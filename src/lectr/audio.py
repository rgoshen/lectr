"""Chapter WAV files, M4B part planning, and ffmpeg encoding."""

import filecmp
import os
import re
import shutil
import tempfile
import wave
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from lectr.errors import AudioError
from lectr.tts import SAMPLE_RATE, Audio

FFMPEG_HINT = (
    "ffmpeg is required. Install it with `brew install ffmpeg` (macOS/Linux Homebrew), "
    "`sudo apt install ffmpeg` (Debian/Ubuntu), or `winget install ffmpeg` (Windows)."
)
_ILLEGAL_FILENAME = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_RESERVED_NAMES = frozenset(
    {
        "CON",
        "PRN",
        "AUX",
        "NUL",
        *(f"COM{i}" for i in range(1, 10)),
        *(f"LPT{i}" for i in range(1, 10)),
    }
)


@dataclass(frozen=True)
class ChapterAudio:
    number: int  # 1-based position in the book
    title: str
    path: Path
    seconds: float


@dataclass(frozen=True)
class Tags:
    title: str
    author: str
    album: str


def write_wav(path: Path, samples: Audio, *, trailing_silence: float = 1.0) -> None:
    """Write 16-bit mono PCM atomically and flush it before the final rename."""
    silence = np.zeros(int(SAMPLE_RATE * trailing_silence), dtype=np.float32)
    pcm = (np.concatenate([np.clip(samples, -1.0, 1.0), silence]) * 32767).astype("<i2")
    fd, partial_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".part", dir=path.parent)
    partial = Path(partial_name)
    try:
        with os.fdopen(fd, "wb") as raw:
            with wave.open(raw, "wb") as out:
                out.setnchannels(1)
                out.setsampwidth(2)
                out.setframerate(SAMPLE_RATE)
                out.writeframes(pcm.tobytes())
            raw.flush()
            os.fsync(raw.fileno())
        try:
            os.replace(partial, path)
        except OSError:
            if not path.exists() or not filecmp.cmp(partial, path, shallow=False):
                raise
    finally:
        partial.unlink(missing_ok=True)


def wav_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as wav:
        return wav.getnframes() / wav.getframerate()


def plan_parts(chapters: Sequence[ChapterAudio], max_hours: float) -> list[list[ChapterAudio]]:
    """Group chapters in order; start a new part when the next chapter would pass the limit."""
    limit = max_hours * 3600
    parts: list[list[ChapterAudio]] = []
    current: list[ChapterAudio] = []
    total = 0.0
    for item in chapters:
        if current and total + item.seconds > limit:
            parts.append(current)
            current, total = [], 0.0
        current.append(item)
        total += item.seconds
    if current:
        parts.append(current)
    return parts


def escape_metadata(value: str) -> str:
    value = value.replace("\x00", "").encode("utf-8", "ignore").decode("utf-8")
    value = " ".join(value.split())
    for special in "\\=;#":  # backslash first so later escapes are not doubled
        value = value.replace(special, "\\" + special)
    # ffmpeg treats a newline after any backslash, even an escaped one, as part of the value.
    return value + " " if value.endswith("\\") else value


def ffmetadata(tags: Tags, chapters: Sequence[ChapterAudio]) -> str:
    lines = [
        ";FFMETADATA1",
        f"title={escape_metadata(tags.title)}",
        f"artist={escape_metadata(tags.author)}",
        f"album={escape_metadata(tags.album)}",
        "genre=Audiobook",
    ]
    elapsed = 0.0
    for item in chapters:
        start = round(elapsed * 1000)
        elapsed += item.seconds
        lines += [
            "",
            "[CHAPTER]",
            "TIMEBASE=1/1000",
            f"START={start}",
            f"END={round(elapsed * 1000)}",
            f"title={escape_metadata(item.title)}",
        ]
    return "\n".join(lines) + "\n"


def sanitize_filename(name: str, max_length: int = 120) -> str:
    cleaned = _ILLEGAL_FILENAME.sub("_", " ".join(name.split()))[:max_length]
    # Filesystems cap names at 255 bytes, and callers still append part numbers and suffixes.
    cleaned = cleaned.encode("utf-8", "ignore")[:200].decode("utf-8", "ignore")
    cleaned = cleaned.strip(" .")
    if not cleaned:
        return "untitled"
    if cleaned.split(".")[0].upper() in _RESERVED_NAMES:
        cleaned = "_" + cleaned
    return cleaned


def cover_suffix(data: bytes) -> str | None:
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    return None


def m4b_paths(base: Path, count: int) -> list[Path]:
    if count == 1:
        return [base.with_name(base.name + ".m4b")]
    return [base.with_name(f"{base.name} - Part {i} of {count}.m4b") for i in range(1, count + 1)]


def find_ffmpeg() -> str:
    if os.name == "nt":
        os.environ["NODEFAULTCURRENTDIRECTORYINEXEPATH"] = "1"
    executable = shutil.which("ffmpeg.exe" if os.name == "nt" else "ffmpeg")
    if executable is None:
        raise AudioError(FFMPEG_HINT)
    return executable
