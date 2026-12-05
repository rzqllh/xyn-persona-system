# Tamaki competency provenance

The SKILL, WORKFLOW, reference docs (`schema-integrity.md`, `index-and-plan-analysis.md`, `migration-phases.md`, `backfills-and-rollback.md`, `operations.md`) and the `tools/` linter, fixtures and harness are original XYN procedural synthesis. The pinned upstream texts below are integrated byte-exact under `upstream/` as decision-rule references. No upstream code runs at runtime; the tool depends only on the Python standard library and `sqlite3`.

## Pinned upstream sources

Revisions are taken from the repo-root `upstream/sources.lock.json`. Every integrated file is byte-identical to its pinned snapshot (verified by SHA-256 against `upstream/`): **46 skill files + 6 license files, 0 mismatches**.

| Source | Repo | Commit | License (legal file under `upstream/licenses/`) | Files integrated | How Tamaki routes to it |
|---|---|---|---|---|---|
| Supabase Postgres best practices | https://github.com/supabase/agent-skills.git | `c9be0e931b7930f7d02126d04774d904c381e7d7` | MIT (`supabase-agent-skills/LICENSE`, sha256 `b65e575eb4f04a13c187d64e958321298e2ab84d67aa8428819f362056ba292c`) | `upstream/skills/supabase-postgres-best-practices/` (SKILL, CHANGELOG, references/*.md, 36 files) | Wrong/right SQL for schema, indexes, plans, locks, vacuum, partitioning, privileges, RLS; routed per rule in [index-and-plan-analysis.md](index-and-plan-analysis.md) and [operations.md](operations.md) |
| Superior database | https://github.com/KodekaTeam/superior-skills.git | `b600920ec07a4f3f426405882c42f77d5c245ad9` | MIT (`superior-skills/LICENSE`, sha256 `3df07c0cd972317e4afdef8bd7abfffbbf6a50045d1912e6c8c022216d27b303`) | `upstream/skills/superior-database/` (SKILL, 3 references) | Schema/query/index method and backfill sequencing; [schema-integrity](schema-integrity.md), [index-and-plan-analysis](index-and-plan-analysis.md), [backfills-and-rollback](backfills-and-rollback.md). `transactions-and-consistency.md` is routed to Kanade when transaction ownership crosses into services |
| Migration | https://github.com/JuliusBrussee/caveman.git | `a192894723a8f47e7f504c7b5041967ff1f18e55` | Apache-2.0 (`caveman/LICENSE` `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`, `LICENSE-MIT` `5eb826cd03151bcc7cce3f80d40e87733237fedfc6c36d6908aca5fd650a0bdb`, `NOTICE` `20112dc6e62e91da4f03c29fd10cfa41743a9c526389fdf1396c3649c18216fc`, `LICENSING.md` `e36ef7b22766ea22f01bce187f629669e62f2346948435154a295f91bd3c3ff2`) | `upstream/skills/migration/` (SKILL, agents/openai.yaml) | Expand → migrate → verify → contract and rollback paths; [migration-phases.md](migration-phases.md) |
| Superior reliability | https://github.com/KodekaTeam/superior-skills.git | `b600920ec07a4f3f426405882c42f77d5c245ad9` | MIT (same `superior-skills/LICENSE`) | `upstream/skills/superior-reliability/` (SKILL, 3 references) | One routed rule: **verify backups through restoration, not job success** for restore-based rollback; used in [backfills-and-rollback.md](backfills-and-rollback.md) and [SKILL.md](SKILL.md) upstream map. The resilience/degradation reference is shipped for the same source's integrity, not routed by any Tamaki reference |

## Verify the snapshot

From the repo root, recompute and compare SHA-256 for every file (the command used in this build):

```powershell
$repo = (Get-Location).Path
$dest = Join-Path $repo "personas\08_xyn_tamaki-database\competencies\upstream"
foreach ($s in "supabase-postgres-best-practices","superior-database","migration","superior-reliability") {
  $src = Join-Path $repo ("upstream\skills\" + $s)
  Get-ChildItem -Recurse -File $src | ForEach-Object {
    $rel = $_.FullName.Substring($src.Length).TrimStart('\')
    $a = (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash
    $b = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path (Join-Path (Join-Path $dest "skills") $s) $rel)).Hash
    if ($a -ne $b) { "MISMATCH $rel" }
  }
}
```

Representative hashes (identical in both trees): `superior-database/references/safe-migrations-and-backfills.md` `4036aa6703ae0a0ca3f0a7cbae25b4559201d6b8897998c070862357c0de442b`, `supabase-postgres-best-practices/references/schema-foreign-key-indexes.md` `7587713d12a65a212365459b3d39e4717d8a79e4073b10bd62f1054d8192c0dd`, `migration/SKILL.md` `fe7cf96a58b0521130fbb886dab2a326869d6ed0001e0306fd244014ba7a9662`, `superior-reliability/references/recovery-observability-and-operations.md` `abcce23221dfa2239e8f0ae9d64011fdd2c747619b671c0666203be1f6f17ec7`.

## Local tool

`tools/` is original XYN code and runs on SQLite only:

| File | sha256 |
|---|---|
| `tools/schema_review.py` | `7a21e7188a8b885ecdbd69cad1cc7542ea7c7f00a51ff7e0aef610f52ba090bc` |
| `tools/harness.py` | `458c1e13c342e282314e4a7c812a0b66ac54dec47245c6b22c6417a29b624a60` |
| `tools/fixtures/defective_schema.sql` | `870322a2313d73bed735708ed59ad5db565bd11c3e71c42489d4eda82e26b13c` |
| `tools/fixtures/clean_schema.sql` | `2eefb9994830a5e232a71b134179f914035e919cabd9253288d7b3580661d1d1` |

It declares its limits in [tools/README.md](tools/README.md) and is exercised by the harness (clean schema loads and enforces constraints; defective schema is rejected with the expected rule ids).

## Considered and not integrated

- `superior-reliability` references `objectives-and-risk-model.md` and `resilience-and-graceful-degradation.md` are shipped as part of the byte-exact skill but no Tamaki reference routes to them; the only routed decision is restore-verified backups (`recovery-observability-and-operations.md`).
- `superior-logic`, `superior-performance`, `superior-debugging`, `superior-api-security`, `xyeena-*`: borrowed as method only through XYN governance and handoff; their bodies are not shipped because Kanade, Suzune, Mayu and Sae own those domains and shipping them here would duplicate ownership.
- `Squawk` and PostgreSQL documentation source (referenced in earlier metadata) are not integrated; they are upstream references outside the `upstream/` snapshot and no body is shipped.

## Portable runtime selection

The portable generator retains the root `upstream/` tree for maintenance and copies only the upstream method files explicitly routed by this competency, their linked Markdown references within the same skill, and the source license attribution. These selected resources are byte-identical to the central snapshot. The remaining competency-local upstream tree is maintenance provenance and is not bundled.
