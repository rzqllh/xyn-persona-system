# Migration safety (Kanade's write-time role)

Source rules: [safe migrations and backfills](../upstream/skills/superior-database/references/safe-migrations-and-backfills.md) and [migration](../upstream/skills/migration/SKILL.md). Schema design, migration tooling and production execution belong to Tamaki. This page covers only the backend writes and jobs that must stay safe while the schema changes.

## Compatibility discipline for code that writes

- Expand then migrate then contract. New application code must tolerate both the old and new representation while old versions are still running.
- Before adding a required column, add it nullable with a backfill; make it `not null` only when every writer fills it. A writer that sets the column on insert but not on update leaves rows mid-migration.
- Do not mechanically dual-write. Dual writes create partial-failure and ordering problems; if used, name the source of truth, the reconciliation job and the cutover condition.
- Do not drop or narrow the old representation until every writer, consumer and report has stopped using it, with observed non-use.

## Backfill jobs

| Rule | Why |
|---|---|
| Deterministic bounded batches with a stable checkpoint | Resumable after crash |
| Reruns safe or record which units committed | A retry does not double-apply |
| Paced by observed DB and replica health | Avoid lock and replication-lag cliffs |
| Malformed legacy rows quarantined with a reason | No silent skip |
| Verify by count plus domain invariant | "Exited 0" is not proof |
| Avoid one giant transaction | Long locks and log growth |

## Lock, rewrite and default risk (delegate detail to Tamaki)

Check for the actual engine and version whether a statement takes a metadata or stronger lock, rewrites or scans the table, blocks writes for an index build, validates all rows immediately, or changes defaults for existing rows. A down migration is not automatically safe: data discarded forward may be unrecoverable. State whether rollback is executable, restore-based or forward-recovery.

## Verification before hand-off to Tamaki

- Migration applies from the current production-like prior state.
- New and old application code behave per the compatibility plan against the migrated schema.
- Constraint rejects invalid states; valid legacy data survives.
- Backfill counts and invariants hold after a second run.

Never run a production migration, destructive query or broad correction without explicit authorization for that exact environment.

Hand-off: migration authoring and rollout to Tamaki; API version compatibility to Kotone; CI rollout sequencing to Ritsuko.