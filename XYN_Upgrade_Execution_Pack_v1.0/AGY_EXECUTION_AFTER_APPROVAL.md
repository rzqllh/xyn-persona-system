# AGY Controlled Upgrade Execution — USE ONLY AFTER SPECIFIC OWNER APPROVAL

**Do not invoke just because the ZIP was uploaded or read.** First get the owner to approve a precisely scoped action/phase and destination.

## Read and reconcile

- `START_HERE.md`, `canonical/OWNER_CANON_21.json`, `contracts/*`, `plans/*`, `schemas/*`.
- Current repository actual code, manifests, test contracts, Git state. Never rely on audit screenshots as runtime evidence.
- Identify which earlier v1.1/v4.1 sections are historical or proposed. Do not overwrite owner-approved 2026-11-11 decisions.

## Phase-by-phase rules

1. Execute **only** the owner-approved gate. For preservation, write exclusively to an approved new isolated destination; avoid `/MIR` and overwrite. Verify source stability and SHA-256, Git HEAD/index/working status and backup restore-readiness.
2. For Git structural repair, maintain a curated change inventory; no `reset --hard`, `clean`, blind stash, blanket commit, or `AGENTS.md` changes.
3. For canon patch, produce exact diff from owner roster and historical IDs, including display name/title/surname separation. Do not infer missing fusion weights or dorm placements.
4. For governance hardening, secure task approval at real call sites and independent QA; never let simulated social text authorize tools.
5. For Social Plane, no provider calls before privacy gate negative tests with mocked transport and explicit approval for outbound calls. Gemini Free is a non-private free inference provider.
6. Implement deterministic world state and event persistence before UI. Reuse existing Python implementation patterns when verified; do not force legacy task ledger into same social trust domain.
7. Implement four-character vertical slice, then visual layer, then grow to 21 only after pass/fail evidence.
8. Report every specialist actually involved, independent Rinne QA result, tests **actually executed**, resulting diffs, commands, and the next approval gate. No worker self-approval.

## Exit conditions

After each phase: changed file inventory, verified tests/QA, no leaked data, rollback path and an explicit STOP. Do not chain automatically into later phases without owner authorization.
