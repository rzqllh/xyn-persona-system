# XYN Persona Agent System — Source Directory Inventory

**Audit Date:** 2026-11-01  
**Auditor:** Xyeena Axazeela (Lead Software Architect & Migration Engineer)  
**Root Scope:** `C:\Users\Hafizh Rizqullah\Documents\Code\_sandbox` and associated locations.

---

## 1. Directory Classification Matrix

| Directory / Package | Classification | Description & Provenance | Consolidation Action |
|---|---|---|---|
| `xyn-persona-system-public-v2.0.0-rc1\XYN-Persona-System-v2.0.0-rc1` | **Authoritative Source** (Personas & Adapters) | Canonical 21 personas (`xyn-01` to `xyn-21`), `roster.json`, adapter generator (`build_adapters.py`), MIT LICENSE, documentation. | Migrated canonical personas to `personas/`, generated adapters to `adapters/`, and tools to `tools/`. |
| `XYN-Gateway-Orchestration-v0.3.4` | **Authoritative Source** (Hermes Integration) | Latest Hermes gateway plugin (`xyn-orchestrator`), guarded PowerShell installers (`Deploy-XYN-Gateway.ps1`, `Finish-XYN-Gateway.ps1`, `Install-XYN-Gateway.ps1`, `Audit-XYN-Gateway.ps1`), 57 unit/mock tests. | Migrated plugin to `integrations/hermes/plugin/`, test contracts to `tests/`, and PowerShell installers to `integrations/hermes/installers/`. C-cli moved the PowerShell scripts to `integrations/hermes/legacy/`. |
| `C:\Users\Hafizh Rizqullah\Documents\Code\_automation\xyn\xyn_orchestration` | **Authoritative Source** (Core Control Plane) | Durable SQLite task ledger (`ledger.py`), parent relay (`relay.py`), recovery controller (`recovery.py`), maker-checker (`makerchecker.py`), approval store (`approval.py`). | Migrated and enhanced into modular `core/` package (`core.evidence`, `core.orchestration`, `core.qa`, `core.governance`). |
| `xyn-persona-system` | **Historical Version** / Staging | Contains historical snapshots `Exports/`, `Preflight/`, and nested `Releases/XYN-Persona-System-v2.0.0-rc1`. | Superseded by public-v2.0.0-rc1. Preserved untouched on disk. |
| `XYN-Gateway-Orchestration-v0.3` | **Historical Version** | Initial gateway plugin release with v0.2 bridge logic. | Superseded by v0.3.4. Preserved untouched on disk. |
| `XYN-Gateway-Orchestration-v0.3.2` | **Historical Version** | Gateway plugin adding deploy and evidence audit scripts. | Superseded by v0.3.4. Preserved untouched on disk. |
| `XYN-Gateway-Orchestration-v0.3.3` | **Historical Version** (Defective Launch) | Attempted `hermes -p xyn-01-xyn` controller invocation which triggered exit code 1 on owner machine. | Superseded by v0.3.4. Preserved untouched on disk; defect captured in regression tests. |
| `XYN-Orchestration-Bridge-v0.1` | **Historical Version** | Early standalone bridge script (`tools/xyn_bridge.py`). | Superseded by v0.3.4 plugin bridge. Preserved untouched on disk. |
| `XYN-Orchestration-Bridge-v0.2` | **Historical Version** | Early parallel execution prototype with `test_v02.py`. | Superseded by v0.3.4 plugin bridge. Preserved untouched on disk. |
| `hermes-xyn-v0.22.5` | **Runtime Dependency** / Staging | Hermes Agent repository on branch `integrate/xyn-hermes-v0.22.5` (worktree linked to `AppData/Local/hermes/hermes-agent`). All index conflicts are resolved (`git ls-files -u` is empty), but merge remains uncommitted with active `MERGE_HEAD` (`bf0203a794a07aac3ff764972ab9087baa4e4f4e`). | **CRITICAL SAFETY BOUNDARY**: Preserved untouched. Not committed, merged, reset, or cleaned. |
| `xyn-audit` | **Historical Analysis** | Contains `skill-overlap.md` (21,926 bytes) analyzing agent skill overlaps. | Preserved untouched on disk. Reference captured in documentation. |
| `xyn-avatar` | **Branded Asset** | Contains `xyn-avatar-v2.png` (1.7 MB). | Preserved untouched on disk. |
| `new-myport-production-qa` | **Unrelated** | Next.js/Supabase/Playwright portfolio application. | Excluded completely from consolidation. |
| `Hermes-Agentic` | **Unrelated / Empty** | Contains single 0-byte file `asd`. | Excluded from consolidation. |

---

## 2. File Duplication and SHA-256 Analysis

### Persona Content Parity
A recursive SHA-256 comparison between `xyn-persona-system\Releases\XYN-Persona-System-v2.0.0-rc1\personas` and `xyn-persona-system-public-v2.0.0-rc1\XYN-Persona-System-v2.0.0-rc1\personas` confirmed **100% byte-for-byte identity across all 21 persona subdirectories**:
- All 21 `SOUL.md` files: IDENTICAL.
- All 21 `STYLE.md` files: IDENTICAL.
- All 21 `ROLE.md` files: IDENTICAL.
- All 21 `PERSONA.json` files: IDENTICAL.

The only differences between the two folders were four additional public release files present in `public-v2.0.0-rc1`:
1. `LICENSE` (`111C138E45AB721555EA7572974131B480546B92C0A914666843D4532954BFCB`) — MIT License.
2. `tests/test_public_release.py` (`951302E860C97B6CC3AEA89D05A8A6B8B550D69D9DCECBCA661CE30CCFD9E38C`).
3. `docs/RELEASE-NOTES-v2.0.0-rc1.md` (`4F5F2705ABEEE01CDCE6B46C3A978A67F1F7466CD4A2F171E66DA6AC4BCFE09C`).
4. Updated public documentation (`GITHUB-PUBLICATION.md`, `LICENSE-DECISION.md`, `PUBLIC-RELEASE-CHECKLIST.md`).

Therefore, `xyn-persona-system-public-v2.0.0-rc1` is the authoritative persona source.

### Gateway Evolution Parity
Progressive comparison of `xyn_bridge.py`:
- `v0.1`: 19,761 bytes (initial single-runner bridge).
- `v0.2`: 23,860 bytes (added concurrent execution).
- `v0.3`: 23,860 bytes (packaged as Hermes plugin).
- `v0.3.2`: 24,034 bytes (added audit evidence integration).
- `v0.3.3`: 32,422 bytes (added recovery and Ritsuka controller context, but introduced `-p xyn-01-xyn`).
- `v0.3.4`: 33,971 bytes (fixed controller launch contract, added Markdown verdict parsing, bounded revision, attribution credits).

`XYN-Gateway-Orchestration-v0.3.4` is the authoritative Hermes gateway integration.
