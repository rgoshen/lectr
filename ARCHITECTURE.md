# Architecture

lectr is a single-process CLI with a three-stage pipeline.

    book file ─► readers/ ─► Book(chapters) ─► pipeline.synthesize_chapters ─► cache/NNN.wav
                                                                │
                                              audio.encode_m4b / encode_mp3 ─► .m4b parts / .mp3 files

## Components

| Module | Responsibility | Depends on |
|---|---|---|
| `readers/` | One reader per format → `Book`; `read_book` dispatches by extension and cleans text | stdlib, pypdf, mobi |
| `tts.py` | Verified model download; `KokoroSynthesizer` (text → float32 samples at 24 kHz) | kokoro-onnx, platformdirs |
| `pipeline.py` | Chapter selection, cache key, resume, output naming, orchestration | readers, tts, audio, config |
| `audio.py` | WAV I/O, part planning, FFMETADATA, ffmpeg invocation | numpy, ffmpeg (external) |
| `config.py` / `wizard.py` | Settings: flag > YAML file > default; interactive setup | PyYAML, platformdirs |
| `cli.py` | argparse subcommands, exit codes, progress output | all of the above |

## Key properties

- **Resumable:** each chapter is written to `NNN.wav.part` and renamed when complete; reruns skip finished chapters. The cache key is sha256(book bytes, voice, speed, lectr version).
- **Fail fast:** format, chapter range, ffmpeg presence, and output collisions are checked before the model loads.
- **No shell:** ffmpeg runs with argument lists; metadata goes through an escaped FFMETADATA file.
- **Network access:** lectr itself only downloads the model files, which are verified against pinned SHA-256 digests. Telemetry is disabled before model sessions on every OS; on Windows, ONNX Runtime's ETW provider may record an initialization event during import before lectr can disable later events, and Windows may forward it according to the user's diagnostic-data settings.

## Trade-offs

- Whole chapters are synthesized in one call (kokoro-onnx batches internally); progress is per chapter.
- PDF text quality depends on the PDF; running headers and footers are not removed.
- One TTS engine; no plugin interface until a second engine is needed.

Decisions: see `docs/adr/`.
