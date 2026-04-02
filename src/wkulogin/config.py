"""Config management - credentials stored locally, never hardcoded."""

import os
from pathlib import Path

import yaml

from wkulogin.constants import CONFIG_DIR, CONFIG_FILE

_config_dir = Path(os.path.expanduser(CONFIG_DIR))
_config_path = _config_dir / CONFIG_FILE

_defaults = {
    "role": "student",      # "student" or "faculty"
    "username": "",
    "password": "",
    "language": "en",       # "ko", "en", "zh"
    "auto_login": False,
    "proxy_enabled": False,
}

_cache: dict | None = None


def _ensure_dir():
    _config_dir.mkdir(parents=True, exist_ok=True)


def load() -> dict:
    """Load config from disk. Returns defaults if not found."""
    global _cache
    if _cache is not None:
        return _cache

    _ensure_dir()
    if _config_path.is_file():
        try:
            data = yaml.safe_load(_config_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                merged = {**_defaults, **data}
                _cache = merged
                return merged
        except (yaml.YAMLError, OSError):
            pass

    _cache = dict(_defaults)
    return _cache


def save(data: dict):
    """Save config to disk."""
    global _cache
    _ensure_dir()
    merged = {**_defaults, **data}
    _config_path.write_text(
        yaml.dump(merged, allow_unicode=True, default_flow_style=False),
        encoding="utf-8",
    )
    _cache = merged


def get(key: str, default=None):
    """Get a single config value."""
    return load().get(key, default)


def set_value(key: str, value):
    """Set a single config value and save."""
    cfg = load()
    cfg[key] = value
    save(cfg)


def has_credentials() -> bool:
    """Check if credentials are configured."""
    cfg = load()
    return bool(cfg.get("username")) and bool(cfg.get("password"))


def clear_cache():
    """Force reload from disk on next access."""
    global _cache
    _cache = None
