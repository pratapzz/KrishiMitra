"""Local Bengali MMS-TTS inference for short spoken answers."""
from functools import lru_cache
from io import BytesIO
import json
import re
from threading import Lock
import unicodedata
import wave

import numpy as np

from backend.local_ai import MODEL

_lock = Lock()
_rate = 16000


@lru_cache(maxsize=1)
def _model():
    import onnxruntime as ort
    ort.disable_telemetry_events()
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    session = ort.InferenceSession(str(MODEL / "bn.onnx"), opts, providers=["CPUExecutionProvider"])
    return session, json.loads((MODEL / "bn.json").read_text(encoding="utf8"))


def _phrases(text):
    text = unicodedata.normalize("NFC", text).translate(str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789"))
    for unit, spoken in (("°C", " ডিগ্রি সেলসিয়াস"), ("%", " শতাংশ"), (" mm", " মিলিমিটার"),
                         ("KVK", "কৃষি বিজ্ঞান কেন্দ্র"), ("pH", "পিএইচ"), ("NPK", "এন পি কে")):
        text = text.replace(unit, spoken)
    text = re.sub(r"(?<=\d)\.(?=\d)", " দশমিক ", text)
    for line in re.split(r"[।?!;:\n·.]+", text):
        words = re.sub(r"[^\u0980-\u09ff0-9 ]", " ", line).split()
        chunk = ""
        for word in words:
            if len(word) > 120:
                raise ValueError("Word too long")
            if len(chunk) + len(word) > 120:
                yield chunk
                chunk = ""
            chunk = (chunk + " " + word).strip()
        if chunk:
            yield chunk


def synthesize(text: str) -> bytes:
    phrases = list(_phrases(text))
    if not phrases or len(phrases) > 24:
        raise ValueError("Expected a short Bengali message")
    output = BytesIO()
    with _lock, wave.open(output, "wb") as wav:
        session, vocab = _model()
        wav.setparams((1, 2, _rate, 0, "NONE", ""))
        for phrase in phrases:
            # VITS interleaves characters with blank token 0.
            tokens = [vocab[c] for c in phrase if c in vocab]
            if not tokens:
                continue
            ids = np.zeros((1, 2 * len(tokens) + 1), dtype=np.int64)
            ids[0, 1::2] = tokens
            audio = session.run(["waveform"], {"input_ids": ids, "attention_mask": np.ones_like(ids)})[0]
            wav.writeframes((np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes())
            wav.writeframes(bytes(_rate // 2))
    return output.getvalue()


@lru_cache(maxsize=1)
def _male_voice():
    import sys
    folder = MODEL / "indic-bn"
    sys.path.insert(0, str(folder))
    try:
        from indic_tiny_tts import TinyTTSOnnx
        return TinyTTSOnnx.from_pretrained(str(folder), threads=1)
    finally:
        sys.path.remove(str(folder))


def male_speech(text: str) -> bytes:
    phrases = list(_phrases(text))
    if not phrases or len(phrases) > 24:
        raise ValueError("Expected a short Bengali message")
    output = BytesIO()
    with _lock:
        voice = _male_voice()
        samples = np.concatenate([voice.synthesize(t, voice="male", speed=.96) for t in phrases])
        with wave.open(output, "wb") as wav:
            wav.setparams((1, 2, voice.sample_rate, 0, "NONE", ""))
            wav.writeframes((np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes())
    return output.getvalue()
