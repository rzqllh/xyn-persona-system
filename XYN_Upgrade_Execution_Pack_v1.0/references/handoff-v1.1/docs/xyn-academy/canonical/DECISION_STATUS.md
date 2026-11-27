# Decision evidence and boundaries — v1.1

**Scope of labels:** `VERIFIED` means confirmed against supplied files or quoted user messages, not necessarily live runtime. `INFERRED` is a reasoned reading; `UNKNOWN` cannot be proven from supplied materials; `PROPOSED` is unapproved design; `INCOMPLETE` requires more evidence; `BLOCKED` disallows action; `DEFERRED-OWNER` awaits owner choice. No decision is called LOCKED without a verbatim quoted owner statement.

## Owner-quoted decisions (VERIFIED in conversation; scope limited)

| Topic | Exact owner quote / date | Consequence |
|---|---|---|
| Fusion first eight | 2026-11-10: **"ini setuju yg 8"** | Eight substitutions shown to owner accepted; see `source-v4.1/01_Character_Bible/Reconciliation/OWNER_APPROVED_FUSIONS_2026-11-10.md` rows 11–29 for complete 19-swap inventory |
| Fusion four more | 2026-11-10: **"Hitagi - Yukino setuju"**, **"rapthalia lebihsetuju ke bishamon"**, **"nezuko --> yui"**, **"inca --> homura"** | Explicit four swaps, not numerical fusion weights |
| Fusion final seven / exception | 2026-11-10: **"setuju yg 8 pengganti lain kecuali `Touko Aozak`i"** | Seven additional swaps accepted; Touko remains in Miori; Mashiro not substituted |
| Character direction | 2026-11-10: **"Japanese voice=original; adaptasi bahasa Indonesia=adaptive; kedalaman dinamika sosial=expressive; intensitas kelemahan dan konflik karakter=balanced"** | Global voice/social direction only, not individual pronoun register |
| Shared Uniform Base | Earlier project conversation: **"Pilih B — Shared Uniform Base sebagai kontrak outfit XYN Academy."** | Base principle accepted; exact shirt/mark/jacket undecided |
| Runtime-owns-task / free-API-social | 2026-11-10: **"api apapun yg free kita jadikan social llm"** and **"task akti menggunakan suatu llm yg kita punya apapun itu bukan sebuah api yg udah di register di env/config"** | Task inference follows chosen authenticated dispatch runtime; social uses eligible free API; no fixed vendor chosen |

**VERIFIED:** `canonical/APPROVED_FUSION_ROSTER.json` contains 21 trios / 19 substitutions from owner message approvals. **UNKNOWN:** Full external conversation transcript with line-numberable provenance for every historical base trio is not embedded in this ZIP. This ledger is not a license to load the new fusion into runtime TOML.

## Historical project contracts — source evidence, owner quote unavailable in this package

- **VERIFIED existing specification:** 21 persona IDs; Ritsuka (`xyn-01-xyn`) acts as single controller; specialist participation and mandatory Rinne QA as stated in historical TOML and governance docs. **UNKNOWN primary owner quotation** for each original governance rule in this ZIP; do not label as newly owner-LOCKED here.
- **VERIFIED documentation assertion:** Three dorm categories/colors (Astraea Navy/Silver, Hermetica Charcoal/Gold, Valkyrie White/Cobalt), 7/7/7, and Ritsuka's Astraea affiliation are recorded in prior docs. **UNKNOWN owner quote:** not present in supplied audit evidence; see owner question #5. The other 20 placements stay **PROPOSED**.
- **VERIFIED source file content:** historical Source V2 / Runtime Proposal TOMLs and current approved fusion descriptions differ for 17 personas; see `canonical/FUSION_DIVERGENCE_LEDGER.md`.

## PROPOSED and DEFERRED-OWNER, not automatically deployable

- **PROPOSED:** Per-persona voice choices, pronouns, micro-gestures, species, palettes, wardrobe, 2.5D/3D visual strategy, specific provider/database/hosting, emotion mechanics and relationship seed values.
- **DEFERRED-OWNER:** Pronoun/register reconciliation, private owner social chat privacy/retention/provider consent, fusion weight provenance and four replacement percentages, 20 specialist dorm memberships and audit independence optics, source quotes for legacy claims.
- **BLOCKED:** No social-to-task permission escalation; no external free provider sending owner work/source code/CI/keys; no owner private social prompt outbound until affirmative consent; no TOML runtime migration, implementation, installs, AGENTS.md/config/env edits, or repo mutation authorized by this revision.
- **UNKNOWN:** Live CLI invocation capability/AGY/Hermes/Codex auth, actual repo state, provider quotas, third-party code licenses/commit SHAs, live event trust evidence, offline hosting.

**Review starting points:** `canonical/FUSION_WEIGHT_PROVENANCE.md`, `canonical/PRONOUN_REGISTER_DIVERGENCE.md`, `planning/03_OPEN_DECISIONS.md`, `design/06_MEMORY_STATE_AND_EVENT_CONTRACT.md`.
