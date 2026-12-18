import json
import os
import re
import tempfile
import time
from pathlib import Path

DEFAULT = dict(use24Hour=False, showWeekday=True, showDate=True, showSeconds=True,
               animateTiles=True, colorTheme=0, backgroundTransparency=0,
               lineTransparency=0, tileTransparency=0, tileFont=0, weekdayFont=0,
               secondsColor="#f4faf8")
HOST = dict(x=80, y=80, width=300, height=164, locked=False, monitor="", font="", startup=False)
FILE = Path(os.environ["LOCALAPPDATA"]) / "RanielWidgets/settings.json"


def validate(values, schema):
    if not isinstance(values, dict):
        raise ValueError("Invalid settings")
    result = schema.copy()
    for key, default in schema.items():
        value = values.get(key, default)
        if type(value) is not type(default):
            raise ValueError(key)
        if type(value) is int:
            low, high = (0, 100)
            if key in ("tileFont", "weekdayFont"):
                high = 5
            elif key == "colorTheme":
                high = 6
            elif key in ("x", "y"):
                low, high = -100000, 100000
            elif key in ("width", "height"):
                low, high = 1, 32768
            if not low <= value <= high:
                raise ValueError(key)
        if key == "secondsColor" and not re.fullmatch("#(?:[0-9a-fA-F]{2})?[0-9a-fA-F]{6}", value):
            raise ValueError(key)
        if isinstance(value, str) and "\0" in value:
            raise ValueError(key)
        result[key] = value
    return result


def load(path=None):
    path = path or FILE
    try:
        data = json.loads(path.read_text(encoding="utf8"))
        if not isinstance(data, dict) or data.get("version") != 1:
            raise ValueError("version")
        return validate(data["appearance"], DEFAULT), validate(data["host"], HOST)
    except FileNotFoundError:
        pass
    except (ValueError, KeyError):
        path.rename(path.with_suffix(f".{time.time_ns()}.corrupt"))
    return DEFAULT.copy(), HOST.copy()


def save(appearance, host, path=None):
    path = path or FILE
    data = dict(version=1, appearance=validate(appearance, DEFAULT), host=validate(host, HOST))
    path.parent.mkdir(parents=True, exist_ok=True)
    f = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temp = Path(f.name)
    try:
        with f:
            f.write(json.dumps(data, indent=2).encode())
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)

