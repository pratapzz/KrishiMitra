"""Install the pinned Bengali voice runtime and model with verified checksums."""
import hashlib
import json
from pathlib import Path
from urllib.request import urlretrieve
from concurrent.futures import ThreadPoolExecutor

root = Path(__file__).resolve().parent
manifest = json.loads((root / "voice-manifest.json").read_text())
base = "https://huggingface.co/sulabhkatiyar/indic-tiny-tts-bengali/resolve/"


def install(name):
    path = root / "models/mitra/indic-bn" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    checksum = manifest["files"][name]
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == checksum:
        return
    temp = path.with_suffix(path.suffix + ".part")
    urlretrieve(base + manifest["revision"] + "/" + name, temp)
    if hashlib.sha256(temp.read_bytes()).hexdigest() != checksum:
        raise ValueError(f"Unexpected checksum for {name}")
    temp.replace(path)


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(install, manifest["files"]))
