from datetime import date
import httpx
import pytest
from fastapi import HTTPException
from backend import mandi


def row(day="15/06/2025", unit="Quintal", state="West Bengal", crop="Potato", price="1,250"):
    fields = [crop, day, "Local", state, "Malda", "Gajol",
              f"₹ 900/{unit}", f"₹ 1,500/{unit}", f"Rs. {price}/{unit}"]
    return "<tr>" + "".join(f"<td><span>{v}</span></td>" for v in fields) + "</tr>"


def test_exact_product_date_and_unit():
    html = row() + row("14/06/2025",price="999") + row("18/06/2025") + row(unit="kg")
    html += row(state="Delhi") + row(crop="Rice") + row(price="1,550")
    records = mandi.parse_prices(html, "potato", "West Bengal", date(2025,6,16))
    assert len(records)==1 and records[0]["price"]==1250 and records[0]["date"]=="2025-06-15"
    assert not mandi.parse_prices(row(crop="Rice"), "paddy-dhan-common", "West Bengal", date(2025,6,16))


def test_cache_fallback(monkeypatch):
    monkeypatch.setattr(mandi, "_cache", {})
    monkeypatch.setattr(mandi.httpx, "get", lambda url, **kw: httpx.Response(
        200, text=row(), request=httpx.Request("GET",url)))
    first = mandi.prices("West Bengal","potato")
    assert first["records"] and not first["stale"]
    def offline(*a,**kw):
        raise httpx.ConnectError("offline")
    monkeypatch.setattr(mandi.httpx, "get", offline)
    assert not mandi.prices("West Bengal","potato")["stale"]
    mandi._cache[first["source"]] = (0, first["records"], False)
    cached = mandi.prices("West Bengal","potato")
    assert cached["records"]==first["records"] and cached["stale"]
    paddy = mandi.prices("West Bengal","paddy-dhan-common")
    assert not paddy["records"] and paddy["benchmark_crop"]=="rice"
    with pytest.raises(HTTPException):
        mandi.prices("invalid","potato")


def test_bag_units_and_price():
    page = "Urea at &#8377;266.50 per 45 kg bag and DAP at ₹1,350 per 50 kg bag"
    assert mandi.parse_bag_prices(page) == mandi.BAG_PRICES
    with pytest.raises(ValueError):
        mandi.parse_bag_prices(page.replace("45 kg", "50 kg"))


def test_fertilizer_snapshot(monkeypatch):
    def offline(*args, **kwargs):
        raise httpx.ConnectError("offline")
    monkeypatch.setattr(mandi, "_fertilizer_cache", {})
    monkeypatch.setattr(httpx, "get", offline)
    report = mandi.fertilizers()
    assert report["saved"] and report["records"][0]["price"] == 266.50
    assert report["source"] == mandi.BULLETIN



def test_market_includes_regions_without_yield_history():
    states = mandi.options()["states"]
    assert len(set(states)) == 36
    assert {"Rajasthan", "Nagaland", "West Bengal"} <= set(states)
