# Rollout, progressive delivery, and rollback

Routing: deployment sequencing, migrations during rollout, canary/blue-green/rolling/feature-flag choice, health verification, pause/abort, rollback vs forward recovery. Upstream method: `upstream/skills/superior-delivery/references/rollout-rollback-and-verification.md`.

## Preconditions (fill before touching traffic)

- Authorized target and current deployed version + digest.
- Artifact digest or immutable version to deploy (from [artifacts-and-provenance.md](artifacts-and-provenance.md)).
- Config and secret **references** resolved for the target (not values).
- Capacity and quota margin for coexistence (rolling/canary/blue-green each need different spare capacity).
- Migration state and compatibility with both old and new application versions.
- Dashboards, logs, traces, alerts and the safe business check used to verify.
- Rollback owner, prior known-good digest, procedure, expected duration, and what was/was not exercised.
- Pause/abort thresholds and observation windows set in advance.

A runbook not checked against the current pipeline and platform is `Unverified`; say so.

## Strategy choice

| Strategy | Choose when | Cost / risk |
|---|---|---|
| Rolling | old and new can coexist; capacity holds during replacement | mixed versions during window (workers, queues, scheduled jobs, caches, data writers) |
| Canary | traffic segmentation + representative metrics/checks exist | canary must be representative; don't end permanently in partial rollout |
| Blue-green | fast switch needed and full duplicate env is affordable and state-compatible | double capacity; single shared DB still couples both |
| Feature flag | want deploy separate from exposure | both flag states maintained and tested; cleanup tracked |
| Recreate / maintenance window | no coexistence possible; downtime accepted | honest maintenance communication |

Account for session affinity, background workers, queues, scheduled jobs, caches and schema compatibility when picking. Do not pick by fashion.

## Health at several layers

1. **Liveness** — process up (does not prove serving).
2. **Readiness** — accepting work (dependency connections, warmup done).
3. **Dependency connectivity** — DB, cache, queue, upstream services reachable within budget.
4. **Business journey** — a small, safe, non-destructive real flow succeeds.
5. **Resource behavior** — error rate, latency (p95/p99), saturation, queue age under load.
6. **Data correctness** — counts/consistency checks for the changed path.

A green health endpoint is not proof users are served. Use the business journey for that.

## Progressive rollout loop

```text
deploy to % (or N instances)
wait observation window
evaluate: error rate, latency, saturation, business check vs baseline
  within thresholds -> increase exposure
  breach OR missing telemetry -> PAUSE, investigate
repeat until 100%
remove temporary paths, elevated permissions, and the flag/fallback if not permanent
record the deployed digest and result
```

Pause conditions: missing telemetry, unexpected version mix, migration uncertainty, rising errors, degraded latency, saturation, failed business check. Never move thresholds after failure to finish the rollout.

## Rollback vs forward recovery

Rollback (redeploy prior digest) is safe **only when** the prior application remains compatible with:

- the current schema and data (new columns nullable, old reads still valid),
- events/queues already produced,
- configuration and feature-flag state,
- external side effects already committed.

When not compatible, use a prepared forward fix, feature disablement, traffic isolation, or a separate authorized restore. These are distinct operations:

| Operation | Data-loss risk | Who authorizes |
|---|---|---|
| Redeploy prior digest | none if schema-compatible | environment owner |
| Feature flag off | none; track cleanup | environment owner |
| Forward fix deploy | none | environment owner |
| Destructive migration reversal | possible | owner + data owner |
| Database restore | yes (to backup point) | owner explicit |
| Queue replay / failover | duplicates / consistency | owner explicit |

## App/schema version window

Never let a migration and an application change that depend on each other go out atomically across a rolling deploy. Sequence schema-compatible steps: add (nullable/expand) -> deploy code reading both -> backfill -> switch -> contract later. Migration mechanics route to Tamaki (`xyn-08-db`); rollout sequencing stays here.

## Evidence to return

Deployed digest(s), strategy and exposure curve, observed metrics/business check at each step, pause/abort reason if any, rollback target and whether rollback was exercised (and where), cleanup status, and every external mutation performed. A plan, dry-run or local simulation is never reported as "deployed".