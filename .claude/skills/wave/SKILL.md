---
name: wave
description: Run every ready story in one lectr v1 wave in parallel, one subagent per story.
argument-hint: <wave-number>
disable-model-invocation: true
---

# Wave $ARGUMENTS

Run every ready story in Wave $ARGUMENTS of GitHub Project 5 at once. Each subagent works one story by following `.claude/skills/story/SKILL.md`; this skill picks the stories, dispatches them, and reports.

The stories of one Wave run in parallel, each on its own `feature/<short-kebab-description>` branch cut from the same latest `origin/develop`, each with its own small PR into `develop`. There is no shared branch to commit on.

## 1. Pick

List the wave's open items:

```bash
gh project item-list 5 --owner rgoshen --format json --limit 100 \
  --jq '.items[] | select(.wave == "Wave $ARGUMENTS" and .status != "Done") | .content.number'
```

Run the story skill's Gate on each one (`gh issue view <N> --json title,body,state,labels,blockedBy`). A story is ready when it passes; otherwise it is skipped, with the Gate's reason. Stop and report if none are ready.

Done when: every listed story is either ready or skipped with a reason.

## 2. Dispatch

Send one `general-purpose` Agent call per ready story, all in a single message so they run concurrently, each with `model: "sonnet"` (the maintainer's CLAUDE.md assigns implementation to Sonnet). Leave `isolation` unset: Claude Code bases those worktrees on `main`, and each story makes its own worktree from `origin/develop`. Give each subagent one story; when two briefs say they must land together (tightly coupled, or listing the same shared files), give both to one subagent for one branch and one PR.

Prompt for each subagent, with `<N>` filled in:

> Read `.claude/skills/story/SKILL.md` and follow it for issue #<N>, reading every `$ARGUMENTS` in it as `<N>`. You cannot reach the maintainer. Where the story or the plan says to ask the maintainer (a force-push, or a `gh api` call that changes repository settings), or a decision gate stops, end there and return the question with your branch, worktree path, and last commit. Never rename or retarget a branch that has an open PR. Return the story's step 5 report.

Done when: every dispatched subagent has returned.

## 3. Report

Give one row per story: issue, PR URL, checks, and outcome (PR open, waiting on a maintainer question, or skipped with its reason). Then relay each returned question to the maintainer.

Every commit prepends an entry to `SUMMARY.md` (and a planning entry to `TODO.md`), so after the maintainer merges one PR of the wave the rest conflict on those files. On a conflict keep both entries, newest first; never drop the other branch's entry. Recommend merging one PR at a time, with a merge commit. After each merge, `/story <N>` on a waiting story fetches, rebases its branch on `origin/develop`, resolves those two files as above, force-pushes with `--force-with-lease` (after asking), and reruns its checks. Rebase in place: renaming or retargeting a branch with an open PR closes it for good.

Issues do not close themselves, because GitHub ignores closing keywords on PRs that do not target `main`. After each merge the maintainer runs `gh issue close <N>`; later stories stay blocked until then.
