"""Dated wholesale observations. No interpolation or substitution between products."""
from datetime import date, datetime, timedelta, timezone
from html import unescape
import json
import os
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



STATES = sorted(set(YIELDS) | {"Andaman and Nicobar Islands","Chandigarh",
    "Dadra and Nagar Haveli and Daman and Diu","Ladakh","Lakshadweep","Rajasthan"})
RESOURCE = "9ef84268-d588-465a-a308-a864a43d0070"
GOV = "https://data.gov.in/apis/" + RESOURCE


def clean(day, market, district, variety, low, high, price, today):
    lo, hi, mid = map(float,(low,high,price))
    if day>today or not 0<lo<=mid<=hi<1000000 or not market:
        raise ValueError()
    return dict(date=day.isoformat(),market=market,district=district,
                variety=variety,low=lo,high=hi,price=mid)


def official(state,crop,today,key):
    name = {"paddy-dhan-common":"Paddy(Dhan)(Common)","green-chilli":"Green Chilli",
            "bajra":"Bajra(Pearl Millet/Cumbu)"}.get(crop,crop.title())
    result=[]
    res=httpx.get("https://api.data.gov.in/resource/"+RESOURCE,params={
        "api-key":key,"format":"json","limit":1000,"filters[state]":state,
        "filters[commodity]":name},timeout=8)
    res.raise_for_status()
    for r in res.json().get("records",[]):
        try:
            if slug(r["state"])!=slug(state) or slug(r["commodity"])!=slug(name):
                continue
            result.append(clean(datetime.strptime(r["arrival_date"],"%d/%m/%Y").date(),r["market"],
                r["district"],r["variety"],r["min_price"],r["max_price"],r["modal_price"],today))
        except (KeyError,ValueError,TypeError):
            continue
    return result


def parse_acrop(page,state,crop,today):
    # Decode the published AGMARKNET market rows, including split page chunks.
    chunks=re.findall(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)',page)
    stream="".join(json.loads(x) for x in chunks)
    if "agmarknet" not in page.lower() or "quintal" not in page.lower():
        return []
    result=[]
    for match in re.finditer(r'"rows":\[',stream):
        rows,_=json.JSONDecoder().raw_decode(stream[match.end()-1:])
        for r in rows:
            try:
                if r["state"]!=slug(state) or not r["href"].endswith("/"+crop):
                    continue
                result.append(clean(date.fromisoformat(r["date"]),r["name"],r["district"],
                    r.get("variety",""),r["min"],r["max"],r["price"],today))
            except (KeyError,ValueError,TypeError):
                continue
    return result


@router.get("/options")
def options():
    return {"states":STATES,"crops":CROPS}


@router.get("/prices")
def prices(state:str,crop:str,refresh:bool=False):
    if state not in STATES or crop not in CROPS:
        raise HTTPException(400,"Unsupported state or crop")
    today=datetime.now(IST).date()
    now=time.monotonic()
    name={"paddy-dhan-common":"paddy","green-chilli":"green-chilli"}.get(crop,crop)
    url=f"https://acrop.app/prices/{name}/{slug(state)}"
    with _lock:
        saved=_cache.get(url,(0,[],False))
    expiry,records,stale=saved[:3]
    source=saved[3] if len(saved)>3 else url
    if expiry<=now or (refresh and stale and expiry-now<285):
        try:
            key=os.getenv("DATA_GOV_API_KEY")
            parsed=[]
            if key:
                try:
                    parsed=official(state,crop,today,key)
                except (ValueError,TypeError,httpx.HTTPError):
                    pass
            if parsed:
                source=GOV
            else:
                response=httpx.get(url,timeout=10,follow_redirects=True)
                response.raise_for_status()
                parsed=parse_acrop(response.text,state,name,today) or parse_prices(response.text,crop,state,today)
                if not parsed:
                    raise ValueError()
                source=url
            records=sorted(parsed,key=lambda row:row["date"],reverse=True)
            stale=False
        except (httpx.HTTPError, ValueError):
            stale=True
        with _lock:
            _cache[url]=(now+(300 if stale else 1800),records,stale,source)
    benchmark="rice" if crop=="paddy-dhan-common" else crop
    return dict(state=state,crop=crop,today=today.isoformat(),records=records,stale=stale,
        source=source,benchmark=YIELDS.get(state,{}).get(benchmark),benchmark_crop=benchmark)


# This bulletin reports national prices, not district-level dealer quotes.
BULLETIN = "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2348836&lang=1&reg=3"
BAG_PRICES = {"urea": (45, 266.50), "dap": (50, 1350)}
_fertilizer_lock = Lock()
_fertilizer_cache = {}


def parse_bag_prices(html):
    text = " ".join(unescape(re.sub("<[^>]+>", " ", html)).split())
    pattern = r"\b(Urea|DAP) at ₹\s*(\d+(?:,\d{3})*(?:\.\d{1,2})?) per (\d+) kg bag"
    prices = {}
    for name, price, weight in re.findall(pattern, text, re.I):
        key = name.lower()
        value = float(price.replace(",", ""))
        if int(weight) == BAG_PRICES[key][0] and 0 < value < 100000:
            prices[key] = (int(weight), value)
    if prices.keys() != BAG_PRICES.keys():
        raise ValueError("Incomplete fertilizer bulletin")
    return prices


@router.get("/fertilizers")
def fertilizers():
    with _fertilizer_lock:
        if time.monotonic() < _fertilizer_cache.get("expires", 0):
            return _fertilizer_cache["report"]
        try:
            response = httpx.get(BULLETIN, timeout=5, follow_redirects=True)
            response.raise_for_status()
            prices = parse_bag_prices(response.text)
            saved = False
        except (httpx.HTTPError, ValueError):
            prices, saved = BAG_PRICES, True
        report = dict(source=BULLETIN, date="2026-12-12", saved=saved,
                      records=[dict(id=k, kg=prices[k][0], price=prices[k][1]) for k in BAG_PRICES])
        _fertilizer_cache.update(report=report, expires=time.monotonic() + (300 if saved else 21600))
        return report
