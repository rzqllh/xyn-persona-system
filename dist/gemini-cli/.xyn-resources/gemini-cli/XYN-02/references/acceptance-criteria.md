# Acceptance criteria

A requirement is not complete because it is phrased well. It is complete when another person, working only from the criterion, can distinguish pass from failure from the same observation. This reference turns requirement rows into that form.

## Scenarios as first-class rows

Write acceptance criteria as `AC-NN` rows linked to `R-NN`, using Gherkin structure. The linter in `tools/spec_lint.py` accepts `Given/When/Then` inside the `Acceptance` cell (or directly under an `AC-NN` heading). Minimum shape:

```
Given <initial state with concrete data and actor>
When <one action or event>
Then <observable outcome, including the evidence that proves it>
And <optional additional observable, not a restatement>
```

Discipline for each part:

- `Given` names the actor, the authorization scope and the relevant state. "An eligible refund exists for the queue" is too vague; "lead L-7 is assigned to queue Q-2 containing refund F-9 in state `pending`" can be reproduced.
- `When` is a single trigger. Two actions in one step hidden a fixturing choice that Rinne cannot reproduce.
- `Then` is observable *outside* the implementation: a stored state, an emitted event, a returned error code, a queue item count, an audit row. Checking a private method or a log line the user cannot see is not acceptance.
- Concrete data over named actors' decisions. If a criterion depends on a policy still undecided, it links `OD-*` and does not pretend to be final.

## One behavior per criterion

Split when the criterion contains:

- two different actors (and each produces its own outcome),
- two different priorities (e.g. "approve and send email"),
- a happy path and a rejection path (the rejection usually differs only in `Then`; give it its own `AC`), or
- two thresholds with different measurement points.

Do not split a single atomic outcome across rows to make coverage numbers look larger; each AC must protect a distinct failure.

## Negative, recovery and duplicate criteria

Every `Required` row whose rule can be violated, retried, timed out or rejected needs AC coverage for those branches, because their outcome usually differs from the happy path. Standard branch set (adapt to the rule, do not apply blindly):

| Branch | `Then` should prove |
|---|---|
| Unauthorized actor | Denied, no state change, no leaked existence or fields. |
| Wrong scope / cross-tenant | Not found or forbidden consistently; no data leakage in the error. |
| Duplicate / retry after timeout | One effect, the original outcome returned; a changed payload is rejected. |
| Partial failure | Partial state is not presented as complete; recovery path is reachable. |
| Out-of-order activation | The earlier state does not resurrect a closed or older record. |
| Empty/boundary input | Validation outcome, not a crash; no silent truncation. |
| Timeout during processing | Acknowledgement reflects recorded decision, not processed completion. |

A criterion whose `Then` only asserts "the response is 200" is not acceptance; it is a smoke check.

## Pick the credible test level

Choose the boundary where the failure is reachable. Use `upstream/skills/superior-testing/references/test-strategy-and-levels.md` for the general rules; for specifications, this is the decision table:

| Risk | Cheapest credible level | What must be real |
|---|---|---|
| Authorization rule on one action | Component or route test with an authorization decision | The policy decision, not a mock of the policy. |
| State transition guarded by persistence | Integration test against the real store | The store, transaction boundary and constraint. |
| Producer/consumer contract (API, event) | Contract test | The wire schema both sides compile against. |
| Cross-system recovery after timeout | Integration with induced ambiguity (drop response) | The network boundary and durable store. |
| Critical journey only wiring can prove | One end-to-end test | The deployed chain; keep the set small. |
| Timing/percentile claim | Load or soak test with stated population | The measurement point, not an artificial sleep. |

Avoid duplicating the same assertion at every level; add a level only when it distinguishes a new failure mode. If a claim cannot be verified in the available environment, say so and mark it `BLOCKED` or `NOT_TESTED` rather than inventing a level.

## Pass/fail wording

For each criterion write the failure evidence as well:

```
Expected: one audit record with reason and approver id.
Failure: zero records, two records, or a record missing either field; or a 200 response whose body omits the recorded decision.
```

If the author cannot state the failure, the criterion is not yet testable. This is the criterion Yukari applies to her own rows before handing them over.

## Pitfalls

- "Valid", "appropriate", "reasonable", "works correctly": naming an unknown observer. Replace with a decision or move to `OD-*`.
- Latency written in `Then` with no load, percentile, population or window: see NFR reference.
- Timing via `sleep` in an acceptance criterion: the criterion must describe the observable condition and its bound, not the mechanism.
- Mocking the behavior under test, or asserting private calls, hides the real risk. Mock only boundaries the system does not own.
- Criteria copied from a draft that already failed; re-check each one for what it actually proves.

## Exit

Each `AC-NN` has one trigger, concrete state, an externally observable outcome and a stated failure evidence; links to at least one `R-NN`; and the level chosen matches the risk. Every `Required` row has at least one basic and one negative or recovery criterion when the rule can fail.
