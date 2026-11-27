# XYN Academy — v4.0 historical visual QA + 2026-11-10 fusion documentary validation

**Method:** programmatic checks on the output files; not independent QA, no rendering, no live runtime test, no web re-verification (no network).

| Check | Actual result | Status |
|---|---|---|
| Hair HEX separation | closest Sae–Kaname ΔE 18.4; pairs below 14: 0 | PASS |
| Hair separation inside one dorm | Astraea 18.7, Hermetica 20.2, Valkyrie 26.5 (threshold 15) | PASS |
| Hair vs own dorm coat colour | lowest Kiyora ΔE 22.0 (threshold 17 dark dorms, 22 white) | PASS |
| Iris HEX separation | closest Kotone–Tsumugi ΔE 10.4 (threshold 10) | PASS |
| Skin diversity | deep skin (L<56): Suzune, Kotone, Kotoha across 3 dorms; L range 33–93 (v3 was 74–90) | PASS |
| Hex validity | all hex fields match #RRGGBB | PASS |
| Fusion weights (historical v4.0) | 5 personas with weights, all sum to 100 **BEFORE** owner swaps | HISTORICAL ONLY |
| Active fusion weights (2026-11-10) | Rinne, Reika, Kiyora, Ayumi have replacement-reference percentages **TBD**; do not transfer old shares | PENDING_OWNER_WEIGHT_DECISION |
| Alignment sheets | 21/21 bible files have section 10 and 21/21 Data JSON have the v4 block | PASS |
| Adult-coded statement | 21/21 visual files state adult-coded | PASS |
| TOML proposals | 21/21 parse as TOML; originals untouched; see DIFF_REPORT | PASS |
| Source TOML hashes | 21/21 match the hash recorded in each persona file | PASS |
| Internal path references | unresolved: 0 [] | PASS |
| Legacy / banned tokens | occurrences: 0 | PASS |
| Manifest | SHA256 of every file except the manifest, regenerated at packaging | PASS |

## Not verified
| Item | Status |
|---|---|
| Visual HEX and species designs | numerically checked only; NOT rendered |
| TOML proposals in a live agent | NOT_TESTED |
| 58 inherited reference URLs | NOT_REVERIFIED |
| 5 new reference characters | NOT_YET_SOURCED |
| Specialist dorm assignments | PROPOSED |

**Verdict:** `ALIGNED_DATASET_FOR_OWNER_REVIEW`. Do not label canon-locked before the open items in `CHANGELOG_v4.md` are resolved.

## Fusion-document-only checks (2026-11-10)

- 19 owner-approved slot replacements across 17 personas; unchanged 4 personas. Miori retains Touko Aozaki.
- 21 × 3 = 63 active fusion slots; 63 unique reference characters; TOMLs not modified.
- 17 Character Bible + 17 individual Visual MD + 17 Data JSON + ALL_21 + TRACEABILITY synchronized; `OWNER_APPROVED_FUSIONS_2026-11-10.md` is authoritative.
- New franchise/reference facts NOT source verified; image generation NOT RUN; source v2/runtime TOML fusion mismatch is an intended documented constraint, **not** a PASS.
- Earlier v4.0 internal path audit claim must not be used as evidence the current links were fixed; the present edit does not tackle existing path issues.
