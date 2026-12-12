# Summary

## [2026-12-12 15:21] Commit Summary

**Change Type:** CI
**Scope:** release workflow, supply chain, release documentation

**Summary:**
Restricted publication to merged release/hotfix PRs, distinguished missing tags from remote failures, published interrupted draft releases on recovery, disabled build/publish uv caches, hash-locked CycloneDX and its transitive dependencies in the CI group, rebuilt changelogs for same-version hotfix recovery, and prohibited manual tags in contributor guidance.

**Rationale:**
Only reviewed release branches may publish, partial failures must be recoverable without silently skipping tags or overwriting released assets, and release signing/publishing must use isolated hash-pinned tooling with documentation that matches the workflow.

**Bug Fix Context:**
PR #63 review identified seven release automation gaps. Updated the DevOps spec alongside the workflow, AGENTS.md, CLAUDE.md, and CONTRIBUTING.md. YAML/config assertions passed, Zizmor reported no findings, `uv lock --check` passed, and the actual isolated CycloneDX environment command produced a nonempty SBOM. All 50 tests, the 98.01% coverage result, Ruff, formatting, and strict mypy passed. No release was executed.

**References:**
- PR: GH-63
- Spec: docs/specs/2026-10-02-devops-design.md sections 1, 4.3, 4.4, and 5
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 16)

## [2026-12-12 14:59] Commit Summary

**Change Type:** Tests
**Scope:** config

**Summary:**
Scoped the unknown `~user` expansion regression to POSIX platforms.

**Rationale:**
Windows does not raise `RuntimeError` for the tested unknown-user form, while the review-reported crash occurs on macOS and Linux. The production `RuntimeError` conversion remains cross-platform; only the platform-specific fixture changed.

**Bug Fix Context:**
PR #61 Windows CI failed because the new regression expected an exception that Windows `Path.expanduser` does not raise. All 73 tests, the 94.33% coverage result, Ruff, formatting, and strict mypy passed locally after the fixture correction.

**References:**
- PR: GH-61
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 8)

## [2026-12-12 14:57] Commit Summary

**Change Type:** Fix
**Scope:** config, configuration documentation

**Summary:**
Converted UTF-8 decoding, impossible YAML dates, and unknown `~user` expansion failures into `ConfigError`; preserved config symlinks during atomic saves; anchored relative YAML folder paths to the config file's directory; made saved paths absolute; and documented the distinction from cwd-relative command-line paths.

**Rationale:**
Configuration errors should name the file or setting without raw tracebacks, saving must not break dotfile symlinks, and global user configuration must resolve folders consistently regardless of where lectr runs.

**Bug Fix Context:**
PR #61 review identified four configuration failure modes. The maintainer selected config-directory anchoring for relative YAML paths. Added regressions for UTF-16, cp1252, impossible dates, unknown users, symlinks, file-vs-flag path semantics, and absolute saves; each failed before its fix. All 73 tests, the 94.33% coverage result, Ruff, formatting, and strict mypy passed afterward. The symlink test skips Windows when symlink privileges are unavailable.

**References:**
- PR: GH-61
- Spec: docs/specs/2026-09-26-lectr-design.md section 3
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 8)

## [2026-12-12 14:50] Commit Summary

**Change Type:** Fix
**Scope:** audio

**Summary:**
Hardened WAV writes with unique temporary files, fsync-before-rename durability, and byte-identical race recovery; sanitized metadata NULs, surrogates, and trailing backslashes; capped UTF-8 filename bytes and stripped leading dots; and restricted Windows ffmpeg discovery to an `.exe` outside the current directory.

**Rationale:**
Chapter output must remain atomic and durable across concurrent conversions and crashes, metadata must survive ffmpeg's parser, generated filenames must work across supported filesystems, and Windows lookup must not execute current-directory binaries or batch wrappers.

**Bug Fix Context:**
PR #59 review identified eight audio failure modes, including two Windows security paths. Added eight focused regressions and observed each fail before its fix, including synchronized concurrent writers and deterministic rename-race coverage. All 70 tests, the 98.12% coverage result, Ruff, formatting, and strict mypy passed afterward; real Windows process execution and power-loss behavior were not simulated.

**References:**
- PR: GH-59
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 10)

## [2026-12-12 14:41] Commit Summary

**Change Type:** Fix
**Scope:** tts, privacy documentation, v1 plan Tasks 7 and 14

**Summary:**
Called ONNX Runtime's `disable_telemetry_events()` after the lazy Kokoro import and before constructing a model session, while retaining the POSIX environment opt-out. Used `importlib` to keep strict mypy clean without a new suppression or dependency, added an ordering regression, synchronized the plan, and documented the Windows ETW initialization-event limitation.

**Rationale:**
ONNX Runtime 1.31.1's Windows ETW provider does not consult `ORT_DISABLE_TELEMETRY`. The runtime API disables later events on Windows, but an initialization event may already be recorded during import, so the documentation must not promise absolute offline behavior there.

**Bug Fix Context:**
PR #60 review identified the Windows-only gap. Verified the runtime source's environment-variable caveat and the installed Python API, then observed the new ordering test fail before implementation. All 52 tests, the 98.02% coverage result, Ruff, formatting, and strict mypy passed afterward; no real Windows runtime session was run.

**References:**
- PR: GH-60
- Issue: GH-56
- Plan: docs/plans/2026-09-26-lectr-v1.md (Tasks 7 and 14)

## [2026-12-12 15:13] Commit Summary

**Change Type:** Fix
**Scope:** readers/plain, Markdown title specification

**Summary:**
Added UTF-16 BOM and mostly-UTF-8 recovery, expanded and bounded TXT chapter detection, folded repeated contents blocks into front matter, removed plain-text scene breaks, hardened Markdown front matter/fences/headings/comments, protected inline code and backslash escapes, corrected list/link/entity/blockquote/emphasis cleanup, and used a top-level heading as the book title only when it is unique.

**Rationale:**
Readers must preserve prose and Unicode while recognizing real structure; malformed or uncommon markup must not delete narration, create phantom chapters, leak URLs or markup into speech, or name chapter-based books after their first chapter.

**Bug Fix Context:**
PR #62 review identified 25 reader failure modes. Added 26 focused regressions across TXT decoding, chapter boundaries, contents detection, Markdown structure, and inline markup; all new cases failed before their fixes. The complete 87-test suite, 98.31% coverage result, Ruff, formatting, and strict mypy passed afterward. No external book fixtures were added.

**References:**
- PR: GH-62
- Spec: docs/specs/2026-09-26-lectr-design.md section 4
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 3)

## [2026-12-12 14:26] Commit Summary

**Change Type:** Fix
**Scope:** readers/plain

**Summary:**
Normalized CRLF and CR newlines in `decode_text` before plain-text heading and Markdown parsing, with a focused Windows-newline regression test.

**Rationale:**
Windows text fixtures use CRLF, and the heading and Markdown patterns must see consistent LF newlines before `read_book` performs shared cleanup.

**Bug Fix Context:**
PR #62 Windows CI found three reader failures while the other platforms passed. The new regression failed before the fix; all 61 tests, the 98.39% coverage result, Ruff, formatting, and strict mypy passed afterward.

**References:**
- PR: GH-62
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 3)

## [2026-12-12 14:22] Commit Summary

**Change Type:** Feature
**Scope:** readers/plain, read_book

**Summary:**
TXT/Markdown readers with conservative chapter-heading detection and cp1252 fallback; central cleanup in `read_book`.

**Rationale:**
Rejects prose that merely starts with "Chapter"/"Part"; one cleanup path for every format.

**References:**
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 3)

## [2026-12-12 14:22] Commit Summary

**Change Type:** Feature
**Scope:** config

**Summary:**
`Settings`, per-key validation, YAML load/save (safe_load, atomic write), flag > file > default with source tracking.

**Rationale:**
One validator set shared by file, flags, and wizard.

**References:**
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 8)

## [2026-12-12 14:22] Commit Summary

**Change Type:** Feature
**Scope:** audio

**Summary:**
Atomic WAV writing, greedy chapter-boundary part planning, FFMETADATA generation with escaping, cross-platform filename sanitizing.

**Rationale:**
Pure functions keep the ffmpeg layer thin and testable.

**References:**
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 10)

## [2026-12-12 14:22] Commit Summary

**Change Type:** Fix
**Scope:** tts

**Summary:**
Set `ORT_DISABLE_TELEMETRY=1` before the lazy Kokoro import, added an import-order regression test using the existing fake model, and restored the verified offline-after-setup documentation.

**Rationale:**
Official ONNX Runtime builds enable telemetry by default. Setting the documented opt-out before Kokoro imports ONNX Runtime prevents its telemetry uploader, events, and persistent device identifier from being created, so synthesis remains offline after the verified model download.

**Bug Fix Context:**
PR #54 disclosed the default telemetry behavior and deferred this code change to issue #56. The new test failed with a missing environment variable before the fix; all 51 tests, Ruff, formatting, and strict mypy passed afterward.

**References:**
- Issue: GH-56
- PR: GH-54
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 7)

## [2026-12-12 14:24] Commit Summary

**Change Type:** Feature
**Scope:** release, Homebrew

**Summary:**
Release on merge to `main` (skipped when the version is tagged) → reusable CI + sdist-from-lock smoke test + real-model e2e → PyPI via trusted publishing with PEP 740 attestations → tag and GitHub Release with `requirements.lock`, CycloneDX SBOM, build provenance; Homebrew tap updated by hand from the release assets; formula installs the hash-pinned lock from the release asset; ADR-006; release runbook.

**Rationale:**
Only reviewed GitFlow merges publish, PyPI versions are append-only so CI must gate publishing, and every job can be re-run.

**References:**
- Spec: docs/specs/2026-10-02-devops-design.md §4.3–§4.5
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 16)

## [2026-12-12 14:02] Commit Summary

**Change Type:** Fix
**Scope:** tts model installation

**Summary:**
Handled a failed atomic model rename as successful only when another concurrent download has already installed a target with the expected pinned SHA-256. Added deterministic regressions for a verified competing winner and for an unverified target that must still propagate the rename error.

**Rationale:**
Windows can deny the second of two concurrent `os.replace` calls even though each download used an independent verified temporary file. A verified winning target already satisfies the operation's postcondition; an unverified or missing target must never silence the error.

**Bug Fix Context:**
PR #57 reported red CI after the Dependabot action update. The push run's Windows job failed with WinError 5 in the concurrent download test while the PR run on the same SHA passed, and setup-uv succeeded in both runs. The new deterministic regression reproduced the rename race before the fix. All 50 tests, the 98.01% coverage result, Ruff, formatting, and strict mypy passed locally; Windows CI remains the platform verification.

**References:**
- PR: GH-57
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 7)

## [2026-12-12 13:38] Commit Summary

**Change Type:** Docs
**Scope:** ARCHITECTURE.md, README.md, ADR-002, v1 plan Tasks 7 and 14

**Summary:**
Corrected the GPL redistribution rationale to cover modified and unmodified works, qualified network claims to disclose ONNX Runtime's default telemetry, and updated the Task 7 plan to disable that telemetry before the lazy Kokoro import with an import-order regression test. Linked issue #56 for implementation and for later restoration of the verified offline wording.

**Rationale:**
GPL sections 4 and 6 impose obligations on redistribution regardless of modification, and the locked ONNX Runtime 1.31.1 privacy notice states that official builds enable telemetry by default. Documentation must describe the current behavior rather than promising network isolation before the code change lands.

**Bug Fix Context:**
PR #54 review identified the license misstatement and unsupported offline claims. Verified the relevant LICENSE.md sections and the installed ONNX Runtime Privacy.md, then kept this PR docs-only as the reviewer requested. All nine tests, the 100% coverage gate, Ruff, formatting, and strict mypy passed.

**References:**
- PR: GH-54
- Issue: GH-56
- Plan: docs/plans/2026-09-26-lectr-v1.md (Tasks 7 and 14)

## [2026-12-12 13:22] Commit Summary

**Change Type:** Fix
**Scope:** readers/text

**Summary:**
Preserved numeric range hyphens, normalized Unicode and Latin ligatures, hardened HTML extraction for malformed superscripts and skipped elements, separated headings and additional block elements, expanded footnote and page-marker removal, preserved CDATA, normalized HTML source newlines, and improved sentence boundaries around closing quotes, titles, and initials.

**Rationale:**
Extracted text must retain the words and paragraph boundaries intended by the book without reading navigation markers or notes aloud, and long-chapter splits must not create mid-sentence narration breaks.

**Bug Fix Context:**
PR #53 review identified 14 reader failure modes. Added 13 focused regression tests covering each requested behavior and observed the new cases fail before their fixes; the complete text suite and all project gates then passed. The paragraph-pause review thread requested synthesis-side tracking instead of changing extracted text, so issue #55 records that follow-up.

**References:**
- PR: GH-53
- Issue: GH-55
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 2)

## [2026-12-12 13:01] Commit Summary

**Change Type:** Fix
**Scope:** tts

**Summary:**
Revalidated existing model files against their pinned SHA-256 hashes, isolated concurrent downloads in unique temporary files, converted interrupted HTTP reads to `ModelError`, sanitized NULs and surrogates before synthesis, and returned empty float32 audio for chapters with nothing speakable.

**Rationale:**
Model verification must cover manually installed and previously downloaded files, concurrent conversions must not corrupt shared downloads, and expected input or network failures must not stop conversion with raw exceptions or silently drop spoken text.

**Bug Fix Context:**
PR #52 review identified five failure modes. Added regression tests for existing-file corruption, synchronized concurrent downloads, mid-body `IncompleteRead`, ornament-only text, unrelated Kokoro `ValueError`s, and NUL/surrogate sanitization; each new failure case was observed red before its fix. The full 23-test suite, coverage gate, Ruff checks, formatting check, and strict mypy passed.

**References:**
- PR: GH-52
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 7)

## [2026-12-12 12:36] Commit Summary

**Change Type:** Docs
**Scope:** architecture, ADRs, README

**Summary:**
Added ARCHITECTURE.md; ADR-001…005; README prerequisites corrected (espeak-ng bundled, Python range, Intel Mac note), disk space and time expectations, and standard output notes.

**Rationale:**
Records decisions from brainstorming and planning verification.

**References:**
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 14)
- Issue: GH-29

## [2026-12-12 12:35] Commit Summary

**Change Type:** Feature
**Scope:** tts

**Summary:**
Verified model download (hash-pinned, atomic rename), English voice list, Kokoro wrapper with en-us/en-gb accent.

**Rationale:**
Never load unverified weights; lazy import keeps non-convert commands fast.

**References:**
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 7)

## [2026-12-12 12:35] Commit Summary

**Change Type:** Feature
**Scope:** book model, readers/text

**Summary:**
`Book`/`Chapter` and shared text cleanup + HTML extraction.

**Rationale:**
stdlib `html.parser` avoids an AGPL EPUB dependency and tolerates malformed XHTML.

**References:**
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 2)

## [2026-12-12 12:11] Commit Summary

**Change Type:** Chore
**Scope:** Kimi Code project skills, AGENTS.md, TODO.md

**Summary:**
Added manual `/skill:story <issue>` and `/skill:wave <n>` adapters under `.kimi-code/skills/`. Both point to the canonical `.claude/skills/` workflows, preserving every blocker, worktree, branch, PR, CI, and reporting rule. The wave adapter maps Claude's `general-purpose` Sonnet agents to Kimi `coder` agents with the host's default model. AGENTS.md now records both invocation styles.

**Rationale:**
Kimi Code does not scan `.claude/skills/`; its documented project-skill location is `.kimi-code/skills/`. Thin adapters make the workflows discoverable without creating a second copy that could drift. Manual flow skills match the existing user-invoked Claude skills, and Kimi's catalog reload confirmed the new project root.

**References:**
- TODO.md: add Kimi Code adapters for story and wave skills
- Docs: https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills.html

## [2026-12-10 20:37] Commit Summary

**Change Type:** Docs
**Scope:** v1 plan (Global Constraints, Task 1 `pyproject.toml` block, Task 1b `ci.yml` block and local commands, Task 16 Step 4), DevOps spec section 2 rule 5 and section 4.2

**Summary:**
Synced the plan and spec with the `ci` dependency group: the exact CI tool pins in Global Constraints, the group in the Task 1 `pyproject.toml` block, the `uv run --locked --only-group ci` commands and the lint-first step order in the Task 1b `ci.yml` block, and the same commands in the Task 1b local run and the Task 16 workflow validation. Spec rule 5 no longer says all tools run through `uvx`.

**Rationale:**
The plan's `ci.yml` and `pyproject.toml` blocks are code that an executor copies, so they have to match the live files exactly; a script confirmed both blocks are byte-identical to the files from the previous commit. ADR-007's follow-up bullet for this work and the dated changelog tables are history and stay as written.

**References:**
- TODO.md: hash-pin `pip-audit` and `zizmor` through a `ci` dependency group (issue #38)
- Issue: GH-38

## [2026-12-10 20:34] Commit Summary

**Change Type:** Fix
**Scope:** CI (`pyproject.toml`, `uv.lock`, `.github/workflows/ci.yml`), TODO.md

**Summary:**
Added a non-default `ci` dependency group (`pip-audit==2.10.1`, `zizmor==1.33.1`) and changed the `advisories` and `supply-chain` jobs to run both tools with `uv run --locked --only-group ci`. `zizmor` moved from 1.31.1 to 1.33.1, the latest release; both versions report no findings on the workflows. The lint step now runs before the license step. `uv.lock` gains 26 packages and no existing package changes version. `pip-licenses` stays on `uvx`.

**Rationale:**
The `uvx <tool>==<version>` pins sat inside `run:` strings, so Dependabot could not see them and nothing verified their hashes; `zizmor` had already fallen two minor releases behind. A group in `uv.lock` fixes both, and the existing `uv` Dependabot entry bumps it with no config change. The lint step goes first because it installs the `ci` group into `.venv`, and the exact `uv sync --locked --no-dev` in the license step then rebuilds `.venv` from runtime dependencies alone, so `pip-licenses` cannot audit the lint tool whatever order the steps are later put in. Alternatives rejected: a second requirements file read by Dependabot's `pip` ecosystem (more moving parts and a second lock), and moving `pip-licenses` into the group too (it would audit itself unless given a separate project environment, which the issue scopes out; its latest release is now 6.0.1 against the pinned 5.5.5, a major bump that may change the allow-list strings, so it needs its own follow-up).

**Bug Fix Context:**
Root cause (PR #37, review thread T6): tool pins lived in workflow scripts instead of the lockfile. Checked before this commit: `uv export` output for the runtime set and for the dev set is byte-identical to `develop`, so the group reaches neither the four test runners nor the future `requirements.lock`; both CI jobs were run from a clean `.venv` and passed. The Dependabot bump (issue acceptance criterion) can only be observed on the next monthly run.

**References:**
- TODO.md: hash-pin `pip-audit` and `zizmor` through a `ci` dependency group (issue #38)
- Issue: GH-38

## [2026-12-10 20:22] Commit Summary

**Change Type:** Docs
**Scope:** AGENTS.md, CONTRIBUTING.md, DevOps spec sections 3 and 4.2, TODO.md

**Summary:**
Updated the text that said `ci-gate` was not yet a required check. The live `protect-main-develop` ruleset has required `ci-gate` since 2026-12-10 (file merged in #42, then applied with a `gh api` PUT and re-read to confirm). AGENTS.md lines on repository settings and CI, the CONTRIBUTING.md merge rule, and the spec's ruleset table row and final step now state it as done. The TODO.md entry for issue #40 records the status.

**Rationale:**
These lines were deliberately left unchanged in #42 so no document claimed a state the live ruleset lacked. The PUT has now run, so they would otherwise mislead a reader into thinking merges are ungated. The v1 plan's Task 1b Step 6 checkbox is not ticked: no step anywhere in that plan is ticked, and ticking one would be inconsistent. The guardrails plan copy of `branches.json` is an executed record and stays as written.

**References:**
- TODO.md: require `ci-gate` on the branch ruleset (issue #40)
- Spec: docs/specs/2026-10-02-devops-design.md sections 3 and 4.2
- Issue: GH-40

## [2026-12-10 20:12] Commit Summary

**Change Type:** Docs
**Scope:** `/story` and `/wave` skills, plan Global Constraints

**Summary:**
Changed the push policy of the rewired skills: a story agent pushes its own feature branch and opens the PR into `develop` without asking. It still asks before a force-push and before any `gh api` call that changes repository settings, and never merges. The plan's Global Constraints push line says the same.

**Rationale:**
The previous commit made `/story` ask before every push and before the PR, which was a behaviour change nobody asked for: the old sub-branch flow pushed and opened its PR on its own, and only the umbrella steps asked. With the ask in place a `/wave` subagent cannot reach the maintainer, so it would end at local commits and the wave would need one `/story <N>` per story. The maintainer decided on 2026-12-10 to keep the old autonomy. The merge stays with the maintainer, so nothing reaches `develop` unreviewed.

**References:**
- TODO.md: rewire the story and wave skills
- Issue: GH-16, GH-21 (wave 2 stories that wait for this change)


## [2026-12-10 20:08] Commit Summary

**Change Type:** Docs
**Scope:** DevOps spec section 4.2 and 4.4, TODO.md, AGENTS.md

**Summary:**
Replaced the "Decided change, not yet implemented" bullet in spec section 4.2 with the real jobs: `supply-chain` (licenses, zizmor), `advisories` (`pip-audit`), `advisories-alert`, the schedule trigger, the changed `ci-gate` condition and the concurrency note. The section 4.4 `ci` row now lists `issues: write` and that `publish` waits on `advisories`. TODO.md marks step 2 done and adds the remaining step 3 (issues #38 and #40). AGENTS.md names the new job.

**Rationale:**
The spec, plan and `ci.yml` must describe the same workflow, and the previous bullet said the descriptions stayed as written until this change. Two limits are written down so nobody relies on a signal that is not live yet: scheduled runs use the default branch, so the alert starts only after `ci.yml` reaches `main`, and the release gate exists only once `release.yml` is written (Task 16a, issue #30). ADR-007 is unchanged; it stays Accepted and has no factual error.

**References:**
- TODO.md: split the supply-chain check (ADR-007, issue #39)
- ADR: docs/adr/ADR-007-split-supply-chain-check.md
- Spec: docs/specs/2026-10-02-devops-design.md sections 4.2 and 4.4
- Issue: GH-39, GH-38, GH-40

## [2026-12-10 20:05] Commit Summary

**Change Type:** Feature
**Scope:** CI (`ci.yml`, v1 plan Tasks 1b and 16)

**Summary:**
Split the `supply-chain` job by volatility (ADR-007). `supply-chain` keeps `pip-licenses` and `zizmor` and stays in `ci-gate`'s `needs:`. `pip-audit` moves to a new `advisories` job that `ci-gate` does not need. A daily `schedule` (`17 5 * * *`) runs `advisories` alone: `test` and `supply-chain` are skipped on it and `ci-gate` does not run (`if: always() && github.event_name != 'schedule'`), so a skipped need still counts as a failure on pull requests. A new `advisories-alert` job, the only one with `issues: write`, opens or updates one issue when a scheduled run fails. The plan's Task 1b block (code, interface, expected output, SUMMARY text, commit message) equals `ci.yml` again, and the Task 16 `ci` job now grants `issues: write` and records that `publish` waits on `advisories` through the `workflow_call`.

**Rationale:**
A failing scheduled run has no pull request to show red, so an issue is the smallest visible signal; a separate job keeps `issues: write` away from the scan. The alert has to live in `ci.yml` because the schedule does, and a called workflow cannot raise its caller's token permissions (GitHub reusable-workflow docs), which is why `release.yml`'s `ci` call must grant `issues: write` even though the alert job is skipped there. Alternatives: a `workflow_run` alert workflow (zizmor treats that trigger as dangerous) and relying on GitHub's cron-editor email only (no code, but not visible in the repository). `advisories` has no `if`, so it also runs on pushes to `develop`; that is harmless and shows an advisory that landed after merge. Checked: YAML parses, `zizmor 1.31.1` reports no findings on `ci.yml` and on the Task 16 `release.yml` block, `pip-audit` and `pip-licenses` pass as written, the plan block equals `ci.yml` byte for byte, and the issue lookup `--jq` runs against the repository.

**References:**
- TODO.md: split the supply-chain check (ADR-007, issue #39)
- ADR: docs/adr/ADR-007-split-supply-chain-check.md
- Plan: docs/plans/2026-09-26-lectr-v1.md (Tasks 1b and 16)
- Issue: GH-39


## [2026-12-10 20:01] Commit Summary

**Change Type:** Docs
**Scope:** CLAUDE.md, AGENTS.md, CONTRIBUTING.md, v1 plan (Global Constraints, Task 1 Step 1, Task 1b Step 4, Task 16 Step 8)

**Summary:**
Replaced the live references to the retired `feature/lectr-v1` umbrella branch. CLAUDE.md and AGENTS.md now say each story is its own `feature/<short-kebab-description>` branch from `develop` with its own small PR into `develop`, that `SUMMARY.md` and `TODO.md` conflicts keep both entries, that story issues are closed by hand after the merge, and that a branch with an open PR is never renamed or retargeted. CONTRIBUTING.md gained the same last rule and the closing-keyword note. Plan: the Git line in Global Constraints and the push-after-commit line (push once the maintainer approves); Task 1 Step 1 now creates `feature/v1-wave-1-scaffold-and-ci`, the branch PR #37 used; Task 1b Step 4 opens a normal PR into `develop` instead of a draft umbrella PR; Task 16 Step 8 no longer says to mark a draft PR ready.

**Rationale:**
The umbrella model was replaced by one short-lived branch and one PR per story, and a rerun of the plan would otherwise recreate the dead branch. Left alone on purpose, because they are dated records: the earlier `SUMMARY.md` entries that name `feature/lectr-v1`, the plan's Revision changelog tables, and the AGENTS.md header line `Branch: feature/v1-wave-1-scaffold-and-ci` (the branch the document was last checked against). The design specs never named the umbrella branch and are unchanged.

**References:**
- TODO.md: rewire the story and wave skills to one branch and one PR per story
- Plan: docs/plans/2026-09-26-lectr-v1.md (Global Constraints, Tasks 1, 1b, 16)


## [2026-12-10 20:00] Commit Summary

**Change Type:** Docs
**Scope:** Claude Code project skills (`/story`, `/wave`)

**Summary:**
Rewired both skills from the retired umbrella branch `feature/lectr-v1` to one branch and one PR per story. `/story`: the branch is `feature/<short-kebab-description>` cut from the latest `origin/develop` (one per story or per tightly coupled pair), the PR is opened with `--base develop` and kept small, the agent asks before the push and before the PR, the Direct mode for Tasks 1 and 1b and the "CI has not reached the umbrella branch" caveat are removed, `ci-gate` joins the checks to wait for, the issue is closed by hand after the merge, and a branch with an open PR is never renamed or retargeted. `/wave`: stories of one Wave run in parallel on separate branches from the same `develop`, `SUMMARY.md` and `TODO.md` conflicts keep both entries newest first, and the maintainer closes each issue after its merge.

**Rationale:**
The umbrella branch no longer exists; wave 1 merged as PR #37 from `feature/v1-wave-1-scaffold-and-ci` straight into `develop`. Renaming the head branch of an open PR closes that PR and it cannot be reopened, so both skills now forbid renaming or retargeting. The story skill states that it owns the branch rule and tells the agent to ignore the old "How to work it" sentence in any issue body that still names `feature/lectr-v1`, because the issue bodies are edited separately by the maintainer. Alternatives considered: keeping a Direct mode for the unfinished part of Task 1b (rejected, its remaining Step 6 is a maintainer-approved chore PR that needs no special mode) and merging `develop` into the branch instead of rebasing (rejected to keep the existing rebase and `--force-with-lease` flow; open question for the maintainer).

**References:**
- TODO.md: rewire the story and wave skills to one branch and one PR per story
- Skills: .claude/skills/story/SKILL.md, .claude/skills/wave/SKILL.md

## [2026-12-10 19:59] Commit Summary

**Change Type:** Fix
**Scope:** repository settings (`.github/rulesets/branches.json`)

**Summary:**
Added one `required_status_checks` rule to `.github/rulesets/branches.json` with the single context `ci-gate` (integration 15368, the GitHub Actions app) and `strict_required_status_checks_policy: false`. No server-filled defaults are pinned and no other key changed. The live ruleset `protect-main-develop` is not changed by this commit: the maintainer must approve and run the `gh api` PUT afterwards.

**Rationale:**
The live ruleset has only `pull_request`, `non_fast_forward` and `deletion`, so `develop` and `main` have no CI merge gate. `ci.yml` and its `ci-gate` job are now on `develop`, which is the precondition in plan Task 1b Step 6. Requiring the one aggregate job, not the matrix-derived names, keeps the rule valid when a runner label or job name changes. Alternatives: requiring `test` and `supply-chain` directly (breaks silently on renames, and conflicts with the ADR-007 split). Docs that still say the check is "not yet required" are left for the change that follows the PUT, so they never claim a state the live ruleset lacks.

**Bug Fix Context (if applicable):**
Root cause: the required-checks rule was reverted from the live ruleset (PR #37, thread T1) because it was applied before `ci.yml` existed on `develop`. Fix: add it back to the file now that the workflow is present, then re-apply with a PUT after approval.

**References:**
- TODO.md: require `ci-gate` on the branch ruleset (issue #40)
- Plan: docs/plans/2026-09-26-lectr-v1.md Task 1b Step 6
- Issue: GH-40


## [2026-12-10 19:57] Commit Summary

**Change Type:** Docs
**Scope:** ADR-007, DevOps spec section 4.2, TODO.md, AGENTS.md

**Summary:**
Recorded the decision on issue #39: split the supply-chain check. Added `docs/adr/ADR-007-split-supply-chain-check.md`, a "decided change, not yet implemented" note in spec section 4.2, a TODO.md entry with the two-step approach, and the `docs/adr/` line in the AGENTS.md structure list. No workflow, ruleset or plan block changed.

**Rationale:**
Review thread T3 on PR #37 showed that `pip-audit` reads a live advisory database, so a new advisory turns the required check red on every pull request, while `release.yml` also waits on that job. Splitting by volatility keeps `pip-licenses` and `zizmor` required and moves `pip-audit` to a job that does not gate merges but still gates releases. Alternatives were keeping one required job and a maintainer bypass actor (both in the ADR). The plan's Task 1b and Task 16 blocks are left alone on purpose: they must equal the committed files, and `ci.yml` is not split yet, so they change in the implementing pull request.

**References:**
- TODO.md: split the supply-chain check (ADR-007, issue #39)
- ADR: docs/adr/ADR-007-split-supply-chain-check.md
- Spec: docs/specs/2026-10-02-devops-design.md section 4.2
- Review: PR #37 thread T3
- Issue: GH-39, GH-38, GH-40

## [2026-12-10 19:00] Commit Summary

**Change Type:** Docs
**Scope:** AGENTS.md

**Summary:**
Refreshed the AGENTS.md header metadata: generated date 2026-12-10, base commit e9b8363, branch feature/v1-wave-1-scaffold-and-ci. The body is unchanged.

**Rationale:**
The header still named the 2026-10-12 snapshot (commit 46db0bf on develop), although the body was rewritten on 2026-11-01 for the landed scaffold and CI. A reader could take the stale commit as the state the document describes. The commit hash is the base the text was checked against; it cannot name the commit that contains the edit itself.

**References:**
- TODO.md: lectr v1
- Issue: GH-14, GH-15

## [2026-11-01 14:23] Commit Summary

**Change Type:** Docs
**Scope:** v1 plan Tasks 1 and 1b, devops-design spec section 4.2

**Summary:**
Synced the plan and spec with the files on this branch. Plan: the dev-dependency pins in Global Constraints and the Task 1 `pyproject.toml` block; the Task 1b `ci.yml` block (conditional `cancel-in-progress`, the ffmpeg verification step, the `ci-gate` job, setup-uv v10.3.3, zizmor 1.31.1); the same setup-uv and zizmor pins in the Task 16 `release.yml` blocks; the Task 1b interface and Step 5 expectation (`ci-gate`); and Step 6, which now says to require only `ci-gate` in a small chore PR after the workflow is on `develop`, with no server-filled defaults pinned. Spec section 4.2: conditional concurrency, the ffmpeg verification, `ci-gate`, zizmor 1.31.1, and the same corrected final step. The extracted plan YAML is identical to `ci.yml`, and the plan's Task 1 TOML block is identical to `pyproject.toml`.

**Rationale:**
A re-run of the plan would otherwise reintroduce the old pins, the always-cancelling concurrency, the missing ffmpeg check and a Step 6 that hangs pull requests lacking the workflow; commit 7523647 set the precedent of keeping plan blocks equal to the committed files. The historical research table in the spec (section 3, "Latest: ... setup-uv v10.2.0") is a dated record of what was true on 2026-10-02 and was left as written. The Task 16 pins were updated so that block does not paste older versions when it is executed.

**References:**
- TODO.md: lectr v1
- Spec: docs/specs/2026-10-02-devops-design.md section 4.2
- Plan: docs/plans/2026-09-26-lectr-v1.md (Tasks 1, 1b and 16)
- Review: PR #37 threads on ci.yml and branches.json
- Issue: GH-14, GH-15

## [2026-11-01 14:21] Commit Summary

**Change Type:** Docs
**Scope:** AGENTS.md, CLAUDE.md, CONTRIBUTING.md

**Summary:**
Brought the project docs in line with the state this PR creates. `AGENTS.md`: the overview no longer says no code has landed, the `.github/` line no longer says "no CI yet", the commands section no longer says "No scaffold yet" or tells agents to validate with `git diff --check`, and the ruleset and CI notes now say CI exists and that the `ci-gate` check is required in a follow-up chore PR. `CLAUDE.md`: "Implementation has not started" now says the Task 1 scaffold and Task 1b CI have landed. `CONTRIBUTING.md`: CI is described as running on Linux (x86_64 and aarch64), macOS and Windows, and the required-check sentence names `ci-gate`.

**Rationale:**
Review found these statements contradicted the merged state, and the global rule is that documentation is updated with the change. `AGENTS.md` line 81 was the most harmful: it told agents to skip the real gates. Two further stale spots with the same cause (`AGENTS.md` line 76 and `CONTRIBUTING.md` line 53) were fixed too. Left alone on purpose: the `feature/lectr-v1` references in `AGENTS.md`, `CLAUDE.md` and the `/story` and `/wave` skills, which belong to the branching change and will be rewired in their own chore PR.

**References:**
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Tasks 1 and 1b)
- Review: PR #37 thread on ci.yml line 1
- Issue: GH-14, GH-15

## [2026-11-01 14:21] Commit Summary

**Change Type:** Fix
**Scope:** tests

**Summary:**
Added `test_version_matches_pyproject` to `tests/test_cli.py`. It reads `[project].version` from `pyproject.toml` with `tomllib` (path built from `__file__`, so it does not depend on the working directory) and asserts it equals `lectr.__version__`.

**Rationale:**
The existing version test compares the `--version` output with the same `__version__` the CLI prints, so it checks wiring but cannot fail if the installed metadata and `pyproject.toml` disagree, for example after a semantic-release bump without a re-sync. The new test pins `pyproject.toml` as the single source of truth. Red/green: with the real files it passes; with `pyproject.toml` temporarily set to 0.9.9 and pytest run through `.venv/bin/python` (no re-sync) it fails with `assert '0.1.0' == '0.9.9'`; the file was then restored. Under `uv run` the project is re-synced automatically, so the test mostly guards other entry points and stale environments, which is cheap. Alternative considered: keep only the wiring test; rejected as tautological for the value.

**References:**
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 1)
- Review: PR #37 thread on tests/test_cli.py line 11
- Issue: GH-14

## [2026-11-01 14:20] Commit Summary

**Change Type:** Fix
**Scope:** dependencies and CI tooling

**Summary:**
Bumped the dev tool pins in `pyproject.toml` to their latest releases and re-locked: pytest 9.1.1 to 9.2.0, ruff 0.16.9 to 0.17.3, mypy 2.3.1 to 2.4.1, types-PyYAML 6.0.12.20260906 to 6.0.12.20261030 (pytest-cov 7.1.0 is already current). In `.github/workflows/ci.yml`, `astral-sh/setup-uv` moves from v10.2.0 to v10.3.3 (commit `68559e99cc807c1eb7e9238fd43a15bba460eec2`, both uses) and `zizmor` from 1.30.1 to 1.31.1. `uv.lock` changes only those four packages.

**Rationale:**
The project rule is that every component is pinned to its latest release. These pins were a month old and behind on the day this PR was reviewed. Sources: ruff https://pypi.org/project/ruff/, mypy https://pypi.org/project/mypy/, pytest https://pypi.org/project/pytest/, types-PyYAML https://pypi.org/project/types-PyYAML/, zizmor https://pypi.org/project/zizmor/, setup-uv https://github.com/astral-sh/setup-uv/releases/tag/v10.3.3 (the tag is a commit tag; checked with the GitHub API). `actions/checkout` v7.0.1, `pip-audit` 2.10.1 and `pip-licenses` 5.5.5 were checked and are already the latest. Verified after the bump: pytest 8 passed with 100% coverage, ruff check, ruff format --check and mypy src clean, zizmor 1.31.1 reports no findings, pip-audit reports no known vulnerabilities. No code changes were needed. The plan and spec copies of these pins are synced in a later commit on this branch.

**References:**
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Tasks 1 and 1b)
- Review: PR #37 threads on pyproject.toml line 37 and ci.yml
- Issue: GH-14, GH-15

## [2026-11-01 14:20] Commit Summary

**Change Type:** Fix
**Scope:** repository settings

**Summary:**
Reverted `.github/rulesets/branches.json` to its content on `develop` (pull request, non_fast_forward and deletion rules; no `required_status_checks`) and re-applied it to the live `protect-main-develop` ruleset with `gh api --method PUT`. The previous commit on this branch that added the five required checks and pinned two server-filled `pull_request` fields is undone in the file; this PR no longer changes `branches.json`.

**Rationale:**
Two review findings. First, the required checks were applied before `ci.yml` exists on `develop`: a required context must be present on the commit, and a pull request whose head and base both lack the workflow can never report it, so any other PR into `develop` (for example a Dependabot PR) would hang. Second, the file was not a faithful copy of live state: it pinned two server defaults but omitted `do_not_enforce_on_create`, and GitHub documents `require_extra_approval_for_unattributed_changes` as applying only when Copilot opens a pull request with a non-zero approval count, so it is inert at `required_approving_review_count: 0` (https://docs.github.com/en/rest/repos/rules). Pinning none of the server defaults is consistent. Verified: before the PUT, live differed from the file only by the `required_status_checks` rule and the two fields; after the PUT, the live rule types are the original three, the `pull_request` parameters are identical to before (the server re-fills the two fields), and `bypass_actors` is still empty. Required checks come back in a follow-up chore PR after this one merges, requiring the single `ci-gate` context; that PUT will be asked about first. Until then pull requests into `develop` and `main` are not gated by CI. Rollback: apply the earlier version of this file with the same PUT.

**References:**
- TODO.md: lectr v1
- Spec: docs/specs/2026-10-02-devops-design.md section 4.2
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 1b, Step 6)
- Review: PR #37 threads on branches.json lines 25 and 18
- Issue: GH-15

## [2026-11-01 14:19] Commit Summary

**Change Type:** Feature
**Scope:** CI

**Summary:**
Added a `ci-gate` job to `.github/workflows/ci.yml`. It `needs` `test` and `supply-chain`, runs with `if: always()`, and fails unless every needed job's result is exactly `success`. Results are passed through an `env` variable, not interpolated into the script.

**Rationale:**
Branch rules matched the five check names derived from the matrix labels (`test (ubuntu-latest)` and so on). Renaming the job, changing an `os` label or adding a matrix axis would leave every pull request waiting on a context that never reports, fixable only by a manual ruleset PUT. A single stable `ci-gate` context removes that coupling. `if: always()` is needed because a job whose needs failed is skipped, and a skipped required check counts as passing; the explicit `success` comparison also catches `skipped` and `cancelled`. The loop was run locally against `success success`, `success failure`, `success skipped` and `cancelled success`; only the first exits 0. Alternative considered: keep the five contexts and document the risk (what the PR body did); rejected because the failure mode is a stuck repository. This deviates from the five contexts named in the DevOps spec section 4.2; the spec and plan are updated in a later commit on this branch. Requiring the context is a separate step after this branch merges.

**References:**
- TODO.md: lectr v1
- Spec: docs/specs/2026-10-02-devops-design.md section 4.2
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 1b)
- Review: PR #37 thread on ci.yml line 22
- Issue: GH-15

## [2026-11-01 14:19] Commit Summary

**Change Type:** Feature
**Scope:** CI

**Summary:**
Added a `Verify ffmpeg and ffprobe are on PATH` step to the `test` job in `.github/workflows/ci.yml`. It runs `ffmpeg -version && ffprobe -version` under `shell: bash` right after the three per-OS install steps and before `uv sync`.

**Rationale:**
The ffmpeg-dependent tests use `@requires_ffmpeg`, which skips when ffmpeg is absent. If an `apt`, `brew` or `choco` install or its PATH setup failed quietly, that OS's job would stay green with every ffmpeg test skipped, which defeats the four-platform matrix. Failing the job at the install is the earliest and clearest signal. `shell: bash` makes the `&&` behave the same on the Windows runner (Git Bash). Alternative considered: failing the run on any skip with `pytest -rs` parsing; rejected as heavier and noisier. No ffmpeg test exists yet, so this guards the install steps that already exist. This was deferred as a minor finding in the Task 1b review and is now picked up from the PR review.

**References:**
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 1b)
- Review: PR #37 thread on ci.yml line 41
- Issue: GH-15

## [2026-11-01 14:18] Commit Summary

**Change Type:** Fix
**Scope:** CI

**Summary:**
`cancel-in-progress` in `.github/workflows/ci.yml` is now `${{ github.event_name == 'pull_request' }}` instead of `true`, so only pull request runs are superseded by a newer push.

**Rationale:**
The concurrency group is shared by every trigger. With `true`, two quick merges to `develop` cancelled the first merge commit's post-merge run and left that commit with a cancelled check instead of a result. Pull request runs still cancel, which is the case that saves runner time. For `workflow_call`, `github.event_name` is the caller's event, so a release run is not cancelled either.

**Bug Fix Context (if applicable):**
Root cause: an unconditional `cancel-in-progress: true` on a workflow with `push` and `workflow_call` triggers. Fix: cancel only when the triggering event is a pull request.

**References:**
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 1b)
- Review: PR #37 thread on ci.yml line 15
- Issue: GH-15

## [2026-11-01 13:38] Commit Summary

**Change Type:** Feature
**Scope:** repository settings

**Summary:**
The five CI checks (`test (ubuntu-latest)`, `test (ubuntu-24.04-arm)`, `test (macos-latest)`, `test (windows-latest)`, `supply-chain`) are now required on `main` and `develop`. `.github/rulesets/branches.json` gains a `required_status_checks` rule (integration 15368, the GitHub Actions app, `strict_required_status_checks_policy: false`) and was re-applied to the live `protect-main-develop` ruleset with `gh api --method PUT`. The file also pins two `pull_request` fields that GitHub had filled in server-side: `require_extra_approval_for_unattributed_changes: true` and `required_reviewers: []`.

**Rationale:**
The check names exist only after the first CI run, which was green on all five jobs on PR #36. A PUT replaces the whole ruleset and the plan's literal JSON omitted those two fields, so pinning them keeps the PUT to exactly one change. That pinning is the only departure from plan Step 6. Before the PUT the file was diffed against the live ruleset (only the new rule differed) and the five contexts were matched against the real check names; afterwards the live ruleset was re-read and its `pull_request` parameters were unchanged. No bypass actors are configured, so a failing check blocks merges to `main` and `develop` for everyone, hotfixes included. Rollback: re-apply `branches.json` without the `required_status_checks` rule. GitHub also defaults `do_not_enforce_on_create: false` inside the new rule; it is not pinned in the file.

**References:**
- TODO.md: lectr v1
- Spec: docs/specs/2026-10-02-devops-design.md §4.2
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 1b, Step 6)
- Issue: GH-15

## [2026-11-01 13:26] Commit Summary

**Change Type:** Feature
**Scope:** CI

**Summary:**
Added `.github/workflows/ci.yml`: a test matrix on macOS arm64, Linux x86_64 and aarch64, and Windows x86_64 with Python 3.13 and ffmpeg (ruff, format, mypy, pytest with the 80% gate), plus a supply-chain job (pip-audit, pip-licenses GPL allow-list, zizmor). Actions are pinned by SHA, and the workflow is callable from the release workflow.

**Rationale:**
Moved forward from Task 15 so every later task is checked on every supported platform as it lands. Verified locally before the commit: the workflow parses, pip-audit reports no known vulnerabilities, pip-licenses passes the allow-list, and zizmor reports no findings. The two action SHAs resolve to the tags in their version comments (v7.0.1 and v10.2.0). The pins were left as written in the plan; astral-sh/setup-uv has a newer release (v10.3.3), which Dependabot can bump.

**References:**
- TODO.md: lectr v1
- Spec: docs/specs/2026-10-02-devops-design.md §4.2
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 1b)
- Issue: GH-15

## [2026-11-01 13:07] Commit Summary

**Change Type:** Docs
**Scope:** v1 plan Task 1

**Summary:**
Synced the Task 1 Step 2 `pyproject.toml` block in `docs/plans/2026-09-26-lectr-v1.md` with the committed file: the `uv_build` pin is now `>=0.13.6,<0.14`, and `[tool.ruff]` gains the `extend-exclude = ["*.md"]` setting with its comment. The block is now identical to `pyproject.toml`. No other part of the plan changed.

**Rationale:**
A re-run of Task 1 from the plan would otherwise reintroduce the `uv_build` sync warning and the `ruff format --check` failure on the Markdown docs. The repo was searched for other mentions of the old pin; the only other hits (`uv_build` named without a version in the plan overview and the design spec) do not refer to the pin and were left alone.

**References:**
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 1)
- Issue: GH-14

## [2026-11-01 13:06] Commit Summary

**Change Type:** Fix
**Scope:** build backend

**Summary:**
Bumped the build-system pin in `pyproject.toml` from `uv_build>=0.12.19,<0.13` to `uv_build>=0.13.6,<0.14`. Nothing else in `pyproject.toml` changed, and `uv.lock` is unchanged.

**Rationale:**
The plan's `<0.13` pin excluded the current uv-build 0.13.6, so every `uv sync` printed a "does not contain the current uv version" warning. The project pins every component to its latest release, and 0.13.6 is that release (https://pypi.org/project/uv-build/). Verified after the bump: `uv sync` is warning-free, `uv lock --check` passes, and `uv build` produces an sdist and a wheel.

**Bug Fix Context (if applicable):**
Root cause: the build-backend range stopped one minor version short of the installed uv. The new range tracks the 0.13 series.

**References:**
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 1)
- Issue: GH-14

## [2026-11-01 12:33] Commit Summary

**Change Type:** Feature
**Scope:** tests

**Summary:**
Added `tests/test_errors.py` (the verbatim `DRM_MESSAGE`, `LectrError` deriving from `Exception`, and the four specific errors deriving from `LectrError`) and a `main([])` returns-zero test in `tests/test_cli.py`. No production code changed.

**Rationale:**
Review found `uv run pytest --cov=lectr` at 61%, below the 80% `fail_under` gate: `errors.py` was never imported by a test and the `return 0` in `cli.main` was never reached, so the first CI run would have gone red. The plan says to cover a task's own code rather than lower the gate. Coverage is now 100% (18 statements, 0 missed). The `DRM_MESSAGE` test also guards the constant that must stay verbatim.

**References:**
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 1)
- Issue: GH-14

## [2026-11-01 12:26] Commit Summary

**Change Type:** Feature
**Scope:** Project scaffold

**Summary:**
uv project with `uv_build`, pinned deps, ruff/mypy/pytest and semantic-release config, error types, and `lectr --version`. Adds `TODO.md` for the v1 plan and ignores `*.partial` (half-written ffmpeg outputs).

**Rationale:**
Establishes the toolchain and GitFlow branches every later task relies on. One deviation from the plan's `pyproject.toml`: `[tool.ruff]` gains `extend-exclude = ["*.md"]`. ruff 0.16.9 formats Python code blocks inside Markdown, so `uv run ruff format --check` failed on `docs/plans/2026-09-26-lectr-v1.md` and `docs/specs/2026-09-26-lectr-design.md`, whose verbatim plan code is not ruff-formatted. Excluding Markdown keeps the gate scoped to Python files; alternatives (reformatting the plan, narrowing the gate command) would alter the binding plan or its stated gates.

**References:**
- TODO.md: lectr v1
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 1)

## [2026-11-01 12:20] Commit Summary

**Change Type:** Docs
**Scope:** AGENTS.md

**Summary:**
Committed the rewritten `AGENTS.md` (generated 2026-10-12 against `46db0bf`). It replaces the short "Repository Guidelines" with a project knowledge base: overview, structure, where-to-look table, planned code map, conventions, anti-patterns, commands, and notes.

**Rationale:**
The file sat uncommitted for three weeks. `develop` has not moved since it was generated, so its header (commit `46db0bf`, branch `develop`) is still accurate. All old content is covered except the PR description checklist (change, rationale, risks, linked issue, verification commands), which the pull request template already carries. Its "Required approving reviews: 0" line supersedes the old "require one peer review", matching the live ruleset.

**References:**
- TODO.md: none (docs only)
- Issue: none

## [2026-11-01 12:18] Commit Summary

**Change Type:** Docs
**Scope:** .gitignore, local tool state

**Summary:**
Ignore `.mcp.json`, the Mission Control `diagram` and `recall` skills, and `.omo/`. These showed up as uncommitted changes in every session.

**Rationale:**
The `diagram` and `recall` skills and the `.mcp.json` ignore line are written by Mission Control at the start of each session (file times matched the session start), and they need `MC_API_URL` and `MC_API_TOKEN`, which only exist inside Mission Control. `.omo/` holds per-session run-continuation JSON from an Oct 12 session. None of it is project content. The project skills `story` and `wave` stay tracked because they are the v1 workflow. Alternative considered: commit the two Mission Control skills for other contributors; rejected because they cannot run outside Mission Control.

**References:**
- TODO.md: none (repo hygiene)
- Issue: none

## [2026-10-02 20:13] Commit Summary

**Change Type:** Docs
**Scope:** Claude Code project skills

**Summary:**
Added two user-invoked project skills for the lectr v1 GitHub Project (#5). `/story <issue>` gates on open blockers, works the story in its own worktree branched from `origin/feature/lectr-v1` using the plan task the issue links to, and stops at a green PR into `feature/lectr-v1`. `/wave <n>` picks the ready stories in one wave and runs them in parallel, one Sonnet subagent each following the story skill.

**Rationale:**
The issue bodies carry each story's details, so one procedure covers every story. Both skills are user-invoked (`disable-model-invocation`) because they create branches and PRs. The wave skill leaves Agent `isolation` unset because Claude Code bases those worktrees on `main`, not `feature/lectr-v1`. Story PRs say "Part of #N" because GitHub ignores closing keywords on PRs that do not target `main`, so the maintainer closes each issue after merging.

**References:**
- Project: https://github.com/users/rgoshen/projects/5
- Plan: docs/plans/2026-09-26-lectr-v1.md

## [2026-10-02 18:24] Commit Summary

**Change Type:** Docs
**Scope:** CONTRIBUTING.md, bug issue template

**Summary:**
Corrected the pull request bullets in CONTRIBUTING.md: GitHub enforces a pull request and a merge commit today, required CI checks arrive with CI (v1 plan Task 1b), and the multi-OS CI claim is qualified with "once CI lands". Added the tag ruleset update command and a note that Dependabot security-update PRs may target `main`. Added an optional `os_version` input to the bug report form.

**Rationale:**
The docs claimed enforcement that does not exist yet. The Dependabot note is phrased as "may" because the behavior is unverified. `allow_auto_merge` was deliberately left out of the PATCH command.

**References:**
- PR: #7

## [2026-10-02 18:22] Commit Summary

**Change Type:** Docs
**Scope:** repository settings

**Summary:**
Guardrails applied to the live repo: rulesets `protect-main-develop` and `protect-release-tags` created, squash and rebase merges disabled, and the earlier `protect-main` ruleset deleted (same three rules, now superseded). GitHub accepted `allowed_merge_methods` and `update_allows_fetch_and_merge`, so the plan's fallback was not needed. Dependabot check: `.github/dependabot.yml` exists on `develop` and is absent from `main`; no Dependabot PRs exist yet. Whether Dependabot reads the file from a non-default branch could not be confirmed through the API.

**Rationale:**
Records the outcome of guardrails plan Task 3 Step 4. The maintainer should open Insights, Dependency graph, Dependabot: if it shows no configuration, Dependabot reads only `main` and starts after the first release merges `develop` into `main`.

**References:**
- Plan: docs/plans/2026-10-02-repo-guardrails.md (Task 3)
- Spec: docs/specs/2026-10-02-devops-design.md §4.1
- PR: #6

## [2026-10-02 18:15] Commit Summary

**Change Type:** Feature
**Scope:** repository hygiene

**Summary:**
Monthly grouped Dependabot updates for uv and GitHub Actions targeting `develop`; CODEOWNERS;
project PR template; bug and feature issue forms.

**Rationale:**
One Dependabot PR per ecosystem instead of one per package; issue forms capture the platform
details that matter for lectr's narrow platform support.

**References:**
- Spec: docs/specs/2026-10-02-devops-design.md §4.1

## [2026-10-02 18:14] Commit Summary

**Change Type:** Feature
**Scope:** repository settings

**Summary:**
Branch ruleset (PR required, merge commits only, no force-push or deletion on `main`/`develop`)
and tag ruleset (`v*` cannot be moved or deleted) as JSON, with the `gh api` commands in
CONTRIBUTING. CONTRIBUTING no longer claims a required review.

**Rationale:**
GitFlow rules were documented but unenforced. Required checks wait for CI (v1 Task 1b).

**References:**
- Spec: docs/specs/2026-10-02-devops-design.md §4.1

## [2026-10-02 17:30] Commit Summary

**Change Type:** Docs
**Scope:** DevOps spec, v1 plan, guardrails plan, design spec

**Summary:**
Closed spec review findings R1–R22 on the DevOps design. Spec revised with inline `[Rxx]` tags
and a revision changelog; planning-time §10 kept. v1 plan: ci.yml no longer runs on push to
`main` (release.yml calls it) and uses `fail-fast: false`; release smoke test installs
`requirements.lock` plus the sdist like the Homebrew formula; `homebrew` job, environment, and
`HOMEBREW_TAP_TOKEN` removed in favour of a manual tap update in the runbook; one `psr version`
run with `build_command` replaces the three-run sequence. Guardrails plan: Dependabot
`commit-message.prefix: "chore(deps)"`. Design spec §9 note mentions the manual tap update.

**Rationale:**
Findings came from a spec-gap audit, an adversarial review, and a DevOps review checked against
GitHub, pip-audit, zizmor, and PSR sources. Maintainer chose the recommended options: sdist
smoke test, single PSR run, keep both PEP 740 and build provenance, manual tap updates (no
expiring token for one formula). IDs are R-prefixed because the plan already uses G1–G7. Both
plan workflows were extracted, YAML-parsed, and linted with zizmor 1.30.1 (no findings). The
single PSR run is not yet dry-run tested; Task 16 Step 6 requires it.

**References:**
- Spec: docs/specs/2026-10-02-devops-design.md (revision changelog R1–R22)
- Plans: docs/plans/2026-09-26-lectr-v1.md (Tasks 1, 1b, 16); docs/plans/2026-10-02-repo-guardrails.md (Task 3)

## [2026-10-02 17:22] Commit Summary

**Change Type:** Docs
**Scope:** v1 plan, guardrails plan

**Summary:**
New `docs/plans/2026-10-02-repo-guardrails.md` (rulesets as JSON, merge commits only, Dependabot
targeting `develop`, CODEOWNERS, PR template, issue forms, CONTRIBUTING settings section). v1
plan: Task 1 adds the semantic-release config and requires the guardrails plan first; new Task
1b (CI right after Task 1, 4-OS matrix with Linux aarch64, supply-chain job, required checks);
Task 15 becomes a pointer; Task 16 rewritten (release on merge to `main`, reusable CI, wheel
smoke test, attestations, SBOM, re-runnable tap PR, ADR-006, release runbook, hand-off list);
Global Constraints require green CI after each task; revision rows D1–D8; stale test count,
A2 row, file map, and a broken code fence in Task 14 fixed.

**Rationale:**
Every new command was dry-run in a scratch project (pip-audit, pip-licenses, cyclonedx-bom,
semantic-release) and both workflows were linted with zizmor before going into the plan, keeping
the plan's "every step was executed" standard. Tasks were renamed 1b instead of renumbered to
avoid breaking cross-references.

**References:**
- Spec: docs/specs/2026-10-02-devops-design.md
- Plans: docs/plans/2026-09-26-lectr-v1.md (Tasks 1, 1b, 14, 15, 16); docs/plans/2026-10-02-repo-guardrails.md

## [2026-10-02 17:20] Commit Summary

**Change Type:** Docs
**Scope:** design spec, DevOps spec

**Summary:**
Design spec: §1 platforms now name the supported architectures (Windows on ARM unsupported); §9
carries an amendment note pointing to the DevOps spec and lists all GitFlow branch types; §10
adds the release ADR; §12 notes that `requirements.lock` is a release asset. DevOps spec: new
§10 records what planning dry runs changed (SHA pins in both workflows per zizmor, `$/`
self-repository call, `actions/attest` for provenance and SBOM attestation, environment-mode
SBOM, exact license strings with two hand-reviewed `UNKNOWN` packages, release concurrency,
tap token in a `homebrew` environment); §4 tables aligned with it.

**Rationale:**
The DevOps spec supersedes design §9; leaving §9 unannotated would let an executor follow the
old tag-triggered design. Planning findings are recorded in the spec so spec and plan agree.

**References:**
- Spec: docs/specs/2026-10-02-devops-design.md

## [2026-10-02 16:43] Commit Summary

**Change Type:** Docs
**Scope:** DevOps design

**Summary:**
Added `docs/specs/2026-10-02-devops-design.md`: repo guardrails as ruleset JSON (merge-commit
only, PR required, `v*` tags immutable), CI moved to right after v1 Task 1 with a 4-OS matrix
(adds Linux aarch64) and a supply-chain job (pip-audit, pip-licenses GPL allow-list, zizmor),
python-semantic-release on `release/*` and `hotfix/*` branches, and a release workflow triggered
by merges to `main` that reuses CI, smoke-tests the wheel, attaches `requirements.lock` and a
CycloneDX SBOM to the GitHub Release, and publishes with build provenance and PEP 740
attestations.

**Rationale:**
An adversarial review of v1 plan Tasks 15–16 found that a release never waited for CI and that
a `v*` tag on any commit would publish; research found `uv publish` does not create attestations.
Releasing on merge to `main` (skipped when the version is already tagged) closes both and makes
re-runs harmless. `requirements.lock` moved to a release asset so Dependabot PRs stay green.
Alternatives considered: manual tag trigger with an ancestry guard; committed lock with manual
regeneration; CodeQL and Scorecard (out of scope for a single-maintainer CLI).

**References:**
- Spec: docs/specs/2026-10-02-devops-design.md
- Amends: docs/specs/2026-09-26-lectr-design.md §9; docs/plans/2026-09-26-lectr-v1.md Tasks 15–16

## [2026-10-01 17:40] Commit Summary

**Change Type:** Docs
**Scope:** docs/ layout

**Summary:**
Moved `docs/superpowers/plans/` and `docs/superpowers/specs/` to `docs/plans/` and
`docs/specs/`, removed the empty `docs/superpowers/`, and rewrote every path reference
(README, CONTRIBUTING, AGENTS.md, CLAUDE.md, SUMMARY.md, the plan).

**Rationale:**
The `superpowers` folder named the tool that generated the docs, not their content. Older
SUMMARY.md entries were rewritten too so their references still resolve. The plan's
`superpowers:` skill names are not paths and were left alone.

**References:**
- Spec: docs/specs/2026-09-26-lectr-design.md
- Plan: docs/plans/2026-09-26-lectr-v1.md

## [2026-09-27 18:35] Commit Summary

**Change Type:** Docs
**Scope:** CLAUDE.md

**Summary:**
Added CLAUDE.md for Claude Code: project status (spec and plan are the source of truth; spec
§12 amends earlier sections), uv/pytest/ruff/mypy commands including single-test runs, the
readers → pipeline/tts → audio architecture, project rules that are easy to break, and the
GitFlow workflow.

**Rationale:**
No code exists yet, so the file points at the spec and plan instead of listing a file tree
that Task 1 would make stale. It records non-obvious constraints (the local hook that rejects
the str.format call, ruff RUF001, merge commits only for PRs) that otherwise cost a failed attempt.

**References:**
- Plan: docs/plans/2026-09-26-lectr-v1.md (Global Constraints)

## [2026-09-27 18:34] Commit Summary

**Change Type:** Docs
**Scope:** Implementation plan, design spec, README (tech stack versions)

**Summary:**
Pinned the tech stack to its latest releases. Python is 3.13 only (`>=3.13,<3.14`, classifier,
ruff `py313`, CI matrix and lock-check runner, Homebrew `python@3.13`). Removed the onnxruntime
1.23.2 lock fork for Intel Macs, so onnxruntime is 1.30.0 on every platform. Intel Macs are
unsupported, and the Homebrew formula declares `depends_on arch: :arm64` on macOS. Updated spec
§1 platforms and §12, ADR-001, the Task 1 TODO risks, the README prerequisites, and plan
changelog row V1.

**Rationale:**
A version audit found every pinned package and GitHub Action already at its latest release.
Python 3.14 is newer, but the latest kokoro-onnx, 0.6.1, declares `requires-python <3.14`
(https://github.com/thewh1teagle/kokoro-onnx/blob/main/pyproject.toml#L9; support pending in
https://github.com/thewh1teagle/kokoro-onnx/issues/187), so 3.13 is the newest supported version.
The user decided to run the latest onnxruntime on every platform. onnxruntime 1.30.0 has no
macOS x86_64 wheels (https://pypi.org/project/onnxruntime/1.30.0/#files); the last release with
them is 1.23.2, so Intel Macs are dropped instead of pinned to it. Verified: the plan's
pyproject.toml locks to `==3.13.*`, syncs and imports on 3.13.8, and all 37 locked packages match
their latest PyPI release.

**References:**
- Plan: docs/plans/2026-09-26-lectr-v1.md (Tasks 1, 14-16; changelog V1)
- Spec: docs/specs/2026-09-26-lectr-design.md (§1, §12)
- https://docs.brew.sh/Formula-Cookbook (depends_on arch)

## [2026-09-27 16:10] Commit Summary

**Change Type:** Docs
**Scope:** Implementation plan (Task 1)

**Summary:**
Task 1 Step 1 now brings the design work into `develop` by merging PR #1, not by fast-forwarding
locally. It pulls `develop` and uses `git merge-base --is-ancestor` to confirm the design work
landed before creating `feature/lectr-v1`.

**Rationale:**
Review asked for an ancestry check before `git merge --ff-only`. The fast-forward worked today
(`develop` sat at the base of `feature/design-spec`), but PR #1 now targets `develop`, so a local
merge would bypass the PR and commit directly to `develop`. If GitHub merges the PR with a merge
commit, the design tip is still an ancestor of `develop`, so the check holds either way.

**References:**
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 1, Step 1)
- PR: rgoshen/lectr#1

## [2026-09-26 17:55] Commit Summary

**Change Type:** Docs
**Scope:** Implementation plan (Task 1)

**Summary:**
Created local `main` and `develop` branches. Task 1 now fast-forwards `develop` to the design
work before branching, and appends `*.partial` to the existing `.gitignore` instead of replacing it.

**Rationale:**
The user asked for a `main` branch and committed a comprehensive `.gitignore`. The old Task 1
steps would have failed on `git branch main` and overwritten that file.

**References:**
- Plan: docs/plans/2026-09-26-lectr-v1.md (Task 1)

## [2026-09-26 17:45] Commit Summary

**Change Type:** Docs
**Scope:** Implementation plan, design spec

**Summary:**
Fold the adversarial review (A1–A20) into the plan. Long chapters now split into equal-sized
parts titled "Part i of n" (A8, refining G1 as the user directed).

**Rationale:**
A separate Opus reviewer attacked the plan with real probes. Before release it would have broken
CI (nonexistent setup-uv tag), the Homebrew formula on Intel Macs and macOS 13, and the tap push.
It also found common real-world books handled badly: Gutenberg-style EPUBs, nested PDF outlines,
and lopsided part sizes. The user kept A's split rule (any chapter over ~5,000 words) instead of
the reviewer's split-only-structureless-books proposal, and asked for balanced part sizes.
Every fix was implemented and tested in scratch first, then ported into the plan. Rebuilding
from the plan alone gives 121 passing tests, 95% coverage, and clean ruff and mypy.

**References:**
- Plan: docs/plans/2026-09-26-lectr-v1.md (Revision changelog A1–A20)
- Spec: docs/specs/2026-09-26-lectr-design.md §12 (Intel Macs row)

## [2026-09-26 17:10] Commit Summary

**Change Type:** Docs
**Scope:** Implementation plan

**Summary:**
Finalize G1: chapters over 5,000 words are split into `Title (i/n)` segments (option A).

**Rationale:**
The user chose A over streaming synthesis (B) and rejecting long chapters (C). A bounds memory,
keeps resume granular, and adds navigation to chapterless books with the least code.

**References:**
- Plan: docs/plans/2026-09-26-lectr-v1.md (Revision changelog, G1)

## [2026-09-26 16:55] Commit Summary

**Change Type:** Docs
**Scope:** Implementation plan

**Summary:**
Revise the lectr v1 plan after a spec-gap audit: gaps G1–G7 closed. G1 (segmenting books that
have no chapter markers) is marked PROVISIONAL pending the user's decision.

**Rationale:**
The audit ran every code block in the plan in a scratch project instead of reviewing it by eye.
It found ruff and mypy gate failures (G2, G3) that would have stalled implementation, and a
memory/WAV-size failure for chapterless books (G1), confirmed in the kokoro-onnx source.
After the fixes: 107 tests pass, 95% coverage, and ruff and mypy are clean.

**References:**
- Plan: docs/plans/2026-09-26-lectr-v1.md (Revision changelog)

## [2026-09-26 16:20] Commit Summary

**Change Type:** Docs
**Scope:** Design spec, implementation plan

**Summary:**
Add the lectr v1 implementation plan (16 TDD tasks) and record the planning verification results
in spec §12.

**Rationale:**
Every to-verify item was checked against real artifacts instead of memory:
- kokoro-onnx 0.6.1 source: espeak-ng is bundled and long input is batched.
- voices-v1.0.bin: downloaded, hash verified, voices listed.
- GitHub release digests: model file hashes.
- onnxruntime wheel matrix: Python 3.11–3.13; no Intel-Mac wheels after 1.23.2.
- mobi: tested on Calibre-generated MOBI/AZW3 fixtures.
- pypdf: encrypted-PDF behavior (needs `cryptography`).
- ffmpeg 9.0.2: M4B/MP3 arguments checked with ffprobe.
- Homebrew: forces source builds, so the tap formula uses uv.

**References:**
- Spec: docs/specs/2026-09-26-lectr-design.md
- Plan: docs/plans/2026-09-26-lectr-v1.md

## [2026-09-26 15:40] Commit Summary

**Change Type:** Docs
**Scope:** README, design spec

**Summary:**
Replace the `<owner>` placeholder with `rgoshen`, so the Homebrew tap is `rgoshen/homebrew-tap`
and the install command is `brew install rgoshen/tap/lectr`.

**Rationale:**
The user confirmed `rgoshen` as the owning GitHub account. The `lectr` name is unclaimed on PyPI,
and neither `rgoshen/lectr` nor `rgoshen/homebrew-tap` exists yet.

**References:**
- Spec: docs/specs/2026-09-26-lectr-design.md

## [2026-09-26 15:35] Commit Summary

**Change Type:** Docs
**Scope:** Project docs

**Summary:**
Add README.md, CONTRIBUTING.md, and LICENSE.md (GPL-3.0).

**Rationale:**
Adapted from the README and CONTRIBUTING templates to the agreed design: uv and Homebrew
install paths, per-OS prerequisites, CLI usage, YAML config and wizard, GitFlow, TDD, and
Conventional Commits. LICENSE.md is the official GPL-3.0 Markdown text from gnu.org instead of
the MIT template, because bundling the GPL-3.0 `mobi` library requires GPL-3.0. The README marks
the project as unreleased, since the commands describe the planned v1.

**References:**
- Spec: docs/specs/2026-09-26-lectr-design.md

## [2026-09-26 15:05] Commit Summary

**Change Type:** Docs
**Scope:** Design

**Summary:**
Add the v1 design spec for lectr, a CLI that converts DRM-free e-books (EPUB, PDF, MOBI/AZW3,
TXT, Markdown) into M4B/MP3 audiobooks with the local Kokoro-82M TTS model.

**Rationale:**
Agreed during brainstorming: Kokoro for CPU-friendly quality (Piper sounds more synthetic,
XTTS-v2 is GPU-hungry and non-commercially licensed); GPL-3.0 so the `mobi` library can make
MOBI/AZW3 work without Calibre; per-chapter WAV cache so multi-hour jobs resume after
interruption and M4B parts can be planned from known durations (single-pass streaming and a
SQLite job store were rejected); 12-hour default part split to stay clear of player limits;
CLI flags over a YAML config written by a `lectr setup` wizard; distribution via PyPI with uv
plus a Homebrew tap.

**References:**
- Spec: docs/specs/2026-09-26-lectr-design.md
