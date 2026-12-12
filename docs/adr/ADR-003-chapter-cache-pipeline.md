# ADR-003: Per-chapter WAV cache with resume

- **Date**: 2026-09-26
- **Status**: Accepted

## Context

Synthesizing a long book on CPU takes hours; interruptions must not lose finished work, and M4B parts need known chapter durations.

## Decision

Synthesize each chapter to `cache/<key>/NNN.wav` through an atomic rename, then assemble with ffmpeg; delete the cache after success unless `--keep-cache`.

## Rationale

Reruns resume at chapter granularity; durations are known before encoding; each stage is testable without the model.

## Consequences

- **Positive**: resumable, testable, simple.
- **Negative**: temporary disk use (~170 MB per hour of audio).
- **Follow-ups**: parallel chapter synthesis only if measurements justify it.

## Alternatives Considered

- Single streaming pass — loses all work on interruption and cannot plan parts.
- SQLite job store with sentence checkpoints — more machinery for little gain.
