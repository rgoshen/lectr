# TODO

## [2026-12-10] Feature: split the supply-chain check (ADR-007, issue #39)

**Objective:**
Stop a newly published advisory from blocking every pull request, while keeping known-vulnerable
dependencies out of releases. Raised by review thread T3 on PR #37; decided as option B on #39.

**Approach:**
Step 1 (this change): record the decision as ADR-007 and note it in DevOps spec section 4.2.
Step 2 (separate PR, with the plan blocks): `supply-chain` keeps `pip-licenses` and `zizmor` and
stays in `ci-gate`'s `needs:`; `pip-audit` moves to an `advisories` job that is not required on
pull requests, runs on a schedule, and is waited on by `release.yml`. Then update `ci-gate` and
the ruleset together (issue #40) and move `pip-audit` into the `ci` dependency group (issue #38).

**Tests:**
Docs only in step 1: the four gates stay green. Step 2: a PR with a failing `advisories` job can
still merge; a release run with a failing `advisories` job does not publish; a scheduled failure
is visible without opening the Actions tab.

**Risks & Tradeoffs:**
A known-vulnerable dependency can reach `develop` (not PyPI). The scheduled alert and the release
gate are the controls, so both must exist before the PR gate is relaxed.

## [2026-09-26] Feature: lectr v1

**Objective:**
CLI that converts DRM-free EPUB, PDF, MOBI/AZW3, TXT, and Markdown books into chaptered M4B
(or per-chapter MP3) audiobooks with the local Kokoro-82M model; installable with uv and Homebrew.

**Approach:**
readers → per-chapter WAV cache (resume) → ffmpeg assembly. Flags > YAML config > defaults, with
a `lectr setup` wizard. Plan: docs/plans/2026-09-26-lectr-v1.md.

**Tests:**
Unit tests per module with generated fixtures and a fake synthesizer; ffmpeg integration tests
verified with ffprobe; one opt-in e2e test with the real model; ≥80% coverage.

**Risks & Tradeoffs:**
Homebrew formula for wheel-only onnxruntime; messy PDF text; long CPU synthesis times; Intel Macs
are unsupported (onnxruntime 1.30 has no Intel Mac build).
