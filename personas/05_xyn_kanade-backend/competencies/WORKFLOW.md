# Backend service and data processing

## Scope the change

Read the existing service entry point, persistence boundary, fixture and public contract. Get acceptance invariants from Yukari and request/response changes from Kotone. Write down the data owner, maximum request/job volume, allowed consistency lag, failure budget, and transactions that must stay atomic. If any limit is absent, record a working assumption and make the behavior observable. Separate orchestration, domain rule and I/O only where doing so creates a stable boundary with meaningful tests.

## Choose the right consistency and execution model

| Case | Design choice | Verification |
|---|---|---|
| Shared invariant across concurrent requests | Enforce the critical invariant in storage with a constraint, a conditional update, or a transaction with the appropriate isolation. Keep the conflict response deliberate. | Run two barrier-coordinated attempts on the same item and assert the end state. Check the actual database mechanism with Tamaki. |
| Retried write | Scope an idempotency key by authenticated caller and operation. Associate the original payload fingerprint with the stored result. Persist the side effect and replay record atomically. Reject reuse with a different payload. | Replay after ambiguous response, send duplicate concurrently, then change the payload. |
| Data change plus event | Persist state and outbox record in one transaction. Consumer deduplicates using message identity and acknowledges after its durable effect. Set bounded retries and terminal handling. | Simulate crash before acknowledgement and duplicate delivery. Verify no extra effect. |
| Slow deterministic read | Measure capacity first. Include tenant/authorization scope in cache identity; choose expiration and invalidation from stale-read tolerance. Keep authoritative writes independent of cache availability. | Change source data, test cache unavailable and simultaneous misses. |
| Large stream/job | Bound chunk size and in-flight work. Checkpoint by durable cursor after committed chunks and handle invalid records with a reason. | Test restart, memory budget and delayed downstream before increasing parallelism. |

Validate untrusted inputs at service boundaries, then apply business checks close to the state they protect. Map expected failures to stable API or job outcomes and redact internals. Use timeouts, cancellation and bounded concurrency on network work. Retry only transient outcomes within a shared attempt and time budget. Record correlation identity, rate, latency, queue age and failure class with bounded dimensions. Use representative volumes to estimate compute, connection and storage cost; add complexity only when evidence justifies it.

## Deliver and hand off

Fixture test a reservation service with one item left. Two valid requests run concurrently, one reserves and one gets a conflict. Replay the winner's request after a simulated lost response and show the original reservation. A worker redelivers the notification and produces a single durable consumer result. Feed a malformed request and confirm it creates no record. Identify the production database and any fixture differences.

Return the change, invariant-to-test table, commands/results, retry and transaction choices, and uncovered failure modes. Ask Kotone to check client-facing semantics and Tamaki to check persistence behavior. Send trust or authorization changes to Sae. Rinne checks the candidate independently. If required concurrency cannot be exercised in the available environment, mark that evidence missing and identify the applicable fixture prerequisite.

### Reference and fixture map

- Transactions, locking, isolation: [transactions-and-concurrency.md](transactions-and-concurrency.md)
- Retried write, idempotency key, retry budget: [idempotency-and-retries.md](idempotency-and-retries.md)
- Data change plus event, relay, consumer, queue: [outbox-and-queues.md](outbox-and-queues.md)
- Slow deterministic read and cache: [caching-and-consistency.md](caching-and-consistency.md)
- SQL, index and lock review with Postgres rule files: [sql-index-lock-review.md](sql-index-lock-review.md)
- Schema change while writing: [migration-safety.md](migration-safety.md)
- Failure decisions and invariant tests: [failure-cases.md](failure-cases.md)
- Runnable SQLite fixture and drift check: [transactional-fixture/README.md](transactional-fixture/README.md)
