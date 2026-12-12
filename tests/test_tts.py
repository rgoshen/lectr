import hashlib
import io
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from lectr import tts
from lectr.errors import ModelError

CONTENT = {tts.MODEL_FILE: b"model-bytes", tts.VOICES_FILE: b"voice-bytes"}


class FakeResponse(io.BytesIO):
    def __init__(self, data: bytes) -> None:
        super().__init__(data)
        self.headers = {"Content-Length": str(len(data))}


@pytest.fixture
def pinned(monkeypatch: pytest.MonkeyPatch) -> None:
    digests = {name: hashlib.sha256(data).hexdigest() for name, data in CONTENT.items()}
    monkeypatch.setattr(tts, "MODEL_FILES", digests)


def opener_for(content: dict[str, bytes], calls: list[str]) -> Any:
    def opener(url: str) -> FakeResponse:
        calls.append(url)
        return FakeResponse(content[url.rsplit("/", 1)[1]])

    return opener


def test_english_voices() -> None:
    assert "af_heart" in tts.ENGLISH_VOICES
    assert len(tts.ENGLISH_VOICES) == 28
    assert all(v[:2] in {"af", "am", "bf", "bm"} for v in tts.ENGLISH_VOICES)


@pytest.mark.usefixtures("pinned")
def test_downloads_and_verifies_missing_files(tmp_path: Path) -> None:
    calls: list[str] = []
    progress: list[tuple[str, int, int]] = []
    model, voices = tts.ensure_model(
        tmp_path,
        opener=opener_for(CONTENT, calls),
        progress=lambda name, done, total: progress.append((name, done, total)),
    )
    assert model.read_bytes() == CONTENT[tts.MODEL_FILE]
    assert voices.read_bytes() == CONTENT[tts.VOICES_FILE]
    assert calls == [
        f"{tts.MODEL_RELEASE_URL}/{tts.MODEL_FILE}",
        f"{tts.MODEL_RELEASE_URL}/{tts.VOICES_FILE}",
    ]
    assert (tts.MODEL_FILE, 11, 11) in progress
    assert not list(tmp_path.glob("*.part"))


@pytest.mark.usefixtures("pinned")
def test_existing_files_are_not_downloaded(tmp_path: Path) -> None:
    for name, data in CONTENT.items():
        (tmp_path / name).write_bytes(data)
    calls: list[str] = []
    tts.ensure_model(tmp_path, opener=opener_for(CONTENT, calls))
    assert calls == []


@pytest.mark.usefixtures("pinned")
def test_checksum_mismatch_deletes_download(tmp_path: Path) -> None:
    tampered = {**CONTENT, tts.MODEL_FILE: b"tampered"}
    with pytest.raises(ModelError, match="checksum"):
        tts.ensure_model(tmp_path, opener=opener_for(tampered, []))
    assert not (tmp_path / tts.MODEL_FILE).exists()
    assert not list(tmp_path.glob("*.part"))


@pytest.mark.usefixtures("pinned")
def test_network_failure_explains_offline_options(tmp_path: Path) -> None:
    def offline(url: str) -> FakeResponse:
        raise OSError("no route to host")

    with pytest.raises(ModelError, match="lectr model download"):
        tts.ensure_model(tmp_path, opener=offline)
    assert not list(tmp_path.iterdir())


class FakeKokoro:
    rate = tts.SAMPLE_RATE
    instance: "FakeKokoro"

    def __init__(self, model_path: str, voices_path: str) -> None:
        self.calls: list[dict[str, Any]] = []
        FakeKokoro.instance = self

    def get_voices(self) -> list[str]:
        return ["af_heart", "bf_emma"]

    def create(self, text: str, **kwargs: Any) -> tuple[Any, int]:
        self.calls.append({"text": text, **kwargs})
        return np.ones(10, dtype=np.float32), self.rate


def test_synthesizer_uses_voice_speed_and_accent(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr("kokoro_onnx.Kokoro", FakeKokoro)
    synth = tts.KokoroSynthesizer(tmp_path / "m", tmp_path / "v", "bf_emma", 1.2)
    assert synth("Hello.").shape == (10,)
    assert FakeKokoro.instance.calls == [
        {"text": "Hello.", "voice": "bf_emma", "speed": 1.2, "lang": "en-gb"}
    ]


def test_synthesizer_rejects_unknown_voice(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr("kokoro_onnx.Kokoro", FakeKokoro)
    with pytest.raises(ModelError, match="am_adam"):
        tts.KokoroSynthesizer(tmp_path / "m", tmp_path / "v", "am_adam", 1.0)


def test_synthesizer_rejects_unexpected_sample_rate(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr("kokoro_onnx.Kokoro", FakeKokoro)
    monkeypatch.setattr(FakeKokoro, "rate", 16_000)
    synth = tts.KokoroSynthesizer(tmp_path / "m", tmp_path / "v", "af_heart", 1.0)
    with pytest.raises(ModelError, match="16000"):
        synth("Hi.")
