# ADR-002: License lectr as GPL-3.0 to bundle the mobi library

- **Date**: 2026-09-26
- **Status**: Accepted

## Context

MOBI/AZW3 support needs either the GPL-3.0 `mobi` library in-process or Calibre's `ebook-convert` as an external program.

## Decision

License lectr GPL-3.0-only and depend on `mobi`.

## Rationale

All formats work right after install on every OS; Calibre is a large desktop app and is not a Homebrew formula on Linux. GPL does not restrict running lectr; anyone who redistributes it, modified or not, must pass on the license and the corresponding source.

## Consequences

- **Positive**: no extra software for Kindle formats.
- **Negative**: closed-source reuse of lectr is not allowed; new dependencies must be GPL-compatible.
- **Follow-ups**: none.

## Alternatives Considered

- MIT/Apache with optional Calibre — freer reuse, but MOBI/AZW3 would fail for most users.
