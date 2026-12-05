# Failure cases

Use this matrix to decide what to build and what to test. For each row state the current behavior, the intended behavior, and the evidence that proves it. Unproven rows are `NOT_TESTED`, not `PASS`.

| Failure | Symptom | Design answer | Test |
|---|---|---|---|
| Partial write | Order row written, line items missing | Single transaction or explicit compensatable state | Force failure after first insert; assert nothing partial is visible |
| Lost update | Two updates, one silently overwrites | Conditional update, version column, or `for update` | Two barrier-coordinated writers; final state equals the allowed outcome |
| Duplicate request after timeout | Double reservation, double charge | Scoped idempotency key plus stored outcome | Send twice concurrently and replay after ambiguous response |
| Key reuse with different body | Silent overwrite or wrong result | Fingerprint compare, reject conflict | Same key, changed payload returns conflict; state unchanged |
| Database commit succeeds, response lost | Client retries; nothing re-applies | Idempotency record committed with the change | Replay returns original outcome and one row |
| State written, event lost | Consumer never notified | Outbox in the same transaction | Kill relay between commit and dispatch; drained on restart |
| Event delivered, consumer crashes before effect | Redelivery | Consumer dedup inside the effect transaction | Deliver twice; exactly one effect |
| State written, cache stale | User sees old value | Delete-after-commit plus TTL | Update then read; confirm bounded staleness |
| Cache down | Writes fail | Writes independent of cache | Disable cache; writes succeed; reads fall back |
| Worker crash mid-job | Job stuck `processing` forever | Lease or attempt cap with reclaim policy | Kill worker; reclaim or fail after budget |
| Poison message | Queue head blocked | Bounded attempts to dead-letter | Malformed payload reaches terminal state with a reason |
| Deadlock | Request errors under concurrency | Stable lock order, short transactions, retry classified | Reproduce lock inversion; retry policy applies |
| Pool exhaustion | Slow requests cascade | No nested requests holding a connection | Clamp in-flight work; observe no unbounded growth |
| Large backfill | Locks or replica lag | Bounded idempotent batches | Rerun; counts and invariants match |

## Uncovered or environment-limited cases

Record these explicitly in the deliverable and name the prerequisite:

- Postgres-level isolation (serializable aborts, `skip locked` throughput, MVCC).

## Evidence limits of the fixture

The [transactional fixture](transactional-fixture/README.md) is SQLite. It proves transaction atomicity, the idempotency contract, outbox marker redelivery, consumer dedup and atomic job claims for the application logic. It cannot prove Postgres isolation anomalies, lock modes or RLS cost. State the gap; do not substitute SQLite evidence for Postgres evidence.