"""Tests for live weather service (Google Weather API primary + Open-Meteo fallback)."""

from __future__ import annotations

from typing import Any

from fastapi.testclient import TestClient
import httpx
import pytest

from backend.main import app
from src.weather_service import fetch_live_weather


class _FakeResponse:
    def __init__(self, status_code: int, payload: dict[str, Any]) -> None:
        self.status_code = status_code
        self._payload = payload

    def json(self) -> dict[str, Any]:
        return self._payload

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            request = httpx.Request("GET", "https://example.test")
            response = httpx.Response(self.status_code, request=request)
            raise httpx.HTTPStatusError("HTTP error", request=request, response=response)


def test_google_weather_primary_when_key_configured(monkeypatch: pytest.MonkeyPatch) -> None:
    """When GOOGLE_WEATHER_API_KEY is set, Google Weather API is queried first."""
    monkeypatch.setenv("GOOGLE_WEATHER_API_KEY", "test-google-key")
    called_urls: list[str] = []

    def fake_get(self: httpx.Client, url: str, params: dict[str, Any] | None = None) -> _FakeResponse:
        called_urls.append(url)
        if "currentConditions:lookup" in url:
            assert params is not None
            assert params["key"] == "test-google-key"
            assert params["location.latitude"] == 22.5726
            assert params["location.longitude"] == 88.3639
            return _FakeResponse(
                200,
                {
                    "currentTime": "2026-12-16T18:00:00Z",
                    "timeZone": {"id": "Asia/Kolkata"},
                    "isDaytime": True,
                    "temperature": {"degrees": 24.3, "unit": "CELSIUS"},
                    "feelsLikeTemperature": {"degrees": 25.0, "unit": "CELSIUS"},
                    "dewPoint": {"degrees": 17.8, "unit": "CELSIUS"},
                    "relativeHumidity": 68,
                    "cloudCover": 35,
                    "uvIndex": 4,
                    "airPressure": {"meanSeaLevelMillibars": 1014.2},
                    "visibility": {"distance": 10.0},
                    "precipitation": {
                        "probability": {"percent": 20},
                        "qpf": {"quantity": 1.2},
                    },
                    "wind": {
                        "speed": {"value": 9.4},
                        "gust": {"value": 14.0},
                        "direction": {"degrees": 315, "cardinal": "NORTHWEST"},
                    },
                    "weatherCondition": {
                        "type": "PARTLY_CLOUDY",
                        "description": {"text": "Partly cloudy"},
                        "iconBaseUri": "https://maps.gstatic.com/weather/v1/partly_cloudy",
                    },
                },
            )
        if "forecast/days:lookup" in url:
            return _FakeResponse(
                200,
                {
                    "forecastDays": [
                        {
                            "sunEvents": {
                                "sunriseTime": "2026-12-16T00:40:00Z",
                                "sunsetTime": "2026-12-16T11:25:00Z",
                            }
                        }
                    ]
                },
            )
        if "maps.googleapis.com" in url:
            return _FakeResponse(
                200,
                {
                    "results": [
                        {
                            "address_components": [
                                {"long_name": "Kolkata", "types": ["locality"]},
                                {"long_name": "West Bengal", "types": ["administrative_area_level_1"]},
                            ]
                        }
                    ]
                },
            )
        raise AssertionError(f"Unexpected URL: {url}")

    monkeypatch.setattr(httpx.Client, "get", fake_get)

    res = fetch_live_weather(22.5726, 88.3639, lang="en")
    assert res["provider"] == "google_weather"
    assert res["provider_label"] == "Google Live Weather"
    assert res["google_weather_configured"] is True
    assert res["temperature"] == 24.3
    assert res["humidity"] == 68.0
    assert res["pressure_hpa"] == 1014.2
    assert res["rain_probability"] == 20
    assert res["cloud_cover"] == 35
    assert res["uv_index"] == 4.0
    assert res["wind_direction_cardinal"] == "NW"
    assert res["sunrise"] == "2026-12-16T00:40:00Z"
    assert res["sunset"] == "2026-12-16T11:25:00Z"
    assert res["condition_category"] == "cloudy"
    assert res["rainfall"] == 1.2
    assert res["location_name"] == "Kolkata, West Bengal"
    assert any("currentConditions:lookup" in u for u in called_urls)


@pytest.mark.parametrize("geocode_timeout", [False, True])
def test_open_meteo_fallback_without_google_key(
    monkeypatch: pytest.MonkeyPatch, geocode_timeout: bool
) -> None:
    """Without a Google key, Open-Meteo + reverse geocode serve live weather."""
    monkeypatch.delenv("GOOGLE_WEATHER_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_MAPS_API_KEY", raising=False)

    def fake_get(
        self: httpx.Client, url: str, params: dict[str, Any] | None = None,
        timeout: float | None = None,
    ) -> _FakeResponse:
        if "open-meteo.com" in url:
            return _FakeResponse(
                200,
                {
                    "timezone": "Asia/Kolkata",
                    "current": {
                        "time": "2026-12-16T14:30",
                        "temperature_2m": 21.8,
                        "apparent_temperature": 22.1,
                        "relative_humidity_2m": 74,
                        "is_day": 1,
                        "precipitation": 0.0,
                        "rain": 0.0,
                        "weather_code": 61,
                        "cloud_cover": 80,
                        "pressure_msl": 1011.6,
                        "wind_speed_10m": 7.5,
                        "wind_direction_10m": 135,
                        "wind_gusts_10m": 12.2,
                        "dew_point_2m": 16.9,
                    },
                    "hourly": {
                        "time": ["2026-12-16T14:00"],
                        "precipitation_probability": [70],
                        "uv_index": [3.2],
                        "visibility": [9500],
                    },
                    "daily": {
                        "sunrise": ["2026-12-16T06:08"],
                        "sunset": ["2026-12-16T16:54"],
                        "time": ["2026-12-16"],
                        "precipitation_sum": [0.4],
                    },
                },
            )
        if "bigdatacloud.net" in url:
            assert timeout == 3.0
            if geocode_timeout:
                raise httpx.ReadTimeout("slow reverse lookup")
            return _FakeResponse(
                200,
                {"city": "Barasat", "principalSubdivision": "West Bengal", "countryName": "India"},
            )
        raise AssertionError(f"Unexpected URL: {url}")

    monkeypatch.setattr(httpx.Client, "get", fake_get)

    res = fetch_live_weather(22.72, 88.48, lang="bn")
    assert res["provider"] == "open_meteo"
    assert res["google_weather_configured"] is False
    assert res["temperature"] == 21.8
    assert res["humidity"] == 74.0
    assert res["pressure_hpa"] == 1011.6
    assert res["rain_probability"] == 70
    assert res["cloud_cover"] == 80
    assert res["uv_index"] == 3.2
    assert res["wind_direction_cardinal"] == "SE"
    assert res["sunrise"] == "2026-12-16T06:08"
    assert res["sunset"] == "2026-12-16T16:54"
    assert res["condition_category"] == "rainy"
    assert res["rainfall"] == 0.0
    assert res["forecast"][0]["rain"] == 0.4
    if geocode_timeout:
        assert "22.72" in res["location_name"] and "88.48" in res["location_name"]
    else:
        assert res["location_name"] == "Barasat, West Bengal"


def test_fastapi_live_weather_and_location_search_endpoints(monkeypatch: pytest.MonkeyPatch) -> None:
    """FastAPI /api/weather/live and /api/weather/search-location validate params and return data."""
    client = TestClient(app)

    bad = client.get("/api/weather/live?lat=120&lon=88")
    assert bad.status_code == 422

    monkeypatch.setattr(
        "backend.main.fetch_live_weather",
        lambda lat, lon, lang="en": {
            "provider": "google_weather",
            "provider_label": "Google Live Weather",
            "google_weather_configured": True,
            "is_fallback": False,
            "location_name": "Kolkata, West Bengal",
            "latitude": lat,
            "longitude": lon,
            "temperature": 25.0,
            "feels_like": 25.5,
            "humidity": 65.0,
            "pressure_hpa": 1013.0,
            "rainfall": 0.0,
            "rain_probability": 10,
            "cloud_cover": 15,
            "uv_index": 5.0,
            "dew_point": 17.5,
            "visibility_km": 10.0,
            "wind_speed_kmh": 8.0,
            "wind_gust_kmh": 11.0,
            "wind_direction_deg": 180,
            "wind_direction_cardinal": "S",
            "sunrise": "2026-12-16T06:08",
            "sunset": "2026-12-16T16:54",
            "is_daytime": True,
            "condition_category": "sunny",
            "condition_text": "Clear",
            "icon_url": None,
            "observed_at": "2026-12-16T18:00:00Z",
            "timezone": "Asia/Kolkata",
            "note": "",
        },
    )
    ok = client.get("/api/weather/live?lat=22.57&lon=88.36&lang=en")
    assert ok.status_code == 200
    assert ok.json()["location_name"] == "Kolkata, West Bengal"

    monkeypatch.setattr(
        "backend.main.search_weather_locations",
        lambda q, lang="en": [
            {
                "name": "Barasat",
                "admin1": "West Bengal",
                "country": "India",
                "display_name": "Barasat, West Bengal, India",
                "latitude": 22.722,
                "longitude": 88.481,
            }
        ],
    )
    search_resp = client.get("/api/weather/search-location?q=Barasat&lang=en")
    assert search_resp.status_code == 200
    assert search_resp.json()["locations"][0]["name"] == "Barasat"


def test_outlook_preserves_missing_data_and_limits_week():
    from src.weather_service import _daily_outlook
    week = _daily_outlook({"time": [f"2026-12-{d}" for d in range(10, 19)],
                           "precipitation_sum": [0, None], "temperature_2m_min": [-2],
                           "weather_code": [0, 95]}, "en")
    assert len(week) == 7
    assert week[0]["low"] == -2 and week[0]["rain"] == 0
    assert week[1]["rain"] is None and week[1]["category"] == "thunderstorm"
    assert week[2]["high"] is None and week[2]["chance"] is None
    assert _daily_outlook({}, "bn") == []


def test_google_place_search_and_fallback(monkeypatch):
    from src.weather_service import search_weather_locations

    monkeypatch.setenv("GOOGLE_WEATHER_API_KEY", "unit-test")
    calls = []

    def get(self, url, params, **kwargs):
        calls.append(url)
        if "googleapis" in url:
            if params["address"] == "Kolkata":
                return _FakeResponse(200, {"results": [{"formatted_address": "Kolkata, India",
                    "geometry": {"location": {"lat": 22.57, "lng": 88.36}}}]})
            return _FakeResponse(403, {})
        return _FakeResponse(200, {"results": [
            {"name": "Barasat", "latitude": 22.72, "longitude": 88.48}]})

    monkeypatch.setattr(httpx.Client, "get", get)
    assert search_weather_locations("Kolkata")[0]["longitude"] == 88.36
    assert len(calls) == 1
    assert search_weather_locations("Barasat")[0]["latitude"] == 22.72
    assert "open-meteo.com" in calls[-1]
