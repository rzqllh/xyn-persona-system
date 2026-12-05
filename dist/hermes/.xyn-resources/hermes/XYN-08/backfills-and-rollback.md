# Backfills and rollback

Source rules: [safe migrations and backfills](../upstream/skills/superior-database/references/safe-migrations-and-backfills.md), [migration](../upstream/skills/migration/SKILL.md), and [recovery / verify backups by restore](../upstream/skills/superior-reliability/references/recovery-observability-and-operations.md).

## Backfill design

| Requirement | Concrete rule |
|---|---|
| Deterministic units | Stable ordering (e.g. `ORDER BY id` on a key), fixed batch size, no `ORDER BY random()` |
| Resumable | A recorded checkpoint or "process rows where `new_col IS NULL`" that is idempotent |
| Idempotent | Rerun produces the same result; or record exactly which units committed |
| Rate-limited by health | Pace from observed replica lag / lock waits / CPU, not a guessed `sleep` alone |
| Quarantine malformed rows | Write to a side table with the reason; never silently skip |
| Separate transient from permanent | Distinguish a retryable timeout from a row that cannot be transformed |
| No single giant transaction | Unless atomic-all is truly required and operationally safe; long transactions block vacuum and grow WAL |
| Audit without secrets | Log row ids and outcomes; do not copy personal data or secrets into audit tables |

## Verification (the part people skip)

"The command exited 0" is not proof. Verify with queries:

```sql
-- completeness: rows still missing the new value
select count(*) from orders where new_status is null;            -- expect 0

-- correctness: the transform invariant
select count(*) from orders where new_total <> total * 100;     -- expect 0

-- duplicates/orphans introduced
select count(*) from orders o left join customers c on c.id = o.customer_id
where c.id is null;                                              -- expect 0

-- second-run no-op: the same query should touch ~0 rows
```

For each query, record the value, the expected value, and the run timestamp. A backfill is "verified" only when these pass **after** a second run.

## Rollback classification

A down migration is not automatically safe: data discarded forward may be unrecoverable.

| Class | Meaning | When it applies |
|---|---|---|
| **Executable** | A reverse migration restores the prior schema *and* data | Purely additive, or transform is exactly invertible |
| **Restore-based** | Recovery = restore a verified backup / point-in-time snapshot | Destructive forward step (drop/narrow/truncate) |
| **Forward-recovery** | Recovery = roll forward with a corrective migration | Restore is too costly or unavailable; a fix-forward is feasible and authorized |

State which class applies **before** execution, and whether that path has been exercised. A restore-based claim requires a backup that has been **restored and integrity-checked**, not merely a backup job that exited 0 (`recovery-observability-and-operations.md`: "verify backups through restoration, not job success alone"). If you cannot restore in the available environment, mark the rollback **NOT TESTED**.

## Rollback procedure template

1. **Trigger**: what observable condition (error rate, lock wait, row count mismatch, replica lag) causes rollback.
2. **Preconditions**: schema/version check; the migration or backfill is the one you think it is.
3. **Steps**: exact reverse commands or the restore command; who runs them.
4. **Verification**: the same invariant queries as forward, run after rollback.
5. **Data loss statement**: what forward data is lost or must be re-derived; who decides.

## Destructive steps

Before any drop, narrow, rename or truncate:

- name every application, worker, report, integration, backup and rollback path that reads the old representation;
- record **observed non-use** (query logs, code search, API access logs) — "we think nobody uses it" is not evidence;
- prefer a delayed removal window after the compatibility phase closes;
- confirm the **target environment and authorization immediately before** the destructive command.

Hand-off: execution on the shared/production environment is Ritsuko's under owner authorization; the verification queries and rollback class are Tamaki's deliverable; Rinne independently checks the evidence; if the rollback is restore-based, Ritsuko runs the restore and Sae reviews what the backup contains.
