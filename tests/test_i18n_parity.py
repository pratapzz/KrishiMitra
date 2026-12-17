"""Verify 100% translation key parity across English, Hindi, and Bengali JSON files."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

I18N_DIR = Path(__file__).resolve().parent.parent / "frontend" / "src" / "i18n"


def _flatten_keys(obj: dict[str, Any], prefix: str = "") -> set[str]:
    keys: set[str] = set()
    for k, v in obj.items():
        full = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            keys |= _flatten_keys(v, full)
        else:
            keys.add(full)
    return keys


def test_translation_files_have_identical_keys() -> None:
    """Every translation key in en.json must exist in hi.json and bn.json and vice versa."""
    en = json.loads((I18N_DIR / "en.json").read_text(encoding="utf-8"))
    hi = json.loads((I18N_DIR / "hi.json").read_text(encoding="utf-8"))
    bn = json.loads((I18N_DIR / "bn.json").read_text(encoding="utf-8"))

    en_keys = _flatten_keys(en)
    hi_keys = _flatten_keys(hi)
    bn_keys = _flatten_keys(bn)

    assert en_keys == hi_keys, f"Mismatch en vs hi: {en_keys ^ hi_keys}"
    assert en_keys == bn_keys, f"Mismatch en vs bn: {en_keys ^ bn_keys}"
