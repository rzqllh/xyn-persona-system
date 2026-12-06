# Bible Internal Consistency & Code-Gap Audit (`docs/audits/BIBLE-ISSUES.md`)

**Date:** 2026-11-27  
**Scope:** Read-only inspection of extracted bible files in `docs/bible/` (`subagent-personas-bible.zip` v1.1.0 GOLDEN MASTER, 2026-11-16).  
**Policy:** Bible files are strictly read-only. Issues below are logged verbatim from `Observed` text and NOT silently resolved inside the bible.

---

## 1. Internal Discrepancies Within the Bible Pack

### B-ISSUE-01: `XYN-03` Fuyuka `Core External Skills` mismatch (`xyn-03_fuyuka_bible.md` vs `xyn_skills_matrix.md`)
- **Status:** `RESOLVED_IN_RUNTIME` (Owner D-4: Character Bible wins; `xyn_skills_matrix.md` untouched; divergence logged here).
- **Observed in `docs/bible/xyn-03_fuyuka_bible.md` (Module 9):**
  `*Core External Skills:* \`research, deep-research, research-synthesis\``
- **Observed in `docs/bible/xyn_skills_matrix.md` (§2 row XYN-03):**
  `• research • research-synthesis • superior-logic`
- **Impact:** `deep-research` vs `superior-logic`. `compile_runtime.py` follows Owner D-4 / authority order (`Character Bible` > `External Skills` matrix) and emits `["research", "deep-research", "research-synthesis"]`.

### B-ISSUE-02: `XYN-17` Fumika `On-Demand Skills` includes non-skill prose (`Export Docx/PDF`)
- **Status:** `RESOLVED_IN_RUNTIME` (Owner D-4: Character Bible wins; `Export Docx/PDF` remains in `on_demand`; `xyn_skills_matrix.md` untouched; divergence logged here).
- **Observed in `docs/bible/xyn-17_fumika_bible.md` (Module 9):**
  `*On-Demand Skills:* \`cardigan, Export Docx/PDF (Trigger: Saat memproduksi panduan pengguna resmi atau dokumentasi formal arsitektur)\``
- **Observed in `docs/bible/xyn_skills_matrix.md` (§2 row XYN-17):**
  `• cardigan` (no `Export Docx/PDF`).
- **Impact:** `Export Docx/PDF` is kept in `17_xyn_fumika-documenter/runtime.json` `skills.on_demand` per Owner D-4.

### B-ISSUE-03: `XYN-04` Miori Layer 2 Rubric #4 embeds Visual Bible Loadout wording
- **Observed in `docs/bible/xyn-04_miori_bible.md` (Module 9 L115):**
  `4. **Visual SSoT Compliance:** Menjaga konsistensi identitas visual asrama (Astraea, Hermetica, Valkyrie) sesuai Visual Bible v0.4 (3 Loadouts & 4 Camera Presets) tanpa kontaminasi antar-palet.`
- **Observed conflict:** `xyn_governance.md` §1 separates Level 2 Character Bible from Level 3 Visual Bible v0.4, and Amendment v1.2 `B-c` forbids `"Visual Bible"` / `"LOADOUT_"` tokens in compiled runtime files.
- **Handling:** Logged in `RUNTIME-DECISIONS.md` §3.4; `compile_runtime.py` filters the reference phrase to `"sistem token desain kanonikal"` in Miori's runtime output without touching the bible.

### B-ISSUE-04: `xyn_governance.md` §3.1/§3.2 vs §2.3 Blocking Authority Ambiguity for `XYN-13` (Rinne) and `XYN-18` (Yuzuki)
- **Status:** `RESOLVED` (Owner D-1: `authority_tier` stays `"none"`; Admission Gate encoded in `core/governance/governance.json` as gate checker capable of `BOUNCE`; bible untouched).
- **Observed in `xyn_governance.md` §3.1 & §3.2:**
  - Tier 1 Hard Veto lists 4 holders: `Yukari (02)`, `Sae (15)`, `Reika (14)`, `Kaname (16)`.
  - Tier 2 Domain Block lists 5 holders: `Tamaki (08)`, `Kanade (05)`, `Kotone (06)`, `Ritsuko (10)`, `Suzune (21)`.
- **Observed in `xyn_governance.md` §2.3 & Module 9:**
  - §2.3 Admission Gate requires Rinne's (`XYN-13`) QA & Chaos Certificate and Yuzuki's (`XYN-18`) ADR Ledger Confirmation before `PASS-to-Handler`, and `xyn-13_rinne_bible.md` Module 9 lists `Authority Tier: Verification Gatekeeper (QA Certificate Authority)` (`BOUNCE`). `xyn-18_yuzuki_bible.md` lists `Domain Ledger Gatekeeper`.
- **Impact:** Kept as `"none"` in `runtime.json` with exact gatekeeper scope preserved in `veto_or_block_scope`; Admission Gate enforcement will be encoded in Phase E `governance.json`.

### B-ISSUE-05: `xyn_governance.md` §5.2 lacks an explicit reviewer for `XYN-14` (Reika)
- **Status:** `RESOLVED` (Owner Ratification 2026-12-06: `XYN-14.reviewers = ["XYN-15", "XYN-16"]` ratified as `CANONICAL` in `runtime.json`, `governance.json`, and `RUNTIME-DECISIONS.md`).
- **Observed:** §5.2 assigns Reika (`XYN-14`) to audit Stage 2, Ritsuka's Stage 4 Gate, and Stage 6 post-audit, and `xyn_governance.md` §2 forbids self-review. However, no checker is explicitly named when Reika herself produces a deliverable (unlike legacy `AGENTS.md` which assigned `xyn-13-test`, or peer Hard Veto cross-checks).
- **Handling:** Ratified `"reviewers": ["XYN-15", "XYN-16"]` with `"reviewers_status": "CANONICAL"` in `14_xyn_reika-auditor/runtime.json` and `core/governance/governance.json`.

### B-ISSUE-06: Module 9 Boilerplate Mixes Level 3 Visual Loadout Pointers Into All 21 Runtime Sections
- **Observed:** All 21 `xyn-NN_*_bible.md` files include lines L101 (`Visual Bible v0.4 (3 Loadouts & 4 Camera Presets)`) and L102 (`Pemetaan Otomatis Visual Loadout: CAMPUS_DUTY -> LOADOUT_1...`) inside Module 9 (`AGENT RUNTIME`).
- **Handling:** Stripped/filtered deterministically in `compile_runtime.py` per Amendment `B-b`; bible untouched.

---

## 2. Bible vs Repository Code Gaps (To Be Closed in Phases C–E)

| Area | Bible (`docs/bible/xyn_governance.md`) | Current Repo Code (`core/`, `xyn_bridge.py`, `personas/`) | Target Phase |
|---|---|---|---|
| Governance spec vs `.agents/rules/xyn-governance.md` | 25,822 bytes (2-Tier Blocking, 5 Build Chains, 3-Output Contract, Break-Glass, Stage 0/4) | 1,397 bytes stub (6 basic invariants) | Phase C / E |
| Hard Veto, Domain Block, 3-Tier Routing, Break-Glass | Required as binding rules (§3, §5.1) | 0 hits in `core/` and `xyn_bridge.py` (`maker_checker.py` still hardcodes "Rinne reviews all, Reika reviews Rinne") | Phase E |
| `xyn_bridge.py` engine parity | Single governance ruleset | Reimplements routing/verdict/pipeline locally without importing `core/` | Phase E |
| Permissions & capabilities | Tool & domain constraints in prose | `PERSONA.json` has zero tool allowlist, capabilities, or `model_tier` (`runtime.json` closes data side in Phase B; enforcement in C/E) | Phase B / C |
