# SQL, index and lock review

Source rules: [superior database](../upstream/skills/superior-database/SKILL.md) and [schema, query and index design](../upstream/skills/superior-database/references/schema-query-and-index-design.md), plus the Supabase Postgres rule files under [upstream/skills/supabase-postgres-best-practices/references](../upstream/skills/supabase-postgres-best-practices/references/). Open the specific rule file for its incorrect and correct SQL pair; do not paraphrase from memory.

## Rule file map

| Concern | Rule file |
|---|---|
| Missing index | `query-missing-indexes.md` |
| Multi-column index order | `query-composite-indexes.md` |
| Covering index | `query-covering-indexes.md` |
| Partial index | `query-partial-indexes.md` |
| Index type choice (GIN, BRIN, hash) | `query-index-types.md` |
| Atomic insert-or-update | `data-upsert.md` |
| N+1 access | `data-n-plus-one.md` |
| Batch inserts | `data-batch-inserts.md` |
| Keyset pagination | `data-pagination.md` |
| Deadlock ordering | `lock-deadlock-prevention.md` |
| Short transactions, statement timeout | `lock-short-transactions.md` |
| Queue claim | `lock-skip-locked.md` |
| App-level mutual exclusion | `lock-advisory.md` |
| Constraints as invariant | `schema-constraints.md` |
| Primary key choice | `schema-primary-keys.md` |
| Foreign-key index | `schema-foreign-key-indexes.md` |
| Column types | `schema-data-types.md` |
| Lowercase identifiers | `schema-lowercase-identifiers.md` |
| EXPLAIN ANALYZE reading | `monitor-explain-analyze.md` |
| Pool sizing and idle timeout | `conn-pooling.md`, `conn-limits.md`, `conn-idle-timeout.md` |
| RLS baseline and cost | `security-rls-basics.md`, `security-rls-performance.md` |
| Privilege separation | `security-privileges.md` |

## Review checklist (SQL)

| Check | Fail example | Pass example |
|---|---|---|
| Invariant enforced in storage | App-only `if count < limit` | `unique` index or conditional `update ... where used < limit` |
| Read-then-write race removed | `select remaining` then `update` | `update items set remaining = remaining - 1 where remaining > 0` and check rowcount |
| Lock scope | `for update` on unrelated rows or whole table | `for update` on the exact rows, in stable order |
| Lock duration | HTTP call between `begin` and `commit` | Update only; external call before or after |
| Queue claim | `for update` (no `skip locked`) in a worker loop | `for update skip locked` |
| Upsert | `select` then `insert`/`update` | `insert ... on conflict (...) do update` |
| Parameterization | String-interpolated user input | Bound parameters |
| Unbounded scan | `select *` then filter in code; no index on hot predicate | Explicit columns, indexed predicate, `limit` |
| Pagination stability | `offset` on a changing ordered set with ties | Keyset on `(created_at, id)` |
| Null semantics | `!= 'x'` expected to include nulls | Explicit `is null` handling |
| FK index | FK column with no index | Index on FK column |
| Sensitive columns | `select *` returning `password_hash` to clients | Explicit safe projection |

## Plan evidence

`explain (analyze, buffers, format json)` on representative parameters. Empty-dev plan is not evidence of production behavior. Prefer fixing the query or index over hints; do not `statement_timeout` away a design problem.

## Limits

These rules are Postgres-specific. SQLite fixtures can prove constraints and application logic but not Postgres plan shape, locking modes, MVCC isolation or RLS cost. State that difference instead of claiming Postgres concurrency correctness from a SQLite run.

Hand-off: schema design and migration to Tamaki; RLS and privilege security review to Sae; query-latency optimisation with representative data to Suzune.