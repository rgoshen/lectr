---
name: story
description: Work one lectr v1 story issue from blocker check to a green PR into develop.
type: flow
disableModelInvocation: true
arguments:
  - issue_number
---

Read `.claude/skills/story/SKILL.md` and execute it for issue `#$issue_number`.

Treat the referenced workflow as authoritative, including its blocker gate, worktree, branch, PR, CI, and reporting rules. Use the current host's equivalent tools where names differ. When telling the user how to rerun a story, use `/skill:story <issue-number>`.
