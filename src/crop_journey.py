"""Amar Fasal - Persistent Crop Journey & Timeline tracker backed by SQLite."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.config import DB_PATH
from src.database import get_connection, utc_now_iso

ALLOWED_JOURNEY_STATUSES: tuple[str, ...] = ("Planned", "Active", "Harvested")
ALLOWED_EVENT_TYPES: tuple[str, ...] = (
    "Sowing",
    "Watering",
    "Fertilizer",
    "Growth Observation",
    "Problem Noticed",
    "Harvest",
    "Other",
)


def create_crop_journey(
    farm_id: int,
    crop_name: str,
    sowing_date: str,
    land_area: float = 0.0,
    land_unit: str = "bigha",
    seed_info: str = "",
    harvest_date: str = "",
    status: str = "Active",
    notes: str = "",
    language: str = "en",
    db_path: Path = DB_PATH,
) -> dict[str, Any]:
    """Create a crop journey record and automatically add its initial sowing timeline event."""
    clean_crop = crop_name.strip()
    if not clean_crop:
        raise ValueError("Crop name is required to start a Crop Journey.")
    if land_area < 0:
        raise ValueError("Land area cannot be negative.")
    if status not in ALLOWED_JOURNEY_STATUSES:
        raise ValueError(f"Invalid journey status '{status}'. Choose from {ALLOWED_JOURNEY_STATUSES}.")

    clean_sowing = sowing_date.strip()
    if not clean_sowing:
        raise ValueError("Sowing date is required.")

    now = utc_now_iso()
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO crop_journeys (
                farm_id, crop_name, sowing_date, land_area, land_unit,
                seed_info, harvest_date, status, notes, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                farm_id,
                clean_crop,
                clean_sowing,
                round(float(land_area), 2),
                land_unit.strip().lower() or "bigha",
                seed_info.strip(),
                harvest_date.strip(),
                status,
                notes.strip(),
                now,
                now,
            ),
        )
        journey_id = int(cursor.lastrowid)

        seed_note = f"Seed: {seed_info.strip()}" if seed_info.strip() else "Crop cycle started"
        if notes.strip():
            seed_note = f"{seed_note} | {notes.strip()}"
        conn.execute(
            """
            INSERT INTO crop_timeline_events (
                journey_id, event_date, event_type, title, details, language, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                journey_id,
                clean_sowing,
                "Sowing",
                f"Sowed {clean_crop}",
                seed_note,
                language,
                now,
            ),
        )

        row = conn.execute("SELECT * FROM crop_journeys WHERE id = ?", (journey_id,)).fetchone()
        return dict(row)


def list_crop_journeys(farm_id: int, db_path: Path = DB_PATH) -> list[dict[str, Any]]:
    """Return all crop journeys for a given farm profile, newest first."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM crop_journeys WHERE farm_id = ? ORDER BY sowing_date DESC, id DESC",
            (farm_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def update_crop_journey(
    journey_id: int,
    status: str,
    harvest_date: str = "",
    notes: str = "",
    db_path: Path = DB_PATH,
) -> dict[str, Any]:
    """Update crop journey status, harvest date, or notes."""
    if status not in ALLOWED_JOURNEY_STATUSES:
        raise ValueError(f"Invalid journey status '{status}'.")
    now = utc_now_iso()
    with get_connection(db_path) as conn:
        conn.execute(
            """
            UPDATE crop_journeys
            SET status = ?, harvest_date = ?, notes = ?, updated_at = ?
            WHERE id = ?
            """,
            (status, harvest_date.strip(), notes.strip(), now, journey_id),
        )
        row = conn.execute("SELECT * FROM crop_journeys WHERE id = ?", (journey_id,)).fetchone()
        if row is None:
            raise ValueError(f"Crop journey id={journey_id} not found.")
        return dict(row)


def add_timeline_event(
    journey_id: int,
    event_date: str,
    event_type: str,
    title: str,
    details: str = "",
    language: str = "en",
    db_path: Path = DB_PATH,
) -> dict[str, Any]:
    """Append a dated observation or activity event to a crop journey timeline."""
    if event_type not in ALLOWED_EVENT_TYPES:
        raise ValueError(f"Invalid event type '{event_type}'. Choose from {ALLOWED_EVENT_TYPES}.")
    clean_title = title.strip()
    if not clean_title:
        raise ValueError("Event summary/title is required.")
    clean_date = event_date.strip()
    if not clean_date:
        raise ValueError("Event date is required.")

    now = utc_now_iso()
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO crop_timeline_events (
                journey_id, event_date, event_type, title, details, language, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (journey_id, clean_date, event_type, clean_title, details.strip(), language, now),
        )
        event_id = int(cursor.lastrowid)
        if event_type == "Harvest":
            conn.execute(
                "UPDATE crop_journeys SET status = 'Harvested', harvest_date = ?, updated_at = ? WHERE id = ?",
                (clean_date, now, journey_id),
            )
        row = conn.execute(
            "SELECT * FROM crop_timeline_events WHERE id = ?",
            (event_id,),
        ).fetchone()
        return dict(row)


def get_crop_timeline(journey_id: int, db_path: Path = DB_PATH) -> list[dict[str, Any]]:
    """Return chronological timeline events for a crop journey."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM crop_timeline_events WHERE journey_id = ? ORDER BY event_date ASC, id ASC",
            (journey_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def delete_crop_journey(journey_id: int, db_path: Path = DB_PATH) -> None:
    """Delete a crop journey and its associated timeline events."""
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM crop_journeys WHERE id = ?", (journey_id,))
