# Repo root extraction notice — documentation only

**VERIFIED ZIP structure:** Every entry in this v1.1 ZIP starts with `docs/xyn-academy/`. Extract at the **repository root**, not inside `docs/xyn-academy/`.

**Safe manual procedure:** inspect archive paths and repository collisions; only after owner authorizes the repository change run `unzip -n XYN_Living_Academy_Repo_Handoff_v1_1_2026-11-11.zip -d <REPO_ROOT>` (or use an equivalent staging extract followed by reviewed copy). The `-n` option avoids overwriting existing files but may leave stale content; for a controlled update prefer a reviewed diff/PR. This ZIP preparation itself performed no repo writes.

**BLOCKED:** Do not overwrite any repo files without new explicit authorization. No changes to runtime TOML, AGENTS.md, .env, config, dependency or database.

**Historical note:** v1.0 shipped a top-level `README_REPO_DROPIN.txt`; v1.1 places this notice under `docs/xyn-academy/`.
