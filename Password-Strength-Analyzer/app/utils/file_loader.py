from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path

_UTILS_DIR = Path(__file__).resolve().parent
COMMON_PASSWORDS_PATH = _UTILS_DIR / "common_passwords.txt"
KEYBOARD_PATTERNS_PATH = _UTILS_DIR / "keyboard_patterns.json"

@lru_cache(maxsize=1)
def load_common_passwords() -> list[str]:
    if not COMMON_PASSWORDS_PATH.exists():
        return []
    with COMMON_PASSWORDS_PATH.open("r", encoding="utf-8") as handle:
        return [line.strip().lower() for line in handle if line.strip()]

@lru_cache(maxsize=1)
def load_keyboard_patterns() -> dict:
    if not KEYBOARD_PATTERNS_PATH.exists():
        return {"rows": [], "sequences": [], "common_patterns": []}
    with KEYBOARD_PATTERNS_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)
