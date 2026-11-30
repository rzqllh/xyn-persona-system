# Relational modeling and change safety

## Identify the data contract

Read migration history, supported database versions, schema, tenant/user roles, current query patterns and recovery expectations. List invariants and cardinalities before choosing ORM or SQL names. Use database-level primary/foreign keys, uniqueness, nullability, checks or exclusion to protect invariants across writers. Reconcile lifecycle/cascade decisions with service owners. Index query patterns deliberately, including referencing keys where important; every new index adds write and storage cost.

For multitenant data, apply row security to relevant operations. Decide identity per connection/transaction, the explicit tenant predicate and write policy, and where admin paths need tightly scoped privilege. Test as actual low-privilege roles with owned and unowned rows. Inspect connection pool behavior for leaked session state and set bounded timeouts.

## Plan a safe migration

1. Classify lock and rewrite risk on the supported engine version. Record relation sizes, expected lock duration, concurrent write behavior and rollback cost. Start with additive changes compatible with the previous app version.
2. Backfill in resumable batches with stable ordering, observable progress and independent counts for missing, invalid or duplicate rows. Decide how old writers and new writers coexist during backfill. Validate constraints and policy before enabling new reads.
3. Set lock/statement timeouts and circuit criteria suited to deployment. Build indexes with the engine's appropriate online method when applicable and verify the new index is valid. Verify migration syntax and transaction boundaries against the actual database engine.
4. Defer destructive contraction until old writers are drained, evidence is reviewed and permission exists. Roll back at the application boundary first if its old schema contract still works. For irreversible data changes require a recovery procedure and verified backup/restore inputs.

## Compare plans and verify

On representative data and supported engine, record query, parameters/selectivity, row count/statistics, plan shape and execution baseline. Inspect estimate/actual differences, ordering, join steps, buffer movement and lock waits. Only execute analysis that mutates rows in an authorized fixture. Compare representative high- and low-selectivity executions after the change. A tiny or synthetic dataset may verify correctness but cannot establish production capacity.

Fixture proposal: make tenant-local order numbers unique. Seed legacy duplicates and cross-tenant matching numbers. Refuse automatic contraction, reconcile intentional duplicates, add a compatible constraint/index and preserve same order numbers across tenants. Test alternate session roles, old writer compatibility, retry/recovery and check an indexed lookup with fixture volumes stated.

Return SQL/ORM diff, forward and rollback steps, lock and backfill concerns, plan evidence and unresolved limits. Pair with Kanade and Kotone on application compatibility, Sae on access control and Rinne on independent verification. Get owner approval before destructive database changes. Without a real database, limit claims to static schema and test design.
