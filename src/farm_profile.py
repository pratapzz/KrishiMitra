"""Farmer onboarding and persistent My Farm (Amar Jomi) profile service."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from src.config import DB_PATH
from src.database import get_connection, utc_now_iso

ALLOWED_LAND_UNITS: tuple[str, ...] = ("bigha", "katha", "acre")
ALLOWED_LANGUAGES: tuple[str, ...] = ("en", "bn", "hi")
ALLOWED_SOIL_TYPES: tuple[str, ...] = (
    "Unknown / Not Tested",
    "Alluvial",
    "Clay / Heavy Loam",
    "Sandy / Loamy Sand",
    "Loamy",
    "Red / Laterite",
    "Black (Regur)",
)
ALLOWED_IRRIGATION_MODES: tuple[str, ...] = (
    "Unknown",
    "Rainfed Only",
    "Limited / Seasonal",
    "Canal / Pond Available",
    "Borewell / Pump Available",
    "Drip / Sprinkler Available",
)
ALLOWED_SEASONS: tuple[str, ...] = (
    "Kharif (Monsoon)",
    "Rabi (Winter)",
    "Zaid (Summer)",
    "Perennial / Year-round",
    "Not Sure",
)


def validate_farm_profile_data(data: Mapping[str, Any]) -> dict[str, Any]:
    """Validate and normalize farmer onboarding / farm profile fields.

    Name and personal identifiers are optional and never required.
    """
    lang = str(data.get("preferred_language", "en")).strip().lower()
    if lang not in ALLOWED_LANGUAGES:
        raise ValueError(f"Unsupported language '{lang}'. Choose from {ALLOWED_LANGUAGES}.")

    land_unit = str(data.get("land_unit", "bigha")).strip().lower()
    if land_unit not in ALLOWED_LAND_UNITS:
        raise ValueError(f"Unsupported land unit '{land_unit}'. Choose from {ALLOWED_LAND_UNITS}.")

    try:
        land_area = float(data.get("land_area", 0.0) or 0.0)
    except (TypeError, ValueError) as exc:
        raise ValueError("Land area must be a valid number.") from exc
    if land_area < 0:
        raise ValueError("Land area cannot be negative.")

    try:
        budget_inr = float(data.get("budget_inr", 0.0) or 0.0)
    except (TypeError, ValueError) as exc:
        raise ValueError("Farming budget must be a valid number.") from exc
    if budget_inr < 0:
        raise ValueError("Farming budget cannot be negative.")

    soil_type = str(data.get("soil_type", "Unknown / Not Tested")).strip() or "Unknown / Not Tested"
    irrigation = str(data.get("irrigation_availability", "Unknown")).strip() or "Unknown"
    season = str(data.get("current_season", "Kharif (Monsoon)")).strip() or "Kharif (Monsoon)"

    return {
        "farmer_name": str(data.get("farmer_name", "") or "").strip(),
        "village": str(data.get("village", "") or "").strip(),
        "district": str(data.get("district", "") or "").strip(),
        "state": str(data.get("state", "") or "").strip(),
        "preferred_language": lang,
        "land_area": round(land_area, 2),
        "land_unit": land_unit,
        "soil_type": soil_type,
        "irrigation_availability": irrigation,
        "budget_inr": round(budget_inr, 2),
        "previous_crop": str(data.get("previous_crop", "") or "").strip(),
        "current_season": season,
    }


def save_farm_profile(
    profile_data: Mapping[str, Any],
    profile_id: int | None = None,
    db_path: Path = DB_PATH,
) -> dict[str, Any]:
    """Create a new farm profile or update an existing one in SQLite."""
    cleaned = validate_farm_profile_data(profile_data)
    now = utc_now_iso()

    with get_connection(db_path) as conn:
        if profile_id is not None:
            existing = conn.execute(
                "SELECT id FROM farm_profiles WHERE id = ?",
                (profile_id,),
            ).fetchone()
            if existing is None:
                raise ValueError(f"Farm profile id={profile_id} was not found.")
            conn.execute(
                """
                UPDATE farm_profiles
                SET farmer_name = ?, village = ?, district = ?, state = ?,
                    preferred_language = ?, land_area = ?, land_unit = ?,
                    soil_type = ?, irrigation_availability = ?, budget_inr = ?,
                    previous_crop = ?, current_season = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    cleaned["farmer_name"],
                    cleaned["village"],
                    cleaned["district"],
                    cleaned["state"],
                    cleaned["preferred_language"],
                    cleaned["land_area"],
                    cleaned["land_unit"],
                    cleaned["soil_type"],
                    cleaned["irrigation_availability"],
                    cleaned["budget_inr"],
                    cleaned["previous_crop"],
                    cleaned["current_season"],
                    now,
                    profile_id,
                ),
            )
            saved_id = profile_id
        else:
            cursor = conn.execute(
                """
                INSERT INTO farm_profiles (
                    farmer_name, village, district, state, preferred_language,
                    land_area, land_unit, soil_type, irrigation_availability,
                    budget_inr, previous_crop, current_season, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cleaned["farmer_name"],
                    cleaned["village"],
                    cleaned["district"],
                    cleaned["state"],
                    cleaned["preferred_language"],
                    cleaned["land_area"],
                    cleaned["land_unit"],
                    cleaned["soil_type"],
                    cleaned["irrigation_availability"],
                    cleaned["budget_inr"],
                    cleaned["previous_crop"],
                    cleaned["current_season"],
                    now,
                    now,
                ),
            )
            saved_id = int(cursor.lastrowid)

        row = conn.execute(
            "SELECT * FROM farm_profiles WHERE id = ?",
            (saved_id,),
        ).fetchone()
        return dict(row)


def get_active_farm_profile(db_path: Path = DB_PATH) -> dict[str, Any] | None:
    """Return the most recently updated farm profile, or None if not onboarded yet."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM farm_profiles ORDER BY updated_at DESC, id DESC LIMIT 1"
        ).fetchone()
        return dict(row) if row is not None else None


def list_farm_profiles(db_path: Path = DB_PATH) -> list[dict[str, Any]]:
    """Return all saved farm profiles ordered by most recently updated."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM farm_profiles ORDER BY updated_at DESC, id DESC"
        ).fetchall()
        return [dict(r) for r in rows]
