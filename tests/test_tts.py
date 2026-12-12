import builtins
import hashlib
import http.client
import io
import os
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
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


class BlockingResponse(FakeResponse):
    def __init__(self, data: bytes, barrier: threading.Barrier) -> None:
        super().__init__(data)
        self.barrier = barrier

    def read(self, size: int = -1) -> bytes:
        self.barrier.wait(timeout=5)
        return super().read(size)


class IncompleteReadResponse(FakeResponse):
    def __init__(self, data: bytes) -> None:
        super().__init__(data)
        self.reads = 0

    def read(self, size: int = -1) -> bytes:
        self.reads += 1
        if self.reads == 1:
            return super().read(3)
        raise http.client.IncompleteRead(b"")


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
def test_existing_checksum_mismatch_is_downloaded_again(tmp_path: Path) -> None:
    (tmp_path / tts.MODEL_FILE).write_bytes(b"old-model")
    (tmp_path / tts.VOICES_FILE).write_bytes(CONTENT[tts.VOICES_FILE])
    calls: list[str] = []

    model, voices = tts.ensure_model(tmp_path, opener=opener_for(CONTENT, calls))

    assert model.read_bytes() == CONTENT[tts.MODEL_FILE]
    assert voices.read_bytes() == CONTENT[tts.VOICES_FILE]
    assert calls == [f"{tts.MODEL_RELEASE_URL}/{tts.MODEL_FILE}"]


def test_concurrent_downloads_use_independent_temp_files(tmp_path: Path) -> None:
    barrier = threading.Barrier(2)
    data = CONTENT[tts.MODEL_FILE]
    target = tmp_path / tts.MODEL_FILE

    def opener(url: str) -> BlockingResponse:
        return BlockingResponse(data, barrier)

    with ThreadPoolExecutor(max_workers=2) as pool:
        downloads = [
            pool.submit(
                tts._download,
                f"{tts.MODEL_RELEASE_URL}/{tts.MODEL_FILE}",
                target,
                hashlib.sha256(data).hexdigest(),
                opener,
                None,
            )
            for _ in range(2)
        ]
        for download in downloads:
            download.result()

    assert target.read_bytes() == data
    assert list(tmp_path.iterdir()) == [target]


def test_concurrent_rename_accepts_verified_winning_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    data = CONTENT[tts.MODEL_FILE]
    target = tmp_path / tts.MODEL_FILE

    def opener(url: str) -> FakeResponse:
        return FakeResponse(data)

    def competing_replace(source: Path, destination: Path) -> None:
        destination.write_bytes(data)
        raise PermissionError("Access is denied")

    monkeypatch.setattr(tts.os, "replace", competing_replace)
    tts._download(
        f"{tts.MODEL_RELEASE_URL}/{tts.MODEL_FILE}",
        target,
        hashlib.sha256(data).hexdigest(),
        opener,
        None,
    )

    assert target.read_bytes() == data
    assert list(tmp_path.iterdir()) == [target]


def test_rename_failure_does_not_accept_unverified_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    data = CONTENT[tts.MODEL_FILE]
    target = tmp_path / tts.MODEL_FILE

    def opener(url: str) -> FakeResponse:
        return FakeResponse(data)

    def failed_replace(source: Path, destination: Path) -> None:
        destination.write_bytes(b"unverified")
        raise PermissionError("Access is denied")

    monkeypatch.setattr(tts.os, "replace", failed_replace)
    with pytest.raises(PermissionError, match="Access is denied"):
        tts._download(
            f"{tts.MODEL_RELEASE_URL}/{tts.MODEL_FILE}",
            target,
            hashlib.sha256(data).hexdigest(),
            opener,
            None,
        )

    assert not list(tmp_path.glob("*.part"))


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


@pytest.mark.usefixtures("pinned")
def test_incomplete_read_explains_offline_options(tmp_path: Path) -> None:
    def interrupted(url: str) -> IncompleteReadResponse:
        return IncompleteReadResponse(CONTENT[tts.MODEL_FILE])

    with pytest.raises(ModelError, match="lectr model download"):
        tts.ensure_model(tmp_path, opener=interrupted)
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


def test_synthesizer_disables_onnxruntime_telemetry_before_import(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.delenv("ORT_DISABLE_TELEMETRY", raising=False)
    real_import = builtins.__import__

    def checked_import(name: str, *args: Any, **kwargs: Any) -> Any:
        if name == "kokoro_onnx":
            assert os.environ["ORT_DISABLE_TELEMETRY"] == "1"
            return SimpleNamespace(Kokoro=FakeKokoro)
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", checked_import)
    tts.KokoroSynthesizer(tmp_path / "m", tmp_path / "v", "af_heart", 1.0)


def test_synthesizer_disables_runtime_events_before_session(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    events: list[str] = []
    real_import = builtins.__import__

    class OrderedKokoro(FakeKokoro):
        def __init__(self, model_path: str, voices_path: str) -> None:
            events.append("session")
            super().__init__(model_path, voices_path)

    def disable_telemetry_events() -> None:
        events.append("disable")

    def checked_import(name: str, *args: Any, **kwargs: Any) -> Any:
        if name == "kokoro_onnx":
            return SimpleNamespace(Kokoro=OrderedKokoro)
        return real_import(name, *args, **kwargs)

    def import_runtime(name: str) -> Any:
        assert name == "onnxruntime"
        return SimpleNamespace(disable_telemetry_events=disable_telemetry_events)

    monkeypatch.setattr(builtins, "__import__", checked_import)
    monkeypatch.setattr(tts.importlib, "import_module", import_runtime)
    tts.KokoroSynthesizer(tmp_path / "m", tmp_path / "v", "af_heart", 1.0)

    assert events == ["disable", "session"]


def test_synthesizer_uses_voice_speed_and_accent(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr("kokoro_onnx.Kokoro", FakeKokoro)
    synth = tts.KokoroSynthesizer(tmp_path / "m", tmp_path / "v", "bf_emma", 1.2)
    assert synth("Hello.").shape == (10,)
    assert FakeKokoro.instance.calls == [
        {"text": "Hello.", "voice": "bf_emma", "speed": 1.2, "lang": "en-gb"}
    ]


def test_synthesizer_removes_nuls_and_surrogates(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr("kokoro_onnx.Kokoro", FakeKokoro)
    synth = tts.KokoroSynthesizer(tmp_path / "m", tmp_path / "v", "af_heart", 1.0)

    synth("A\x00B\ud800C\udfffD")

    assert FakeKokoro.instance.calls[0]["text"] == "ABCD"


def test_synthesizer_returns_empty_audio_when_nothing_is_speakable(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr("kokoro_onnx.Kokoro", FakeKokoro)

    def nothing_to_synthesize(self: FakeKokoro, text: str, **kwargs: Any) -> tuple[Any, int]:
        raise ValueError("Nothing to synthesize")

    monkeypatch.setattr(FakeKokoro, "create", nothing_to_synthesize)
    synth = tts.KokoroSynthesizer(tmp_path / "m", tmp_path / "v", "af_heart", 1.0)

    samples = synth("---")

    assert samples.dtype == np.float32
    assert samples.size == 0


def test_synthesizer_preserves_other_value_errors(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr("kokoro_onnx.Kokoro", FakeKokoro)

    def invalid_speed(self: FakeKokoro, text: str, **kwargs: Any) -> tuple[Any, int]:
        raise ValueError("Speed must be between 0.5 and 2.0")

    monkeypatch.setattr(FakeKokoro, "create", invalid_speed)
    synth = tts.KokoroSynthesizer(tmp_path / "m", tmp_path / "v", "af_heart", 1.0)

    with pytest.raises(ValueError, match="Speed must be"):
        synth("Hello.")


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
