# ADR-007: Split the supply-chain check; advisories do not gate pull requests

- **Date**: 2026-12-10
- **Status**: Accepted

## Context

`supply-chain` is a required check (DevOps spec section 4.2). It runs three tools in one job:
`pip-audit` (queries a live advisory database), `pip-licenses` (checks the locked runtime
dependencies against the GPL-compatible allow-list) and `zizmor` (lints the workflows).

Review of PR #37 (thread T3) raised that the advisory database changes without any change to the
repository. A newly published advisory against a locked runtime dependency turns the check red on
every open pull request, Dependabot's included, until the fix reaches `develop`. For an advisory
with no fixed release, the only way out is a pull request that weakens `ci.yml`. A pull request
that fixes an advisory is not blocked, because a `pull_request` run uses the workflow from the
pull request's own merge commit.

`release.yml` waits on CI through `workflow_call` (ADR-006), so `supply-chain` also gates every
release.

## Decision

Split by volatility, not by tool.

- `supply-chain` keeps the checks whose result depends only on the repository: the `pip-licenses`
  allow-list and the `zizmor` lint. It stays in `ci-gate`'s `needs:` and so stays required.
- `pip-audit` moves to its own `advisories` job. It runs on pull requests, on a schedule, and when
  `release.yml` calls CI. It is not in `ci-gate`'s `needs:`.

Three conditions apply. Without them the vulnerability signal is lost.

1. The release stays gated: a failing `advisories` job stops a release from publishing.
2. A failing scheduled run is visible without anyone opening the Actions tab (for example, it
   opens or updates an issue).
3. New workflow files follow the existing rules: actions pinned by SHA,
   `persist-credentials: false`, and no `zizmor` findings.

## Rationale

The merge gate should answer "does this change work", and a vulnerability scan answers "is the
world still safe". Only the first belongs in the merge queue. Keeping `advisories` in the release
path preserves the point of the check: a known-vulnerable dependency must not reach PyPI, which
is append-only.

## Consequences

- **Positive**: an advisory no longer freezes unrelated and Dependabot pull requests. A
  no-fixed-release advisory is handled with a reviewed `--ignore-vuln` entry in the
  `advisories` job, which does not weaken the merge gate.
- **Negative**: a known-vulnerable dependency can be merged to `develop`. The scheduled alert and
  the release gate are the controls. One more job and workflow trigger to maintain.
- **Follow-ups**: implement the split in `ci.yml` and `release.yml`, with the plan's Task 1b and
  Task 16 blocks changed in the same pull request (issue #39). Keep `ci-gate` and the ruleset in
  step (issue #40). Move `pip-audit` and `zizmor` into the `ci` dependency group (issue #38).

## Alternatives Considered

- Keep `supply-chain` as one required job: simplest, but the three problems above remain.
- A maintainer bypass actor on the rulesets: gives an exit for the no-fix case, but does not stop
  unrelated pull requests going red and weakens the rulesets for one privileged path.
