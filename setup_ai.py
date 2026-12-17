"""Install optional local model files and compile the macOS assistant when supported."""
import hashlib
from pathlib import Path
import subprocess
import sys
import urllib.request

if __name__ == "__main__":
    if sys.platform == "darwin":
        subprocess.run(["swiftc", "-parse-as-library", "backend/Mitra.swift",
                        "-o", str(Path(sys.prefix) / "bin" / "mitra")], check=False)
    folder = Path("models/mitra")
    folder.mkdir(exist_ok=True)
    for name, checksum in [
        ("onnx/model_quantized.onnx", "f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193"),
        ("tokenizer.json", "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39"),
    ]:
        dest = folder / ("model.onnx" if name.endswith("onnx") else name)
        tmp = dest.with_suffix(".part")
        urllib.request.urlretrieve("https://huggingface.co/Xenova/multilingual-e5-small/resolve/main/" + name, tmp)
        if hashlib.sha256(tmp.read_bytes()).hexdigest() != checksum:
            raise ValueError("Unexpected model checksum")
        tmp.replace(dest)
