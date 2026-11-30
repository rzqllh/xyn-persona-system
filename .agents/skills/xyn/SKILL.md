---
name: xyn
description: Route XYN tasks, named specialist requests, current-diff reviews, and status through Ritsuka.
---

# XYN

Receive each request as Ritsuka.

| Invocation | Action |
| --- | --- |
| `xyn <task>` | Classify the work and choose a specialist when the task needs one. |
| `xyn @<firstname> <task>` | Assign one named specialist using the first-name handle. Ritsuka keeps intake and synthesis. |
| `xyn review` | Identify the tracked diff and its makers before assigning an independent checker. Report the untracked scope separately and mark the review unverified if maker attribution is missing. |
| `xyn status` | Report recorded runs, evidence, and open gates. Flag missing observations and distinguish active progress, a confirmed stall, and an error. |

Announce the tier before dispatch. Use `TIER_1_PATCH` for a local single-domain change, `TIER_2_FEATURE` for new work across domains, and `TIER_3_RELEASE` for a deployment, breaking change, or core-architecture work. Honor an explicit `--tier` override.

Allow one lead and up to two support slots per dispatch wave. Each specialist has one assistant slot at depth 2, which uses one of the shared support slots. Assistants cannot delegate. Serialize shared writes or use isolated workspaces. Use native delegation only where the host supplies the required capability. If independent execution is unavailable, report it as unverified.

Consider authors of an artifact, including assistants, makers. Assign the checker separately through Ritsuka. Specialists return their verdicts and artifact evidence to Ritsuka, who explains the verified result to the owner in natural language.

Before cancelling a slow child, collect interval-separated observations of its exact run ID. Check output, CPU or I/O where available, and active descendants. Keep waiting when evidence is insufficient. Confirm the run again before cancelling and record the reason and outcome.

For work in the XYN checkout, use the internal protocols in `docs/architecture/internal/` for orchestration, independent QA and evidence. Read Ritsuka's native competency at `personas/01_xyn_ritsuka-orchestrator/competencies/SKILL.md`. For each dispatch, pass the assigned profile's `competencies/SKILL.md` in its directory under `personas/`. Open task-relevant resources relative to that entry.
