"""End-to-end Streamlit AppTest suite for KrishiMitra AI Farming Companion."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.i18n import get_text

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


def test_full_farmer_companion_journey(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test onboarding, Home, My Farm, Crop Advisor, Crop Journey, Budget, FAQ, and Insights."""
    test_db = tmp_path / "apptest_farm.db"
    monkeypatch.setenv("KRISHIMITRA_DB_PATH", str(test_db))

    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert not at.exception
    assert any("Your Farm, Your Mitra" in m.value for m in at.markdown)

    # 1. Onboard via My Farm (Amar Jomi)
    at.button(key="nav_btn_farm").click().run()
    assert not at.exception
    at.text_input[0].set_value("Ramesh")  # Optional preferred name
    at.text_input[1].set_value("Sonarpur")
    at.number_input[0].set_value(2.5)  # Land area
    at.number_input[1].set_value(15000.0)  # Budget INR
    save_farm_btn = [b for b in at.button if b.label == get_text("save_farm_btn")][0]
    save_farm_btn.click().run()
    assert not at.exception

    # 2. Verify Home greets farmer personally and shows weather card
    at.button(key="nav_btn_home").click().run()
    assert not at.exception
    assert any("Namaste, Ramesh" in m.value for m in at.markdown)
    assert any("Live Weather API: Not Configured" in m.value for m in at.markdown)

    # 3. Navigate to Crop Advisor -> Load Example -> Predict Crop
    at.button(key="nav_btn_predict").click().run()
    assert not at.exception
    at.button(key="btn_load_example").click().run()
    assert not at.exception
    predict_btn = [b for b in at.button if b.label == get_text("predict_button")][0]
    predict_btn.click().run()
    assert not at.exception
    assert any("Top Statistical Match" in m.value for m in at.markdown)
    assert any("ONLY evaluates 7 numerical inputs" in i.value for i in at.info)

    # 4. Crop Journey (Amar Fasal): start a crop record
    at.button(key="nav_btn_journey").click().run()
    assert not at.exception
    at.text_input[0].set_value("Rice (Aman)")
    create_j_btn = [b for b in at.button if b.label == "Save Crop Record"][0]
    create_j_btn.click().run()
    assert not at.exception
    assert any("Rice (Aman)" in m.value for m in at.markdown)

    # 5. My Farming Budget: record an actual expense
    at.button(key="nav_btn_budget").click().run()
    assert not at.exception
    at.number_input[0].set_value(2000.0)
    add_exp_btn = [b for b in at.button if b.label == "Save Expense"][0]
    add_exp_btn.click().run()
    assert not at.exception
    assert any("Rs. 2,000" in m.value for m in at.markdown)

    # 6. Ask KrishiMitra (Offline FAQ + Safety Guardrail)
    at.button(key="nav_btn_assistant").click().run()
    assert not at.exception
    safety_chip = [b for b in at.button if "pesticide" in b.label.lower()][0]
    safety_chip.click().run()
    assert not at.exception
    assert len(at.warning) >= 1

    # 7. Soil Analysis, Crop Library, Model Insights, About
    for nav_key in ("nav_btn_soil", "nav_btn_crops", "nav_btn_insights", "nav_btn_about"):
        at.button(key=nav_key).click().run()
        assert not at.exception


def test_crop_advisor_ood_warning_and_reset(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify manual OOD input triggers warning, syncs to Soil Analysis, and Reset clears it."""
    test_db = tmp_path / "apptest_ood.db"
    monkeypatch.setenv("KRISHIMITRA_DB_PATH", str(test_db))

    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    at.button(key="nav_btn_predict").click().run()

    at.number_input(key="input_N").set_value(220.0)
    predict_btn = [b for b in at.button if b.label == get_text("predict_button")][0]
    predict_btn.click().run()
    assert not at.exception
    assert len(at.warning) >= 1

    at.button(key="nav_btn_soil").click().run()
    assert not at.exception
    assert at.metric[0].value == "220.0"

    at.button(key="nav_btn_predict").click().run()
    at.button(key="btn_reset_form").click().run()
    assert not at.exception
    assert len(at.warning) == 0
