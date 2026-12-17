"""Dated wholesale observations. No interpolation or substitution between products."""
from datetime import date, datetime, timedelta, timezone
from html import unescape
import json
import re
from threading import Lock
import time

from fastapi import APIRouter, HTTPException
import httpx
from src.config import PROJECT_ROOT

router = APIRouter(prefix="/api/mandi")
YIELDS = json.loads((PROJECT_ROOT / "data/raw/state_yields.json").read_text())
CROPS = ("potato","paddy-dhan-common","rice","wheat","maize","mustard","onion","tomato",
         "brinjal","green-chilli","garlic","groundnut","soyabean","bajra","cabbage","cauliflower")
IST = timezone(timedelta(hours=5, minutes=30))
_cache = {}
_lock = Lock()


def slug(value):
    return re.sub("[^a-z0-9]+", "-", value.lower()).strip("-")


def parse_prices(page: str, crop: str, state: str, today: date):
    # Read only fully labelled rows. Ignore ads, charts, mobile duplicates and
    # any different units or fallback national listings.
    rows = {}
    for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>", page, re.I | re.S):
        cells = [" ".join(unescape(re.sub("<[^>]+>", " ", cell)).split())
                 for cell in re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.I | re.S)]
        if len(cells) < 9 or slug(cells[0]) != crop or slug(cells[3]) != slug(state):
            continue
        try:
            day = datetime.strptime(cells[1], "%d/%m/%Y").date()
            values = [float(m[1].replace(",", "")) for cell in cells[6:9]
                      if (m := re.fullmatch(r"(?:Rs\.?|₹)\s*([\d,.]+)\s*/\s*Quintal",cell,re.I))]
        except ValueError:
            continue
        if day > today or len(values) != 3 or not 0 < values[0] <= values[2] <= values[1] < 1000000:
            continue
        variety, district, market = cells[2], cells[4], cells[5]
        if not market:
            continue
        key = (district, market, variety)
        if key not in rows or rows[key]["date"] < day.isoformat():
            rows[key] = dict(date=day.isoformat(), market=market, district=district, variety=variety,
                             low=values[0], high=values[1], price=values[2])
    return sorted(rows.values(), key=lambda item: item["date"], reverse=True)


@router.get("/options")
def options():
    return {"states":sorted(YIELDS), "crops":CROPS}


@router.get("/prices")
def prices(state: str, crop: str):
    if state not in YIELDS or crop not in CROPS:
        raise HTTPException(400, "Unsupported state or crop")
    url = f"https://www.commodityonline.com/mandiprices/{crop}/{slug(state)}"
    today = datetime.now(IST).date()
    now = time.monotonic()
    with _lock:
        expiry, records, stale = _cache.get(url, (0, [], False))
    if expiry <= now:
        try:
            response = httpx.get(url, timeout=10)
            response.raise_for_status()
            parsed = parse_prices(response.text, crop, state, today)
            if not parsed:
                raise ValueError("No comparable prices")
            records, stale = parsed, False
        except (httpx.HTTPError, ValueError):
            stale = True
        with _lock:
            _cache[url] = (now + (300 if stale else 1800), records, stale)
    return dict(state=state, crop=crop, today=today.isoformat(), records=records, stale=stale,
                source=url, benchmark=YIELDS[state].get("rice" if crop == "paddy-dhan-common" else crop),
                benchmark_crop="rice" if crop == "paddy-dhan-common" else crop)
