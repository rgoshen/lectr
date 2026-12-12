---
name: wave
description: Run every ready story in one lectr v1 wave in parallel, one subagent per story.
type: flow
disableModelInvocation: true
arguments:
  - wave_number
---

Read `.claude/skills/wave/SKILL.md` and execute it for Wave `$wave_number`.

Treat the referenced workflow as authoritative, including its readiness gates, parallel dispatch, branch, PR, CI, and reporting rules. When it requests Claude `general-purpose` agents with model `sonnet`, dispatch the current host's `coder` agents instead and omit unsupported model selection. Keep one agent per ready story and make all dispatch calls in a single message. When telling the user how to rerun workflows, use `/skill:story <issue-number>` and `/skill:wave <wave-number>`.
