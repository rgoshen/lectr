# ADR-001: Kokoro-82M via kokoro-onnx for local speech

- **Date**: 2026-09-26
- **Status**: Accepted

## Context

Audiobooks must be generated locally on ordinary CPUs across macOS, Linux, and Windows, and the tool must be freely redistributable.

## Decision

Use Kokoro-82M (Apache-2.0) through the `kokoro-onnx` package on ONNX Runtime, with English voices only in v1.

## Rationale

Best naturalness among CPU-friendly open models; ONNX Runtime ships wheels for all target platforms; `kokoro-onnx` bundles espeak-ng via `espeakng-loader` and batches long input itself.

## Consequences

- **Positive**: no GPU, no system espeak-ng, one ~350 MB download.
- **Negative**: English only; Intel Macs are unsupported, because onnxruntime 1.30 publishes no Intel Mac wheels (the last release with them is 1.23.2).
- **Follow-ups**: add Piper for other languages only when requested.

## Alternatives Considered

- Piper (MIT, ~35 languages) — sounds more synthetic over long listening.
- XTTS-v2 — slow without a GPU; non-commercial license.
