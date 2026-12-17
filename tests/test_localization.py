"""Automated multilingual localization tests for English, Hindi, and Bengali."""

from __future__ import annotations

from pathlib import Path
import re

from fastapi.testclient import TestClient
import pytest

from backend.main import app
from src.config import EXPECTED_FEATURES
from src.crop_information import CROP_INFORMATION, get_crop_info
from src.localization import (
    CROP_TRANSLATIONS,
    FEATURE_LOCALIZED,
    LEAF_CHECK_TEMPLATES,
    MESSAGES,
    SUPPORTED_LANGS,
)

BENGALI_RE = re.compile(r"[\u0980-\u09FF]")
DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")


def test_backend_message_and_crop_dictionaries_complete() -> None:
    """Every message code, feature, and all 22 crops must exist across en, hi, and bn."""
    en_codes = set(MESSAGES["en"].keys())
    for lang in SUPPORTED_LANGS:
        assert set(MESSAGES[lang].keys()) == en_codes
        assert set(FEATURE_LOCALIZED[lang].keys()) == set(EXPECTED_FEATURES)

    for crop_label in CROP_INFORMATION.keys():
        assert crop_label in CROP_TRANSLATIONS
        for lang in SUPPORTED_LANGS:
            info = get_crop_info(crop_label, lang=lang)
            assert info["display_name"]
            assert info["category"]
            assert info["description"]
            if lang == "bn":
                assert BENGALI_RE.search(info["display_name"])
                assert BENGALI_RE.search(info["description"])
            elif lang == "hi":
                assert DEVANAGARI_RE.search(info["display_name"])
                assert DEVANAGARI_RE.search(info["description"])


@pytest.mark.parametrize("lang", ["en", "hi", "bn"])
def test_api_advisor_crops_budget_reports_and_assistant_localized(
    lang: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify FastAPI endpoints return localized explanations, warnings, crops, and reports."""
    monkeypatch.setenv("KRISHIMITRA_DB_PATH", str(tmp_path / f"loc_{lang}.db"))
    client = TestClient(app)

    client.put(
        "/api/farm",
        json={
            "farmer_name": "TestFarmer",
            "preferred_language": lang,
            "land_area": 2.0,
            "land_unit": "bigha",
            "soil_type": "Unknown / Not Tested",
            "irrigation_availability": "Rainfed Only",
            "budget_inr": 0.0,
            "previous_crop": "rice",
            "current_season": "Kharif (Monsoon)",
        },
    )

    # OOD N=220 + rice-like climate triggers OOD warning + water risk + rotation note + missing info
    pred = client.post(
        "/api/advisor/predict",
        json={
            "N": 220.0,
            "P": 42.0,
            "K": 43.0,
            "temperature": 21.0,
            "humidity": 82.0,
            "ph": 6.5,
            "rainfall": 203.0,
            "lang": lang,
        },
    )
    assert pred.status_code == 200
    body = pred.json()

    assert len(body["ml_result"]["warnings"]) >= 1
    assert len(body["why_suggested"]) >= 1
    assert len(body["unsuitable_or_risks"]) >= 1
    assert len(body["missing_information"]) >= 1
    assert len(body["verify_before_sowing"]) >= 1

    if lang in ("bn", "hi"):
        regex = BENGALI_RE if lang == "bn" else DEVANAGARI_RE
        combined = " ".join([
            body["ml_model_scope_note"],
            *body["ml_result"]["warnings"],
            *body["why_suggested"],
            *body["supporting_conditions"],
            *body["unsuitable_or_risks"],
            *body["missing_information"],
            *body["verify_before_sowing"],
            body["top_crop_info"]["description"],
        ])
        assert regex.search(combined)
        for forbidden_en in (
            "Out-of-distribution input",
            "Model Scope Transparency",
            "Water risk:",
            "Verify a recommended",
        ):
            assert forbidden_en not in combined

    # Crops endpoint localized
    crops_resp = client.get(f"/api/crops?lang={lang}")
    assert crops_resp.status_code == 200
    crops = crops_resp.json()["crops"]
    assert len(crops) == 22
    if lang == "bn":
        assert BENGALI_RE.search(crops[0]["description"])
    elif lang == "hi":
        assert DEVANAGARI_RE.search(crops[0]["description"])

    # Budget endpoint localized notice
    budget_resp = client.get(f"/api/budget?lang={lang}")
    assert budget_resp.status_code == 200
    notice = budget_resp.json()["summary"]["estimate_notice"]
    if lang == "bn":
        assert BENGALI_RE.search(notice)
    elif lang == "hi":
        assert DEVANAGARI_RE.search(notice)

    # Assistant contextual my-farm query must not leak raw English enum tokens
    farm_q = {"en": "Tell me about my farm", "bn": "আমার জমি সম্পর্কে বলো", "hi": "मेरा खेत बताओ"}[lang]
    ask_resp = client.post("/api/assistant/ask", json={"question": farm_q, "lang": lang}).json()
    if lang in ("bn", "hi"):
        for raw_enum in ("Rainfed Only", "Kharif (Monsoon)", "bigha"):
            assert raw_enum not in ask_resp["answer"]

    # CSV and PDF reports
    rep_payload = {
        "entered_params": body["ml_result"]["cleaned_features"],
        "top_predictions": body["ml_result"]["top_predictions"],
        "warnings": body["ml_result"]["warnings"],
        "lang": lang,
    }
    csv_resp = client.post("/api/reports/csv", json=rep_payload)
    assert csv_resp.status_code == 200
    if lang == "bn":
        assert BENGALI_RE.search(csv_resp.text)
    elif lang == "hi":
        assert DEVANAGARI_RE.search(csv_resp.text)

    pdf_resp = client.post("/api/reports/pdf", json=rep_payload)
    assert pdf_resp.status_code == 200
    assert pdf_resp.content.startswith(b"%PDF-")

    # Leaf observation guidance endpoint localized and honest (no fake CV diagnosis)
    assert set(LEAF_CHECK_TEMPLATES.keys()) >= set(SUPPORTED_LANGS)
    leaf_payload = {
        "crop_name": "rice",
        "symptoms": {"en": "Yellow spots on leaf", "bn": "পাতায় হলুদ দাগ", "hi": "पत्ती पर पीले धब्बे"}[lang],
        "has_image": True,
        "lang": lang,
    }
    leaf_resp = client.post("/api/diagnosis/check", json=leaf_payload)
    assert leaf_resp.status_code == 200
    leaf_body = leaf_resp.json()
    assert leaf_body["automated_cv_available"] is False
    assert leaf_body["recommend_kvk"] is True
    assert len(leaf_body["next_steps"]) >= 3
    if lang == "bn":
        assert BENGALI_RE.search(leaf_body["summary"])
        assert BENGALI_RE.search(leaf_body["safety_notice"])
    elif lang == "hi":
        assert DEVANAGARI_RE.search(leaf_body["summary"])
        assert DEVANAGARI_RE.search(leaf_body["safety_notice"])

    # Voice command routing to leaf diagnosis across en/hi/bn
    voice_q = {"en": "Check leaf disease", "bn": "পাতার রোগ পরীক্ষা করো", "hi": "पत्ती रोग जांच खोलो"}[lang]
    voice_resp = client.post("/api/voice/route", json={"transcript": voice_q, "lang": lang})
    assert voice_resp.status_code == 200
    v_body = voice_resp.json()
    assert v_body["intent"] == "open_leaf_diagnosis"
    assert v_body["target_tab"] == "crops"
    assert v_body["target_section"] == "leaf"
