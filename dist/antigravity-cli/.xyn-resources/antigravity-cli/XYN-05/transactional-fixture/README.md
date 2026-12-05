# Transactional fixture

Runnable backend fixture and invariant checker. Standard library only (Python 3.10+), bundled `sqlite3`. No network, no third-party packages, no files written outside a temporary directory.

## Run

```text
python harness.py                                  # all scenarios, one JSON line each, exit 0 if all pass
python harness.py concurrent_reservation         # one scenario
python harness.py check path/to/app.sqlite3      # diff data/tables.json against a real database
python harness.py contract path/to/app.sqlite3   # print columns, unique indexes, foreign keys, DDL
```

`check` exits 0 when no drift, 1 when drift is found, 2 for a bad invocation. `contract` is read-only.

## Scenarios

| Scenario | Invariant proved |
|---|---|
| `concurrent_reservation` | Two barrier-coordinated requests on one item yield exactly one reservation and a 409 for the loser |
| `replay_and_reuse` | Same caller/key/payload replays the stored outcome; key reuse with a changed payload is rejected without change |
| `conflict_is_replayed` | A losing request replayed returns the stored conflict rather than a fresh attempt |
| `outbox_duplicate_delivery` | Consumer applies an event exactly once across redelivery |
| `outbox_crash_before_mark` | Relay crash before the published marker causes redelivery, still one effect |
| `bad_input_no_record` | Invalid input creates no idempotency record, reservation or outbox row |
| `job_claims_are_exclusive` | Three concurrent workers claim three distinct jobs |
| `job_retry_budget` | Transient errors retry up to the cap, then become terminal and unclaimable |

Each scenario runs under `check_invariants`: one reservation per item, reserved flag matches reservation, every reservation has an outbox event, no consumer effect without a source event, attempts within budget, finished jobs unclaimed.

## Module API

`fixture.py` exposes `setup`, `seed_item`, `reserve`, `dispatch_outbox`, `consume`, `claim_job`, `finish_job`, `add_job`, `table_counts`, `check_invariants`. Point it at any database that follows `data/tables.json`, or use it as a starting shape for the project's schema.

`data/tables.json` is the declared contract (columns, primary key, unique indexes, foreign keys, checks). `check` compares it against a live database so drift from the intended constraints is visible before it reaches production.

## Limits

The engine is SQLite. The concurrency proof is serialized-writer atomicity (`begin immediate`), not Postgres MVCC, `skip locked` parallel throughput, or serialization-failure retry. Run the equivalent scenarios against Postgres when the invariants depend on Postgres isolation, lock modes, RLS or query plans, and record the engine version. On Windows, a freshly closed WAL file may briefly hold a share lock; the harness cleans up best-effort and this does not affect scenario results.

## License

The fixture, harness, README and `data/tables.json` are original XYN work. The upstream rule texts they are modelled on carry their own licenses under `../upstream/licenses/`.