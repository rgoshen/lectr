---
name: story
description: Work one lectr v1 story issue from blocker check to a green PR into develop.
argument-hint: <issue-number>
disable-model-invocation: true
---

# Story #$ARGUMENTS

Take issue #$ARGUMENTS of `rgoshen/lectr` (GitHub Project 5) to a green PR, then stop. The issue body is the brief: plan link and scoped steps, needs, shared files, and its "Done when" list. This skill owns the branch and PR rules; if the brief's "How to work it" still names `feature/lectr-v1`, ignore that sentence. The linked task in `docs/plans/2026-09-26-lectr-v1.md` is the source of truth for code, tests, commit messages, and `SUMMARY.md` content; its Global Constraints bind every step.

The shell returns to the main checkout after every command, so prefix each command with `cd <worktree> &&` to keep commits on the story's branch.

## 1. Gate

Run `gh issue view $ARGUMENTS --json title,body,state,labels,blockedBy`. Stop and report the reason when the issue is closed, is labelled `epic`, says "Maintainer only", or has any `blockedBy` issue still `OPEN` (name each one). The maintainer closes a story by hand after its PR merges, so a blocker whose PR has merged but whose issue is still open means the close is pending; report that instead of working around it.

Done when: the issue is an open story with every blocker `CLOSED`.

## 2. Workspace

Every story is its own short-lived branch from `develop` with its own small PR into `develop`. There is no umbrella branch.

- Name the branch `feature/<short-kebab-description>` (for example `feature/book-model-and-text-extraction`): one branch per story, or one per tightly coupled pair that the briefs say must land together.
- If the branch already exists (a rerun), reuse it: `git fetch origin`, rebase on `origin/develop`, resolve `SUMMARY.md` and `TODO.md` by keeping both entries newest first, and push with `--force-with-lease`.
- Otherwise run `git fetch origin` and `git worktree add -b <branch> <path> origin/develop`, with `<path>` under a `lectr-worktrees/` folder next to the main checkout.
- Never rename or retarget a branch that has an open PR: renaming the head branch closes the PR and it cannot be reopened. If the name or base is wrong, stop and ask the maintainer.

Then set the project status:

```bash
gh project item-edit 5 --owner rgoshen --url https://github.com/rgoshen/lectr/issues/$ARGUMENTS \
  --field Status --value "In Progress"
```

Done when: the worktree is on the right branch, based on the latest `origin/develop`, and the item shows In Progress.

## 3. Build

Run the brief's plan steps (only the steps it scopes for split Tasks 14 and 16) in the step 2 worktree with superpowers:subagent-driven-development, which the plan names as its required sub-skill. Commit with the plan's message (or the brief's, for split tasks), a prepended `SUMMARY.md` entry, and no trailer lines.

Done when: every scoped plan step is done, and `uv run pytest`, `uv run ruff check`, `uv run ruff format --check`, and `uv run mypy src` pass in the worktree.

## 4. PR

Keep the PR small: one story (or one coupled pair). If the diff has grown past what a reviewer can read in one sitting, stop and ask the maintainer how to split it.

Push the branch and run `gh pr create --base develop` (the repo's default branch is `main`) without asking; the maintainer reviews and merges, and you never merge. Ask first only before a force-push and before any `gh api` call that changes repository settings. Title the PR with the commit subject. Fill `.github/pull_request_template.md` and replace its `Closes #` line with `Part of #$ARGUMENTS`: GitHub ignores closing keywords on PRs that do not target `main`, so the issue is closed by hand after the merge.

Run `gh pr checks --watch`. On a red check, fix it in the worktree, commit (with its own `SUMMARY.md` entry), push, and watch again.

Done when: the four `test` jobs, `supply-chain` and `ci-gate` are green.

## 5. Report

Your run ends at the open PR; the maintainer reviews and merges (merge commit, never squash or rebase). Report:

- PR URL and check results
- each "Done when" item from the brief, met or not and why
- every deviation from the plan
- for the maintainer, after merging: `gh issue close $ARGUMENTS` (the PR cannot close it) and `git worktree remove <path>`; later stories blocked by this one stay blocked until the issue is closed
