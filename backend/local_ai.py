"""Optional local generation and multilingual retrieval. No external inference requests."""
from functools import lru_cache
from pathlib import Path
import subprocess
import sys

import numpy as np
from src.assistant import FAQ_TOPICS
from backend.farm_guide import GUIDE, localized
from src.crop_information import list_all_crops, get_crop_info

MODEL = Path(__file__).resolve().parents[1] / "models" / "mitra"
HELPER = Path(sys.prefix) / "bin" / "mitra"


@lru_cache(maxsize=1)
def apple_available():
    try:
        return HELPER.is_file() and subprocess.run([HELPER, "--check"], timeout=5).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


@lru_cache(maxsize=1)
def index():
    if not (MODEL / "model.onnx").exists():
        return None
    try:
        import onnxruntime as ort
        from tokenizers import Tokenizer
        ort.disable_telemetry_events()
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 2
        session = ort.InferenceSession(str(MODEL / "model.onnx"), opts, providers=["CPUExecutionProvider"])
        tokenizer = Tokenizer.from_file(str(MODEL / "tokenizer.json"))
        tokenizer.enable_truncation(max_length=96)
        tokenizer.enable_padding(pad_id=1, pad_token="<pad>")

        def embed(texts):
            batch = tokenizer.encode_batch(["query: " + text for text in texts])
            ids = np.array([row.ids for row in batch], dtype=np.int64)
            mask = np.array([row.attention_mask for row in batch], dtype=np.int64)
            hidden = session.run(None, {"input_ids": ids, "attention_mask": mask,
                                        "token_type_ids": np.zeros_like(ids)})[0]
            pooled = (hidden * mask[:, :, None]).sum(axis=1)
            return pooled / np.linalg.norm(pooled, axis=1, keepdims=True)

        entries = [(q, topic) for topic, data in GUIDE.items() for q in data[0]]
        for lang in ("en", "bn", "hi"):
            entries.extend((item["title"][lang], item["id"]) for item in FAQ_TOPICS)
            entries.extend((crop["display_name"], crop["label"]) for crop in list_all_crops(lang))
        return embed, entries, embed([title for title, _ in entries])
    except Exception:
        import logging
        logging.getLogger(__name__).exception("Local search unavailable")
        return None


def respond(question, lang, result):
    if result.get("matched_topic") != "fallback" and question.strip().lower() not in ("rice", "ধান"):
        return result
    question = question[:800]
    if not (MODEL / "model.onnx").exists():
        # Resolve exact crop names in any supported language on small hosts.
        name = question.strip().casefold()
        for language in ("en", "bn", "hi"):
            for crop in list_all_crops(language):
                if name == crop["label"] or name in crop["display_name"].casefold().split(" / "):
                    return dict(result, answer=get_crop_info(crop["label"], lang)["description"],
                                matched_topic=crop["label"], mode="Guide", recommend_kvk=False)
    search = index()
    match = None
    if search:
        embed, entries, vectors = search
        scores = vectors @ embed([question])[0]
        best = int(scores.argmax())
        if scores[best] >= 0.90:
            topic = entries[best][1]
            faq = next((t for t in FAQ_TOPICS if t["id"] == topic), None)
            if topic in GUIDE:
                match = localized(GUIDE[topic][1:], lang)
            else:
                match = faq["answer"][lang] if faq else get_crop_info(topic, lang)["description"]
    if lang == "en" and apple_available() and not match:
        try:
            answer = subprocess.run([HELPER], input=f"Reference: {match or 'None'}\nQuestion: {question}",
                                    text=True, capture_output=True, timeout=18, check=True).stdout.strip()
            if answer:
                return dict(result, answer=answer, matched_topic="generated", mode="Apple Intelligence",
                            recommend_kvk=False)
        except (OSError, subprocess.SubprocessError):
            pass
    if match:
        return dict(result, answer=match, matched_topic=topic, mode="E5", recommend_kvk=False)
    return result
