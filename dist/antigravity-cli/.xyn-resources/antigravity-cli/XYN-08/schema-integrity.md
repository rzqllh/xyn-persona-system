# Schema integrity

Source rules: [superior database schema method](../upstream/skills/superior-database/references/schema-query-and-index-design.md), plus Supabase Postgres rules [schema-primary-keys](../upstream/skills/supabase-postgres-best-practices/references/schema-primary-keys.md), [schema-data-types](../upstream/skills/supabase-postgres-best-practices/references/schema-data-types.md), [schema-constraints](../upstream/skills/supabase-postgres-best-practices/references/schema-constraints.md). Rules marked **SQLite-verified** were exercised by `tools/harness.py`; rules marked **Postgres** come from the rule files and are not exercised here.

## Keys

| Decision | Default | Why |
|---|---|---|
| Primary key | Integer surrogate (`INTEGER PRIMARY KEY` in SQLite, `bigint generated always as identity` in Postgres) | Stable identity for FKs, upserts, replication. Non-integer/text PKs complicate storage and joins (**SQLite-verified SR010**). |
| Every table has a PK | Always | No PK means no target for FKs, no upsert target, no stable replication row identity (**SQLite-verified SR001**). |
| Natural keys | Keep as `UNIQUE` beside the surrogate if stable and immutable | Letting users mutate a natural key that is also the PK cascades churn. |
| Tenant key | Put tenant id in keys, uniqueness and joins; a globally unique id does not by itself prove tenant authorization | Cross-tenant leakage via missing predicate is a data bug, not only an authz bug (**Postgres**). |

A PK column is implicitly `NOT NULL`. Do not rely on it to make a *separate* unique column non-null.

## Uniqueness and NULLs

`UNIQUE` on a nullable column does **not** guarantee uniqueness for `NULL`: both SQLite and Postgres treat `NULL`s as distinct, so many `NULL`s coexist. If the column is optional but must be unique when present, use a partial unique index (`... WHERE email IS NOT NULL`) and document the intent. **SQLite-verified SR003** flags a unique index or constraint over a nullable column.

- Inline `UNIQUE` and a separate `CREATE UNIQUE INDEX` on the same column are duplicate indexes — keep one (**SQLite-verified SR009/SR003 path**).
- Composite `UNIQUE(a, b)` requires both `a` and `b` to be `NOT NULL` for full uniqueness; the linter lists the nullable members (**SQLite-verified SR003**).

## Data types

| Semantic | Wrong | Right (SQLite) | Right (Postgres) |
|---|---|---|---|
| Identifier | `TEXT`, `REAL` PK | `INTEGER PRIMARY KEY` | `bigint generated always as identity` |
| Timestamp | `TEXT created_at` with '2024-01-15 10:00' | `INTEGER` epoch or `TEXT` ISO-8601 UTC; declare the contract | `timestamptz` (never naive `timestamp`) |
| Boolean / flag | `TEXT is_verified` ('true'/'yes') | `INTEGER NOT NULL CHECK (x IN (0,1))` | `boolean` |
| Money | `REAL`/`FLOAT` | integer cents, or exact decimal stored as `NUMERIC` | `numeric(…)` |
| Enum-like | free `TEXT` | `TEXT … CHECK (col IN (...))` | `text` + `CHECK`, or a native enum type |

`varchar(n)` limits are an artificial constraint unless the domain truly bounds length; `text` compares and indexes the same. **SQLite-verified SR005** (text timestamp) and **SR006** (text boolean) flag the type-vs-name mismatch.

## Constraints as truth

Application-level `if` checks are feedback, not protection: a second service, a batch job, an admin console or a migration script can bypass them. Encode durability terms in storage:

| Invariant | Constraint |
|---|---|
| A value is required | `NOT NULL` |
| A value is one of a closed set | `CHECK (col IN (...))` |
| A reference is valid | `FOREIGN KEY` (+ declared `ON DELETE`) |
| A combination is unique | `UNIQUE (...)` / partial unique index |
| A numeric range holds | `CHECK (col BETWEEN lo AND hi)`, `CHECK (col > 0)` |
| Money non-negative per row | `CHECK (amount >= 0)` |

**SQLite-verified SR007** flags an enum-like `<x>_status` column with no `CHECK`. **SR008** (info) flags a `CHECK` that pins a single value (likely a typo or an under-specified closed domain) or an `OR` chain where `IN (...)` is clearer. Keep cross-aggregate business policy (e.g. "a user may have at most 5 active projects spanning two tables") in the domain owner, not in a web of triggers.

### Foreign-key delete behavior

Every FK states `ON DELETE`:

| Behavior | Use when |
|---|---|
| `CASCADE` | Child cannot outlive parent and no audit/soft-delete requirement applies |
| `RESTRICT` / `NO ACTION` | Parent must not vanish silently; the caller must resolve or reassign |
| `SET NULL` | Relationship is optional and the row survives logically |

An undeclared `ON DELETE` is an implicit `NO ACTION` — the delete path is undefined until it fails in production. **SQLite-verified SR011** flags the omission. The harness proves `ON DELETE CASCADE` removes children and `ON DELETE RESTRICT` blocks the parent delete.

## SQLite vs Postgres

- This reference's *invariant reasoning* applies to both; the *type names* and the linter do not.
- SQLite stores integers as 1-8 byte signed values and other numerics as float/int; use `INTEGER` PK deliberately, not `INT PRIMARY KEY`-on-rowid assumptions carried from another engine.
- Postgres does not auto-index FK columns (**Postgres**, `schema-foreign-key-indexes.md`); SQLite also does not for reads (FK enforcement uses an implicit index only for the *parent* key lookup, not the child column) — index the child column in both (**SQLite-verified SR004** on the declaration; the actual query-path speedup is Postgres/fixture-dependent).

Hand-off: type and identifier choices that change the API shape go to Kotone; pre-existing data that cannot satisfy a new constraint is a backfill problem (see [backfills-and-rollback](backfills-and-rollback.md)).
