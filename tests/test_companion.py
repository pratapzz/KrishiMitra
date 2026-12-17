"""Tests for Amar Fasal (Crop Journey), My Farming Budget, and Ask KrishiMitra FAQ."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.assistant import answer_farmer_question, get_quick_questions
from src.budget_tracker import add_expense, delete_expense, list_expenses, summarize_budget
from src.crop_journey import (
    add_timeline_event,
    create_crop_journey,
    delete_crop_journey,
    get_crop_timeline,
    list_crop_journeys,
    update_crop_journey,
)
from src.farm_profile import save_farm_profile


def test_crop_journey_and_multilingual_timeline(tmp_path: Path) -> None:
    """Create a crop journey, log multilingual timeline events, and verify harvest update."""
    db_file = tmp_path / "journey.db"
    farm = save_farm_profile({"farmer_name": "Anita", "land_area": 2.0, "land_unit": "bigha"}, db_path=db_file)

    journey = create_crop_journey(
        farm_id=farm["id"],
        crop_name="Rice (Aman)",
        sowing_date="2026-07-01",
        land_area=1.5,
        land_unit="bigha",
        seed_info="Swarna",
        notes="রোপণ সম্পন্ন হয়েছে",
        language="bn",
        db_path=db_file,
    )
    assert journey["status"] == "Active"
    assert len(list_crop_journeys(farm["id"], db_path=db_file)) == 1

    add_timeline_event(
        journey_id=journey["id"],
        event_date="2026-07-20",
        event_type="Watering",
        title="প্রথম সেচ",
        details="হালকা জল দেওয়া হলো",
        language="bn",
        db_path=db_file,
    )
    add_timeline_event(
        journey_id=journey["id"],
        event_date="2026-11-10",
        event_type="Harvest",
        title="Harvest completed",
        details="Stored grain cleanly",
        language="en",
        db_path=db_file,
    )

    timeline = get_crop_timeline(journey["id"], db_path=db_file)
    assert [e["event_type"] for e in timeline] == ["Sowing", "Watering", "Harvest"]
    assert timeline[1]["title"] == "প্রথম সেচ"

    refreshed = list_crop_journeys(farm["id"], db_path=db_file)[0]
    assert refreshed["status"] == "Harvested"
    assert refreshed["harvest_date"] == "2026-11-10"

    update_crop_journey(journey["id"], status="Active", harvest_date="", notes="Updated", db_path=db_file)
    delete_crop_journey(journey["id"], db_path=db_file)
    assert list_crop_journeys(farm["id"], db_path=db_file) == []


def test_budget_tracker_calculations_and_validation(tmp_path: Path) -> None:
    """Verify actual expenses sum accurately and remaining budget updates without fake income."""
    db_file = tmp_path / "budget.db"
    farm = save_farm_profile({"budget_inr": 10000.0}, db_path=db_file)

    exp1 = add_expense(farm["id"], "2026-07-01", "Seeds", 2400.0, "Paddy seeds", db_path=db_file)
    add_expense(farm["id"], "2026-07-10", "Fertilizers", 1600.0, "Basal dose", db_path=db_file)
    add_expense(farm["id"], "2026-07-18", "Labour", 2500.0, "Transplanting", db_path=db_file)

    summary = summarize_budget(farm["id"], total_budget_inr=10000.0, db_path=db_file)
    assert summary["total_spent_inr"] == 6500.0
    assert summary["remaining_inr"] == 3500.0
    assert summary["is_over_budget"] is False
    assert summary["by_category"]["Seeds"] == 2400.0
    assert "does not display fabricated cost estimates" in summary["estimate_notice"]

    delete_expense(exp1["id"], db_path=db_file)
    assert len(list_expenses(farm["id"], db_path=db_file)) == 2

    with pytest.raises(ValueError, match="greater than zero"):
        add_expense(farm["id"], "2026-07-20", "Other", 0.0, db_path=db_file)


def test_ask_krishimitra_multilingual_and_high_risk_safety() -> None:
    """Verify offline FAQ responses in en/bn/hi and refusal to invent pesticide doses."""
    for lang in ("en", "bn", "hi"):
        quick = get_quick_questions(lang)
        assert len(quick) >= 5

        soil_resp = answer_farmer_question(quick[0]["question"], lang=lang)
        assert soil_resp["is_high_risk"] is False
        assert "Offline FAQ Guide" in soil_resp["mode"]

        risk_resp = answer_farmer_question(quick[-1]["question"], lang=lang)
        assert risk_resp["is_high_risk"] is True
        assert risk_resp["recommend_kvk"] is True
        assert "KVK" in risk_resp["answer"]
