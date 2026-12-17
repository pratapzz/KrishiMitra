"""Live local weather & geocoding service supporting Google Weather API with Open-Meteo fallback."""

from __future__ import annotations

from datetime import datetime, timezone
import math
import os
from typing import Any

import httpx

from src.localization import normalize_lang

GOOGLE_WEATHER_URL = "https://weather.googleapis.com/v1/currentConditions:lookup"
GOOGLE_FORECAST_DAYS_URL = "https://weather.googleapis.com/v1/forecast/days:lookup"
GOOGLE_GEOCODE_URL = "https://maps.googleapis.com/maps/api/geocode/json"
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
OPEN_METEO_GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
BIGDATACLOUD_REVERSE_URL = "https://api.bigdatacloud.net/data/reverse-geocode-client"

_CARDINALS_8: tuple[str, ...] = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")

_WMO_WEATHER_LABELS: dict[int, dict[str, str]] = {
    0: {"en": "Clear sky", "bn": "পরিষ্কার আকাশ", "hi": "साफ़ आसमान"},
    1: {"en": "Mainly clear", "bn": "প্রধানত পরিষ্কার", "hi": "मुख्यतः साफ़"},
    2: {"en": "Partly cloudy", "bn": "আংশিক মেঘলা", "hi": "आंशिक बादल"},
    3: {"en": "Overcast", "bn": "মেঘাচ্ছন্ন", "hi": "घने बादल"},
    45: {"en": "Foggy", "bn": "কুয়াশাচ্ছন্ন", "hi": "कोहरा"},
    48: {"en": "Rime fog", "bn": "ঘন কুয়াশা", "hi": "घना कोहरा"},
    51: {"en": "Light drizzle", "bn": "হালকা গুঁড়ি গুঁড়ি বৃষ্টি", "hi": "हल्की बूंदाबांदी"},
    53: {"en": "Moderate drizzle", "bn": "মাঝারি গুঁড়ি গুঁড়ি বৃষ্টি", "hi": "मध्यम बूंदाबांदी"},
    55: {"en": "Dense drizzle", "bn": "ঘন গুঁড়ি গুঁড়ি বৃষ্টি", "hi": "तेज़ बूंदाबांदी"},
    61: {"en": "Light rain", "bn": "হালকা বৃষ্টি", "hi": "हल्की बारिश"},
    63: {"en": "Moderate rain", "bn": "মাঝারি বৃষ্টি", "hi": "मध्यम बारिश"},
    65: {"en": "Heavy rain", "bn": "ভারী বৃষ্টি", "hi": "भारी बारिश"},
    80: {"en": "Rain showers", "bn": "বৃষ্টিপাত", "hi": "बौछारें"},
    81: {"en": "Moderate showers", "bn": "মাঝারি ঝোড়ো বৃষ্টি", "hi": "मध्यम बौछारें"},
    82: {"en": "Violent showers", "bn": "প্রবল বৃষ্টিপাত", "hi": "तेज़ बौछारें"},
    95: {"en": "Thunderstorm", "bn": "বজ্রসহ বৃষ্টি", "hi": "आंधी-तूफ़ान"},
    96: {"en": "Thunderstorm with hail", "bn": "শিলাবৃষ্টি ও বজ্রপাত", "hi": "ओलावृष्टि के साथ तूफ़ान"},
    99: {"en": "Severe thunderstorm", "bn": "তীব্র বজ্রঝড়", "hi": "तेज़ आंधी और ओले"},
}


def get_google_weather_api_key() -> str | None:
    """Return configured Google Weather/Maps API key if present in environment."""
    raw = os.environ.get("GOOGLE_WEATHER_API_KEY") or os.environ.get("GOOGLE_MAPS_API_KEY") or ""
    cleaned = raw.strip()
    return cleaned or None


def is_google_weather_configured() -> bool:
    """Return True when a Google Weather / Maps API key is configured."""
    return get_google_weather_api_key() is not None


def _validate_coordinates(latitude: float, longitude: float) -> tuple[float, float]:
    """Validate finite geographic coordinates."""
    lat = float(latitude)
    lon = float(longitude)
    if not (math.isfinite(lat) and math.isfinite(lon)):
        raise ValueError("Latitude and longitude must be finite numbers.")
    if not (-90.0 <= lat <= 90.0):
        raise ValueError("Latitude must be between -90 and 90.")
    if not (-180.0 <= lon <= 180.0):
        raise ValueError("Longitude must be between -180 and 180.")
    return lat, lon


def _degrees_to_cardinal(degrees: float | None) -> str:
    """Convert wind bearing in degrees to an 8-point compass cardinal."""
    if degrees is None or not math.isfinite(float(degrees)):
        return "N"
    idx = int((float(degrees) + 22.5) // 45.0) % 8
    return _CARDINALS_8[idx]


def _normalize_google_cardinal(cardinal: str | None, degrees: float | None) -> str:
    """Normalize Google's cardinal direction string to short compass code."""
    mapping = {
        "NORTH": "N",
        "NORTH_NORTHEAST": "NE",
        "NORTHEAST": "NE",
        "EAST_NORTHEAST": "NE",
        "EAST": "E",
        "EAST_SOUTHEAST": "SE",
        "SOUTHEAST": "SE",
        "SOUTH_SOUTHEAST": "SE",
        "SOUTH": "S",
        "SOUTH_SOUTHWEST": "SW",
        "SOUTHWEST": "SW",
        "WEST_SOUTHWEST": "SW",
        "WEST": "W",
        "WEST_NORTHWEST": "NW",
        "NORTHWEST": "NW",
        "NORTH_NORTHWEST": "NW",
    }
    if cardinal and cardinal.upper() in mapping:
        return mapping[cardinal.upper()]
    return _degrees_to_cardinal(degrees)


def _classify_condition_from_wmo(wmo_code: int | None, wind_speed_kmh: float) -> str:
    """Classify weather animation category strictly from real WMO code & wind speed."""
    if wmo_code is not None:
        if 95 <= wmo_code <= 99:
            return "thunderstorm"
        if 51 <= wmo_code <= 67 or 80 <= wmo_code <= 82:
            return "rainy"
        if wmo_code in (45, 48):
            return "foggy"
        if wind_speed_kmh >= 22.0 and wmo_code in (0, 1, 2, 3):
            return "windy"
        if wmo_code in (2, 3):
            return "cloudy"
        if wmo_code in (0, 1):
            return "sunny"
    if wind_speed_kmh >= 22.0:
        return "windy"
    return "cloudy"


def _classify_condition_from_google(condition_type: str | None, wind_speed_kmh: float) -> str:
    """Classify weather animation category strictly from Google Weather condition type & wind."""
    ctype = (condition_type or "").upper()
    if "THUNDER" in ctype or "STORM" in ctype:
        return "thunderstorm"
    if any(tok in ctype for tok in ("RAIN", "SHOWER", "DRIZZLE", "DOWNPOUR")):
        return "rainy"
    if any(tok in ctype for tok in ("FOG", "MIST", "HAZE", "SMOKE")):
        return "foggy"
    if "WIND" in ctype or wind_speed_kmh >= 22.0:
        return "windy"
    if any(tok in ctype for tok in ("CLOUD", "OVERCAST")):
        return "cloudy"
    if any(tok in ctype for tok in ("CLEAR", "SUN")):
        return "sunny"
    return "cloudy"


def _wmo_description(code: int | None, lang: str) -> str:
    """Map WMO weather code to a localized condition string."""
    safe_lang = normalize_lang(lang)
    if code is None:
        return {"en": "Current weather", "bn": "বর্তমান আবহাওয়া", "hi": "वर्तमान मौसम"}[safe_lang]
    if code in _WMO_WEATHER_LABELS:
        return _WMO_WEATHER_LABELS[code][safe_lang]
    if 50 <= code <= 69 or 80 <= code <= 82:
        return _WMO_WEATHER_LABELS[61][safe_lang]
    if 95 <= code <= 99:
        return _WMO_WEATHER_LABELS[95][safe_lang]
    return _WMO_WEATHER_LABELS[2][safe_lang]


def _format_coord_label(lat: float, lon: float) -> str:
    return f"{lat:.3f}, {lon:.3f}"


def _reverse_geocode_free(client: httpx.Client, lat: float, lon: float, lang: str) -> str:
    """Resolve city/locality name without an API key; fall back to coordinates on failure."""
    try:
        resp = client.get(
            BIGDATACLOUD_REVERSE_URL,
            timeout=min(client.timeout.read or 3.0, 3.0),
            params={"latitude": lat, "longitude": lon, "localityLanguage": normalize_lang(lang)},
        )
        if resp.status_code == 200:
            data = resp.json()
            parts = [
                str(data.get("city") or data.get("locality") or "").strip(),
                str(data.get("principalSubdivision") or "").strip(),
                str(data.get("countryName") or "").strip(),
            ]
            deduped: list[str] = []
            for part in parts:
                if part and part not in deduped:
                    deduped.append(part)
            if deduped:
                return ", ".join(deduped[:2])
    except Exception:
        pass
    return _format_coord_label(lat, lon)


def _reverse_geocode_google(
    client: httpx.Client,
    lat: float,
    lon: float,
    lang: str,
    api_key: str,
) -> str | None:
    """Resolve locality via Google Geocoding API when enabled on the Google key."""
    try:
        resp = client.get(
            GOOGLE_GEOCODE_URL,
            params={"latlng": f"{lat},{lon}", "language": normalize_lang(lang), "key": api_key},
        )
        if resp.status_code != 200:
            return None
        payload = resp.json()
        results = payload.get("results") or []
        if not results:
            return None
        components = results[0].get("address_components") or []
        locality = ""
        admin_area = ""
        for comp in components:
            types = comp.get("types") or []
            if not locality and ("locality" in types or "administrative_area_level_2" in types):
                locality = str(comp.get("long_name") or "").strip()
            if not admin_area and "administrative_area_level_1" in types:
                admin_area = str(comp.get("long_name") or "").strip()
        parts = [p for p in (locality, admin_area) if p]
        if parts:
            return ", ".join(parts)
        formatted = str(results[0].get("formatted_address") or "").strip()
        return formatted or None
    except Exception:
        return None


def _fetch_google_sun_events(
    client: httpx.Client,
    lat: float,
    lon: float,
    api_key: str,
) -> tuple[str | None, str | None]:
    """Best-effort fetch of today's sunrise/sunset via Google Weather forecast/days:lookup."""
    try:
        resp = client.get(
            GOOGLE_FORECAST_DAYS_URL,
            params={
                "key": api_key,
                "location.latitude": lat,
                "location.longitude": lon,
                "days": 1,
            },
        )
        if resp.status_code != 200:
            return None, None
        days = resp.json().get("forecastDays") or []
        if not days:
            return None, None
        sun_events = days[0].get("sunEvents") or {}
        sunrise = sun_events.get("sunriseTime")
        sunset = sun_events.get("sunsetTime")
        return (str(sunrise) if sunrise else None, str(sunset) if sunset else None)
    except Exception:
        return None, None


def _fetch_from_google_weather(
    client: httpx.Client,
    lat: float,
    lon: float,
    lang: str,
    api_key: str,
) -> dict[str, Any]:
    """Query Google Maps Platform Weather API currentConditions:lookup."""
    safe_lang = normalize_lang(lang)
    resp = client.get(
        GOOGLE_WEATHER_URL,
        params={
            "key": api_key,
            "location.latitude": lat,
            "location.longitude": lon,
            "unitsSystem": "METRIC",
            "languageCode": safe_lang,
        },
    )
    resp.raise_for_status()
    data = resp.json()

    temp_obj = data.get("temperature") or {}
    feels_obj = data.get("feelsLikeTemperature") or {}
    dew_obj = data.get("dewPoint") or {}
    cond_obj = data.get("weatherCondition") or {}
    desc_obj = cond_obj.get("description") or {}
    precip_obj = data.get("precipitation") or {}
    qpf_obj = precip_obj.get("qpf") or {}
    prob_raw = precip_obj.get("probability")
    if isinstance(prob_raw, dict):
        rain_prob_val = prob_raw.get("percent", 0)
    else:
        rain_prob_val = prob_raw if prob_raw is not None else 0
    history_qpf = ((data.get("currentConditionsHistory") or {}).get("qpf")) or {}
    wind_obj = data.get("wind") or {}
    wind_speed_obj = wind_obj.get("speed") or {}
    wind_gust_obj = wind_obj.get("gust") or {}
    wind_dir_obj = wind_obj.get("direction") or {}
    pressure_obj = data.get("airPressure") or {}
    vis_obj = data.get("visibility") or {}
    tz_obj = data.get("timeZone") or {}

    rainfall_val = qpf_obj.get("quantity")
    if rainfall_val is None:
        rainfall_val = history_qpf.get("quantity")
    if rainfall_val is None:
        rainfall_val = 0.0

    wind_speed_kmh = round(float(wind_speed_obj.get("value", 0.0)), 1)
    wind_dir_deg = wind_dir_obj.get("degrees")
    wind_cardinal = _normalize_google_cardinal(
        wind_dir_obj.get("cardinal"),
        float(wind_dir_deg) if wind_dir_deg is not None else None,
    )

    location_name = (
        _reverse_geocode_google(client, lat, lon, safe_lang, api_key)
        or _reverse_geocode_free(client, lat, lon, safe_lang)
    )
    sunrise, sunset = _fetch_google_sun_events(client, lat, lon, api_key)

    icon_base = str(cond_obj.get("iconBaseUri") or "").strip()
    icon_url = f"{icon_base}.svg" if icon_base else None
    cond_type = cond_obj.get("type")

    temp_c = round(float(temp_obj.get("degrees", 0.0)), 1)
    dew_c = (
        round(float(dew_obj.get("degrees")), 1)
        if dew_obj.get("degrees") is not None
        else None
    )
    vis_km = (
        round(float(vis_obj.get("distance")), 1)
        if vis_obj.get("distance") is not None
        else None
    )

    return {
        "provider": "google_weather",
        "provider_label": "Google Live Weather",
        "google_weather_configured": True,
        "is_fallback": False,
        "location_name": location_name,
        "latitude": round(lat, 5),
        "longitude": round(lon, 5),
        "temperature": temp_c,
        "feels_like": round(float(feels_obj.get("degrees", temp_c)), 1),
        "humidity": round(float(data.get("relativeHumidity", 0.0)), 1),
        "pressure_hpa": round(float(pressure_obj.get("meanSeaLevelMillibars", 1013.0)), 1),
        "rainfall": round(max(0.0, float(rainfall_val)), 2),
        "rain_probability": int(round(max(0.0, min(100.0, float(rain_prob_val or 0))))),
        "cloud_cover": int(round(max(0.0, min(100.0, float(data.get("cloudCover", 0) or 0))))),
        "uv_index": round(float(data.get("uvIndex", 0.0) or 0.0), 1),
        "dew_point": dew_c,
        "visibility_km": vis_km,
        "wind_speed_kmh": wind_speed_kmh,
        "wind_gust_kmh": round(float(wind_gust_obj.get("value", wind_speed_kmh)), 1),
        "wind_direction_deg": int(round(float(wind_dir_deg))) if wind_dir_deg is not None else 0,
        "wind_direction_cardinal": wind_cardinal,
        "sunrise": sunrise,
        "sunset": sunset,
        "is_daytime": bool(data.get("isDaytime", True)),
        "condition_category": _classify_condition_from_google(
            str(cond_type) if cond_type else None,
            wind_speed_kmh,
        ),
        "condition_text": str(desc_obj.get("text") or cond_type or "Current weather"),
        "icon_url": icon_url,
        "observed_at": str(data.get("currentTime") or datetime.now(timezone.utc).isoformat()),
        "timezone": str(tz_obj.get("id") or "UTC"),
        "note": "",
    }


def _match_current_hour_index(hourly_times: list[str], current_time: str | None) -> int:
    """Find the hourly index matching current observation hour prefix."""
    if not hourly_times:
        return 0
    if current_time and len(current_time) >= 13:
        hour_prefix = current_time[:13]
        for idx, t_str in enumerate(hourly_times):
            if str(t_str).startswith(hour_prefix):
                return idx
    return 0


def _daily_outlook(daily: dict, lang: str) -> list[dict]:
    """Keep provider-local calendar dates and distinguish missing readings from zero."""
    days = []
    for i, day in enumerate((daily.get("time") or [])[:7]):
        try:
            date = datetime.strptime(day, "%Y-%m-%d").date().isoformat()
        except (ValueError, TypeError):
            continue

        def value(key):
            arr = daily.get(key) or []
            if i < len(arr) and isinstance(arr[i], (int, float)) and math.isfinite(arr[i]):
                return round(arr[i], 1)
            return None

        code = value("weather_code")
        days.append({
            "date": date, "high": value("temperature_2m_max"), "low": value("temperature_2m_min"),
            "rain": value("precipitation_sum"), "chance": value("precipitation_probability_max"),
            "condition": _wmo_description(code, lang) if code is not None else "—",
            "category": _classify_condition_from_wmo(code, 0) if code is not None else "unknown",
        })
    return days


def _fetch_from_open_meteo(
    client: httpx.Client,
    lat: float,
    lon: float,
    lang: str,
    note: str = "",
) -> dict[str, Any]:
    """Query Open-Meteo live meteorological endpoint (no API key required)."""
    safe_lang = normalize_lang(lang)
    resp = client.get(
        OPEN_METEO_URL,
        params={
            "latitude": lat,
            "longitude": lon,
            "current": (
                "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,"
                "precipitation,rain,weather_code,cloud_cover,pressure_msl,"
                "wind_speed_10m,wind_direction_10m,wind_gusts_10m,dew_point_2m"
            ),
            "hourly": "precipitation_probability,uv_index,visibility",
            "daily": ("sunrise,sunset,precipitation_sum,precipitation_probability_max,"
                      "uv_index_max,temperature_2m_max,temperature_2m_min,weather_code"),
            "timezone": "auto",
            "forecast_days": 7,
        },
    )
    resp.raise_for_status()
    data = resp.json()

    current = data.get("current") or {}
    hourly = data.get("hourly") or {}
    daily = data.get("daily") or {}

    hourly_times = hourly.get("time") or []
    hour_idx = _match_current_hour_index(hourly_times, current.get("time"))

    def _hourly_at(key: str, default: float | None = None) -> float | None:
        arr = hourly.get(key) or []
        if 0 <= hour_idx < len(arr) and arr[hour_idx] is not None:
            return float(arr[hour_idx])
        return default

    daily_precip_list = daily.get("precipitation_sum") or []
    daily_prob_list = daily.get("precipitation_probability_max") or []
    daily_uv_list = daily.get("uv_index_max") or []
    sunrise_list = daily.get("sunrise") or []
    sunset_list = daily.get("sunset") or []

    current_precip = current.get("rain")
    if current_precip is None:
        current_precip = current.get("precipitation")
    if current_precip is None and daily_precip_list:
        daily_val = daily_precip_list[0]
        if daily_val is not None:
            current_precip = daily_val

    rain_prob = _hourly_at("precipitation_probability")
    if rain_prob is None and daily_prob_list and daily_prob_list[0] is not None:
        rain_prob = float(daily_prob_list[0])

    uv_val = _hourly_at("uv_index")
    if uv_val is None and daily_uv_list and daily_uv_list[0] is not None:
        uv_val = float(daily_uv_list[0])

    vis_m = _hourly_at("visibility")
    vis_km = round(vis_m / 1000.0, 1) if vis_m is not None else None

    wmo_code = current.get("weather_code")
    wmo_int = int(wmo_code) if wmo_code is not None else None
    wind_speed_kmh = round(float(current.get("wind_speed_10m", 0.0)), 1)
    wind_dir_deg = current.get("wind_direction_10m")
    wind_deg_int = int(round(float(wind_dir_deg))) if wind_dir_deg is not None else 0

    location_name = _reverse_geocode_free(client, lat, lon, safe_lang)

    return {
        "provider": "open_meteo",
        "forecast": _daily_outlook(daily, safe_lang),
        "provider_label": "Live Weather (Open-Meteo)",
        "google_weather_configured": is_google_weather_configured(),
        "is_fallback": True,
        "location_name": location_name,
        "latitude": round(lat, 5),
        "longitude": round(lon, 5),
        "temperature": round(float(current.get("temperature_2m", 0.0)), 1),
        "feels_like": round(
            float(current.get("apparent_temperature", current.get("temperature_2m", 0.0))),
            1,
        ),
        "humidity": round(float(current.get("relative_humidity_2m", 0.0)), 1),
        "pressure_hpa": round(float(current.get("pressure_msl", 1013.0)), 1),
        "rainfall": round(max(0.0, float(current_precip or 0.0)), 2),
        "rain_probability": int(round(max(0.0, min(100.0, float(rain_prob or 0.0))))),
        "cloud_cover": int(round(max(0.0, min(100.0, float(current.get("cloud_cover", 0) or 0))))),
        "uv_index": round(max(0.0, float(uv_val or 0.0)), 1),
        "dew_point": (
            round(float(current.get("dew_point_2m")), 1)
            if current.get("dew_point_2m") is not None
            else None
        ),
        "visibility_km": vis_km,
        "wind_speed_kmh": wind_speed_kmh,
        "wind_gust_kmh": round(float(current.get("wind_gusts_10m", wind_speed_kmh)), 1),
        "wind_direction_deg": wind_deg_int,
        "wind_direction_cardinal": _degrees_to_cardinal(wind_deg_int),
        "sunrise": str(sunrise_list[0]) if sunrise_list else None,
        "sunset": str(sunset_list[0]) if sunset_list else None,
        "is_daytime": bool(current.get("is_day", 1)),
        "condition_category": _classify_condition_from_wmo(wmo_int, wind_speed_kmh),
        "condition_text": _wmo_description(wmo_int, safe_lang),
        "icon_url": None,
        "observed_at": str(current.get("time") or datetime.now(timezone.utc).isoformat()),
        "timezone": str(data.get("timezone") or "auto"),
        "note": note,
    }


def fetch_live_weather(
    latitude: float,
    longitude: float,
    lang: str = "en",
    timeout_seconds: float = 18.0,
) -> dict[str, Any]:
    """Fetch live weather for GPS coordinates via Google Weather API or Open-Meteo fallback."""
    lat, lon = _validate_coordinates(latitude, longitude)
    safe_lang = normalize_lang(lang)
    api_key = get_google_weather_api_key()

    with httpx.Client(timeout=timeout_seconds) as client:
        if api_key:
            try:
                return _fetch_from_google_weather(client, lat, lon, safe_lang, api_key)
            except httpx.HTTPError as exc:
                return _fetch_from_open_meteo(
                    client,
                    lat,
                    lon,
                    safe_lang,
                    note=f"Google Weather API fallback ({exc.__class__.__name__}).",
                )

        return _fetch_from_open_meteo(client, lat, lon, safe_lang)


def search_weather_locations(
    query: str,
    lang: str = "en",
    limit: int = 6,
    timeout_seconds: float = 6.0,
) -> list[dict[str, Any]]:
    """Search matching cities/towns/districts for manual weather location selection."""
    cleaned = query.strip()
    if len(cleaned) < 2:
        return []
    safe_lang = normalize_lang(lang)
    safe_limit = max(1, min(10, int(limit)))

    with httpx.Client(timeout=timeout_seconds) as client:
        key = get_google_weather_api_key()
        if key:
            try:
                response = client.get(GOOGLE_GEOCODE_URL, params={
                    "address": cleaned, "language": safe_lang, "key": key,
                }, timeout=3)
                response.raise_for_status()
                matches = []
                for item in response.json().get("results", [])[:safe_limit]:
                    point = item["geometry"]["location"]
                    label = item["formatted_address"]
                    matches.append({"display_name": label, "name": label.split(",")[0],
                                    "admin1": "", "country": label.split(",")[-1].strip(),
                                    "latitude": point["lat"], "longitude": point["lng"]})
                if matches:
                    return matches
            except (httpx.HTTPError, KeyError, TypeError, ValueError):
                pass
        resp = client.get(
            OPEN_METEO_GEOCODE_URL,
            params={
                "name": cleaned,
                "count": safe_limit,
                "language": safe_lang,
                "format": "json",
            },
        )
        resp.raise_for_status()
        results = resp.json().get("results") or []
        locations: list[dict[str, Any]] = []
        for item in results:
            name = str(item.get("name") or "").strip()
            admin1 = str(item.get("admin1") or "").strip()
            country = str(item.get("country") or "").strip()
            lat = item.get("latitude")
            lon = item.get("longitude")
            if not name or lat is None or lon is None:
                continue
            parts = [p for p in (name, item.get("admin2"), admin1, country) if p]
            locations.append(
                {
                    "name": name,
                    "admin1": admin1,
                    "country": country,
                    "display_name": ", ".join(parts),
                    "latitude": round(float(lat), 5),
                    "longitude": round(float(lon), 5),
                }
            )
        return locations
