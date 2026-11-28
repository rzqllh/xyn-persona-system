# Runtime Decisions and `UNSPECIFIED` Audit Log

**Date:** 2026-11-27  
**Generator:** `tools/generators/compile_runtime.py`  
**Source SSoT:** `docs/bible/` (extracted from `subagent-personas-bible.zip` v1.1.0, SHA256 `4F522D0D5FFD6BB26A3C49CD6FEC8C3F7EC86C00E5E6B6990E2601EA2B98E2A5`)

---

## 1. `OWNER-DECIDED` Capabilities (Amendment v1.3 D-3)

**Status:** `OWNER-DECIDED` (supersedes the Phase B least-privilege read-only default).

Per **Amendment v1.3 D-3**, all 21 personas are workspace executors bounded to `<project-root>/**` with `shell:test_only`, `spawn_subagent` restricted to `XYN-01`, and `net:docs_only` granted only where Bible Module 9 explicitly names web/doc lookup tools (`XYN-03`, Fuyuka). The following table records that baseline. [Phase D](#7-phase-d--one-assistant-per-specialist) expands only the delegation rule.

| Persona Scope | Capabilities Emitted | `capabilities_unspecified` | Basis (Owner D-3 + Bible Module 9) |
|---|---|---|---|
| **XYN-01 (Ritsuka)** | `["fs.read", "fs.write:<project-root>/**", "shell:test_only", "net:none", "spawn_subagent"]` | `[]` | Workspace executor + `spawn_subagent` (`xyn_governance.md` §2 & §5 DAG dispatch). Module 9 Evidence Tools (`git log, git diff, test runner internal`) silent on network → `net:none`. |
| **XYN-03 (Fuyuka)** | `["fs.read", "fs.write:<project-root>/**", "shell:test_only", "net:docs_only"]` | `[]` | Workspace executor; Module 9 Evidence Tools explicitly cite `curl, web search API, RFC/Doc reader` → `net:docs_only`. |
| **All Other 19 Specialists (`XYN-02`, `04`–`21`)** | `["fs.read", "fs.write:<project-root>/**", "shell:test_only", "net:none"]` | `[]` | Workspace executor (`fs.write:<project-root>/**`, `shell:test_only`); no `spawn_subagent`; Module 9 Evidence Tools do not explicitly require external web lookup → `net:none`. |

### Borderline Network Tools Where Bible Module 9 Is Silent (Kept `net:none` Pending Owner Confirmation)

Per D-3 ("Kalau bible diam: tetap `none` + jadikan pertanyaan owner, jangan ngarang"), the following 5 specialists name tools in Module 9 that *can* optionally query external registries/endpoints or fetch assets/pages depending on workflow, without Module 9 stating network permission:

1. **`XYN-15` (Sae):** `osv-scanner` (OSV database query in online mode vs local lockfile audit).
2. **`XYN-17` (Fumika):** `Markdown link-checker` (external HTTP link checks vs relative repo link checks).
3. **`XYN-04` (Miori):** `Pencil MCP, Figma schema parser` (remote Figma API / MCP server vs local schema files).
4. **`XYN-10` (Ritsuko):** `Terraform/Tofu plan, Cost calculator CLI` (provider/pricing lookup vs offline IaC lint).
5. **`XYN-13` (Rinne):** `K6 / Artillery load tester` and Fallback `curl/CLI` (local test target loopback vs external HTTP; fallback note says `curl/CLI`, not web search/docs).

All 5 remain `net:none` (`OWNER-DECIDED` baseline) unless owner grants `net:docs_only` / `net:full` at a later gate.

---

## 2. `model_tier` Assignments (Addendum v1.1 #5 & Amendment v1.3 D-2)

Per Addendum v1.1 §5 and **Owner Decision D-2** (`XYN-01`, `XYN-03`, `XYN-04` remain `UNSPECIFIED`):

| `model_tier` | Assigned Personas | Basis |
|---|---|---|
| `reasoning_high` | `XYN-02` (Yukari), `XYN-14` (Reika), `XYN-15` (Sae), `XYN-16` (Kaname) | Explicitly required for all 4 Tier 1 `hard_veto` holders. |
| `coder_standard` | `XYN-05` (Kanade), `XYN-06` (Kotone), `XYN-07` (Hibiki), `XYN-08` (Tamaki), `XYN-09` (Kotoha), `XYN-10` (Ritsuko), `XYN-11` (Tsumugi), `XYN-12` (Mayu), `XYN-13` (Rinne), `XYN-20` (Ayumi), `XYN-21` (Suzune) | Engineering builders, debuggers, integration, QA/chaos, and perf/a11y specialists. |
| `fast_local` | `XYN-17` (Fumika), `XYN-18` (Yuzuki), `XYN-19` (Kiyora) | Documentation, context/ADR ledger, and dead-code cleanup/refactoring roles. |
| **`UNSPECIFIED` (`OWNER-DECIDED D-2`)** | **`XYN-01` (Ritsuka), `XYN-03` (Fuyuka), `XYN-04` (Miori)** | Explicitly preserved as `UNSPECIFIED` per Owner Decision D-2. |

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

## 4. `authority_tier` & `reviewers` Mapping Decisions (D-1 & D-5)

1. **Strict 3-Value `authority_tier` (`OWNER-DECIDED D-1`):**
   - `hard_veto`: `XYN-02`, `XYN-14`, `XYN-15`, `XYN-16` (`xyn_governance.md` §3.1).
   - `domain_block`: `XYN-05`, `XYN-06`, `XYN-08`, `XYN-10`, `XYN-21` (`xyn_governance.md` §3.2).
   - `none`: remaining 12 personas (`XYN-01`, `XYN-03`, `XYN-04`, `XYN-07`, `XYN-09`, `XYN-11`, `XYN-12`, `XYN-13`, `XYN-17`, `XYN-18`, `XYN-19`, `XYN-20`). Per **Owner Decision D-1**, `XYN-13` (Rinne) and `XYN-18` (Yuzuki) stay `authority_tier = "none"` and will enter `core/governance/governance.json` in Phase E as Admission Gate checkers (can issue `BOUNCE`). `B-ISSUE-04` remains `OPEN`; bible untouched.
2. **DAG Reviewers (`reviewers[]`) — `PROVISIONAL` on `XYN-14` (D-5):** Mapped from `xyn_governance.md` §2 & §5.2 instead of the legacy "Rinne reviews all" table. Because §5.2 is silent on who reviews Reika (`XYN-14`) when Reika acts as maker, `XYN-14` carries `"reviewers": ["XYN-15", "XYN-16"]` and **`"reviewers_status": "PROVISIONAL"`** (`CANONICAL` for all other 20 personas) per **Owner Decision D-5**. Re-raise for final owner confirmation at the Phase E gate.
3. **Skill Normalization (`runtime.json` & D-4):** Stripped trailing parenthetical prose from `XYN-01` universal skill `antislop-copywriting (khusus deliverable/laporan/verdict)` → `"antislop-copywriting"` for uniform tool lookup; full wording remains in `persona.runtime.md` and `xyn-orchestrate.contract.md`. Per **Owner Decision D-4**, Character Bible precedence applies: `XYN-03` keeps `["research", "deep-research", "research-synthesis"]` and `XYN-17` keeps `Export Docx/PDF` in `on_demand`.

---

## 5. Open Decisions & Phase Gates Requiring Owner Input

1. **Resolved in Amendment v1.3 (`D-1`..`D-5`):**
   - `D-1`: `XYN-13` & `XYN-18` stay `"none"`; Admission Gate checker in Phase E.
   - `D-2`: `XYN-01`, `XYN-03`, `XYN-04` stay `model_tier = "UNSPECIFIED"`.
   - `D-3`: All 21 personas are workspace executors (`fs.write:<project-root>/**`, `shell:test_only`, `net:docs_only` only on `XYN-03`). The original delegation restriction is superseded in Phase D.
   - `D-4`: Character Bible wins over `xyn_skills_matrix.md`; divergencies logged in `BIBLE-ISSUES.md`.
   - `D-5`: `XYN-14.reviewers = ["XYN-15", "XYN-16"]` marked `PROVISIONAL` until Phase E.
2. **Open Question (from D-3):** Whether any of the 5 borderline `net:` tools (`XYN-15` `osv-scanner`, `XYN-17` `Markdown link-checker`, `XYN-04` `Figma/Pencil MCP`, `XYN-10` `Terraform/Cost CLI`, `XYN-13` `K6/curl` loopback) should receive `net:docs_only` / `net:local` or remain `net:none`.
3. **Deferred to Phase E Owner Gate (from D-5):** Confirm permanent reviewer assignment when `XYN-14` (Reika) is maker (`["XYN-15", "XYN-16"]` vs `["XYN-13", "XYN-15"]` vs another peer).


## 6. Amendment v1.4 §4 — Fuyuka network capability

**Observed.** [Fuyuka's Character Bible, Module 9](../bible/xyn-03_fuyuka_bible.md#module-9-agent-runtime-governance--upstream-skill-fallback) lists this evidence tooling under Layer 2:

> *Evidence Tools:* curl, web search API, RFC/Doc reader. Fallback: Ekstraksi kutipan manual dari file dokumentasi lokal.

Under Amendment v1.4 §4, this supports `XYN-03` declaring `net:docs_only` as an exception to the D-3 `net:none` default. The exception covers documentation and primary-source lookup. Host enforcement is recorded separately in each target's capability matrix.

## 7. Phase D — One assistant per specialist

**OWNER-DECIDED.** At the Phase D gate the owner approved C-build option (a).

> GO phase=D. Gua pilih opsi (a), satu asisten per spesialis dalam batas dispatch yang ada. Gas.

Each specialist receives one assistant slot at depth 2 within its Ritsuka-led dispatch. An assistant consumes one of the existing two support slots and cannot delegate. Ritsuka retains controller delegation under the cap of one lead and two support slots per wave. An assistant who writes an artifact is a maker. Ritsuka assigns an independent checker separately. Host enforcement remains a per-target capability claim. [C-build option (a)](C-BUILD.md#pertanyaan-owner) · [Original assistant discussion](../contract/AMENDMENT-v1.4.md#5-satu-asisten-per-spesialis)

**Observed.** Phase D requires Ritsuka to handle `xyn @<firstname> <task>` as an assignment to one named specialist. The Bible's Mode 1 describes mounting an isolated persona and contains no `@name` invocation. **Proposal.** Keep direct Mode 1 use for internal isolation tests. The owner-facing Phase D flow follows the portable contract.

**Observed.** The three Stage 4 outputs are owner-facing statuses. **Proposal.** Reuse specialists' existing verdicts and artifact references in technical handoffs. Ritsuka explains the grounded result to the owner in natural language. The decision on permanent reviewers when Reika is a maker remains open at Phase E. [Phase D contract](../contract/XYN-PORTABLE-CONTRACT.md#6-phase-d--one-front-door) · [C-build handoff review](C-BUILD.md#handoff-satu-pintu-dan-phase-e)
