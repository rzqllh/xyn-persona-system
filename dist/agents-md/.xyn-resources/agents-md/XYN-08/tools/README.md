# schema_review - static DDL linter and harness

Runnable, stdlib-only checks for SQLite-backed DDL. Python standard library plus the bundled `sqlite3` module; no network, no third-party packages, no files written outside a temporary in-memory database. Declared engine: **SQLite** (the version is printed in the output line).

## Run

```text
py -3.13 schema_review.py FILE [FILE ...]               # human-readable findings
py -3.13 schema_review.py FILE --json                   # machine-readable findings + summary
py -3.13 schema_review.py FILE --threshold WARN         # hide INFO
py -3.13 harness.py                                     # run every check, exit 0 only if all pass
py -3.13 harness.py clean_builds                        # run one check
```

Exit codes for `schema_review.py`: `0` no ERROR findings, `1` at least one ERROR, `2` a file could not be read or SQLite rejected the DDL. WARN/INFO alone do not fail the run.

## What it does

1. Reads each DDL file, splits it into statements (comment/string aware), and loads them into an in-memory SQLite database. SQLite validates syntax and FK targets; a file that SQLite rejects is reported as exit `2`, not linted on a guess.
2. Parses `CREATE TABLE` and `CREATE INDEX` (plain column keys; expression indexes are reported `SR100` and skipped) and applies the rules below.
3. Prints every finding as `SEVERITY RULE  file:line [table.column]  message`, sorted by file/line.

## Rules

| ID | Severity | Detects | Why it matters |
|---|---|---|---|
| SR001 | ERROR | Table with no `PRIMARY KEY` | No FK target, upsert key or stable replication identity |
| SR003 | ERROR | `UNIQUE` / unique index over a nullable column | NULLs compare as distinct, so uniqueness does not hold |
| SR004 | ERROR | FK column with no index whose leading column is it | FK checks and cascades scan the child table |
| SR005 | ERROR | Text column whose name suggests a timestamp (`*_at`, `date*`, `time*`, `*_ts`) | Time as unconstrained text sorts wrong and loses timezone |
| SR006 | ERROR | Text column whose name suggests a boolean (`is_*`, `has_*`, `*_flag`, `*_active`) | Boolean as text invites 'yes'/'true'/'1' drift |
| SR007 | ERROR | Enum-like `<x>_status` (x not generic) with no `CHECK` | A typo becomes stored state |
| SR008 | INFO | `CHECK` that pins a single value, or an `OR` chain where `IN (...)` is clearer | Likely under-specified domain / copy-paste risk |
| SR009 | WARN | Duplicate index (same columns, uniqueness, predicate) or duplicate `UNIQUE` on one column | Pure write/storage cost |
| SR010 | WARN | Primary key with a non-integer type (`REAL`, `TEXT`, `NUMERIC`, …) | SQLite rowid-keyed storage wants `INTEGER PRIMARY KEY` |
| SR011 | WARN | FK with no `ON DELETE` behaviour | The delete path is implicit (`NO ACTION`) |
| SR012 | WARN | Composite index whose leading column also appears in a `CHECK` | Low-cardinality flag column as first key; use partial/selective order |
| SR013 | INFO | Index that is a leading-column prefix of a longer index | The longer index already serves those scans |
| SR100 | INFO | Expression index (key columns not plain) | Static checks skipped for that index |

## Fixtures and harness

- `fixtures/defective_schema.sql` — loads in SQLite, plants one defect per rule (SR001, SR003, SR004, SR005, SR006, SR007, SR008, SR009, SR011, SR012, SR013). The linter reports **8 ERROR / 3 WARN / 2 INFO** and exits `1`.
- `fixtures/clean_schema.sql` — every inventoried defect fixed; the linter reports **0 findings** and exits `0`.
- `harness.py` checks: (a) the clean DDL loads in an in-memory SQLite DB with `PRAGMA foreign_keys=ON`, no FK violations, `CHECK` and FK reject bad rows, `ON DELETE CASCADE` removes children and `ON DELETE RESTRICT` blocks the parent delete; (b) the clean DDL lints silent; (c) the defective DDL is rejected with every expected rule id.

The harness runs `schema_review.py` as a subprocess with `PYTHONDONTWRITEBYTECODE=1`, so it also tests the real CLI contract (exit codes, `--json`).

## Limits (read before trusting a result)

This is **SQLite-only evidence**. It proves, for SQLite:

- DDL syntax and FK targets load;
- declared `CHECK`/`FK`/`NOT NULL` behave as written on the rows the harness inserts;
- declared `ON DELETE` behavior fires.

It does **not** prove, and must not be quoted for:

| Postgres-specific concern | Why SQLite cannot prove it |
|---|---|
| Isolation levels (READ COMMITTED vs SERIALIZABLE), MVCC, write skew | SQLite serialises writers; no snapshot isolation model |
| Row lock modes, `FOR UPDATE`, `SKIP LOCKED` throughput | SQLite has a single writer lock, no row locks |
| `EXPLAIN` cost/rows estimate shape | SQLite shows access method, not the Postgres planner's cost model |
| RLS cost and policies | SQLite has no RLS |
| `timestamptz`, `jsonb`, `numeric`, native enums, `CREATE TYPE` | Types are not parsed as Postgres; such DDL is not understood |
| `ALTER TABLE`, triggers, views, `CREATE TABLE AS`, deferred constraints | The linter only analyses `CREATE TABLE`/`CREATE INDEX` in plain form |
| `CREATE INDEX CONCURRENTLY`, `INVALID` index states | Not a SQLite concept |
| Backfill performance, vacuum/bloat, partitioning behavior | Require the real engine and representative data |

The type checks (SR005/SR006) are **name heuristics**: a text column named `created_at` is flagged even if its `CHECK` enforces ISO-8601. Treat SR005/SR006 as review prompts for the intended contract, not as proof of a bug. SR012 keys off the leading column appearing in a `CHECK`; a genuinely high-cardinality column that also has a range `CHECK` would be a false positive.

For any claim about the production engine, run the equivalent checks on that engine (version recorded) and cite the plan/lock/test output. The upstream rule files under `../upstream/` are references, not evidence about this repository's databases.
