import os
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
        ("output_dir: 2026-02-30\n", "invalid YAML"),
        ("- a list\n", "expected 'key: value' settings"),
    ],
)
def test_bad_files_name_the_file_and_problem(tmp_path: Path, text: str, message: str) -> None:
    path = tmp_path / "config.yaml"
    path.write_text(text)
    with pytest.raises(ConfigError, match=message) as info:
        load_file(path)
    assert str(path) in str(info.value)


@pytest.mark.parametrize("encoding", ["utf-16", "cp1252"])
def test_non_utf8_files_name_the_file(tmp_path: Path, encoding: str) -> None:
    path = tmp_path / "config.yaml"
    path.write_bytes("output_dir: /Users/José/Books\n".encode(encoding))

    with pytest.raises(ConfigError, match="invalid YAML") as info:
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


@pytest.mark.skipif(os.name == "nt", reason="Windows does not reject unknown ~user paths")
def test_unknown_home_user_is_a_config_error() -> None:
    with pytest.raises(ConfigError, match="Invalid output_dir"):
        validate("output_dir", "~lectr_no_such_user_7f3c91/Books")


def test_save_round_trips(tmp_path: Path) -> None:
    path = tmp_path / "nested" / "config.yaml"
    original = Settings(voice="am_adam", speed=1.1, output_dir=tmp_path / "out", overwrite=True)
    save(path, original)
    assert path.read_text().startswith("# lectr settings")
    assert resolve(load_file(path), {})[0] == original
    assert set(load_file(path)) == set(KEYS)


@pytest.mark.skipif(os.name == "nt", reason="Windows symlink creation needs extra privileges")
def test_save_preserves_a_config_symlink(tmp_path: Path) -> None:
    target = tmp_path / "dotfiles" / "config.yaml"
    target.parent.mkdir()
    target.write_text("voice: af_heart\n")
    link = tmp_path / "config.yaml"
    link.symlink_to(target)

    save(link, Settings(voice="am_adam"))

    assert link.is_symlink()
    assert load_file(target)["voice"] == "am_adam"


def test_relative_file_paths_anchor_to_config_directory(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    path = tmp_path / "settings" / "config.yaml"
    path.parent.mkdir()
    path.write_text("output_dir: books\ncache_dir: cache\nmodel_dir: models\n")
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)

    values = load_file(path)
    settings, sources = resolve(values, {"model_dir": "flag-models"})

    assert values["output_dir"] == path.parent / "books"
    assert values["cache_dir"] == path.parent / "cache"
    assert settings.output_dir == path.parent / "books"
    assert settings.model_dir == Path("flag-models")
    assert sources["model_dir"] == "flag"


def test_save_makes_relative_paths_absolute(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    runtime = tmp_path / "runtime"
    runtime.mkdir()
    monkeypatch.chdir(runtime)
    path = tmp_path / "settings" / "config.yaml"

    save(path, Settings(output_dir=Path("Books"), cache_dir=Path("cache")))

    values = load_file(path)
    assert values["output_dir"] == runtime / "Books"
    assert values["cache_dir"] == runtime / "cache"


@pytest.mark.parametrize(("key", "value"), [("speed", "nan"), ("max_part_hours", "inf")])
def test_non_finite_numbers_are_rejected(key: str, value: str) -> None:  # [A14]
    with pytest.raises(ConfigError, match=f"Invalid {key}"):
        validate(key, value)
