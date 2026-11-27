# XYN Academy Bible + Visual Spec — v3.0 changelog (from v2.1)

## 1. Fusion (owner decision: follow SOURCE_V2)
- Kanade, Tamaki, Tsumugi, Reika now use the trio from their TOML. Result: 63 slots = 63 unique characters (the 5 duplicated references are gone).
- The v2.1 conflict register file is replaced by `Reconciliation/FUSION_RESOLUTION.md`.
- Catalog is now `ORIGINAL_CHARACTERS_63_SOURCE_PROFILES.md`: 5 new entries (REF-59 to REF-63) marked `NOT_YET_SOURCED`, no URLs.

## 2. Visual data (all PROPOSED)
- 02 Yukari: hair `#28354D`→`#444757`; iris `#859BBB`→`#546781`; hair text; iris text; silhouette; collision guard
- 04 Miori: hair text; collision guard
- 05 Kanade: hair `#7899A8`→`#6DA2B9`; hair text; collision guard; fusion trio → SOURCE_V2
- 06 Kotone: hair `#9C765A`→`#866B3F`; hair text; silhouette
- 07 Hibiki: hair `#B67D60`→`#C16E46`; hair text; silhouette
- 08 Tamaki: hair `#285C60`→`#3A695C`; hair text; silhouette; collision guard; fusion trio → SOURCE_V2
- 10 Ritsuko: hair `#C0A17F`→`#AD8E5D`; hair text; silhouette
- 11 Tsumugi: hair `#2B3F60`→`#313B60`; fusion trio → SOURCE_V2
- 12 Mayu: hair `#443936`→`#5C4A34`; hair text; silhouette; collision guard
- 13 Rinne: hair `#292239`→`#402849`; hair text; silhouette; collision guard; close-up notes
- 14 Reika: iris `#7E9EC2`→`#A4CBE0`; hair text; iris text; silhouette; collision guard; close-up notes; fusion trio → SOURCE_V2
- 15 Sae: hair `#263746`→`#295371`; hair text; silhouette; collision guard
- 17 Fumika: iris `#8FA06D`→`#6F8042`; iris text
- 18 Yuzuki: iris `#C68F56`→`#CA919A`; iris text
- 19 Kiyora: hair `#D9DCE3`→`#B6BAC6`; hair text; silhouette
- 20 Ayumi: hair `#544540`→`#312B26`; iris `#51A8A2`→`#8D7036`; hair text; iris text; silhouette; collision guard; close-up notes
- 21 Suzune: iris `#C8AE76`→`#A2D7D7`; iris text
Details and ΔE numbers: `02_Visual_Design_Spec/QA/UNIQUE_VISUAL_RISKS.md`.

## 3. Documents and formatting
- Archetype lines (21 files) split into proper paragraphs; accessory sentences split into Accessories + Close-up detail notes (21 files); stray double period removed.
- Both START_HERE files, SOURCE_LIMITATIONS, TRACEABILITY.json, ALL_21_VISUAL_SPECS.json, Data JSON (key `canon_fusion_trio_baseline_locked` renamed `fusion_trio`, new `fusion_resolution`), VALIDATION_REPORT and UNIQUE_VISUAL_RISKS updated; MANIFEST_SHA256 regenerated.
- The ambiguous v2.1 validation row ("0 explicit links resolve — PASS") replaced by a real path-resolution check.

## 4. Not changed
- The 21 TOML files (byte-identical, hashes verified), relationship matrix, SHARED_GOVERNANCE, dorm assignments, expressions, outfits, the 63-asset plan.

## 5. Still open
1. Source the 5 new references (REF-59 to REF-63).
2. Re-open the 58 inherited URLs (no network during packaging).
3. Compare the TOMLs with the live checkout.
4. Ratify the 20 specialist dorm assignments.
5. Render a test of the colour changes at 64/96 px before locking visuals.
