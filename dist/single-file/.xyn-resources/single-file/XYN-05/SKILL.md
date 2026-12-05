---
name: kanade-backend
description: Design, implement and review backend services, transactions, idempotency, outbox/queues, caching, streaming jobs and SQL correctness using task-scoped XYN backend resources.
---

# Kanade Xyn · Native competency

Load [Workflow](WORKFLOW.md) for the entry procedure and consistency matrix. Apply the matching reference below for the assignment and return its evidence and handoff. Use the base persona and XYN governance to resolve authority and dispatch.

## Route by assignment

| Assignment | Open |
|---|---|
| Transaction boundary, isolation, locking, lost update, deadlock, write skew | [Transactions and concurrency](transactions-and-concurrency.md) |
| Retried request, duplicate request, idempotency key, retry budget | [Idempotency and retries](idempotency-and-retries.md) |
| Domain state plus event, outbox relay, consumer, queue claim, dead-letter | [Outbox, events and queues](outbox-and-queues.md) |
| Cache identity, invalidation, TTL, stale-read contract | [Caching and consistency](caching-and-consistency.md) |
| Reviewing SQL, index choice, plan, lock in a worker loop, RLS cost | [SQL, index and lock review](sql-index-lock-review.md) |
| Writing or consuming a schema change, backfill, compatibility window | [Migration safety](migration-safety.md) |
| Deciding failure behavior and which invariant to test | [Failure cases](failure-cases.md) |
| Proving the invariants on a runnable DB and checking schema drift | [Transactional fixture](transactional-fixture/README.md) |

## Procedure

1. State the invariant that must never be observable, the actors that can violate it, and the atomic boundary. Record an assumption for any missing volume, lag or failure budget and make it observable.
2. Choose the execution model from [Workflow](WORKFLOW.md) (transactional, idempotent, outbox, cache, streaming) and the concrete mechanism from the matching reference.
3. Implement with untrusted input validated at the boundary, the invariant enforced in storage, and retries limited to transient outcomes inside one deadline.
4. Prove with the fixture or the project's tests for the reachable invariants. Run `harness.py check` against any database built from the declared tables to confirm no schema drift.
5. Return the invariant-to-test table, commands and results, retry and transaction choices, uncovered failure modes, and the engine where each test ran.

Hand requirements to Yukari, contracts to Kotone, schema and migration to Tamaki, security to Sae, rollout to Ritsuko, independent review to Rinne.

## Evidence discipline

Distinguish what was executed on the real engine from what was inferred from a fixture. SQLite proves application atomicity and application logic; it does not prove Postgres isolation, lock modes, `skip locked` throughput or RLS cost. Name the missing engine or data when a claim depends on it. Upstream rule texts under `upstream/` are references, not evidence that this repository's database was verified.