# ADR-006: Release on merge to main, versioned by python-semantic-release

- **Date**: 2026-10-02
- **Status**: Accepted

## Context

lectr publishes to PyPI (append-only: a version can never be re-uploaded) and to a Homebrew
tap. A tag-triggered workflow would publish any commit someone tags, even one that never
reached `main`, and did not wait for the full CI matrix.

## Decision

Release when a `release/*` or `hotfix/*` branch merges into `main`. The release workflow skips
itself when the `pyproject.toml` version is already tagged, otherwise runs CI, builds, installs
the sdist from the hash-pinned lock as Homebrew does, runs the real-model test, publishes to PyPI
with attestations, and creates the tag and GitHub Release (with `requirements.lock` and a
CycloneDX SBOM). The maintainer updates the Homebrew tap from the release assets by hand.
python-semantic-release computes the version and writes `CHANGELOG.md` on the release branch; it
never tags.

## Rationale

Only reviewed GitFlow merges can publish, there is no manual tag step to forget, and every job
can be re-run after a partial failure.

## Consequences

- **Positive**: one way to release; provenance and SBOM on every release; Dependabot PRs stay green
  because `requirements.lock` is generated, not committed.
- **Negative**: a broken release cannot be re-published under the same version; recovery is a
  yank plus a hotfix.
- **Follow-ups**: none.

## Alternatives Considered

- Pushing `v*` tags by hand with an ancestor-of-`main` check: one more manual step and guard.
- release-please: updates `pyproject.toml` but not `uv.lock`, and assumes a single target branch.
- A release job that opens the tap PR: needs a tap-write token that expires, for one formula
  updated a few times a year.
