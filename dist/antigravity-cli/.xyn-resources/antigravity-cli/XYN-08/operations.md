# Database operations

Source rules: Supabase Postgres files [lock-deadlock-prevention](../upstream/skills/supabase-postgres-best-practices/references/lock-deadlock-prevention.md), [lock-short-transactions](../upstream/skills/supabase-postgres-best-practices/references/lock-short-transactions.md), [lock-skip-locked](../upstream/skills/supabase-postgres-best-practices/references/lock-skip-locked.md), [lock-advisory](../upstream/skills/supabase-postgres-best-practices/references/lock-advisory.md), [monitor-vacuum-analyze](../upstream/skills/supabase-postgres-best-practices/references/monitor-vacuum-analyze.md), [monitor-explain-analyze](../upstream/skills/supabase-postgres-best-practices/references/monitor-explain-analyze.md), [monitor-pg-stat-statements](../upstream/skills/supabase-postgres-best-practices/references/monitor-pg-stat-statements.md), [schema-partitioning](../upstream/skills/supabase-postgres-best-practices/references/schema-partitioning.md), [security-privileges](../upstream/skills/supabase-postgres-best-practices/references/security-privileges.md), [security-rls-basics](../upstream/skills/supabase-postgres-best-practices/references/security-rls-basics.md), [security-rls-performance](../upstream/skills/supabase-postgres-best-practices/references/security-rls-performance.md). Connection files (`conn-pooling`, `conn-limits`, `conn-idle-timeout`) belong to Kanade's service wiring; consult them, do not re-own them.

## Locks

| Concern | Rule |
|---|---|
| Lock duration | No remote call, file I/O or user wait between `BEGIN` and `COMMIT`. Update, then commit. |
| Lock scope | `FOR UPDATE` the exact rows in stable order (`ORDER BY id`); never on an unrelated set |
| Deadlock avoidance | All actors acquire multi-row locks in the same key order |
| Queue claim | `FOR UPDATE SKIP LOCKED` in a worker loop; plain `FOR UPDATE` serialises workers |
| App-level mutex | `pg_advisory_lock(key)` when a cross-row critical section has no row to lock |
| Lock timeout | Set `lock_timeout` so a queued DDL/migration fails fast instead of stalling traffic |
| Statement timeout | Set `statement_timeout` per role/statement for user-facing paths |

Lock waits show in `pg_locks` / `pg_stat_activity` (`wait_event_type = 'Lock'`). A plan improvement that serialises on a row lock is worse than a fast scan if it increases contention.

## Vacuum, analyze and bloat

- Dead tuples accumulate after updates/deletes; `VACUUM` reclaims, `ANALYZE` refreshes statistics the planner uses. Stale stats cause wrong plan choices even when indexes exist (`monitor-vacuum-analyze.md`).
- High-churn tables need tighter autovacuum: `autovacuum_vacuum_scale_factor` and `autovacuum_analyze_scale_factor` per table, not only global.
- Bloat is both a size and a **plan** input: a bloated table scans more pages, skewing cost. Track with `pg_stat_user_tables` (`n_dead_tup`, `last_autovacuum`) and a bloat estimate.
- After a large load or backfill, run `ANALYZE` on the touched tables before trusting the next plan.

## Partitioning

Partition (range by time) when the table is large **and** either queries filter by the partition key **and/or** you need fast retention `DROP PARTITION` instead of mass `DELETE`. It is not a first-line performance fix.

- The partition key must be in the PK/unique key (Postgres requires it for global uniqueness; otherwise uniqueness is per partition).
- Queries that do not filter on the partition key scan every partition.
- Plan for partition creation ahead of time and for default partition handling; a missing partition for current data fails inserts.

Rule: `schema-partitioning.md`. Thresholds there ("tables > 100M rows") are a prompt, not a target — confirm with actual access patterns.

## Privileges and row-level security

- **Least privilege**: application roles get the minimum `SELECT/INSERT/UPDATE/DELETE` per table; no superuser for app connections. Revoke default `public` grants where the platform allows (`security-privileges.md`).
- **RLS**: enable row security on tenant/user data; the policy predicate must be cheap and **indexed** (`security-rls-performance.md` — an unindexed RLS predicate turns every query into a scan).
- Identity per request/connection/transaction must be set deliberately (`SET app.user_id = ...` or the platform's auth context); a missing set makes every row invisible or visible depending on the policy.
- **Test as the real low-privilege role**, with owned and unowned rows, and a write policy — not as the owner/admin.

Sae (`15_xyn_sae-security`) owns the security review of RLS and grants; Tamaki owns the storage design and the index that makes the policy viable. Hand the threat model to Sae and the test to Rinne.

## Observability

| Signal | Source | Why |
|---|---|---|
| Slow statements | `pg_stat_statements` (total + mean time, calls, rows) | Rank real offenders, not guesses |
| Plan of a slow query | `EXPLAIN (ANALYZE, BUFFERS)` | Estimate/actual, buffers, sort spill |
| Lock waits | `pg_locks`, `pg_stat_activity` | Contention vs slow query |
| Dead tuples / last autovacuum | `pg_stat_user_tables` | Bloat and vacuum debt |
| Replication lag | replica `pg_stat_replication` | Backfill and index build impact |
| Migration progress | runner log + long-running TX in `pg_stat_activity` | Detect a stuck DDL |
| Backfill progress | checkpoint table / processed count | Resume and pacing |

SQLite alternative: `EXPLAIN QUERY PLAN`, `PRAGMA stats`/`sqlite_stat1`, `PRAGMA freelist_count` for free pages. These are not Postgres-equivalent evidence; label them.

Hand-off: connection pool sizing/timeouts to Kanade; alerting/runbook execution to Ritsuko; incident diagnosis of an unknown failure to Mayu (`12_xyn_dbg`).
