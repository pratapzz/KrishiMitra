"""Tests for SQLite persistence and My Farm (Amar Jomi) onboarding profiles."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.farm_profile import (
    get_active_farm_profile,
    list_farm_profiles,
    save_farm_profile,
)


def test_farm_profile_create_read_and_update(tmp_path: Path) -> None:
    """Create a profile without optional name, retrieve it, and update it persistently."""
    db_file = tmp_path / "test_farm.db"
    assert get_active_farm_profile(db_path=db_file) is None

    created = save_farm_profile(
        {
            "farmer_name": "",  # Optional — must succeed empty
            "village": "Sonarpur",
            "district": "South 24 Parganas",
            "state": "West Bengal",
            "preferred_language": "bn",
            "land_area": 3.5,
            "land_unit": "bigha",
            "soil_type": "Alluvial",
            "irrigation_availability": "Canal / Pond Available",
            "budget_inr": 25000.0,
            "previous_crop": "rice",
            "current_season": "Rabi (Winter)",
        },
        db_path=db_file,
    )
    assert created["id"] >= 1
    assert created["preferred_language"] == "bn"
    assert created["land_area"] == 3.5
    assert created["land_unit"] == "bigha"
    assert created["budget_inr"] == 25000.0

    fetched = get_active_farm_profile(db_path=db_file)
    assert fetched is not None
    assert fetched["district"] == "South 24 Parganas"

    updated = save_farm_profile(
        {
            **fetched,
            "farmer_name": "Ramesh",
            "budget_inr": 32000.0,
            "preferred_language": "hi",
        },
        profile_id=created["id"],
        db_path=db_file,
    )
    assert updated["id"] == created["id"]
    assert updated["farmer_name"] == "Ramesh"
    assert updated["budget_inr"] == 32000.0
    assert updated["preferred_language"] == "hi"
    assert len(list_farm_profiles(db_path=db_file)) == 1


def test_invalid_farm_profile_values_rejected(tmp_path: Path) -> None:
    """Negative land area, negative budget, or invalid unit/language must fail."""
    db_file = tmp_path / "test_invalid.db"
    with pytest.raises(ValueError, match="Land area cannot be negative"):
        save_farm_profile({"land_area": -2.0}, db_path=db_file)
    with pytest.raises(ValueError, match="Farming budget cannot be negative"):
        save_farm_profile({"budget_inr": -100.0}, db_path=db_file)
    with pytest.raises(ValueError, match="Unsupported land unit"):
        save_farm_profile({"land_unit": "hectare"}, db_path=db_file)
    with pytest.raises(ValueError, match="Unsupported language"):
        save_farm_profile({"preferred_language": "fr"}, db_path=db_file)
