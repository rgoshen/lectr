"""Settings: built-in defaults, overridden by config.yaml, overridden by CLI flags."""

import dataclasses
import math
import os
from collections.abc import Callable, Mapping
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any

import platformdirs
import yaml

from lectr.errors import ConfigError
from lectr.tts import ENGLISH_VOICES

FORMATS = ("m4b", "mp3")
_HEADER = (
    "# lectr settings. Any key can be overridden by a command-line flag.\n"
    "# Edit by hand or run `lectr setup`.\n"
)


@dataclass(frozen=True)
class Settings:
    voice: str = "af_heart"
    speed: float = 1.0
    format: str = "m4b"
    bitrate: int = 64
    max_part_hours: float = 12.0
    output_dir: Path | None = None
    cache_dir: Path | None = None
    model_dir: Path | None = None
    keep_cache: bool = False
    overwrite: bool = False


KEYS: tuple[str, ...] = tuple(field.name for field in fields(Settings))
Validator = Callable[[str, object], object]


def default_config_path() -> Path:
    directory = platformdirs.user_config_dir("lectr", appauthor=False, roaming=True)
    return Path(directory) / "config.yaml"


def _invalid(key: str, value: object, expected: str) -> ConfigError:
    return ConfigError(f"Invalid {key}: {value!r} (expected {expected}).")


def _number(
    kind: type[int] | type[float], low: float, high: float | None, expected: str
) -> Validator:
    """Accept numbers or numeric strings in [low, high]; with high=None the bound is (low, ∞)."""

    def check(key: str, value: object) -> object:
        if isinstance(value, bool) or not isinstance(value, int | float | str):
            raise _invalid(key, value, expected)
        if kind is int and isinstance(value, float) and not value.is_integer():
            raise _invalid(key, value, expected)
        try:
            number = kind(value)
        except ValueError:
            raise _invalid(key, value, expected) from None
        if not math.isfinite(number):  # nan/inf slip past range checks [A14]
            raise _invalid(key, value, expected)
        too_low = number <= low if high is None else number < low
        if too_low or (high is not None and number > high):
            raise _invalid(key, value, expected)
        return number

    return check


def _choice(options: tuple[str, ...]) -> Validator:
    def check(key: str, value: object) -> object:
        text = str(value).strip().lower()
        if text not in options:
            raise _invalid(key, value, " or ".join(options))
        return text

    return check


def _voice(key: str, value: object) -> object:
    text = str(value).strip()
    if text not in ENGLISH_VOICES:
        raise _invalid(key, value, "an English voice; run `lectr voices`")
    return text


def _bool(key: str, value: object) -> object:
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"y", "yes", "true"}:
        return True
    if text in {"n", "no", "false"}:
        return False
    raise _invalid(key, value, "y or n")


def _path(key: str, value: object) -> object:
    if value is None or (isinstance(value, str) and value.strip().lower() in {"", "none", "null"}):
        return None
    if isinstance(value, str | Path):
        try:
            return Path(value).expanduser()
        except RuntimeError:  # `~name` when there is no such user
            raise _invalid(key, value, "a folder path or none") from None
    raise _invalid(key, value, "a folder path or none")


_VALIDATORS: dict[str, Validator] = {
    "voice": _voice,
    "speed": _number(float, 0.5, 2.0, "a number from 0.5 to 2.0"),
    "format": _choice(FORMATS),
    "bitrate": _number(int, 16, 320, "a whole number from 16 to 320"),
    "max_part_hours": _number(float, 0, None, "a number of hours above 0"),
    "output_dir": _path,
    "cache_dir": _path,
    "model_dir": _path,
    "keep_cache": _bool,
    "overwrite": _bool,
}


def validate(key: str, value: object) -> object:
    validator = _VALIDATORS.get(key)
    if validator is None:
        raise ConfigError(f"Unknown setting '{key}'. Valid settings: {', '.join(KEYS)}.")
    return validator(key, value)


def load_file(path: Path) -> dict[str, object]:
    if not path.exists():
        return {}
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if data is None:
            return {}
        if not isinstance(data, dict):
            raise ConfigError("expected 'key: value' settings")
        values = {str(key): validate(str(key), value) for key, value in data.items()}
        base = path.absolute().parent
        for key in ("output_dir", "cache_dir", "model_dir"):
            value = values.get(key)
            if isinstance(value, Path) and not value.is_absolute():
                values[key] = base / value
        return values
    except (yaml.YAMLError, ValueError) as exc:  # ValueError: not UTF-8, or an impossible date
        raise ConfigError(f"{path}: invalid YAML ({exc})") from exc
    except ConfigError as exc:
        raise ConfigError(f"{path}: {exc}") from exc


def resolve(
    file_values: Mapping[str, object], flag_values: Mapping[str, object | None]
) -> tuple[Settings, dict[str, str]]:
    values: dict[str, Any] = {}  # Any: dataclasses.replace needs per-field types [G3]
    sources: dict[str, str] = {}
    for key in KEYS:
        flag = flag_values.get(key)
        if flag is not None:
            values[key], sources[key] = validate(key, flag), "flag"
        elif key in file_values:
            values[key], sources[key] = file_values[key], "file"
        else:
            sources[key] = "default"
    return dataclasses.replace(Settings(), **values), sources


def display(value: object) -> str:
    if value is None:
        return "none"
    if isinstance(value, bool):
        return "y" if value else "n"
    return str(value)


def save(path: Path, settings: Settings) -> None:
    data = {}
    for key in KEYS:
        value = getattr(settings, key)
        data[key] = str(value.resolve()) if isinstance(value, Path) else value
    path = path.resolve()  # write through a symlinked config instead of replacing the link
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(_HEADER + yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    os.replace(temporary, path)
