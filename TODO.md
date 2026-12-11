# TODO

## [2026-12-10] Feature: require `ci-gate` on the branch ruleset (issue #40)

**Objective:**
Give `develop` and `main` a CI merge gate. The live ruleset `protect-main-develop` has no required
status check since the rule was reverted from PR #37; `ci.yml` and `ci-gate` are now on `develop`.

**Approach:**
Step 1 (this change): add one `required_status_checks` rule (context `ci-gate`, integration 15368,
non-strict) to `.github/rulesets/branches.json`, pinning no server-filled defaults. Step 2 (after
maintainer approval): PUT the file to ruleset 24401053 and re-read it to confirm the live rules
equal the file. Step 3 (follow-up docs change): update the lines that say the check is "not yet
required" (AGENTS.md, CONTRIBUTING.md, DevOps spec section 4.2, v1 plan Task 1b and the guardrails
plan copy of `branches.json`). Keep `ci-gate`'s `needs:` and the ruleset aligned with ADR-007.

**Tests:**
The JSON parses. After the PUT, `gh api` shows `required_status_checks` with only `ci-gate`. A test
PR with a red job shows `ci-gate` as required and cannot merge.

**Risks & Tradeoffs:**
The PUT changes live branch protection, so it needs explicit maintainer approval. The check must
exist on the PR head, so open PRs that lack `ci.yml` must be rebased first. `ci-gate` is only as
strict as its `needs:` list.

## [2026-12-10] Feature: split the supply-chain check (ADR-007, issue #39)

**Objective:**
Stop a newly published advisory from blocking every pull request, while keeping known-vulnerable
dependencies out of releases. Raised by review thread T3 on PR #37; decided as option B on #39.

**Approach:**
Step 1 (done): record the decision as ADR-007 and note it in DevOps spec section 4.2.
Step 2 (done, `chore/split-supply-chain-advisories`, with the plan blocks): `supply-chain` keeps
`pip-licenses` and `zizmor` and stays in `ci-gate`'s `needs:`; `pip-audit` moves to an `advisories`
job that is not required on pull requests, runs on a daily schedule, and is waited on by
`release.yml` through `workflow_call` (the wait is recorded in the Task 16 block; `release.yml`
itself is Task 16a, issue #30). A failed scheduled run opens or updates one issue
(`advisories-alert`, the only job with `issues: write`).
Step 3 (open): update `ci-gate` and the ruleset together (issue #40) and move `pip-audit` into the
`ci` dependency group (issue #38).

**Tests:**
Docs only in step 1: the four gates stay green. Step 2: the plan's Task 1b block equals
`ci.yml` byte for byte, zizmor reports no findings, and `pip-audit` and `pip-licenses` pass on
their own. To confirm on GitHub after merge: a PR with a failing `advisories` job can still merge;
a release run with a failing `advisories` job does not publish; a scheduled failure opens or
updates the issue. The schedule starts only once `ci.yml` is on `main`.

**Risks & Tradeoffs:**
A known-vulnerable dependency can reach `develop` (not PyPI). The scheduled alert and the release
gate are the controls, so both must exist before the PR gate is relaxed. The alert is live only
after `ci.yml` reaches `main` (scheduled runs use the default branch), and the release gate only
after `release.yml` exists (Task 16a).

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
