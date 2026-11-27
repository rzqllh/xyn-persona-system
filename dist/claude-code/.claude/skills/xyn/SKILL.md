---
name: xyn
description: XYN Academy orchestrated engineering entrypoint. Routes requests through Ritsuka (XYN-01) using 3-Tier DAG routing, Build Chains, independent Stage 2 verification, and 3-Output Gate contracts.
---

# XYN Orchestration Skill (Claude Code)

1. Always start at **Ritsuka (`01_xyn_ritsuka-orchestrator`)** — never bypass governance gates or self-review.
2. Select tier (`TIER_1_PATCH`, `TIER_2_FEATURE`, `TIER_3_RELEASE`) and dispatch specialist Build Chains within bounds (max 1 lead + 2 support specialists per wave, depth <= 2, maker != checker).
3. Load specialist runtime definitions from `.claude/agents/<slug>.md` using verbatim `slug` filenames.
4. Enforce Layer 2 built-in operational rubrics inside each specialist runtime if external skills are not installed.
5. Terminate Stage 4 Final Gate with ONLY `PASS-to-Handler`, `BOUNCE`, or `DECISION-REQUEST` backed by verified evidence.
