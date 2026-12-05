# Migration phases

Source rules: [migration](../upstream/skills/migration/SKILL.md) and [safe migrations and backfills](../upstream/skills/superior-database/references/safe-migrations-and-backfills.md).

## Classify before you write the migration

For every statement, on the **actual engine and version**, answer:

| Question | Why it matters |
|---|---|
| What lock does it take and for how long? | `ALTER TABLE` metadata locks block DDL and can queue writers behind them |
| Does it scan or rewrite the table? | A rewrite doubles disk/log and blocks writes for its duration |
| Does index build block writes? | Postgres `CREATE INDEX` blocks writes; `CREATE INDEX CONCURRENTLY` does not but can leave an `INVALID` index on failure |
| Does it validate existing rows immediately? | Adding `NOT NULL`/`CHECK`/`UNIQUE` validates all rows unless deferred/`NOT VALID` (Postgres) |
| Does it expand log/temp/replication? | Large rewrite strains WAL/redo and lag |
| What does cancellation leave? | An aborted concurrent index leaves state to clean up |
| What does the default change for existing rows? | `DEFAULT` behavior differs by engine/version |

A migration file that compiles locally is not evidence production execution is safe. State the cost class (metadata-only, table-rewrite, index-build, data-scan) per statement.

## The five phases

Use this sequence when more than one application version may be live during the change.

1. **Expand** — add a compatible representation: nullable column, new table, new index, or accepting reader. Old code keeps working; new code tolerates the absence.
2. **Deploy compatibility** — writers and readers handle **both** old and new states. New writers fill the new column on insert *and* update. Readers fall back to the old representation.
3. **Migrate** — [backfill](backfills-and-rollback.md) data in bounded units behind the dual-reader window.
4. **Verify** — completeness (counts), correctness (invariant query), performance (plan on the new path), replication health (lag). Do not skip because the backfill exited 0.
5. **Contract** — stop old writes, drop/rename/narrow old structures only after observed non-use across app, workers, reports, integrations and backups.

## Per-operation playbook

| Operation | Safe pattern | Avoid |
|---|---|---|
| Add column | Nullable first; backfill; then `NOT NULL`/default | `ADD COLUMN NOT NULL` without default on a populated table |
| Add `NOT NULL` | Add `CHECK (col IS NOT NULL) NOT VALID`, backfill, then `VALIDATE` + `SET NOT NULL` (Postgres) | Immediate validation on a big table in the request path |
| Add FK | Add `NOT VALID`, validate after data is clean | Adding FK while orphan rows exist → fails mid-deploy |
| Add `UNIQUE` | Build unique index concurrently, then attach constraint (Postgres) | Blocking unique index on a hot table |
| Rename column | Add new column, dual-write, backfill, switch readers, then drop old | `RENAME` while old code is live |
| Change type | Add new column, backfill with cast, switch, drop old | In-place cast rewrite under load |
| Drop column | Stop references, confirm non-use, then drop; keep a backup window | Dropping with live readers |
| Drop/replace index | `CREATE` new concurrently, switch, `DROP` old | Drop-then-create (window with no index) |

For dual-writes: they create partial-failure and ordering problems. Use them only with a named source of truth, a reconciliation job, and a cutover condition. Prefer "new code writes both, old code writes old, backfill fills the gap" with the new representation authoritative once verified.

## Transaction and timeout boundaries

- Keep each migration step short; long transactions hold locks and grow WAL. Run the DDL step and the backfill step as separate transactions.
- Set `lock_timeout` and `statement_timeout` per session so a queued lock fails fast rather than stalling traffic (`lock-short-transactions.md`).
- A migration runner that wraps many DDL statements in one transaction can hold locks across a long index build; check the runner's behavior on the target engine.

## Cancellation and failure states

| Engine | Example | What a failure leaves |
|---|---|---|
| Postgres | `CREATE INDEX CONCURRENTLY` aborted | An `INVALID` index that still costs writes; must `DROP` and retry |
| Postgres | `ALTER TABLE` with in-progress rewrite | Locked table until rollback; check `pg_stat_activity` |
| SQLite | `ALTER TABLE` schema change | Older SQLite rewrote the table; modern SQLite runs most `ADD COLUMN`/`RENAME` as metadata-only, but indexes/triggers/views are rewritten — verify on the version |
| Any | Backfill batch crash | Counts incomplete; the checkpoint decides resume point |

Hand-off: migration authoring and rollout sequence is Tamaki's; the service-side compatibility (what writers send during dual-window) is Kanade's; CI/CD execution of the migration job and environment gating is Ritsuko's (`10_xyn_devops`). Never run the production step without owner authorization for that environment.
