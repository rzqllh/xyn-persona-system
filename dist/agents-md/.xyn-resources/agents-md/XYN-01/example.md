# Scenario · Retry a webhook import without duplicates

The owner wants retried webhook imports to be idempotent, with no production rollout. No current retry contract exists, so this is treated as `TIER_2_FEATURE`. Ritsuka states the tier in one line, then plans a DAG of one node per verifiable artifact and dispatches sequential waves.

## Stage 0

Yukari (`02`) specifies duplicate semantics, permitted inputs and acceptance; Kotone (`06`) drafts the API contract in the same wave (caller identity, idempotency key, replay rules). Fuyuka (`03`) is not dispatched here — the owner outcome is already concrete. The plan goes to Rinne for independent review of the spec itself (Rinne reviews specialist work) before Stage 1. If the spec needs design or UX, that routes to Miori (`04`), not a second lead in this wave.

## Wave 1 · build (chain `1C`: `06 -> 05 -> 08 -> 06`)

Kanade (`05`) implements the import handler against the accepted contract; Tamaki (`08`) adds the schema constraint that enforces uniqueness. This is one lead (Kanade) plus one support (Tamaki) — within the one-lead/two-support bound. Rinne reviews each artifact.

The schema migration fails review: the unique index on `(caller_id, idempotency_key)` is missing. Verdict `FAIL` with a reason. Because the storage invariant is the whole point of the feature, the chain does not advance on the handler's own `PASS`; the spec's duplicate guarantee is `Unknown` until the constraint lands.

## Reconcile

Ritsuka uses [verdicts-and-escalation](references/verdicts-and-escalation.md):

- The handler's `PASS` is `Observed` for the exercised happy path; the storage guarantee is an `Inference` that the `FAIL` contradicts. So the import node is not done.
- Tamaki is the maker for the migration; Rinne re-reviews the revision after the fix. Kanade cannot review its own handler (different scope, same chain); a chain peer as checker is not independent QA.
- Kanade is not assigned as the migration reviewer — compatibility is part of Tamaki's and Rinne's check, not a self-review.

## Rinne's own test suite

Rinne authors the duplicate-race test suite. Under `get_reviewer_for`, Rinne's work goes to Reika (`14`), whose mapping is **PROVISIONAL** (D-5). The kit reports this as `PROVISIONAL`; it does **not** pretend the audit is canonical, and it does not invent a substitute. Because the only clear D-5 backend is Rinne, Ritsuka cannot mark the suite verified on Reika's word alone.

## Gate

Stage 4 cannot produce `PASS-to-Handler`: one chain node `FAIL`, and a PROVISIONAL route is the only thing in front of Rinne's own suite. Ritsuka emits `DECISION-REQUEST` once the migration `FAIL` returns as a scoped fix/pass, or `BOUNCE [1C: missing uniqueness constraint]` if the owner wants technical correction first. Production approval is a separate owner decision and is never part of admission.