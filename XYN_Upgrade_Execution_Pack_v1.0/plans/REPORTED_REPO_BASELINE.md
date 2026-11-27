# Reported live repository state — AGY outputs, NOT independently verified by this pack

Target `<ROOT>` = user's existing Windows `persona-agent-project` (do not hardcode username into scripts). Branch reported `main`; HEAD `7b50eea962ed6c0c38d77eeecf23c8e7328eb2c9`.

## Previous AGY static reports

- `git status --porcelain`: **399 tracked deletions**, **32 tracked modifications** (23 substantive, 9 with zero visible content diff), **454 individually enumerated untracked files**.
- `git diff --stat`: **422 substantive tracked changes** (399 deletions + 23 substantive modifications).
- `git diff --cached`: reportedly empty.
- Current tree holds numerical slug directories while old stable ID keys remain in `core/routing/roster.py`, `core/governance/catalog.py`, `AGENTS.md`, and Hermes bridge.
- Active registry and generated adapters reportedly agree with one another, but 18/21 approved fusion trios differ from that shared legacy baseline. Registry reportedly has surname `"Xyn"` for 21/21.
- Task/core Python code and SQLite evidence ledger reportedly exist, while social world and 3D UI do not.
- ApprovalStore exists but AGY reported no checks at `runner.py`, `pipeline.py`, or Hermes bridge call sites; code review and actual tests still required.
- Tests NOT RUN; Rinne QA NOT RUN; actual Hermes PATH probe not sufficient to exclude installation elsewhere.

## Audit integrity caveats

Two corrective-audit scripts plus one auxiliary script were created by AGY under its own scratch directory (not under repo) despite strict no-write audit mandate. The agent acknowledged procedural violation. Future read-only commands should be *truly* no-write.

## Preflight inventory conflict

AGY's initial preservation estimate **857 files / 4.42 MB** is internally inconsistent with its own category counts. Do not use as authoritative or size a backup from it. Re-enumerate all physical files, including unchanged tracked and `.git`; verify volume topology (C: vs D: may be partitions of same physical disk).

## No implied repair authorization

These findings permit design and diff proposals only. The preservation destination must be owner-approved and verified independently before writes. Avoid blanket commit or Git reset/clean. Store source audit reports under `evidence/` for provenance, not as verified guarantees.
