# XYN Persona Agent System — Consolidation Map

This document defines the exact source-to-destination mappings, architectural restructuring, and rationale for assembling `persona-agent-project`.

---

## 1. Mapping Matrix

| Source Path | Consolidated Destination | Restructuring & Rationale |
|---|---|---|
| `xyn-persona-system-public-v2.0.0-rc1\XYN-Persona-System-v2.0.0-rc1\personas\` | `persona-agent-project/personas/` | Preserved all 21 canonical persona directories (`xyn-01` to `xyn-21`) with original authored `SOUL.md`, `STYLE.md`, `ROLE.md`, and `PERSONA.json`. |
| `xyn-persona-system-public-v2.0.0-rc1\XYN-Persona-System-v2.0.0-rc1\roster.json` | `persona-agent-project/personas/registry.json` | Renamed and consolidated as canonical persona registry defining metadata, DNA, contributions, and semantic signals. |
| `_automation\xyn\xyn_orchestration\ledger.py` | `persona-agent-project/core/evidence/ledger.py` | Modularized into core evidence engine. Provides SQLite WAL-backed durable task ledger, idempotency keys, and checksum digests. |
| `_automation\xyn\xyn_orchestration\relay.py` | `persona-agent-project/core/orchestration/relay.py` | Modularized into core orchestration engine. Parent-mediated messaging envelopes, secret redaction, and ACK protocol. |
| `_automation\xyn\xyn_orchestration\recovery.py` | `persona-agent-project/core/orchestration/recovery.py` | Modularized into core orchestration engine. Monitoring, timeout detection, side-effect pre-flight checks, and bounded retries. |
| `_automation\xyn\xyn_orchestration\makerchecker.py` | `persona-agent-project/core/qa/maker_checker.py` | Modularized into core QA engine. Maker-checker separation, independent reviewer rationale, and S0/S1 severity gating. |
| `_automation\xyn\xyn_orchestration\approval.py` | `persona-agent-project/core/governance/approval.py` | Modularized into core governance engine. Persistent human approval store with expiry and revocation semantics. |
| `XYN-Gateway-Orchestration-v0.3.4\plugin\xyn-orchestrator\xyn_bridge.py` (routing & synthesis logic) | `persona-agent-project/core/routing/` & `persona-agent-project/core/orchestration/pipeline.py` | Extracted and formalized into Python package: `core.routing.router` (controller routing, prompt construction, JSON repair), `core.orchestration.runner` (runner interface, subprocess execution, failure classifier), and `core.orchestration.pipeline` (end-to-end execution). |
| `XYN-Gateway-Orchestration-v0.3.4\plugin\xyn-orchestrator\` | `persona-agent-project/integrations/hermes/plugin/xyn-orchestrator/` | Preserved self-contained Hermes user plugin (`__init__.py`, `xyn_bridge.py`, `plugin.yaml`, `owner-allowlist.example.json`) for standalone Hermes deployment. |
| `XYN-Gateway-Orchestration-v0.3.4\*.ps1` & `Audit-XYN-Evidence.py` | `integrations/hermes/legacy/` for the PowerShell scripts and `integrations/hermes/installers/` for `Audit-XYN-Evidence.py` | C-cli moved the historical deployment and rollback scripts. The offline evidence auditor keeps its existing path. |
| `xyn-persona-system-public-v2.0.0-rc1\XYN-Persona-System-v2.0.0-rc1\adapters\` | `persona-agent-project/adapters/` | Structured into runtime-specific adapters: `hermes/` (profiles & canonical docs), `antigravity-cli/` (skills & agents), `antigravity-ide/` (rules & instructions), and `codex/` (agents toml). |
| `xyn-persona-system-public-v2.0.0-rc1\XYN-Persona-System-v2.0.0-rc1\tools\build_adapters.py` | `persona-agent-project/tools/generators/build_adapters.py` | Updated adapter compiler to target `persona-agent-project` structure with `--check` parity verification mode. |
| `xyn-persona-system-public-v2.0.0-rc1\XYN-Persona-System-v2.0.0-rc1\tools\make_manifest.py` | `persona-agent-project/tools/generators/make_manifest.py` | Generates project SHA-256 checksums in `manifests/MANIFEST.json`. |
| `xyn-persona-system-public-v2.0.0-rc1\XYN-Persona-System-v2.0.0-rc1\tools\scan_public_release.py` | `persona-agent-project/tools/validators/scan_public_release.py` | Secret preflight scanner verifying no private keys, `.env` files, or credentials exist. |
| `XYN-Gateway-Orchestration-v0.3.4\Audit-XYN-Evidence.py` | `persona-agent-project/tools/validators/audit_evidence.py` | Offline run report verification tool. |
| New persona integrity validator | `persona-agent-project/tools/validators/verify_personas.py` | Validates 21-persona completeness, schema integrity, and identity uniqueness. |
| Tests across all source trees | `persona-agent-project/tests/` | Restructured into 4 distinct categories: `unit/` (63 tests), `integration/` (60 tests), `contract/` (7 tests), `regression/` (4 tests). Total 134 test items. |

---

## 2. Invariants Maintained During Consolidation

1. **Original Character Authored Distinctions:** Not a single word of persona personality, tone, kanji, kana, or DNA was altered or standardized.
2. **Controller Authority:** Ritsuka Xyn (`xyn-01-xyn`) is the sole orchestrator. Controller calls use the existing default Hermes runtime without `-p xyn-01-xyn` (preserving the owner's live main SOUL).
3. **Accountable Domains:** Specialist selection enforces lead + max 2 supporting specialists per dispatch group.
4. **Mandatory Independent QA:** Rinne (`xyn-13-test`) reviews all specialist work. Reika (`xyn-14-aud`) reviews Rinne's work. Self-review is strictly rejected.
5. **Evidence Truth:** Final syntheses cannot claim stronger conclusions than verified evidence supports. Overclaim detector enforces limitation disclosures on hypothetical tasks.
