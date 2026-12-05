# Database design, change and operations workflow

## Scope the task

Read the migration history, supported engine and version, schema, entity/tenant boundaries, access patterns, current row counts and growth, recovery targets (RTO/RPO) and backup policy. Pull acceptance invariants from Yukari (`02_xyn_req`) and the data contract from Kotone (`06_xyn_kotone-api`). If row counts, cardinality or engine version are absent, record them as assumptions and make the relevant claim conditional. Never run production DDL, a destructive query, or a broad data correction without explicit authorization for that environment.

## Topic map

Each row is a decision the assignment activates; open the named reference (or upstream rule file) before deciding.

| Topic | Key decision | Reference |
|---|---|---|
| Schema design | Encode durable invariants in storage; tenant key in keys, uniqueness and access paths | [schema-integrity](schema-integrity.md) |
| Data types | Integer IDs; `text` over `varchar(n)` unless a real limit; `timestamptz`/epoch, never naive text; `numeric` for money; `boolean`/`int` flags | [schema-integrity](schema-integrity.md) |
| Constraints as truth | Uniqueness, references, required values, closed domains as DB constraints; app validation is feedback only | [schema-integrity](schema-integrity.md) |
| Keys | Integer surrogate PK unless the natural key is stable and not null; surrogate keys for mutable natural keys | [schema-integrity](schema-integrity.md) |
| FK indexes | FK columns are not auto-indexed in Postgres; index the referencing column | [index-and-plan-analysis](index-and-plan-analysis.md) |
| Index selection | From predicates, joins, ordering and cardinality; equality first, range last; partial for stable filters | [index-and-plan-analysis](index-and-plan-analysis.md) |
| Query plans | `EXPLAIN (ANALYZE, BUFFERS)` on representative params; compare estimate vs actual; fix query/index before hints | [index-and-plan-analysis](index-and-plan-analysis.md) |
| Lock analysis | Lock mode, scope and duration per statement; short transactions; stable lock order | [operations](operations.md) |
| N+1 | Detect at the call site that creates it; batch or join | [index-and-plan-analysis](index-and-plan-analysis.md) |
| Pagination | Keyset on `(sort_col, id)` with deterministic tie-break; state offset drift/cost if offset is required | [index-and-plan-analysis](index-and-plan-analysis.md) |
| Vacuum / bloat | Autovacuum thresholds on high-churn tables; bloat as a plan and size input | [operations](operations.md) |
| Partition | Range by time when scale/retention justifies; not first-line optimization | [operations](operations.md) |
| Privileges / RLS | Least-privilege roles; RLS predicate columns indexed; test as the real low-privilege role | [operations](operations.md) |
| Migration phases | Expand → deploy compatibility → migrate → verify → contract | [migration-phases](migration-phases.md) |
| Backfills | Bounded, deterministic, checkpointed, rate-limited by health, verified by counts + invariants | [backfills-and-rollback](backfills-and-rollback.md) |
| Rollback | Classify: executable / restore-based / forward-recovery; down migration is not automatically safe | [backfills-and-rollback](backfills-and-rollback.md) |
| Observability | Lock waits, replication lag, dead tuples, slow statements, migration progress | [operations](operations.md) |

## Procedure

1. **State the invariants and the data.** For each entity: identity, relationships, tenant scope, required fields, closed domains, retention. Identify which invariants must survive every writer (DB constraints) versus which are cross-aggregate policy (domain owner).
2. **Design schema and access paths together.** Choose types and constraints from the invariants; choose indexes from the top queries with their expected selectivity. Run `py -3.13 tools/schema_review.py <ddl>.sql` on any SQLite-backed DDL as a first static pass.
3. **Plan the change as a deployment.** Use the phases in [migration-phases](migration-phases.md). For each statement, classify lock, rewrite, validation cost, index-build behavior and cancellation state on the target engine version.
4. **Plan the data move.** Use [backfills-and-rollback](backfills-and-rollback.md): batches, checkpoint, rate limiting, verification queries and rollback class.
5. **Gather plan evidence.** Build representative data (or name the gap) and record plans, lock waits and counts before/after. Label hypotheses as hypotheses.
6. **Verify and hand off.** Run the harness for the linter (`py -3.13 tools/harness.py`) where SQLite DDL is in scope. Return the package in [SKILL.md → Return-to-Ritsuka contract](SKILL.md). Rinne reviews; Sae reviews sensitive data/RLS.

## Consistency matrix

| Risk | Default | When to deviate | Verification |
|---|---|---|---|
| Invariant across concurrent writers | DB constraint + atomic statement | Cross-aggregate policy in domain owner | Force the conflict; assert rejection/conditional |
| Schema change with live writers | Expand/contract with compatibility window | Single-writer, offline migration, recorded | Old + new writer both pass against migrated schema |
| FK delete behavior | Explicit `ON DELETE` (CASCADE/RESTRICT/SET NULL) | `NO ACTION` only if a deferred check is needed and justified | Delete parent with children; assert intended outcome |
| Index addition | Justified by query + plan | — | Plan uses the index on representative data |
| Large backfill | Batched, checkpointed | Single transaction only if atomic-all is required and safe | Counts + invariant after rerun |
| Rollback | Executable if reversible; else restore/forward-recovery | Destructive forward step | Class stated; exercised or labelled |

## Reference and tool map

- Schema, keys, types, constraints: [schema-integrity.md](schema-integrity.md)
- Index selection, FK index, plans, N+1, pagination: [index-and-plan-analysis.md](index-and-plan-analysis.md)
- Migration phases and lock/rewrite risk: [migration-phases.md](migration-phases.md)
- Backfills, verification, rollback: [backfills-and-rollback.md](backfills-and-rollback.md)
- Locks, vacuum/bloat, partitioning, privileges/RLS, observability: [operations.md](operations.md)
- Runnable linter + harness + limits: [tools/README.md](tools/README.md)
