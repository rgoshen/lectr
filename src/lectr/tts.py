"""Kokoro model files and speech synthesis."""

import hashlib
import http.client
import importlib
import os
import tempfile
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import platformdirs
from numpy.typing import NDArray

from lectr.errors import ModelError

SAMPLE_RATE = 24_000
MODEL_RELEASE_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1"
MODEL_FILE = "kokoro-v1.0.onnx"
VOICES_FILE = "voices-v1.0.bin"
# Digests from the GitHub release metadata for model-files-v1.1.
MODEL_FILES: dict[str, str] = {
    MODEL_FILE: "beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a",
    VOICES_FILE: "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}
# American (a*) and British (b*) English voices in voices-v1.0.bin.
ENGLISH_VOICES: tuple[str, ...] = (
    "af_alloy",
    "af_aoede",
    "af_bella",
    "af_heart",
    "af_jessica",
    "af_kore",
    "af_nicole",
    "af_nova",
    "af_river",
    "af_sarah",
    "af_sky",
    "am_adam",
    "am_echo",
    "am_eric",
    "am_fenrir",
    "am_liam",
    "am_michael",
    "am_onyx",
    "am_puck",
    "am_santa",
    "bf_alice",
    "bf_emma",
    "bf_isabella",
    "bf_lily",
    "bm_daniel",
    "bm_fable",
    "bm_george",
    "bm_lewis",
)

Audio = NDArray[np.float32]
SynthesizeFn = Callable[[str], Audio]
Progress = Callable[[str, int, int], None]


def default_model_dir() -> Path:
    return Path(platformdirs.user_data_dir("lectr", appauthor=False)) / "models"


def _open(url: str) -> Any:
    return urllib.request.urlopen(url, timeout=60)


def _matches_checksum(path: Path, digest: str) -> bool:
    sha = hashlib.sha256()
    with path.open("rb") as file:
        while chunk := file.read(1 << 20):
            sha.update(chunk)
    return sha.hexdigest() == digest


def ensure_model(
    model_dir: Path, *, opener: Callable[[str], Any] = _open, progress: Progress | None = None
) -> tuple[Path, Path]:
    """Download missing or invalid model files, verifying SHA-256 before use."""
    model_dir.mkdir(parents=True, exist_ok=True)
    for name, digest in MODEL_FILES.items():
        target = model_dir / name
        if not target.exists() or not _matches_checksum(target, digest):
            _download(f"{MODEL_RELEASE_URL}/{name}", target, digest, opener, progress)
    return model_dir / MODEL_FILE, model_dir / VOICES_FILE


def _download(
    url: str,
    target: Path,
    digest: str,
    opener: Callable[[str], Any],
    progress: Progress | None,
) -> None:
    fd, partial_name = tempfile.mkstemp(
        prefix=f".{target.name}.", suffix=".part", dir=target.parent
    )
    partial = Path(partial_name)
    try:
        sha = hashlib.sha256()
        try:
            with os.fdopen(fd, "wb") as out, opener(url) as response:
                total = int(response.headers.get("Content-Length") or 0)
                done = 0
                while chunk := response.read(1 << 20):
                    sha.update(chunk)
                    out.write(chunk)
                    done += len(chunk)
                    if progress is not None:
                        progress(target.name, done, total)
        except (OSError, http.client.HTTPException) as exc:
            raise ModelError(
                f"Could not download {target.name}: {exc}. Connect to the internet and run "
                f"`lectr model download`, or put the model files in {target.parent} "
                "(see --model-dir)."
            ) from exc
        if sha.hexdigest() != digest:
            raise ModelError(f"{target.name} failed its checksum and was deleted; try again.")
        try:
            os.replace(partial, target)
        except OSError:
            if not target.exists() or not _matches_checksum(target, digest):
                raise
    finally:
        partial.unlink(missing_ok=True)


class KokoroSynthesizer:
    """Speak text with one voice and speed; returns float32 samples at SAMPLE_RATE."""

    def __init__(self, model_path: Path, voices_path: Path, voice: str, speed: float) -> None:
        # Imported here: loading ONNX Runtime is slow and only `convert` needs it.
        os.environ["ORT_DISABLE_TELEMETRY"] = "1"
        from kokoro_onnx import Kokoro

        importlib.import_module("onnxruntime").disable_telemetry_events()
        self._kokoro = Kokoro(str(model_path), str(voices_path))
        if voice not in self._kokoro.get_voices():
            raise ModelError(f"Voice {voice!r} is not in the model's voice file.")
        self._voice = voice
        self._speed = speed
        self._lang = "en-gb" if voice.startswith("b") else "en-us"

    def __call__(self, text: str) -> Audio:
        text = text.replace("\x00", "").encode("utf-8", "ignore").decode("utf-8")
        try:
            samples, rate = self._kokoro.create(
                text, voice=self._voice, speed=self._speed, lang=self._lang
            )
        except ValueError as exc:
            if str(exc) != "Nothing to synthesize":
                raise
            return np.empty(0, dtype=np.float32)
        if rate != SAMPLE_RATE:
            raise ModelError(f"Model returned {rate} Hz audio; expected {SAMPLE_RATE} Hz.")
        return samples
