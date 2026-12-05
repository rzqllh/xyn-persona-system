# Failure-mode coverage

Happy-path tests prove the system works on a good day. Coverage earns confidence when it also shows what happens on a bad one. For each material criterion, walk the classes below and decide whether the failure mode is reachable; if it is, it needs a row, and if it cannot be exercised it needs an explicit limitation.

## Class checklist

| Class | Probe | What a correct result looks like |
|---|---|---|
| Invalid and missing input | Null, empty, wrong type, missing required field, malformed encoding | A documented rejection with no partial side effect and bounded work |
| Boundary values | Empty/one, limit, limit plus one, maximum, integer overflow edges, zero-length and very long values | Behavior changes exactly at the boundary the contract states, not silently |
| Duplicates | The same request, event or message delivered twice, including concurrently | One durable effect; the duplicate is absorbed by an idempotency key or a uniqueness constraint |
| Timeouts and partial failure | Slow or stalled dependency, crash before and after commit, lost response | No half-applied state; retry reaches a terminal result without double effect |
| Permissions | Missing identity, wrong owner, read-only actor attempting a write, cross-tenant access | Denied at the boundary; no unauthorized read or write leaks across scope |
| Concurrency | Two actors paused at the same meaningful boundary with a barrier, not a sleep | The invariant holds for every allowed schedule, and the conflict is reported deliberately |
| State transitions | Repeating, reversing or skipping a step in a state machine | Illegal transitions are rejected; the visible state and side effects match the transition |
| State after failure | The state left behind by a failed operation, then a retry from it | The retry starts from a clean or recoverable state; residual partial output is cleaned or flagged |
| Adversarial and Unicode | Surprising Unicode, path traversal, control bytes, huge payloads, injection-shaped strings | The value is handled as data; no traversal, injection or crash |

## Make the probes able to fail

A negative test that passes for the wrong reason is worse than no test. Confirm that the negative case fails when you remove the protection it is meant to exercise: relax the boundary and watch the case go red. If it stays green, the assertion is not on the behavior under test. Reserve this for the material negatives; do not mutate the whole suite.

## State after failure and recovery

Test both the operation and what it leaves behind. After a refused, interrupted or failed operation, the earlier state should be intact, and a retry from that state should converge. A pass on retry does not erase the initial failure: keep the first failure in the record and find its cause rather than hiding it behind a retry count.

## Time, randomness and flakiness

Control clocks and randomness at the boundary that owns the decision, and wait for observable conditions instead of guessing a sleep. Seed and record random inputs so a failure can be replayed. An intermittent failure is missing information about a cause, not permission to retry until green. Classify it, find the cause, and never mark a flaky case `PASS`; a flaky case is at best `NOT_TESTED` until its cause is resolved.

## Risk-based selection

You cannot probe every class on every criterion. Rank by impact and likelihood: data corruption and authorization gaps first, then irreversibility, then latency and capacity. Spend the adversarial effort where a failure is expensive or silent, and state which lower-risk classes you deliberately left uncovered so the limitation is explicit rather than implied.