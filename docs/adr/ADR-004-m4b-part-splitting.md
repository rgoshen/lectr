# ADR-004: Split long M4B output at chapter boundaries (default 12 hours)

- **Date**: 2026-09-26
- **Status**: Accepted

## Context

Many players fail on very long M4B files: 32-bit sample counters overflow at ~49.7 hours for 24 kHz audio, and users report failures near 50 hours.

## Decision

Group chapters greedily into parts no longer than `max_part_hours` (default 12); a single longer chapter becomes its own part with a warning. Files are named `Title - Part i of N.m4b`.

## Rationale

Well under player limits while keeping most novels in one file; never cuts mid-chapter.

## Consequences

- **Positive**: broad player compatibility.
- **Negative**: very long books become several files.
- **Follow-ups**: none.

## Alternatives Considered

- 8-hour parts (old-iPod safe) — splits most novels.
- No splitting — risks unplayable files.
