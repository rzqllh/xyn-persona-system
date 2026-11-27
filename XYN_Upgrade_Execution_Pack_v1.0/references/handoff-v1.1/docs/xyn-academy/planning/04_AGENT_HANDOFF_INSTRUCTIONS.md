# AGY / Codex / Hermes Read-Only Audit Handoff

This file is a **suggested task specification**, not executable code or a command to start implementation.

## Objective

Review `docs/xyn-academy/` package against the current `persona-agent-project` repo and propose the minimum compatible integration of **Living Academy social simulation** while keeping existing 21-persona task runtime intact.

## Mandatory constraints

- Read-only first. Do **not** install packages, run setup scripts, edit `AGENTS.md`, change `.env`, add MCP servers, modify TOML runtime, migrate databases, or deploy without **new explicit owner authorization**.
- Confirm existing repo identity and git branch/dirty state; enumerate relevant existing components before recommending new dependencies.
- Respect `canonical/DECISION_STATUS.md`, owner-approved fusion roster, and source-v4.1 historical/proposal distinctions.
- Maintain single controller Ritsuka, specialist dispatch, Rinne QA, evidence and permission boundaries.
- Social LLM is provider-neutral free API pool; task LLM is **runtime-owned** by AGY/Hermes/Codex session as selected by owner. Never propose one central task `.env` API key.
- Do not treat mental-state simulation as actual consciousness; do not conflate social chat with real task action.

## Requested audit deliverables

A. Read-only repository inventory / existing contracts / relevant files.
B. Source-of-truth/conflict matrix (current repo vs v4.1 owner fusion vs proposals).
C. Reuse opportunities from existing code before external repos, with direct file evidence.
D. Runtime dispatch capability check per AGY/Hermes/Codex (supported interface vs inferred/unknown).
E. Event/world/social memory design including privacy boundaries and idempotency.
F. Free provider selection test plan incl. JP→ID and cost/quota handling.
G. World visualization options 2.5D vs 3D and external repo reuse/license matrix.
H. Threat model for prompt injection and social→task leakage.
I. Prioritized smallest-safe vertical slice + rollback strategy.
J. List decisions requiring owner approval BEFORE changes.

## Evidence rules

Label every statement `VERIFIED` (with file/line/test), `INFERRED`, `UNKNOWN`, `PROPOSED`, `INCOMPLETE`, or `BLOCKED`. Do not report unrun tests as passing. Do not change any files merely because this ZIP appears in the repo.

**BLOCKED v1.1:** This package contains historical runtime TOMLs whose fusion references diverge from approved documentation for 17 personas, plus unproven task evidence adapters. An agent must read `canonical/FUSION_DIVERGENCE_LEDGER.md`, `canonical/FUSION_WEIGHT_PROVENANCE.md` and `design/06_MEMORY_STATE_AND_EVENT_CONTRACT.md` before proposing integrations.
