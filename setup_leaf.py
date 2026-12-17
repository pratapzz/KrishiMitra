"""Fetch the pinned PlantVillage model and verify its contents before use."""
import hashlib
from pathlib import Path
import urllib.request

URL = ("https://huggingface.co/onnx-community/"
       "mobilenet_v2_1.0_224-plant-disease-identification-ONNX/"
       "resolve/95110a1ffcc188d1b5a36524d52e303e40c2403d/onnx/model.onnx")
SHA256 = "c209f96f0a87a265b0ff6765c2e84d48038a7d8b8692d7629445b4513c344eb7"
MODEL = Path(__file__).resolve().parent / "models/leaf/model.onnx"


def install():
    if MODEL.is_file() and hashlib.sha256(MODEL.read_bytes()).hexdigest() == SHA256:
        return
    with urllib.request.urlopen(URL, timeout=90) as source:
        data = source.read(10_000_000)
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("Leaf model checksum mismatch")
    tmp = MODEL.with_suffix(".part")
    tmp.write_bytes(data)
    tmp.replace(MODEL)


if __name__ == "__main__":
    install()
