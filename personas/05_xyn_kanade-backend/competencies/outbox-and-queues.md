# Outbox, events and queues

Source rules: [transactions and consistency](../upstream/skills/superior-database/references/transactions-and-consistency.md) (events, cross-service work), [skip locked](../upstream/skills/supabase-postgres-best-practices/references/lock-skip-locked.md), [short transactions](../upstream/skills/supabase-postgres-best-practices/references/lock-short-transactions.md), [recovery convergence](../upstream/skills/superior-reliability/references/resilience-and-graceful-degradation.md).

## Outbox pattern

Persist business state and the outbox row in one transaction. A relay reads unpublished rows, delivers them, and only then marks them published. This guarantees at-least-once delivery without distributed transactions. It cannot guarantee exactly-once delivery; the consumer owns exactly-once effect.

| Step | Atomic boundary | Failure outcome |
|---|---|---|
| Write state plus outbox row | One transaction | Neither persists; request fails cleanly |
| Claim and deliver outbox row | Claim in a transaction; delivery outside | Crash before mark: redelivered (safe) |
| Consumer applies event | Dedup decision and effect in one transaction | Crash before effect: redelivered and applied once |

Scenario `outbox_crash_before_mark` exercises the redelivery; `outbox_duplicate_delivery` proves the consumer applies each event once.

## Postgres relay shape

Instead of `select ... for update` blocking each other, use `for update skip locked` so one relay never waits on another, and update inside the same transaction:

```sql
with claimed as (
    select id from outbox
    where published_at is null
    order by id
    limit $1
    for update skip locked
)
update outbox o
set published_at = now()
from claimed c
where o.id = c.id
returning o.id, o.topic, o.payload;
```

Publish after commit or deliver outside the transaction when acknowledging before commit is not idempotent. Marking published before delivery risks lost events; marking after delivery risks duplicates. Choose duplicates and make the consumer idempotent.

## Consumer contract

- Identity is a stable `event_id` from the producer, not the broker sequence.
- The dedup insert (`insert ... on conflict (event_id) do nothing`) is in the same transaction as the effect. Count rowcount to decide applied vs duplicate.
- Respect ordering only for the partitions that need it; do not depend on global order across topics.
- Poison message: bounded attempts, then a dead-letter record with a reason and original payload, not silent drop.

## Queue claim without the outbox

For an in-database job queue, claim atomically and never wait on another worker:

```sql
update jobs
set status = 'processing', worker = $1, started_at = now()
where id = (
    select id from jobs
    where status = 'pending'
    order by id
    for update skip locked
    limit 1
)
returning id, payload, attempts + 1 as attempts;
```

Do not use `select ... for update` without `skip locked` for a multi-worker queue: workers serialize. On SQLite the equivalent is `begin immediate` plus the subquery-select update; the `job_claims_are_exclusive` scenario proves distinct claims for three concurrent workers.

## Effect-sequencing traps

| Mistake | Consequence |
|---|---|
| Publish to broker inside the DB transaction | Broker event visible before commit is durable; rollback strands the event |
| Mark published before delivery succeeds | Lost events on consumer outage |
| Delete outbox row on read | No replay after consumer failure |
| Consumer dedupe via a separate "seen" check then insert | Race; duplicate effects |
| Unbounded retry loop on poison message | Queue head blocked |

Hand-off: broker choice, retention and DLQ operations to Ritsuko; event schema to Kotone.