# XYN Persona Agent System — Acceptance Matrix & Verification Audit

**Audit Date:** 2026-12-07
**Environment:** Windows 11 + Ubuntu GitHub Actions CI, Python 3.13.13 (CI 3.10–3.13), Node.js 24.22.1 (CI 20, 22), Codex CLI 0.173.0
**Branch / Baseline:** `main` (`8ce18ca` + Track 3 Native Competency Acceptance closure)

---

## 1. Core Repository & Native Acceptance Criteria Matrix (`100% PASSED`)

| Category | Requirement | Verification Method / Command | Status | Evidence / Test Module |
|---|---|---|---|---|
| **1. Personas** | All 21 canonical personas complete with `SOUL`, `STYLE`, `ROLE`, `PERSONA.json`, `competencies/` | `python tools/validators/verify_personas.py` | **PASSED** | 21/21 complete; `tests/unit/test_personas_unit.py` |
| **2. Adapters & Runtime** | 5,794 deterministic adapters compiled across 8 targets + 46 runtime artifacts within token budgets | `build_adapters.py --check`, `compile_runtime.py --check`, `compile_governance.py --check`, `verify_portable.py`, `verify_runtime.py` | **PASSED** | 0 drift, 0 leaks, all runtime & single-file token budgets green |
| **3. Routing & Concurrency** | Ritsuka bounded dispatch (1 lead + <=2 support), JSON repair, serialized QA | Automated unit & integration suites | **PASSED** | `tests/unit/test_routing_unit.py`, `tests/integration/test_parallel_execution.py` |
| **4. QA & Evidence Engine** | Maker-checker separation (`XYN-13` primary, `XYN-14` when `XYN-13` is maker, `["XYN-15","XYN-16"]` for `XYN-14`), SQLite ledger, overclaim check | Automated unit & integration suites | **PASSED** | `tests/unit/test_maker_checker_unit.py`, `tests/unit/test_dispatch_gate.py`, `tests/integration/test_audit_evidence.py` |
| **5. Security & Manifest** | Zero secrets, zero hardcoded user paths, fail-closed `AcademyBridge` (`owner_consent_active=False`), full SHA-256 integrity | `scan_public_release.py` & `make_manifest.py --check` | **PASSED** | 10,200+ source files scanned; 0 credentials; 0 manifest drift |
| **6. Universal `npx` & Python Installers** | Zero-dep Node `>=18` CLI (12 official targets), strict `detect`, hard-protected 11 `PROTECTED_USER_FILES`, `codex` vs `antigravity-cli` skill isolation, `GLOSSARY.md` parity | `node --test tests/cli/test_npx_installer.mjs`, `npm pack --dry-run`, `node bin/xyn.mjs doctor --scope user` | **PASSED** | 12/12 Node CLI tests passing; user `doctor` EXIT=0; `tests/contract/test_ccli_install_matrix.py` passing |
| **7. Native Live Codex CLI (21/21)** | All 21 canonical personas executed natively via `codex exec --json` (`spawn_agent`) with `SKILL.md` read proofs & independent Maker-Checker QA | `python -m xyn verify-dispatch ... --phase w29 --phase w30 --phase w31` & `tools/validators/audit_evidence.py` | **PASSED** | `verdict: "PASS"` across all 21 personas; 21/21 `EVIDENCE_CONSISTENT`; [2026-12-07-codex-21-receipts.json](native-competency/2026-12-07-codex-21-receipts.json) |
| **8. Automated Test Suite & CI** | Full Python pytest suite (0 failed, 0 skipped locally) + GitHub Actions CI (`validate` Python 3.10–3.13 + `validate-node` Node 20, 22) | `py -3.13 -m pytest -q -rs` & `.github/workflows/ci.yml` | **PASSED** | Local pytest 0 failed / 0 skipped; GitHub Actions green |

---

## 2. Optional External Connectors / Manual GUI Probes (Out-of-Repo-Scope)

The following external-credential or desktop-GUI checks are intentionally excluded from automated repository gates and remain manual owner-triggered probes:

| Component | Prerequisite | Boundary |
|---|---|---|
| `LiveGeminiTransport` (`apps/academy`) | `GEMINI_API_KEY` + explicit `owner_consent_active=True` | Fail-closed by default in repo tests (`MockGeminiTransport` covered automatically). |
| Hermes Live Telegram DM (`/xyn status`) | `TELEGRAM_BOT_TOKEN` + live gateway process | Detached plugin bridge & safe-staging covered cleanly offline. |
| Antigravity IDE Desktop GUI E2E | Interactive Antigravity IDE desktop application window | Workspace `.agents/rules` discovery, parity, and `doctor` checks pass cleanly. |
