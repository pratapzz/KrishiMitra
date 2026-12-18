"""Persistent SQLite storage initialization and connection utilities for KrishiMitra AI."""

from __future__ import annotations

from contextlib import contextmanager, closing
from contextvars import ContextVar
from datetime import datetime, timezone
import os
from pathlib import Path
import sqlite3
from typing import Iterator

from src.config import DB_PATH

profile_key: ContextVar[str] = ContextVar("profile_key", default="")


def resolve_db_path(db_path: Path | None = None) -> Path:
    """Resolve explicit db_path, KRISHIMITRA_DB_PATH env override, or default DB_PATH."""
    if db_path is not None and db_path != DB_PATH:
        return Path(db_path)
    env_override = os.environ.get("KRISHIMITRA_DB_PATH")
    base = Path(env_override or DB_PATH)
    key = profile_key.get()
    return base.parent / "demo-profiles" / f"{key}.db" if key else base


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS farm_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    farmer_name TEXT NOT NULL DEFAULT '',
    village TEXT NOT NULL DEFAULT '',
    district TEXT NOT NULL DEFAULT '',
    state TEXT NOT NULL DEFAULT '',
    preferred_language TEXT NOT NULL DEFAULT 'en',
    land_area REAL NOT NULL DEFAULT 0.0,
    land_unit TEXT NOT NULL DEFAULT 'bigha',
    soil_type TEXT NOT NULL DEFAULT 'Unknown / Not Tested',
    irrigation_availability TEXT NOT NULL DEFAULT 'Unknown',
    budget_inr REAL NOT NULL DEFAULT 0.0,
    previous_crop TEXT NOT NULL DEFAULT '',
    current_season TEXT NOT NULL DEFAULT 'Kharif',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS crop_journeys (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    farm_id INTEGER NOT NULL,
    crop_name TEXT NOT NULL,
    sowing_date TEXT NOT NULL,
    land_area REAL NOT NULL DEFAULT 0.0,
    land_unit TEXT NOT NULL DEFAULT 'bigha',
    seed_info TEXT NOT NULL DEFAULT '',
    harvest_date TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'Active',
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (farm_id) REFERENCES farm_profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS crop_timeline_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    journey_id INTEGER NOT NULL,
    event_date TEXT NOT NULL,
    event_type TEXT NOT NULL,
    title TEXT NOT NULL,
    details TEXT NOT NULL DEFAULT '',
    language TEXT NOT NULL DEFAULT 'en',
    created_at TEXT NOT NULL,
    FOREIGN KEY (journey_id) REFERENCES crop_journeys(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS farm_expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    farm_id INTEGER NOT NULL,
    journey_id INTEGER,
    expense_date TEXT NOT NULL,
    category TEXT NOT NULL,
    amount_inr REAL NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    FOREIGN KEY (farm_id) REFERENCES farm_profiles(id) ON DELETE CASCADE,
    FOREIGN KEY (journey_id) REFERENCES crop_journeys(id) ON DELETE SET NULL
);
"""


def init_db(db_path: Path | None = None) -> Path:
    """Create the SQLite database file and schema tables if they do not exist."""
    target = resolve_db_path(db_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(target) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(SCHEMA_SQL)
        conn.commit()
    return target


@contextmanager
def get_connection(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    """Yield an initialized SQLite connection with Row factory and foreign keys enabled."""
    from src import cloud_store
    if profile_key.get().startswith("google-") and cloud_store.enabled() and db_path in (None, DB_PATH):
        with cloud_farm(profile_key.get()) as conn:
            yield conn
        return
    target = init_db(db_path)
    conn = sqlite3.connect(target)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@contextmanager
def cloud_farm(owner: str):
    """Lock one farmer's snapshot for the duration of each SQLite transaction."""
    from src.cloud_store import transaction
    with transaction() as db, closing(sqlite3.connect(":memory:")) as conn:
        row = db.execute("SELECT farm FROM krishi_private.farmers WHERE id=%s FOR UPDATE",
                         (owner,)).fetchone()
        if row is None:
            raise RuntimeError("Account unavailable")
        if row[0]:
            conn.deserialize(bytes(row[0]))
        else:
            conn.executescript(SCHEMA_SQL)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        yield conn
        conn.commit()
        if conn.total_changes:
            db.execute("UPDATE krishi_private.farmers SET farm=%s WHERE id=%s",
                       (conn.serialize(), owner))
