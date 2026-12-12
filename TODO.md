# TODO

## [2026-12-12] Chore: add Kimi Code adapters for story and wave skills

**Objective:**
Register the existing story and wave workflows as native Kimi Code project skills without
copying their branch, PR, CI, or reporting rules.

**Approach:**
1. Add manual flow skills under `.kimi-code/skills/story/` and `.kimi-code/skills/wave/`.
2. Point both adapters at the canonical `.claude/skills/` workflows.
3. Translate Claude's agent type and model selection to Kimi's `coder` agent, document the
   `/skill:story` and `/skill:wave` commands, and leave the canonical workflows unchanged.

**Tests:**
Confirm that Kimi reloads the project skill catalog with `.kimi-code/skills` as a root, validate
both SKILL.md files and their arguments, and run the four standard repository gates.

**Risks & Tradeoffs:**
The adapters depend on the canonical files remaining in `.claude/skills/`; that is intentional
so workflow changes still have one source of truth. Kimi uses its default coder model rather
than Claude's Sonnet selection.

## [2026-12-10] Feature: hash-pin `pip-audit` and `zizmor` through a `ci` dependency group (issue #38)

**Objective:**
`ci.yml` installs `pip-audit` and `zizmor` with `uvx <tool>==<version>` inside `run:` scripts.
Dependabot cannot see those pins, so they go stale, and the tools arrive without hash
verification inside the jobs that verify the supply chain (PR #37 review thread T6).

**Approach:**
1. Red: `uv run --only-group ci pip-audit --version` fails because the group does not exist.
2. Add `ci = ["pip-audit==<latest>", "zizmor==<latest>"]` to `[dependency-groups]` and re-lock.
   Gate: no existing package in `uv.lock` may change version, and all four
   `required-environments` must resolve; otherwise stop and ask the maintainer.
3. `advisories` runs `uv run --locked --only-group ci pip-audit ...`; `supply-chain` runs
   `uv run --locked --only-group ci zizmor ...` as its first step, so the later
   `uv sync --locked --no-dev` rebuilds `.venv` exactly and `pip-licenses` still audits runtime
   dependencies only.
4. `pip-licenses` stays on `uvx` (as the issue scopes it) and gets its own follow-up issue.
5. Sync the live statements: plan (Global Constraints, Task 1 `pyproject.toml`, Task 1b `ci.yml`),
   spec section 2 rule 5 and section 4.2, AGENTS.md.

**Tests:**
No Python behaviour changes, so verification is the CI commands themselves: step 1 red then green
locally, `zizmor` and `pip-audit` run from the group on the local machine, `uv sync --locked`,
`uv export --no-dev` and the four gates unchanged, and the PR's `ci-gate` green. The Dependabot
bump (issue acceptance criterion) can only be observed on the next monthly run.

**Risks & Tradeoffs:**
All groups resolve together in one universal lock, so the `ci` tools' transitive dependencies could
pin shared packages (`platformdirs`, `packaging`, `requests`) for the runtime too; the step 2 gate
catches that. `uv.lock` grows by the `ci` tools' dependencies on four platforms. `pip-licenses`
stays an unhashed `uvx` pin until the follow-up. The issue's "supply-chain passes on all four
runners" is stale: ADR-007 left `supply-chain` on `ubuntu-latest` only.

## [2026-12-10] Feature: rewire the story and wave skills to one branch and one PR per story

**Objective:**
The `/story` and `/wave` skills, and the docs around them, still describe the retired umbrella
branch `feature/lectr-v1` with one draft PR. Every story is now its own short-lived branch from
`develop` with its own small PR into `develop` (wave 1 merged that way as PR #37).

**Approach:**
Commit 1 rewrites the two skills: branch name `feature/<short-kebab-description>`, PR with
`--base develop`, ask before the push and before the PR, issues closed by hand after merge,
parallel stories on separate branches, keep both entries on `SUMMARY.md` and `TODO.md` conflicts,
and never rename or retarget a branch that has an open PR. Commit 2 fixes the live statements in
CLAUDE.md, AGENTS.md, CONTRIBUTING.md and the v1 plan (Global Constraints, Task 1 Step 1, Task 1b
Step 4, Task 16 Step 8). Dated history (SUMMARY.md entries, plan changelog tables) stays as
written. The old sentences in issues #14 to #32 are proposed to the maintainer as a batch edit;
no issue is changed here.

**Tests:**
Docs only: the four gates stay green, and `grep -rn "feature/lectr-v1"` lists only dated history.

**Risks & Tradeoffs:**
Until the issue bodies are edited they still name `feature/lectr-v1`; the story skill says its own
branch rule wins. Asking before every push means a `/wave` subagent stops after its last local
commit and the maintainer re-runs `/story <N>` to push; that is slower but keeps pushes approved.
A wave of parallel PRs still conflicts on `SUMMARY.md` after the first merge; merging one at a
time and keeping both entries is the accepted cost.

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
Status 2026-12-10: steps 1 and 2 are done (#42, then the live PUT); step 3 is the docs change that
follows this entry. The plan's checkboxes and the guardrails plan copy of `branches.json` are left
as written: no step in the v1 plan is ticked, and the guardrails plan is an executed record.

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
