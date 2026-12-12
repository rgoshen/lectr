from pathlib import Path

import pytest

from lectr.config import KEYS, Settings, load_file, resolve, save, validate
from lectr.errors import ConfigError


def test_missing_file_means_no_values(tmp_path: Path) -> None:
    assert load_file(tmp_path / "config.yaml") == {}


def test_loads_and_validates_values(tmp_path: Path) -> None:
    path = tmp_path / "config.yaml"
    path.write_text(
        "voice: bf_emma\nspeed: 1.25\nformat: MP3\noutput_dir: ~/Books\nkeep_cache: true\n"
    )
    assert load_file(path) == {
        "voice": "bf_emma",
        "speed": 1.25,
        "format": "mp3",
        "output_dir": Path.home() / "Books",
        "keep_cache": True,
    }


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("colour: red\n", "Unknown setting 'colour'"),
        ("speed: 3\n", "Invalid speed: 3"),
        ("bitrate: 1.5\n", "Invalid bitrate"),
        ("max_part_hours: 0\n", "Invalid max_part_hours"),
        ("keep_cache: maybe\n", "Invalid keep_cache"),
        ("voice: zf_xiaobei\n", "Invalid voice"),
        ("speed: [1\n", "invalid YAML"),
        ("- a list\n", "expected 'key: value' settings"),
    ],
)
def test_bad_files_name_the_file_and_problem(tmp_path: Path, text: str, message: str) -> None:
    path = tmp_path / "config.yaml"
    path.write_text(text)
    with pytest.raises(ConfigError, match=message) as info:
        load_file(path)
    assert str(path) in str(info.value)


def test_flag_beats_file_beats_default() -> None:
    settings, sources = resolve({"voice": "bf_emma", "speed": 1.5}, {"speed": 0.8, "format": None})
    assert (settings.voice, settings.speed, settings.format) == ("bf_emma", 0.8, "m4b")
    assert (sources["voice"], sources["speed"], sources["format"]) == ("file", "flag", "default")


def test_flag_values_are_validated() -> None:
    with pytest.raises(ConfigError, match="Invalid speed"):
        resolve({}, {"speed": 9.0})


def test_wizard_style_strings_are_parsed() -> None:
    assert validate("speed", "1.5") == 1.5
    assert validate("bitrate", "96") == 96
    assert validate("keep_cache", "y") is True
    assert validate("cache_dir", "none") is None
    assert validate("format", " MP3 ") == "mp3"


def test_save_round_trips(tmp_path: Path) -> None:
    path = tmp_path / "nested" / "config.yaml"
    original = Settings(voice="am_adam", speed=1.1, output_dir=tmp_path / "out", overwrite=True)
    save(path, original)
    assert path.read_text().startswith("# lectr settings")
    assert resolve(load_file(path), {})[0] == original
    assert set(load_file(path)) == set(KEYS)


@pytest.mark.parametrize(("key", "value"), [("speed", "nan"), ("max_part_hours", "inf")])
def test_non_finite_numbers_are_rejected(key: str, value: str) -> None:  # [A14]
    with pytest.raises(ConfigError, match=f"Invalid {key}"):
        validate(key, value)
