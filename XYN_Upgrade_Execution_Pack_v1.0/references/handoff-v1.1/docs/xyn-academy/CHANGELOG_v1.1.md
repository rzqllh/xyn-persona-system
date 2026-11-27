# CHANGELOG — XYN Living Academy documentation handoff v1.1 (2026-11-11)

**VERIFIED scope:** Revised only paths inside `docs/xyn-academy/` in an isolated staging tree; no local owner repo, source TOML, runtime proposal TOML, `.env`, `AGENTS.md`, deployment, database, dependency, implementation code or image changed. Source-v4.1 **documentation files** are annotated; their 42 TOML files remain unchanged (see SHA256 CSV).

**DISPUTED:** None of the 12 reviewer findings are rejected. **VERIFIED nuance for P0-1:** original six Ritsuka execution constraint rules were not rewritten; new content appended under a new heading caused historical report to count a changed section. Full diff is attached.

| Finding | Disposition | Revised files (relative to docs/xyn-academy) | Evidence / limits |
|---|---|---|---|
| P0-1 | **FIXED** | `canonical/FUSION_DIVERGENCE_LEDGER.md; canonical/RITSUKA_EXECUTION_CONSTRAINTS_DIFF.md; canonical/CONTROLLER_ALIAS_TABLE.md; source-v4.1/.../Source_SOUL_STYLE_ROLE_V2/README.md; source-v4.1/04_Runtime_Proposals/{README.md,DIFF_REPORT.md}` | 21 extracted trios; 17 mismatches; Ritsuka 6 constraints identical, complete added-heading diff included; no TOML edits |
| P0-2 | **FIXED + DEFERRED-OWNER consent** | `design/{03_SOCIAL_LLM_GATEWAY.md,05_WORLD_DORM_AND_UX.md,08_SECURITY_PRIVACY_AND_GOVERNANCE.md}; planning/03_OPEN_DECISIONS.md` | WORK_PRIVATE never outbound; OWNER_SOCIAL_PRIVATE blocked pending provider and retention consent |
| P0-3 | **FIXED documentation + BLOCKED runtime proof** | `design/{04_TASK_RUNTIME_DISPATCH.md,06_MEMORY_STATE_AND_EVENT_CONTRACT.md}` | unsigned evidence_ref replaces signed claim; per-runtime UNKNOWN evidence table |
| P1-1 | **FIXED** | `design/{04_TASK_RUNTIME_DISPATCH.md,05_WORLD_DORM_AND_UX.md,06_MEMORY_STATE_AND_EVENT_CONTRACT.md}` | one 7-value task status enum and historic mapping; status field unified |
| P1-2 | **FIXED provenance + DEFERRED-OWNER numeric** | `canonical/FUSION_WEIGHT_PROVENANCE.md; source-v4.1/01_Character_Bible/Reconciliation/FUSION_WEIGHTS.md; planning/03_OPEN_DECISIONS.md` | source contradictory claims reconciled to PROPOSED without primary quote; 4 substitutions TBD |
| P1-3 | **FIXED** | `canonical/APPROVED_FUSION_ROSTER.json` | fusion_status and dorm_status distinct; 20 dorm memberships proposed |
| P1-4 | **DEFERRED-OWNER** | `planning/03_OPEN_DECISIONS.md` | documented 3 QA/audit/security dorm cluster and alternative controlled 7/7/7 swap |
| P1-5 | **FIXED ledger + DEFERRED-OWNER selection** | `canonical/PRONOUN_REGISTER_DIVERGENCE.md; design/07_VISUAL_PERSONA_AND_VOICE.md` | 21×3 proposed register matrix; source TOML conflict marked |
| P1-6 | **FIXED** | `evidence/SOURCE_ZIP_FILE_COMPARISON.csv; evidence/SOURCE_ZIP_COMPARISON_REPORT.md; README_FIRST.md` | source ZIP hashes, 135 per-file compare rows and original 134/134 byte equal |
| P2-1 | **FIXED** | `README_FIRST.md; README_REPO_DROPIN.txt (moved inside docs/xyn-academy/)` | all ZIP paths now docs/xyn-academy/; extraction command targets repo root |
| P2-2 | **FIXED labeling, UNKNOWN external canon** | `source-v4.1/01_Character_Bible/Reference_Canon/ORIGINAL_CHARACTERS_63_SOURCE_PROFILES.md` | 82 explicit active flags: 63 true,19 false; updated date; unsourced warning |
| P2-3 | **FIXED documentation + DEFERRED-OWNER thresholds** | `planning/{02_TEST_AND_ACCEPTANCE_MATRIX.md,03_OPEN_DECISIONS.md}; research/{REUSE_LANDSCAPE.md,RESEARCH_SOURCES.md}; design/05_WORLD_DORM_AND_UX.md` | Python inference labeled; TBD-owner thresholds; no ranking/commit/license claim; Tilework warning; formalized wording |

## Acceptance and remaining blocks

- **VERIFIED static/document checks:** see `evidence/VERIFICATION_OUTPUT.txt`, exact commands, file counts, source comparison, archive manifest results and unchanged TOML hashes. No live system tests included.
- **DEFERRED-OWNER:** Consent and retention for private social chat; numeric weight provenance and four pending references; pronoun/voice register conflicts; dorm placements vs independent QA/audit optics; missing direct owner quotes for historical dorm/controller decisions. Listed as exactly five questions in `planning/03_OPEN_DECISIONS.md`.
- **BLOCKED:** Social private chat external routing without owner consent; any TOML activation or runtime adapter implementation; `completed_verified` claims without verified runtime evidence; any repo writes without new authorization.
- **UNKNOWN:** Current contents of local Windows repo; current provider terms and live capacity; runtime adapter event authenticity; actual Japanese voice consistency; franchise/reference external canon details; third-party license and commit audits.
