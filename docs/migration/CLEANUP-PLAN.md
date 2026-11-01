# XYN Persona Agent System — Workspace Cleanup Proposal

> [!CAUTION]
> **NO AUTOMATIC CLEANUP PERFORMED.**  
> In accordance with critical safety boundaries, **no existing directories or files have been deleted, moved, modified, or cleaned.** All historical directories remain 100% intact on disk. This cleanup plan is a proposal requiring **explicit human owner approval** prior to execution.

---

## 1. Directory Disposal Recommendation Matrix

| Directory | Classification | Current State | Proposed Action (Upon Owner Approval) | Retention Justification |
|---|---|---|---|---|
| `XYN-Orchestration-Bridge-v0.1` | Historical Version | Obsolete early prototype | **Archive / Delete** | All capabilities superseded by `core/` and `integrations/hermes/`. |
| `XYN-Orchestration-Bridge-v0.2` | Historical Version | Obsolete parallel prototype | **Archive / Delete** | All concurrency tests and contracts consolidated in `persona-agent-project`. |
| `XYN-Gateway-Orchestration-v0.3` | Historical Version | Superseded gateway plugin | **Archive / Delete** | Superseded by v0.3.4. |
| `XYN-Gateway-Orchestration-v0.3.2` | Historical Version | Superseded gateway plugin | **Archive / Delete** | Superseded by v0.3.4. |
| `XYN-Gateway-Orchestration-v0.3.3` | Historical Version (Defective) | Broken `-p xyn-01-xyn` controller call | **Archive / Delete** | Defect is documented and covered by regression tests in `tests/regression/`. |
| `xyn-persona-system` | Historical Staging | Contains staging exports and preflight | **Archive to zip / Move to backup** | Contains historical logs from 2026-10-30. Can be compressed to single archive. |
| `XYN-Gateway-Orchestration-v0.3.4` | Historical Deployed Reference | Currently deployed on Windows gateway | **RETAIN AS FALLBACK** | Do not delete until owner completes live acceptance of `persona-agent-project` and runs `/xyn status` on Telegram gateway. |
| `xyn-persona-system-public-v2.0.0-rc1` | Authoritative Source (Pre-consolidation) | Release candidate baseline | **RETAIN UNTIL TAG** | Retain until `persona-agent-project` is committed and tagged in version control. |
| `hermes-xyn-v0.22.5` | Git Worktree / Active Merge | 4,690 modified files, active merge conflicts | **NEVER TOUCH / RETAIN** | Active Hermes engine worktree. Must not be modified or deleted without explicit owner instructions. |
| `new-myport-production-qa` | Unrelated Project | Active portfolio QA workspace | **RETAIN** | Completely separate project; do not modify or touch. |
| `Hermes-Agentic` | Empty Artifact | Contains single 0-byte file `asd` | **Delete** | Empty artifact with no functional code. |
| `xyn-avatar` | Asset Directory | Contains `xyn-avatar-v2.png` | **RETAIN** | High-resolution brand avatar asset. |
| `xyn-audit` | Historical Analysis | Contains `skill-overlap.md` | **RETAIN / ARCHIVE** | Reference documentation on agent skill taxonomy. |

---

## 2. Safe Execution Sequence (When Approved)

When the owner authorizes workspace cleanup, execute in this order:

### Step 1: Create Backup Archive
```powershell
$archivePath = "$HOME\Documents\Code\_sandbox\xyn_historical_archive_$(Get-Date -Format 'yyyyMMdd').zip"
Compress-Archive -Path @(
    "XYN-Orchestration-Bridge-v0.1",
    "XYN-Orchestration-Bridge-v0.2",
    "XYN-Gateway-Orchestration-v0.3",
    "XYN-Gateway-Orchestration-v0.3.2",
    "XYN-Gateway-Orchestration-v0.3.3",
    "xyn-persona-system"
) -DestinationPath $archivePath
```

### Step 2: Remove Archived Historical Folders
Only remove the 6 archived directories after verifying the zip archive integrity:
```powershell
Remove-Item -Recurse -Force @(
    "XYN-Orchestration-Bridge-v0.1",
    "XYN-Orchestration-Bridge-v0.2",
    "XYN-Gateway-Orchestration-v0.3",
    "XYN-Gateway-Orchestration-v0.3.2",
    "XYN-Gateway-Orchestration-v0.3.3",
    "xyn-persona-system"
)
```

### Step 3: Retain Active Fallbacks
Keep `XYN-Gateway-Orchestration-v0.3.4`, `xyn-persona-system-public-v2.0.0-rc1`, and `hermes-xyn-v0.22.5` untouched.
