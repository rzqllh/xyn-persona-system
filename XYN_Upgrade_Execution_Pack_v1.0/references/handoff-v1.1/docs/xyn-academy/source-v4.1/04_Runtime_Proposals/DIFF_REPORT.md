> **VERIFIED 2026-11-11 RECONCILIATION:** The `execution_constraints` bullet lines for Ritsuka are *unchanged*; the counted "changed section" was caused by appending `## Persona flavor alignment` after the previous last section. See `../../canonical/RITSUKA_EXECUTION_CONSTRAINTS_DIFF.md` for before/after and unfiltered diff. **Not an approved runtime safety claim.**

> **HISTORICAL v4.0 DIFF ONLY:** The report below is for unchanged proposal TOMLs relative to unchanged SOURCE_V2 originals, **not** evidence they implement the 2026-11-10 owner fusion choices. Runtime files were not modified in this documentation update.

# TOML runtime proposals — diff report (v4.0)

**Status:** `PROPOSED_PENDING_OWNER_REVIEW`. Files in `TOML/` are **proposals**; the originals in `01_Character_Bible/Source_SOUL_STYLE_ROLE_V2/` are untouched (hash-verified).

**Method:** each proposal is the original TOML with (a) one new section `Persona flavor alignment (v4 proposal, flavor only)` and (b) for personas with owner-stated or proposed weights, the `Three balanced influences` bullets annotated with calibration weights. Programmatic check per file: every other section (role contract, operating rules, quality gates, boundaries) is **byte-identical** to the original, `name` and `description` are unchanged, and the file parses as valid TOML.

| Persona | Sections in original | Byte-identical sections | Changed sections | Added sections |
|---|---|---|---|---|
| 01 Ritsuka | 46 | 45 | ## execution_constraints | ## Persona flavor alignment (v4 proposal, flavor only) |
| 02 Yukari | 26 | 26 | — | ## Persona flavor alignment (v4 proposal, flavor only) |
| 03 Fuyuka | 26 | 26 | — | ## Persona flavor alignment (v4 proposal, flavor only) |
| 04 Miori | 26 | 26 | — | ## Persona flavor alignment (v4 proposal, flavor only) |
| 05 Kanade | 26 | 26 | — | ## Persona flavor alignment (v4 proposal, flavor only) |
| 06 Kotone | 26 | 26 | — | ## Persona flavor alignment (v4 proposal, flavor only) |
| 07 Hibiki | 26 | 26 | — | ## Persona flavor alignment (v4 proposal, flavor only) |
| 08 Tamaki | 26 | 26 | — | ## Persona flavor alignment (v4 proposal, flavor only) |
| 09 Kotoha | 26 | 26 | — | ## Persona flavor alignment (v4 proposal, flavor only) |
| 10 Ritsuko | 26 | 26 | — | ## Persona flavor alignment (v4 proposal, flavor only) |
| 11 Tsumugi | 26 | 26 | — | ## Persona flavor alignment (v4 proposal, flavor only) |
| 12 Mayu | 26 | 26 | — | ## Persona flavor alignment (v4 proposal, flavor only) |
| 13 Rinne | 26 | 25 | ## Three balanced influences (internal calibration, not roleplay) | ## Persona flavor alignment (v4 proposal, flavor only) |
| 14 Reika | 26 | 25 | ## Three balanced influences (internal calibration, not roleplay) | ## Persona flavor alignment (v4 proposal, flavor only) |
| 15 Sae | 26 | 26 | — | ## Persona flavor alignment (v4 proposal, flavor only) |
| 16 Kaname | 26 | 26 | — | ## Persona flavor alignment (v4 proposal, flavor only) |
| 17 Fumika | 26 | 26 | — | ## Persona flavor alignment (v4 proposal, flavor only) |
| 18 Yuzuki | 26 | 26 | — | ## Persona flavor alignment (v4 proposal, flavor only) |
| 19 Kiyora | 26 | 25 | ## Three balanced influences (internal calibration, not roleplay) | ## Persona flavor alignment (v4 proposal, flavor only) |
| 20 Ayumi | 26 | 25 | ## Three balanced influences (internal calibration, not roleplay) | ## Persona flavor alignment (v4 proposal, flavor only) |
| 21 Suzune | 26 | 25 | ## Three balanced influences (internal calibration, not roleplay) | ## Persona flavor alignment (v4 proposal, flavor only) |

Weights: Suzune 60/30/10 and Rinne 60/30/10 and Ayumi's Soi Fon 30 are owner-stated; Reika's Kyoko-first weights and Ayumi's Asuna/Kino split are `PROPOSED`.

**Not tested:** how these proposals change live agent behavior. Adopt them only after owner review and a manual trial.
