import wave
from pathlib import Path

import numpy as np
import pytest

from lectr import audio
from lectr.audio import (
    ChapterAudio,
    Tags,
    cover_suffix,
    escape_metadata,
    ffmetadata,
    m4b_paths,
    plan_parts,
    sanitize_filename,
    wav_seconds,
    write_wav,
)
from lectr.errors import AudioError


def chapter(number: int, seconds: float) -> ChapterAudio:
    return ChapterAudio(number, f"C{number}", Path(f"{number:03d}.wav"), seconds)


def test_write_wav_adds_silence_and_clips(tmp_path: Path) -> None:
    path = tmp_path / "001.wav"
    write_wav(path, np.full(24_000, 2.0, dtype=np.float32))
    assert wav_seconds(path) == pytest.approx(2.0)
    with wave.open(str(path)) as wav:
        assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) == (1, 2, 24_000)
        first = np.frombuffer(wav.readframes(1), dtype="<i2")[0]
    assert first == 32767
    assert not list(tmp_path.glob("*.part"))


def test_plan_parts_groups_greedily() -> None:
    hour = 3600.0
    chapters = [chapter(1, hour), chapter(2, hour), chapter(3, hour)]
    assert [[c.number for c in part] for part in plan_parts(chapters, 2)] == [[1, 2], [3]]
    assert [[c.number for c in part] for part in plan_parts(chapters[:2], 2)] == [[1, 2]]
    assert [[c.number for c in part] for part in plan_parts([chapter(1, 3 * hour)], 2)] == [[1]]
    assert plan_parts([], 2) == []


def test_escape_metadata() -> None:
    assert escape_metadata("a=b;c#d\\e\nf") == "a\\=b\\;c\\#d\\\\e f"


def test_ffmetadata_has_cumulative_chapter_times() -> None:
    text = ffmetadata(Tags("Book", "Ann", "Book"), [chapter(1, 1.5), chapter(2, 2.25)])
    assert text.startswith(";FFMETADATA1\ntitle=Book\nartist=Ann\nalbum=Book\n")
    assert "START=0\nEND=1500\ntitle=C1" in text
    assert "START=1500\nEND=3750\ntitle=C2" in text


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ('a/b:c*?"', "a_b_c___"),
        ("CON", "_CON"),
        ("  .. ", "untitled"),
        ("Mr. Smith.", "Mr. Smith"),
    ],
)
def test_sanitize_filename(name: str, expected: str) -> None:
    assert sanitize_filename(name) == expected


def test_sanitize_filename_truncates() -> None:
    assert len(sanitize_filename("x" * 500)) == 120


def test_cover_suffix() -> None:
    assert cover_suffix(b"\xff\xd8\xff\xe0rest") == ".jpg"
    assert cover_suffix(b"\x89PNG\r\n\x1a\nrest") == ".png"
    assert cover_suffix(b"GIF89a") is None


def test_m4b_paths(tmp_path: Path) -> None:
    base = tmp_path / "Mr. Smith"
    assert m4b_paths(base, 1) == [tmp_path / "Mr. Smith.m4b"]
    assert m4b_paths(base, 2) == [
        tmp_path / "Mr. Smith - Part 1 of 2.m4b",
        tmp_path / "Mr. Smith - Part 2 of 2.m4b",
    ]


def test_missing_ffmpeg_explains_how_to_install(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(audio.shutil, "which", lambda name: None)
    with pytest.raises(AudioError, match="winget install ffmpeg"):
        audio.find_ffmpeg()
