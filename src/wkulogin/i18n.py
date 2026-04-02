"""Multi-language support (ko/en/zh)."""

import json
from pathlib import Path

_strings: dict = {}
_lang: str = "en"

_i18n_dir = Path(__file__).parent.parent / "resources" / "i18n"


def set_language(lang: str):
    """Load language file."""
    global _strings, _lang
    _lang = lang
    lang_file = _i18n_dir / f"{lang}.json"
    if not lang_file.is_file():
        lang_file = _i18n_dir / "en.json"
    _strings = json.loads(lang_file.read_text(encoding="utf-8"))


def t(key: str) -> str:
    """Get translated string by dot-separated key."""
    parts = key.split(".")
    obj = _strings
    for p in parts:
        if isinstance(obj, dict):
            obj = obj.get(p, key)
        else:
            return key
    return obj if isinstance(obj, str) else key


def current() -> str:
    """Return current language code."""
    return _lang
