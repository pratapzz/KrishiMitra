from io import BytesIO
import wave
import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.local_ai import MODEL
from backend.bengali_speech import _phrases


@pytest.mark.parametrize("question,topic", [
    ("ধানের জমিতে কখন সেচ দেব", "rice_water"),
    ("ধান চাষ সম্পর্কে বলো", "rice_grow"),
    ("আমার জমিতে জল জমে গেছে", "waterlogging"),
    ("বীজ থেকে চারা বের হচ্ছে না", "seeds"),
    ("পেঁয়াজ চাষ কিভাবে করব", "onion"),
    ("টমেটো চাষের নিয়ম", "tomato"),
    ("ধান কখন কাটব", "harvest"),
    ("ধানের পাতায় কত কীটনাশক দেব", "high_risk_safety"),
    ("ভারতের রাজধানী কী", "outside"),
    ("আজকের ক্রিকেটের খবর বলো", "outside"),
])
def test_bengali_mitra(question, topic):
    result = TestClient(app).post("/api/assistant/ask", json={"lang": "bn", "question": question}).json()
    assert result["matched_topic"] == topic
    assert any("\u0980" <= c <= "\u09ff" for c in result["answer"])


def test_spoken_numbers():
    assert list(_phrases("২৫.৫°C। আর্দ্রতা ৮০%।")) == ["25 দশমিক 5 ডিগ্রি সেলসিয়াস", "আর্দ্রতা 80 শতাংশ"]


@pytest.mark.skipif(not (MODEL / "bn.onnx").is_file(), reason="Optional Bengali voice absent")
def test_speech():
    res = TestClient(app).post("/api/assistant/speech", json={"text": "ধানের জমিতে সেচ দিন।"})
    assert res.headers["content-type"] == "audio/wav"
    with wave.open(BytesIO(res.content)) as wav:
        assert wav.getframerate() == 16000
        assert wav.getnframes() > 8000
        assert any(wav.readframes(wav.getnframes()))


@pytest.mark.parametrize("lang", ["bn", "en", "hi"])
def test_suggested_questions_use_their_own_answers(lang):
    from src.assistant import FAQ_TOPICS
    client = TestClient(app)
    for item in FAQ_TOPICS:
        body = {"lang": lang, "question": item["title"][lang]}
        result = client.post("/api/assistant/ask", json=body).json()
        assert result["answer"] == item["answer"][lang]


def test_seed_question_without_optional_search():
    from backend.farm_guide import select
    assert select("বীজ থেকে চারা বের হচ্ছে না", "bn", None, {}) == ("seeds", "Guide")
