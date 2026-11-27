# Phase B — Runtime Decisions & `UNSPECIFIED` Audit Log

**Date:** 2026-11-27  
**Generator:** `tools/generators/compile_runtime.py`  
**Source SSoT:** `docs/bible/` (extracted from `subagent-personas-bible.zip` v1.1.0, SHA256 `4F522D0D5FFD6BB26A3C49CD6FEC8C3F7EC86C00E5E6B6990E2601EA2B98E2A5`)

---

## 1. `UNSPECIFIED` Capabilities (Least Privilege Defaults — B2 / C1)

The Character Bibles and `xyn_governance.md` define operational responsibilities, evidence tools, and forbidden behaviors, **but do not define filesystem write scopes, shell execution levels, or network access policies** in machine-enforceable terms. Per B2 ("If the bible is silent on a capability, set it to least privilege (read-only) and list it in `docs/audits/RUNTIME-DECISIONS.md` as `UNSPECIFIED`. Do not invent permissions"):

| Persona Scope | Capabilities Emitted | Marked `UNSPECIFIED` (Not Invented) | Basis in Bible |
|---|---|---|---|
| **XYN-01 (Ritsuka)** | `["fs.read", "shell:none", "net:none", "spawn_subagent"]` | `fs.write`, `shell`, `net` | `spawn_subagent` is explicitly grounded in `xyn_governance.md` §2 & §5 DAG dispatch. File write, shell, and network access are silent in bible → defaulted to `shell:none`, `net:none` (read-only). |
| **XYN-02 through XYN-21 (All 20 Specialists)** | `["fs.read", "shell:none", "net:none"]` | `fs.write`, `shell`, `net`, `spawn_subagent` | Bible lists evidence tools (`git diff`, `pytest`, `@playwright/test`, `gitleaks`, etc.) and fallback rules, without formal tool capability/glob grants. Defaulted to least privilege read-only (`fs.read`, `shell:none`, `net:none`). |

*(Note: Phase C adapters and owner review must explicitly approve any non-read-only `fs.write:<glob>`, `shell:test_only|full`, or `net:docs_only|full` promotions per specialist.)*

---

## 2. `model_tier` Assignments (Addendum v1.1 #5)

Per Addendum v1.1 §5, `"model_tier"` prepares `runtime.json` for future hybrid (local + cloud) routing without vendor lock-in:

| `model_tier` | Assigned Personas | Basis |
|---|---|---|
| `reasoning_high` | `XYN-02` (Yukari), `XYN-14` (Reika), `XYN-15` (Sae), `XYN-16` (Kaname) | Explicitly required for all 4 Tier 1 `hard_veto` holders. |
| `coder_standard` | `XYN-05` (Kanade), `XYN-06` (Kotone), `XYN-07` (Hibiki), `XYN-08` (Tamaki), `XYN-09` (Kotoha), `XYN-10` (Ritsuko), `XYN-11` (Tsumugi), `XYN-12` (Mayu), `XYN-13` (Rinne), `XYN-20` (Ayumi), `XYN-21` (Suzune) | Engineering builders, debuggers, integration, QA/chaos, and perf/a11y specialists. |
| `fast_local` | `XYN-17` (Fumika), `XYN-18` (Yuzuki), `XYN-19` (Kiyora) | Documentation, context/ADR ledger, and dead-code cleanup/refactoring roles. |
| **`UNSPECIFIED`** | **`XYN-01` (Ritsuka), `XYN-03` (Fuyuka), `XYN-04` (Miori)** | Addendum v1.1 §5 did not explicitly assign orchestrator, primary-source researcher, or design-system architect. Logged as `UNSPECIFIED` awaiting owner decision (see open questions). |

---

## 3. Module 4 & Module 9 Filtering Decisions (`B-b` & `B3`)

1. **Module 4 Audio/VA Stripping (B2):** Dropped `- **Vocal Timbre & Pitch:**`, `- **Non-Verbal Audio:**`, and `- **Voice Actor Reference (Patokan Tone):**` from all 21 `persona.runtime.md` files and `ritsuka.persona.md`. Preserved `Speech Tempo & Rhythm`, `Diction & Tone`, and `Dialogue Samples`.
2. **Module 9 Authority Hierarchy Rewrite (B-b):** All 21 bibles include `- Hierarki otoritas: \`xyn_governance.md\` > \`Character Bible\` > \`Visual Bible v0.4 (3 Loadouts & 4 Camera Presets)\` > \`External Skills / Rubrics\`.`. In compiled runtime files, this line is rewritten to omit `Visual Bible`:
   ```markdown
     - Hierarki otoritas: `xyn_governance.md` > `Character Bible` > `External Skills / Rubrics`.
   ```
3. **Module 9 Visual Loadout Mapping Drop (B-b):** Dropped `- Pemetaan Otomatis Visual Loadout: \`CAMPUS_DUTY -> LOADOUT_1\`, \`DORM_IDLE -> LOADOUT_2\`, \`INCIDENT_BRANCH / FIELD_DEPLOY -> LOADOUT_3\`.` from all 21 runtime files.
4. **Miori (`XYN-04`) Rubric #4 Visual Bible Sanitization (B-b / B-c):** `docs/bible/xyn-04_miori_bible.md` Module 9 Layer 2 rubric item #4 reads: `Menjaga konsistensi identitas visual asrama (Astraea, Hermetica, Valkyrie) sesuai Visual Bible v0.4 (3 Loadouts & 4 Camera Presets) tanpa kontaminasi antar-palet.` To satisfy `B-c` (zero `"Visual Bible"` token in runtime files) without dropping her design-palette consistency rule, `compile_runtime.py` rewrites `"sesuai Visual Bible v0.4 (3 Loadouts & 4 Camera Presets)"` → `"sesuai sistem token desain kanonikal"`. Bible source remains untouched.
5. **Ritsuka (`XYN-01`) Hermes / Quinella Isolation (B3):**
   - `Quinella` alias from `personas/registry.json` is excluded from `01_xyn_ritsuka-orchestrator/runtime.json["aliases"]` so it exists strictly in the Hermes adapter (`adapters/hermes/main/RITSUKA-HERMES-EXTENSIONS.md`) and legacy `SOUL.md`.
   - `Interfaces`, `Media Output`, `Workspace Access Policy`, `Project Scope`, `Orchestration` (Hermes Kanban), `GitHub Tool Routing`, `Relay Voice Protocol`, `XYN_REMOTE_FIRST_V1`, and `XYN-QUINELLA-CONTROLLER-v1.2.0` were extracted to `adapters/hermes/main/RITSUKA-HERMES-EXTENSIONS.md` and excluded from `ritsuka.persona.md` and `xyn-orchestrate.contract.md`.

---

## 4. `authority_tier` & `reviewers` Mapping Decisions

1. **Strict 3-Value `authority_tier` (`hard_veto` | `domain_block` | `none`):**
   - `hard_veto`: `XYN-02`, `XYN-14`, `XYN-15`, `XYN-16` (`xyn_governance.md` §3.1).
   - `domain_block`: `XYN-05`, `XYN-06`, `XYN-08`, `XYN-10`, `XYN-21` (`xyn_governance.md` §3.2).
   - `none`: remaining 12 personas (`XYN-01`, `XYN-03`, `XYN-04`, `XYN-07`, `XYN-09`, `XYN-11`, `XYN-12`, `XYN-13`, `XYN-17`, `XYN-18`, `XYN-19`, `XYN-20`). Note that `XYN-01` (Final Gatekeeper / Tie-Breaker), `XYN-13` (QA Certificate Authority), and `XYN-18` (Ledger Gatekeeper) hold gate powers in `xyn_governance.md` §2.3 without being classified in §3.1/§3.2; their exact bible scopes remain intact in `veto_or_block_scope` (also logged in `docs/audits/BIBLE-ISSUES.md`).
2. **DAG Reviewers (`reviewers[]`):** Mapped from `xyn_governance.md` §2 & §5.2 instead of the legacy "Rinne reviews all" table. Because §5.2 assigns Reika (`XYN-14`) to audit Ritsuka/Rinne/Sae/Kaname without naming who checks Reika herself, `XYN-14.reviewers` is temporarily mapped to `["XYN-15", "XYN-16"]` (Sae & Kaname, peer Stage 2/3 Hard Veto holders) to prevent self-review until Phase E / owner sign-off.
3. **Skill Normalization (`runtime.json`):** Stripped trailing parenthetical prose from `XYN-01` universal skill `antislop-copywriting (khusus deliverable/laporan/verdict)` → `"antislop-copywriting"` for uniform tool lookup; full wording remains in `persona.runtime.md` and `xyn-orchestrate.contract.md`.

---

## 5. Open Decisions Requiring Owner Input

1. **`authority_tier` for `XYN-13` (Rinne) and `XYN-18` (Yuzuki):** Should they stay `"none"` with mandatory Admission Gate status in Phase E's `governance.json`, or be promoted to `"domain_block"` / `"hard_veto"`?
2. **`model_tier` for `UNSPECIFIED` roles (`XYN-01`, `XYN-03`, `XYN-04`):** Recommended: `XYN-01` = `"reasoning_high"`, `XYN-03` = `"coder_standard"`, `XYN-04` = `"coder_standard"`.
3. **Least-privilege capabilities promotion:** Currently all 21 personas default to `fs.read`, `shell:none`, `net:none` (`+ spawn_subagent` for `XYN-01`). Owner approval needed before Phase C adapter enforcement grants `fs.write:<glob>` / `shell:test_only` to build specialists (`04`–`13`, `17`, `19`, `20`).
