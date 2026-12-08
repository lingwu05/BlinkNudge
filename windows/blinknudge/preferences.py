"""JSON-backed preferences stored in %APPDATA%\\BlinkNudge\\settings.json."""
import json
import os
import threading
from pathlib import Path

from . import constants as C

_DEFAULTS = {
    "fade_speed": C.DEFAULT_FADE_SPEED,
    "blink_threshold": C.DEFAULT_BLINK_THRESHOLD,
    "ear_sensitivity": C.DEFAULT_EAR_SENSITIVITY,
    "fade_color": C.DEFAULT_FADE_COLOR,
    "eye_tracking_enabled": False,
    "has_shown_onboarding": False,
    "selected_camera": None,  # camera name; index is resolved at runtime
    "auto_pause_on_battery": C.DEFAULT_AUTO_PAUSE_ON_BATTERY,
    "auto_switch_camera_free_on_battery": C.DEFAULT_AUTO_SWITCH_CAMERA_FREE_ON_BATTERY,
    "camera_free_enabled": False,
    "camera_free_interval": C.DEFAULT_CAMERA_FREE_INTERVAL,
}


def config_dir() -> Path:
    base = os.environ.get("APPDATA") or str(Path.home())
    path = Path(base) / C.APP_NAME
    path.mkdir(parents=True, exist_ok=True)
    # One-time migration from the pre-rename "BlinkMore" Windows build
    legacy = Path(base) / "BlinkMore" / "settings.json"
    target = path / "settings.json"
    if legacy.exists() and not target.exists():
        try:
            target.write_bytes(legacy.read_bytes())
        except OSError:
            pass
    return path


class Preferences:
    def __init__(self, path: Path | None = None):
        self._path = path or (config_dir() / "settings.json")
        self._lock = threading.Lock()
        self._data = dict(_DEFAULTS)
        try:
            loaded = json.loads(self._path.read_text(encoding="utf-8"))
            for key, value in loaded.items():
                if key in _DEFAULTS:
                    self._data[key] = value
        except (FileNotFoundError, ValueError, OSError):
            pass
        self._sanitize()

    def _sanitize(self):
        d = self._data
        if d["fade_speed"] not in C.FADE_SPEED_CHOICES:
            d["fade_speed"] = C.DEFAULT_FADE_SPEED
        if d["blink_threshold"] not in C.BLINK_THRESHOLD_CHOICES:
            d["blink_threshold"] = C.DEFAULT_BLINK_THRESHOLD
        if d["ear_sensitivity"] not in C.EAR_SENSITIVITY:
            d["ear_sensitivity"] = C.DEFAULT_EAR_SENSITIVITY
        if d["fade_color"] not in C.FADE_COLORS:
            d["fade_color"] = C.DEFAULT_FADE_COLOR
        if d["camera_free_interval"] not in C.CAMERA_FREE_INTERVAL_CHOICES:
            d["camera_free_interval"] = C.DEFAULT_CAMERA_FREE_INTERVAL

    def __getattr__(self, name):
        data = self.__dict__.get("_data")
        if data is not None and name in data:
            return data[name]
        raise AttributeError(name)

    def set(self, name: str, value):
        if name not in _DEFAULTS:
            raise KeyError(name)
        with self._lock:
            self._data[name] = value
            self._sanitize()
            tmp = self._path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self._data, indent=2, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, self._path)

    @property
    def ear_threshold(self) -> float:
        return C.EAR_SENSITIVITY[self._data["ear_sensitivity"]]
