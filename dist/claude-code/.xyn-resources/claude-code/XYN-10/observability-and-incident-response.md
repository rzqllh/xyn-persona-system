# Observability, SLOs, alerting, incident response, postmortems

Routing: SLI/SLO/error budget, alert design, runbooks, backups/restore, incident timeline, postmortems. Upstream method: `upstream/skills/superior-reliability/SKILL.md` and its references (`objectives-and-risk-model.md`, `recovery-observability-and-operations.md`, `resilience-and-graceful-degradation.md`).

## Start from critical journeys, not uptime

Define reliability by what users need: a service can be reachable and still return wrong data, time out at the tail, delay jobs past usefulness, or lose accepted work. Decompose each critical journey into owned services, state, queues, providers and human operations.

## SLI, SLO, error budget

An SLI needs: a defined population of valid events, a good-event criterion tied to the user outcome, an authoritative measurement point, treatment of retries/caches/partial results, segmentation that exposes critical cohorts, and known delay/sampling/retention.

| Do | Don't |
|---|---|
| Set SLO from accepted product/contract/ops requirement | Invent a number because a template expects one |
| State the window and allowed bad events | Exclude failing traffic to look healthy |
| Define fast-burn/slow-burn/exhaustion responses up front | Use budget as punishment or ignore isolated severe failures |
| Use error budget to gate release/risk decisions | Hide a critical-cohort failure under aggregate volume |

If no objective is accepted, state a provisional risk question and gather evidence before building complex controls.

## Failure-domain model

For each critical dependency record: failure mode/trigger; affected journeys and blast radius; detection signal and delay; automatic behavior and operator action; max tolerable duration/loss; recovery dependency and difficulty; existing evidence. Look for common-mode failure in identity, DNS, config, secrets, certificates, quotas, region, deployment pipeline, control plane, datastore. More replicas that share one owner, region or credential can still be one failure domain; verify independence rather than counting.

## Bounded resilience

- **Deadline:** start from the caller's end-to-end deadline, reserve processing/recovery time, pass a shrinking deadline or cancellation downstream. Stacked default timeouts can exceed the user's tolerance.
- **Retry:** only transient, idempotent, plausibly recoverable within the deadline; bound attempts and time; exponential backoff with jitter; respect server retry guidance; expose attempt count in safe diagnostics; avoid retry amplification across layers.
- **Isolation:** bounded queues and concurrency for backpressure; bulkheads only where priority/dependency isolation justifies it; circuit with defined probe/close; shed optional work before critical work.
- **Fallback:** must be safer and cheaper than the failed path; define freshness/completeness/authorization; never return stale permissions, prices, balances, inventory or safety-critical state as if current; keep a recovery route and avoid permanent silent degradation.

Controls must be observable: a full queue, open circuit, exhausted budget or shed request emits a signal with an owner.

## Alert for action

Each alert has owner, urgency, affected objective, first diagnostic, and action/escalation. Prefer symptom alerts tied to user impact and multi-window burn-rate logic where supported; use cause alerts only when they enable a distinct action. Avoid paging on every replica restart, transient retry or low-value threshold.

## Runbook template

```text
Symptom/scope: which objective, which journeys, customer-visible?
Prerequisites: access, tools, safety confirmations (no secret values here)
Diagnostics: steps that preserve evidence; expected output at each step
Decision points: if X then A, if Y then B
Mitigation/rollback/recovery: commands, expected effect, time estimate
Stop conditions: when to stop and escalate
Verification: how we know it's actually recovered (not just green)
Escalation/owner: who, how, when
Data-loss/compatibility notes and last verified date/environment
```

## Backups and recovery

Define protected data, frequency, retention, encryption, isolation, ownership and RPO/RTO. Monitor completion, but verify restorability through authorized drills and integrity/application checks. A replica is not a backup (corruption/deletion/compromised credentials propagate); a backup you cannot locate, decrypt, restore or reconcile does not satisfy recovery.

## Incident response

```text
Detect -> Acknowledge/assign owner -> Stabilize/mitigate (bounded, authorized)
      -> Communicate honest status (impact, what's known, what's not)
      -> Recover (rollback or forward fix, separate authorized operation)
      -> Verify via business journey, not just health endpoint
      -> Close: cleanup temporary paths, then postmortem
```

Code/unknown-cause diagnosis routes to Mayu (`xyn-12-dbg`). Restore, failover, chaos and production load testing need explicit authorization, bounded blast radius, monitoring and an abort path; record the level actually exercised (tabletop, isolated restore, component failover, full regional exercise prove different claims).

## Postmortem

Factual timeline; contributing conditions; what controls succeeded/failed; user impact; recovery evidence; corrective actions assigned to owners with verification criteria. Writing the retrospective is not remediation. Distinguish analysis from repair.

## What this competency does not prove

A configuration review does not demonstrate high availability or disaster recovery. Only executed, observed drills at the stated level count as evidence.