# Kanade competency provenance

The WORKFLOW, reference docs and the transactional fixture are original XYN procedural synthesis. The pinned upstream texts below are integrated byte-exact under `upstream/` as decision-rule references. No upstream code runs at runtime; the fixture depends only on the Python standard library and `sqlite3`.

| Source | Repo | Commit | License (legal file under `upstream/licenses/`) | Files integrated | How used |
|---|---|---|---|---|---|
| Supabase Postgres best practices | https://github.com/supabase/agent-skills.git | `c9be0e931b7930f7d02126d04774d904c381e7d7` | MIT (`supabase-agent-skills/LICENSE`, sha256 `b65e575eb4f04a13c187d64e958321298e2ab84d67aa8428819f362056ba292c`) | `upstream/skills/supabase-postgres-best-practices/` (SKILL, CHANGELOG, references/*.md) | Wrong/right SQL patterns for transactions, locks, indexes, upserts, RLS; routed per rule file in [sql-index-lock-review.md](sql-index-lock-review.md) |
| Superior database | https://github.com/KodekaTeam/superior-skills.git | `b600920ec07a4f3f426405882c42f77d5c245ad9` | MIT (`superior-skills/LICENSE`, sha256 `3df07c0cd972317e4afdef8bd7abfffbbf6a50045d1912e6c8c022216d27b303`) | `upstream/skills/superior-database/` (SKILL, 3 references) | Transactional truth, idempotency, outbox, cache and replica contracts, schema/query/index method, migration rollout sequence |
| Superior reliability | https://github.com/KodekaTeam/superior-skills.git | `b600920ec07a4f3f426405882c42f77d5c245ad9` | MIT (same `superior-skills/LICENSE`) | `upstream/skills/superior-reliability/` (SKILL, 3 references) | Deadlines, bounded retries with jitter, backpressure, fallback safety, recovery convergence |
| Migration | https://github.com/JuliusBrussee/caveman.git | `a192894723a8f47e7f504c7b5041967ff1f18e55` | Apache-2.0 (`caveman/LICENSE` `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`, `LICENSE-MIT` `5eb826cd03151bcc7cce3f80d40e87733237fedfc6c36d6908aca5fd650a0bdb`, `NOTICE` `20112dc6e62e91da4f03c29fd10cfa41743a9c526389fdf1396c3649c18216fc`, `LICENSING.md` `e36ef7b22766ea22f01bce187f629669e62f2346948435154a295f91bd3c3ff2`) | `upstream/skills/migration/` (SKILL, agents/openai.yaml) | Expand/migrate/verify/contract discipline for backend writes during schema change |

Every integrated file is byte-identical to its pinned snapshot (verified by SHA-256 against `upstream/`). Representative hashes: `superior-database/references/transactions-and-consistency.md` `37f159e8d5859ecd878a2e2f641dc9d705309cac3437b08b4661aba51b47db6c`, `supabase-postgres-best-practices/references/lock-skip-locked.md` `6c45077f430f29cd9cd8f448c94d578e827e7bd023fcdaf717a756acb116fa4b`. Re-run `py -3.13 tools/maintenance/upstream.py check` to confirm the snapshot.

## Considered and not integrated

- `superior-logic`, `superior-lean`, `safe-refactor`, `xyeena-core`, `systematic-debugging`, `test-driven-development`, `domain-modeling`: borrowed as method (one authoritative owner, reuse smallest owner, failure-boundary discipline) in the reference docs; their bodies were not shipped because the shipped references plus XYN governance already cover the decisions and shipping more text adds payload without a new rule. The earlier manifest listed `mattpocock-skills` and `xyeena` for XYN-05 as research context only.

## Local tool

`transactional-fixture/` is original XYN code (sha256 `fixture.py` `43f49f2168de46dfae5b996fcc2b3a11e4dffd5404fa255c893f353bb463b641`, `harness.py` `0562145255883cf3480734fec179cb6ce77c5e328613684eb2db3534bd9ed7ac`, `data/tables.json` `e3d96ab2e6bec570c31193ebe3956a54c14b9f2761c4e33294a5d7418d1e8c9d`). It runs on SQLite, declares its limits, and is exercised by the scenarios listed in its README.

## Executed evidence

Run from `personas/05_xyn_kanade-backend/competencies/transactional-fixture/` with `PYTHONDONTWRITEBYTECODE=1`, on Python 3.13, offline, SQLite engine.

Scenario suite (all eight, one JSON line each):

```text
py -3.13 harness.py
```

```text
{"counts": {"consumer_effects": 0, "idempotency_records": 2, "items": 1, "jobs": 0, "outbox": 1, "reservations": 1}, "errors": [], "invariant_violations": [], "pass": true, "scenario": "concurrent_reservation", "statuses": [201, 409]}
{"counts": {"consumer_effects": 0, "idempotency_records": 1, "items": 1, "jobs": 0, "outbox": 1, "reservations": 1}, "first": {"body": {"item_id": 1, "reservation_id": "res_1"}, "replayed": false, "status_code": 201}, "invariant_violations": [], "pass": true, "replay": {"body": {"item_id": 1, "reservation_id": "res_1"}, "replayed": true, "status_code": 201}, "reuse": {"error": "idempotency key reused with a different payload", "replayed": false, "status_code": 409}, "scenario": "replay_and_reuse"}
{"invariant_violations": [], "loser": 409, "loser_replay": {"body": {"error": "item unavailable"}, "replayed": true, "status_code": 409}, "pass": true, "scenario": "conflict_is_replayed", "winner": 201}
{"dispatched": 1, "duplicate": false, "first": true, "invariant_violations": [], "pass": true, "scenario": "outbox_duplicate_delivery"}
{"applied": [true], "crashed": true, "invariant_violations": [], "pass": true, "resent": 1, "scenario": "outbox_crash_before_mark"}
{"bad_item": 422, "counts": {"consumer_effects": 0, "idempotency_records": 1, "items": 1, "jobs": 0, "outbox": 0, "reservations": 0}, "empty_key": 422, "invariant_violations": [], "missing_item": 409, "pass": true, "scenario": "bad_input_no_record"}
{"claimed": [1, 2, 3], "invariant_violations": [], "pass": true, "scenario": "job_claims_are_exclusive"}
{"invariant_violations": [], "pass": true, "reclaim_after_failed": null, "scenario": "job_retry_budget", "sequence": ["pending", "pending", "failed"]}
```

Exit status `0`.

Schema-drift gate, `check`, on a throwaway database built by `fixture.setup()` (path under `%TEMP%`, removed after the run):

```text
py -3.13 harness.py check <tmp>/app.sqlite3
{"database": "<tmp>\\app.sqlite3", "findings": [], "pass": true}
```

Exit status `0`. Control that the gate actually detects drift, after `drop table jobs` on a copy:

```text
py -3.13 harness.py check <tmp>/drift.sqlite3
{"database": "<tmp>\\drift.sqlite3", "findings": [{"problem": "missing table", "table": "jobs"}], "pass": false}
```

Exit status `1`. Both `check` invocations require an explicit database path; `harness.py check` with no argument prints `provide a database path` and exits `2`.

Byte-exact upstream copy (walk this `competencies/upstream/`, compare each file to repo-root `upstream/<relative path>` by SHA-256):

```text
names = [os.path.join(d, f) for d, _, fs in os.walk('upstream') for f in fs]
top = os.path.abspath(os.path.join('..', '..', '..'))
bad = [n for n in names if not os.path.isfile(os.path.join(top, 'upstream', os.path.relpath(n, 'upstream')))]
print('files=%d mismatches=%d' % (len(names), len(bad)))
files=52 mismatches=0
```

Evidence limits: SQLite only. This run does not prove Postgres isolation levels, lock modes, `skip locked` throughput or RLS cost; those remain `NOT_TESTED` until executed on the target engine.

## Portable runtime selection

The portable generator retains the root `upstream/` tree for maintenance and copies only the upstream method files explicitly routed by this competency, their linked Markdown references within the same skill, and the source license attribution. These selected resources are byte-identical to the central snapshot. The remaining competency-local upstream tree is maintenance provenance and is not bundled.
