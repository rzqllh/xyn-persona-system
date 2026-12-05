# Transactions and concurrency

Source rules: [transactions and consistency](../upstream/skills/superior-database/references/transactions-and-consistency.md), [deadlock prevention](../upstream/skills/supabase-postgres-best-practices/references/lock-deadlock-prevention.md), [short transactions](../upstream/skills/supabase-postgres-best-practices/references/lock-short-transactions.md), [advisory locks](../upstream/skills/supabase-postgres-best-practices/references/lock-advisory.md).

## Start from the invariant

Name the outcome that must never be observable, then every actor that can read or write the state it protects. Choose the smallest atomic boundary that blocks that outcome. Do not assume a framework request, repository method or worker callback is transactional: find where the transaction begins, which connection and session join it, when it commits, and what happens on exception, cancellation and client disconnect.

## Choose the mechanism deliberately

| Need | Mechanism | Guardrail |
|---|---|---|
| One row changes only if its current state allows it | Conditional update (`where status = 'pending'`) and check the affected-row count | Rowcount is the decision, not a pre-read |
| Frequency or money constraint across writers | `insert ... on conflict` upsert on a natural unique key | No select-then-insert |
| A read-then-write sequence that cannot tolerate a lost update | `select ... for update` on exactly the rows involved | Keep the lock window short |
| Several rows locked together | Lock in a stable total order first | [Deadlock rule](../upstream/skills/supabase-postgres-best-practices/references/lock-deadlock-prevention.md) |
| Mutual exclusion for a named operation, no row to lock | Advisory lock (`pg_advisory_xact_lock` released at commit) | [Advisory rule](../upstream/skills/supabase-postgres-best-practices/references/lock-advisory.md) |
| Shared invariant neither row locks nor constraints express | A defensible isolation level plus retry | See limits below |

Select isolation from the anomaly the invariant cannot tolerate, not from habit. Serializable can still abort with a serialization failure; that failure is retryable only when the whole operation is safe to repeat. Do not weaken isolation globally to rescue one slow path.

## Short transaction discipline

- No network calls, user interaction, file scans or long computation inside an open transaction.
- Validate and fetch external data first, then open the transaction for the update only.
- Set a statement timeout on runaway paths.
- Avoid holding a lock while broadcasting, logging to a slow sink, or waiting on another connection from the pool. Pool exhaustion under nested waits is the usual self-deadlock.

## Verify concurrency

- Coordinate two workers with a barrier, then assert the permitted final states and the invariant, never thread timing.
- Run against the real database engine when isolation, constraints, locks or query semantics are what the test proves.
- For the common one-resource race the [fixture](transactional-fixture/README.md) shows the atomic-conditional-update shape; it runs on SQLite and is not a substitute for a Postgres test of isolation semantics.

## Boundaries

| Anomaly | Not covered by single-row conditional update |
|---|---|
| Write skew (two rows read, one invariant checked, both write) | Needs serializable isolation or a shared lock row |
| Phantom (a predicate changes under another insert) | Depends on isolation; test with the real engine |
| Cross-table invariant with no shared key | Introduce the shared owner row or a constraint |

## Limits to state, never hide

SQLite `begin immediate` serializes writers on the database file. This proves the application logic, the idempotency replay and the outbox marker, but not PostgreSQL MVCC isolation, `for update` behavior, `skip locked` throughput or serialization-error handling. Any claim about those needs a Postgres run recorded with the engine version.

Hand-off: schema-level locking strategy and migration of these constraints to Tamaki; client-visible conflict semantics (status codes, retry hints) to Kotone.