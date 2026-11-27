# Source ZIP comparison — v1.0, standalone v4.1, annotated v1.1

**VERIFIED by local Python `zipfile`, SHA-256 and byte equality**, 2026-11-11. No network or repo operations.

| File | SHA-256 |
|---|---|
| Original standalone v4.1 ZIP (`XYN_Academy_Complete_Bible_VisualSpec_21_v4_1_FUSION_DOCS_ONLY_2026-11-10.zip`) | `7390a8ac53d31eaca05f1eb06840e237e988182879f30510ae0ec199882df2ea` |
| Original Living Academy handoff v1.0 ZIP (`XYN_Living_Academy_Repo_Handoff_2026-11-10.zip`) | `8aaf96f3a6327354d354de5d14e1a82d1890da715c0c1aeaaa6ad721ad0f488a` |

**VERIFIED:** Original standalone ZIP has `134` file entries. The v1.0 handoff's `source-v4.1/` had `134` entries; matching paths and **all original file bytes are equal**. Therefore v1.0's original byte-for-byte assertion is now independently substantiated (for these actual available ZIPs, not an external source).

**VERIFIED:** v1.1 `source-v4.1/` contains `135` files. Differences from original source: **129 unchanged, 5 modified documentation files, 1 added README, 0 missing**. Its 42 TOML files remain byte-identical. This is an **annotated copy**, not a pristine byte-for-byte original. Nested source manifest was regenerated as documentation metadata.

Detailed per-file SHA256, original/new comparisons and classifications: `SOURCE_ZIP_FILE_COMPARISON.csv` (**135 rows**).

Reproduce from the ZIPs locally: use `zipfile.ZipFile` to strip the single top-level directory from the standalone source ZIP, compare each file to `docs/xyn-academy/source-v4.1/<relative>` in v1.0 and v1.1, and hash raw bytes with `hashlib.sha256`. The verification program output is in `VERIFICATION_OUTPUT.txt`.
