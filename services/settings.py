import base64
import json
from pathlib import Path

SETTINGS_PATH = Path(__file__).resolve().parents[1] / "assets" / "data" / "settings.json"

DEFAULT_SETTINGS = {
    "background": None,
    "message": "",
    "staff": ["Estefani", "Silvia", "Erik", "Lourdes", "Marcelino", "Daniel", "Otro"],
    "areas": {"Terraza": 10, "Comedor": 8, "Palapa": 8, "Galeria": 2, "Jardin": 15},
}


def load_settings():
    settings = dict(DEFAULT_SETTINGS)
    if SETTINGS_PATH.is_file():
        try:
            stored = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            stored = {}
        if isinstance(stored, dict):
            settings.update(stored)
    return settings


def save_settings(settings):
    SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS_PATH.write_text(
        json.dumps(settings, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return settings


def background_bytes(settings=None):
    background = settings.get("background") if isinstance(settings, dict) else None
    if not background:
        return None
    return base64.b64decode(background)
