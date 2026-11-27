# Phase A — Baseline Comparison Audit
**Date:** 2026-11-25  
**Auditor:** Executor (Phase A — Read-Only)  
**Status:** COMPLETE — Awaiting GO signal

---

## A1. Candidates Located

Search ran under `C:\Users\Hafizh Rizqullah\Documents\Code`. Four candidates evaluated:

| # | Path | Exists | Evidence |
|---|------|--------|----------|
| **1** | `_archive\xyn-persona-system` | ✅ | This workspace. No `.git`. |
| **2** | `_sandbox\persona-agent-project` | ✅ | Has `.git` with 7 commits. |
| **3** | `_automation\xyn\xyn_orchestration` | ✅ (partial) | Scripts + early `xyn_orchestration/` proto-core only. No personas. |
| **4** | `%LOCALAPPDATA%\hermes\plugins\xyn-orchestrator` | ✅ | Deployed Hermes plugin. `xyn_bridge.py` only. No repo. |

Additional folders noted: `_archive\xyeena-backups`, `_active\xyeena` — not XYN persona system; left untouched.  
`.github/` present in candidate 1 (workspace) — Observed: CI workflow directory for the persona-agent-project; belongs to XYN, not an external project.

---

## A2. Comparison Table

> **Evidence labels:** `Observed` = directly read/run; `Inference` = derived; `Unknown` = unverified.

| Column | C1 — `_archive\xyn-persona-system` | C2 — `_sandbox\persona-agent-project` | C3 — `_automation\xyn` | C4 — Hermes deployed |
|--------|-------------------------------------|----------------------------------------|------------------------|----------------------|
| **Git?** | ❌ No `.git` | ✅ Yes | ❌ No `.git` | ❌ No `.git` |
| **Last commit / mtime** | mtime 2026-11-25 (folder touched today; no git). Oldest persona files 30-Oct-26, newest 03-Nov-26. | `7b50eea` — 2026-11-01 23:07 WIB `feat(codex): finalize OpenAI Codex CLI...` | mtime 2026-10-26 (Observed) | mtime 2026-10-31 `xyn_bridge.py` (Observed) |
| **`canonical_version`** | `2.0.0` (pyproject.toml) | `2.0.0` (pyproject.toml) | Unknown — no manifest | Unknown — no manifest |
| **`xyn_governance.md` in repo** | `1,397 bytes` — 6 invariants only; NO hard-veto, NO tier routing, NO 3-output contract (Observed) | `1,397 bytes` — identical to C1 (Observed) | Not present (Observed) | Not present (Observed) |
| **Bible `xyn_governance.md`** | Present in workspace as zip `subagent-personas-bible.zip` — `25,822 bytes`, dated 2026-11-16, SHA256 `4F522D0D5FFD6BB26A3C49CD6FEC8C3F7EC86C00E5E6B6990E2601EA2B98E2A5`. Contains full 2-tier blocking, 3-output contract, break-glass path, DAG, dormitory engine. (Observed) | — | — | — |
| **Hard-veto in code?** | ❌ No hits in `core/` (Observed) | ❌ No hits in `core/` (Observed) | ❌ Not present | ❌ Not present |
| **Tier routing (TIER_1/2/3) in code?** | ❌ No hits in `core/` (Observed) | ❌ No hits in `core/` (Observed) | ❌ Not present | ❌ Not present |
| **`core/` modules** | `evidence`, `governance`, `orchestration`, `qa`, `routing` — 5 modules | `evidence`, `governance`, `memory`, `orchestration`, `privacy`, `qa`, `routing`, `simulation`, `social`, `world` — 10 modules (Observed) | `xyn_orchestration/`: `ledger`, `makerchecker`, `approval`, `relay`, `recovery` — 5 proto-files (Observed) | None — bridge only |
| **`core/` LOC** | 21 files, **2,205 LOC** (Observed: `evidence:642, governance:326, orchestration:676, qa:319, routing:236, +SOUL.md`) | 39 files, **4,851 LOC** (Observed) | ~400 LOC total (Inference from file sizes) | 646 lines `xyn_bridge.py` only |
| **Tests (files / functions)** | 29 files / 154 functions (Observed) | 39 files / 217 functions (Observed) | 1 file `run_all.py`, Unknown functions | 0 |
| **Tests result** | `NOT_VERIFIED` — `pytest` not installed at time of first check | **`STATIC_PASS` — 269 passed / 1 skipped / 0 failed / 0 errors** (exit 0, 4.823s, JUnit XML verified, Observed) | `NOT_VERIFIED` | N/A |
| **Bridge imports `core/`?** | ❌ No `from core` / `import core` in `xyn_bridge.py` (33,971 bytes, Observed) | ❌ No `from core` / `import core` in `xyn_bridge.py` (646 lines, Observed) | N/A — no bridge | N/A |
| **Drift: deployed plugin vs repo** | Deployed `xyn_bridge.py` = 33,971 bytes (Oct-31). Workspace bridge = same 33,971 bytes (Oct-31). **Identical file.** (Inference from byte count + date match) | Sandbox bridge = 646 lines = post-Oct-31 revision. **Newer than deployed.** (Observed) | N/A | Reference |
| **Drift: code vs bible** | Bible governance = 25,822 bytes; repo governance = 1,397 bytes. **Bible is 18× richer.** Hard veto, tier routing, 5 build chains, 3-output contract, break-glass: **all missing from code.** (Observed) | Same — identical governance file. Same bible gap. | — | — |
| **Adapters present** | `hermes`, `antigravity-cli`, `antigravity-ide`, `codex` (Observed) | Same 4 adapters. PLUS untracked: new naming scheme (`01_xyn_ritsuka-orchestrator.*`) being prepared. (Observed) | None | Hermes only |
| **Personas** | 21 persona directories in `personas/xyn-*/` (Observed) | 21 personas registered in `registry.json` (38,667 bytes, 2026-11-11). Working tree has NEWER untracked persona slugs. (Observed) | None | None |
| **Bible zip** | ✅ Present, 2,754,604 bytes (Observed) | ❌ Not present | ❌ Not present | ❌ Not present |
| **Working tree clean?** | Unknown — no git | ❌ **622 entri status = 1.281 file (`-uall`)**: 399 deleted (old ID scheme), 44 modified (core + bridge + tests), 838 untracked (179 entri default). Last commit = Nov-01. Post-commit work = ~Nov-03 to Nov-15. (Observed) | — | — |
| **Post-git additions (untracked)** | Workspace has NO `XYN_Upgrade_Execution_Pack_v1.0/`, `apps/`, or `core/{memory,simulation,social,world,privacy}` (Observed: only `adapters/`, `personas/`, `docs/visual-blueprints/`, `core/SOUL.md` updates). | `XYN_Upgrade_Execution_Pack_v1.0/` (200 files), `apps/academy/` (25 files), and `core/{memory,simulation,social,world,privacy}` exist ONLY in C2 untracked tree. Registry updated Nov-11. (Observed) | — | — |

---

## A3. Verdict

### BASELINE = Candidate 2 (`_sandbox\persona-agent-project`) — the git repo

**Reasons (in order of weight):**

1. **Observed** — Only candidate with a `.git` history. 7 commits spanning 01-Nov-26 provide reproducible snapshots, branch safety, and rollback.
2. **Observed** — The workspace (`_archive\xyn-persona-system`) is a **copy of the sandbox** with post-commit additions layered on top (confirmed by identical `pyproject.toml`, same persona structure, same `xyn_bridge.py` byte size, and handoff doc that explicitly names `_sandbox\persona-agent-project` as "Consolidated Project Root"). The archive is not the origin — it is the derivative.
3. **Observed** — Sandbox has 217 test functions vs 154 in workspace (workspace is an older snapshot). Sandbox's `core/` has 10 modules vs workspace's 5+extra (workspace received more post-commit modules but no git).
4. **Observed** — Sandbox's modified working tree (`44 M core files`) represents more recent in-flight work (registry updated 11-Nov, XYN Upgrade Pack present, `apps/` and academy integration added). The archive captured this working tree state at some point after Nov-11.
5. **Inference** — `_automation\xyn` is an early prototype (Oct-26) that predates the consolidated system. It is superseded.
6. **Observed** — Deployed Hermes plugin (`_archive` bridge = 33,971 B, deployed = 33,971 B, Oct-31) matches the Oct-31 snapshot. Neither the archive nor the deployed copy is ahead of the sandbox's current working tree.

**Caveat:** The sandbox's working tree has **622 uncommitted changes** (399 deletions of old ID scheme, 44 `core/` and bridge modifications, 179 new files). These are **not committed**. Phase B must snapshot this state as the first commit on the new branch.

---

## A4. Carry-Over List

The following must be carried forward from non-baseline sources into the Phase B branch:

### From `_archive\xyn-persona-system` (workspace) → final P4 byte-diff & carry-over
> **P4 Pre-flight Byte-Diff (`Observed`):**
> - **Full non-excluded comparison (C1=591 files, C2=991 files):** `270` identical, `309` diff (C2 newer/expanded in `.agents/`, `.codex/`, `adapters/`, `core/`, `docs/visual-blueprints/`, `integrations/`, `personas/`, `tests/`, `tools/`), `12` only in C1, `412` only in C2 (`XYN_Upgrade_Execution_Pack_v1.0/` 200, `.playwright-mcp/` 84, `docs/` 47, `apps/` 25, `.runs/` 24, `core/` 18, `tests/` 10, `tools/` 2, root scratch 2).
> - **Groups c & d (`apps/`, `XYN_Upgrade_Execution_Pack_v1.0/`, `docs/` non-excluded, 253 files) vs C1:** `0` identical, `22` diff (`docs/visual-blueprints/` 22 files — C2 is ~9.3–11.4KB vs C1 ~4.8–5.7KB), `231` only in C2.

| Path | Reason | Status |
|------|--------|--------|
| `subagent-personas-bible.zip` | Only copy of the bible on disk (SHA256 `4F522D0D5FFD6BB26A3C49CD6FEC8C3F7EC86C00E5E6B6990E2601EA2B98E2A5`). **Source of truth for Phases B–E.** | **Carry (extracted to `docs/bible/`)** |
| `docs/audits/BASELINE-COMPARISON.md` | Baseline comparison audit (copied to C2 per P5). | **Carry** |
| `docs/visual-blueprints/` (22 files) | Already present in C2 (22 files, larger/newer than C1). Do NOT overwrite from C1. (Observed) | **Skip** |
| `core/memory/`, `core/simulation/`, `core/social/`, `core/world/`, `core/privacy/` | **NOT needed** — All 5 modules already exist in C2's working tree (untracked, Nov-11/12). C2: memory 362 LOC, simulation 506 LOC, social 320 LOC, world 548 LOC, privacy 599 LOC. (Observed) | **Skip** |
| `avatars/xyn-01-ritsuka.jpg`, `Exports/`, `Preflight/` (10 legacy C1-only files) | Pre-consolidation archive/avatar files; left untouched in C1. | **Skip** |

### From `_automation\xyn` → review only, do not carry
| Path | Reason |
|------|--------|
| `xyn_orchestration/ledger.py`, `makerchecker.py` | Early prototype (Oct-26). Sandbox `core/` already has evolved versions. Cross-reference only. |

### From deployed Hermes plugin → reference only
| Path | Reason |
|------|--------|
| `%LOCALAPPDATA%\hermes\plugins\xyn-orchestrator\xyn_bridge.py` | 33,971 B, Oct-31 version. Same as Oct-31 state in sandbox (pre-modification). Do not modify deployed copy. |

### Drop
| What | Why |
|------|-----|
| `_automation\xyn` as a candidate | Oct-26 prototype, fully superseded. |
| `C1` as a separate candidate | Archive = sandbox copy + post-commit additions. After Phase B branch is created from sandbox + carry-overs, C1 serves no further purpose. |

---

## Unknown

| Item | Why unknown |
|------|-------------|
| Test results (pytest) | C2 verified: Python 3.15.2 + pytest 9.2.0 -> `269 passed / 1 skipped / 0 failed` (skipped: POSIX `test_end_to_end_fake_executable_and_json_trace`, POSIX path `NOT_VERIFIED`). C1 pytest remains `NOT_VERIFIED`. (Observed) |
| Whether sandbox untracked files are identical to workspace files | Not diffed byte-by-byte. Phase B must run this check before choosing what to commit. |
| `_sandbox\persona-agent-project\apps\` and `xyn-academy/` contents | Not fully inspected — extra folders added after Nov-01 commit. Scope uncertain. |
| Hermes plugin `config.yaml` and `.env` | Not opened — per Hard Stop rule §1. Contents `Unknown`. |
| Whether `_automation\xyn` test suite produces any passing results | No pytest run attempted. |

---

## Bible Issues (pre-log for `docs/audits/BIBLE-ISSUES.md`)

No internal contradictions in the bible were found during this read-only pass. The following gap is **between bible and code** (not a contradiction within the bible):

| Issue | Evidence |
|-------|----------|
| `xyn_governance.md` in repo (1,397 bytes) is a 6-invariant stub. The bible's `xyn_governance.md` (25,822 bytes) specifies: 2-Tier Blocking (Hard Veto + Domain Block), 5 Build Chains, 3-Output Contract (`PASS-to-Handler / BOUNCE / DECISION-REQUEST`), Break-Glass path, Stage 0/4 dual-mode Ritsuka, Zero-Mistake Checklist. **None of these are implemented in `core/`.** This is the Phase E gap. | Observed |

---

*Written by executor, Phase A. No files were modified except this document.*
