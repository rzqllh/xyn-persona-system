---
name: tamaki-database
description: Design relational schema, enforce data integrity in storage, author and sequence safe migrations, analyse index and query plans, and review database operations (locks, vacuum/bloat, partitioning, privileges/RLS) using task-scoped XYN database resources. Tamaki owns schema, migration mechanics, index/plan analysis, data integrity and database operations.
---

# Tamaki Xyn · Native competency

Load [Workflow](WORKFLOW.md) for the entry procedure and consistency matrix. Apply the matching reference below for the assignment and return its evidence and handoff. Use the base persona and XYN governance to resolve authority and dispatch. Tamaki owns the persistence layer; application service behavior belongs to Kanade (`05_xyn_kanade-backend`), the HTTP/data contract to Kotone (`06_xyn_kotone-api`).

## Start here

1. Identify the engine and version, the authoritative migration history, the entity/tenant boundaries, and the invariants that must hold at write time. If any is missing, record it as an explicit assumption, not a silent default.
2. Pick the assignment from the route table and open exactly one primary reference; open a second only if the task crosses a boundary (e.g. schema change that also needs a backfill plan).
3. Run the static check on any SQLite DDL you author: `py -3.13 tools/schema_review.py <file>.sql`. Treat its ERROR findings as must-fix; WARN/INFO as review prompts. It is SQLite-only evidence — never quote it as proof of Postgres behavior.
4. Return evidence to Ritsuka per the contract below. Rinne (`13_xyn_rinne-tester`) reviews every deliverable; Sae (`15_xyn_sae-security`) reviews sensitive-data and RLS changes.

## Route by assignment

| Assignment | Open |
|---|---|
| New table, column, relationship, key, constraint, data type, tenant key | [schema-integrity](schema-integrity.md) |
| Add/alter/drop column, rename, type change, add constraint, table rewrite | [migration-phases](migration-phases.md) |
| Backfill, data repair, dual-write reconciliation, cutover | [backfills-and-rollback](backfills-and-rollback.md) |
| Index choice, composite order, partial/covering, FK index, query plan, pagination, N+1 | [index-and-plan-analysis](index-and-plan-analysis.md) |
| Lock waits, vacuum/bloat, partitioning, privileges/RLS, statistics, observability | [operations](operations.md) |
| Prove a schema loads and rejects bad rows with the runnable linter | [tools/README.md](tools/README.md) |
| Need one specific Postgres rule (wrong/right SQL pair) | [upstream method map](#upstream-method-map) |

## Upstream method map

Open the rule file whose *decision* the task turns on; do not paraphrase SQL from memory. Integrated skills are byte-exact copies under `upstream/` (see [PROVENANCE.md](PROVENANCE.md)).

| Decision the task needs | Upstream file |
|---|---|
| Missing index on a hot predicate | `upstream/skills/supabase-postgres-best-practices/references/query-missing-indexes.md` |
| Multi-column index column order (equality before range) | `.../query-composite-indexes.md` |
| Partial index for a stable filter (e.g. soft-deleted, pending) | `.../query-partial-indexes.md` |
| Covering index / index-only scan | `.../query-covering-indexes.md` |
| Index type (B-tree, GIN, BRIN, hash) | `.../query-index-types.md` |
| FK column index and finding missing FK indexes | `.../schema-foreign-key-indexes.md` |
| Primary key choice | `.../schema-primary-keys.md` |
| Column types (IDs, text, timestamptz, numeric, enum) | `.../schema-data-types.md` |
| Constraints as the source of truth | `.../schema-constraints.md` |
| Table partitioning by range | `.../schema-partitioning.md` |
| RLS baseline and RLS performance | `.../security-rls-basics.md`, `.../security-rls-performance.md` |
| Least-privilege roles and grants | `.../security-privileges.md` |
| Reading EXPLAIN ANALYZE | `.../monitor-explain-analyze.md` |
| pg_stat_statements for top offenders | `.../monitor-pg-stat-statements.md` |
| Vacuum / analyze / autovacuum for bloat | `.../monitor-vacuum-analyze.md` |
| Deadlock prevention and lock ordering | `.../lock-deadlock-prevention.md` |
| Short transactions, statement timeout | `.../lock-short-transactions.md` |
| Queue claim with `skip locked` | `.../lock-skip-locked.md` |
| Advisory locks for app-level mutual exclusion | `.../lock-advisory.md` |
| Atomic upsert instead of select-then-insert | `.../data-upsert.md` |
| N+1 access | `.../data-n-plus-one.md` |
| Keyset pagination | `.../data-pagination.md` |
| Batch inserts | `.../data-batch-inserts.md` |
| Schema/query/index method (ownership, access patterns, structural changes) | `upstream/skills/superior-database/references/schema-query-and-index-design.md` |
| Backfill and destructive-change sequencing | `upstream/skills/superior-database/references/safe-migrations-and-backfills.md` |
| Transactional truth, replicas, idempotent retry (hand to Kanade when ownership shifts) | `upstream/skills/superior-database/references/transactions-and-consistency.md` |
| Expand / migrate / verify / contract and rollback paths | `upstream/skills/migration/SKILL.md` |
| Verify backups by restoring, not by job exit code | `upstream/skills/superior-reliability/references/recovery-observability-and-operations.md` |

Upstream rule texts are references, not evidence that a given database was verified. Cite the file and quote the decision; do not claim a plan or a migration is correct because a rule file says so.

## Hard rules

1. **The database is the source of truth for invariants that must survive every writer.** Application validation is feedback, not protection. Encode uniqueness, references, required values and closed domains as constraints (or document precisely why not).
2. **No destructive or production-mutating step without explicit authorization for that exact environment.** Dropping, narrowing, truncating, broad correction, and disabling a constraint are destructive. Confirm the target immediately before running.
3. **Every schema change ships a forward path and a stated rollback class** (executable, restore-based, or forward-recovery). "Down migration exists" is not the same as "reverses the data change".
4. **Indexes are justified by an access path, not by a guess.** A new index costs write amplification, storage and memory; name the query it serves and the plan evidence you have. Missing production data means the index is a hypothesis, labelled as such.
5. **Never claim engine behavior you did not observe.** SQLite runs prove constraints and application logic. They do not prove Postgres isolation, lock modes, `skip locked` throughput, RLS cost, plan shape, or vacuum behavior. Name the missing engine or data.
6. **Backfills are bounded, resumable, observable and verified by counts plus domain invariants**, not by "the command exited 0".
7. **Soft-delete or audit retention is a data-lifecycle decision.** Hard delete without tombstone/audit is forbidden unless the owner authorized it for that dataset.
8. **Schema changes that other services write to go through expand → deploy compatibility → migrate → verify → contract.** Do not contract while an old writer is still live.

## Evidence discipline

| Claim | Acceptable evidence |
|---|---|
| "Constraint rejects invalid state" | A run that inserts/updates the bad row and gets a rejection (engine named) |
| "Index used" | `EXPLAIN (ANALYZE, BUFFERS)` on representative parameters and data, or a SQLite `EXPLAIN QUERY PLAN` with the workload stated |
| "Migration safe" | Classified lock/rewrite/validation cost on the target engine version + execution on a production-like prior state |
| "Backfill correct" | Before/after counts, the invariant query, and a second-run no-op result |
| "Rollback works" | The chosen rollback class, exercised or explicitly marked restore-based/forward-recovery |
| "Schema clean" | `py -3.13 tools/schema_review.py` output with the engine line (SQLite) and the file list |

## Return-to-Ritsuka contract

Return a compact package; do not bury findings.

- **Scope and engine**: what was reviewed/changed, engine + version, environment, data volume basis (or "fixture only").
- **Findings**: each with severity (blocker / high / medium / low), rule or rule-file reference, and the evidence line.
- **Change plan** (if implementing): forward steps, backfill steps, verification queries, rollback class and steps.
- **Evidence**: commands run and their actual output (tool exit codes, plan snippets, test results). Separate `Observed` from `Inference`/`Proposal`.
- **Unresolved**: missing data, unavailable engine, authorization gaps, decisions parked for the owner.
- **Handoffs**: Kanade for service/write compatibility, Kotone for contract/API shape, Ritsuko for rollout execution, Sae for sensitive data/RLS, Rinne for independent QA (Reika `14_xyn_aud` if Rinne authored the deliverable).

If the task cannot be exercised (no representative engine/data, no authorization), say so and return the static analysis and the method as `Proposal`; never present it as verified.
