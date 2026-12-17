from backend import local_ai
from backend.main import api_ask_assistant
from backend.schemas import AskAssistantPayload
from src.assistant import answer_farmer_question


def test_risk_before_personal_context(monkeypatch, tmp_path):
    monkeypatch.setenv("KRISHIMITRA_DB_PATH", str(tmp_path / "safe.db"))
    result = api_ask_assistant(AskAssistantPayload(question="Pesticide dose for my farm?"))
    assert result["is_high_risk"]
    assert result["fallback_mode"]


def test_rotation_and_rain():
    assert answer_farmer_question("crop rotation")["matched_topic"] == "crop_rotation"
    assert answer_farmer_question("rain")["matched_topic"] == "water_irrigation"


def test_generator_timeout(monkeypatch):
    monkeypatch.setattr(local_ai, "index", lambda: None)
    monkeypatch.setattr(local_ai, "apple_available", lambda: True)
    def timeout(*args, **kwargs):
        raise local_ai.subprocess.TimeoutExpired("mitra", 18)
    monkeypatch.setattr(local_ai.subprocess, "run", timeout)
    fallback = {"matched_topic": "fallback"}
    assert local_ai.respond("mulching", "en", fallback) == fallback


def test_multilingual_retrieval():
    if not (local_ai.MODEL / "model.onnx").exists():
        import pytest
        pytest.skip("Optional local model absent")
    assert local_ai.index()
    for text, lang, topic in [("ধান", "bn", "rice"), ("কলা", "bn", "banana"),
                              ("गेहूँ", "hi", "fallback")]:
        result = local_ai.respond(text, lang, {"matched_topic": "fallback"})
        assert result["matched_topic"] == topic


def test_small_host_without_search_weights(monkeypatch, tmp_path):
    monkeypatch.setattr(local_ai, "MODEL", tmp_path)
    result = local_ai.respond("ধান", "bn", {"matched_topic": "fallback"})
    assert result["matched_topic"] == "rice"
    assert result["answer"] and result["mode"] == "Guide"
