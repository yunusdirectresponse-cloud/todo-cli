import json
from pathlib import Path
from typing import Any, Dict

SETTINGS_FILE = Path.home() / ".todo-cli" / "settings.json"

DEFAULT_SETTINGS = {
    "theme": "default",
    "compact_mode": False
}

def load_settings() -> Dict[str, Any]:
    """Loads application settings."""
    if not SETTINGS_FILE.exists():
        SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS
    
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return DEFAULT_SETTINGS

def save_settings(settings: Dict[str, Any]) -> None:
    """Saves application settings."""
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=4)
