"""FastAPI backend integration tests wrapping ML, SQLite, reports, and voice routing."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.main import app


def test_fastapi_health_farm_advisor_and_reports(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify FastAPI endpoints wrap the real model, SQLite DB, and report generators."""
    monkeypatch.setenv("KRISHIMITRA_DB_PATH", str(tmp_path / "api_test.db"))
    client = TestClient(app)

    health = client.get("/api/health")
    assert health.status_code == 200
    h_data = health.json()
    assert h_data["status"] == "ok"
    assert h_data["dataset_rows"] == 2200
    assert h_data["crop_classes"] == 22
    assert h_data["weather_api_configured"] is False

    # Save farm profile
    farm_resp = client.put(
        "/api/farm",
        json={
            "farmer_name": "Suman",
            "village": "Barasat",
            "district": "North 24 Parganas",
            "state": "West Bengal",
            "preferred_language": "bn",
            "land_area": 3.0,
            "land_unit": "bigha",
            "soil_type": "Alluvial",
            "irrigation_availability": "Canal / Pond Available",
            "budget_inr": 20000.0,
            "previous_crop": "rice",
            "current_season": "Rabi (Winter)",
        },
    )
    assert farm_resp.status_code == 200
    assert farm_resp.json()["profile"]["farmer_name"] == "Suman"

    # Load real dataset example & predict
    ex = client.get("/api/advisor/example?cursor=0").json()
    pred_resp = client.post("/api/advisor/predict", json={**ex["inputs"], "lang": "en"})
    assert pred_resp.status_code == 200
    pred_data = pred_resp.json()
    assert len(pred_data["ml_result"]["top_predictions"]) == 3
    assert pred_data["farm_profile_used"] is True

    # Download CSV and PDF reports
    report_payload = {
        "entered_params": pred_data["ml_result"]["cleaned_features"],
        "top_predictions": pred_data["ml_result"]["top_predictions"],
        "warnings": pred_data["ml_result"]["warnings"],
        "lang": "bn",
    }
    csv_resp = client.post("/api/reports/csv", json=report_payload)
    assert csv_resp.status_code == 200
    assert "KrishiMitra" in csv_resp.text or "কৃষিমিত্র" in csv_resp.text

    pdf_resp = client.post("/api/reports/pdf", json=report_payload)
    assert pdf_resp.status_code == 200
    assert pdf_resp.content.startswith(b"%PDF-")


def test_fastapi_journeys_budget_assistant_and_voice(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify SQLite Crop Journey, Budget, Ask Mitra, Insights, Crops, and Voice Router."""
    monkeypatch.setenv("KRISHIMITRA_DB_PATH", str(tmp_path / "api_companion.db"))
    client = TestClient(app)

    client.put("/api/farm", json={"farmer_name": "Kiran", "budget_inr": 12000.0, "preferred_language": "hi"})

    # Create Crop Journey + timeline
    j_resp = client.post(
        "/api/journeys",
        json={
            "crop_name": "Wheat",
            "sowing_date": "2026-11-15",
            "land_area": 2.0,
            "land_unit": "acre",
            "language": "hi",
        },
    )
    assert j_resp.status_code == 200
    jid = j_resp.json()["journey"]["id"]

    t_resp = client.post(
        f"/api/journeys/{jid}/timeline",
        json={
            "event_date": "2026-12-01",
            "event_type": "Watering",
            "title": "पहली सिंचाई",
            "language": "hi",
        },
    )
    assert t_resp.status_code == 200
    assert len(t_resp.json()["timeline"]) == 2

    # Add Budget expense
    b_resp = client.post(
        "/api/budget/expenses",
        json={"expense_date": "2026-11-15", "category": "Seeds", "amount_inr": 3000.0, "journey_id": jid},
    )
    assert b_resp.status_code == 200
    assert b_resp.json()["summary"]["remaining_inr"] == 9000.0

    # Ask Mitra contextual & safety checks
    ask_farm = client.post("/api/assistant/ask", json={"question": "Show my farm and budget", "lang": "en"}).json()
    assert "9,000" in ask_farm["answer"]

    ask_risk = client.post("/api/assistant/ask", json={"question": "What pesticide ml dose to spray?", "lang": "hi"}).json()
    assert ask_risk["is_high_risk"] is True
    assert ask_risk["recommend_kvk"] is True

    # Voice router tests
    v_rice = client.post("/api/voice/route", json={"transcript": "Tell me about rice cultivation", "lang": "en"}).json()
    assert v_rice["intent"] == "crop_info"
    assert v_rice["crop_label"] == "rice"

    v_block = client.post("/api/voice/route", json={"transcript": "Delete my crop record", "lang": "en"}).json()
    assert v_block["blocked_destructive"] is True

    assert client.get("/api/crops").status_code == 200
    assert len(client.get("/api/crops").json()["crops"]) == 22
    assert client.get("/api/insights").status_code == 200


def test_phone_demo_separation(tmp_path, monkeypatch):
    monkeypatch.setenv("KRISHIMITRA_DB_PATH", str(tmp_path / "test.db"))
    c = TestClient(app)
    first = {"X-Demo-Profile": "a" * 64}
    second = {"X-Demo-Profile": "b" * 64}
    assert c.put("/api/farm", headers=first, json={"farmer_name": "Asha"}).is_success
    assert c.get("/api/farm", headers=second).json()["profile"] is None
    assert c.get("/api/farm", headers=first).json()["profile"]["farmer_name"] == "Asha"
    assert c.get("/api/farm", headers={"X-Demo-Profile": "../invalid"}).status_code == 400
