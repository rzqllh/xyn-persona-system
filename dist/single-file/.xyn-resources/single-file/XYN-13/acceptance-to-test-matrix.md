# Acceptance criteria to a test matrix

A criterion that is not mapped to a test is not verified; a test that maps to no criterion is effort without accountability. The matrix makes that mapping explicit so the verdict can be read row by row.

## Matrix rows

Each acceptance criterion becomes one or more rows. Use the shape the [QA report lint](tools/README.md) validates, so the review can be checked mechanically:

```text
| Criterion | Test | Result | Evidence |
```

- Criterion: the stable criterion ID and a short statement.
- Test: the specific case that establishes it, with the entry point and input class.
- Result: one of `PASS`, `FAIL`, `BLOCKED`, `NOT_TESTED`.
- Evidence: a path under the evidence root to the receipt, or a fenced command output block in the review, that shows the result for this candidate.

A criterion may need several rows when different entry points or input classes own different parts. Do not collapse a multi-part criterion into one green row; split it so a failing part cannot hide behind a passing part.

## Derive cases from the contract, not permutations

For each criterion, ask what input classes and state transitions the contract actually distinguishes. Take representative valid values, the missing and malformed cases, the exact boundary values (empty, one, limit, limit plus one, maximum, null) and the adversarial shape. Add combinations only when an interaction changes the outcome. Arbitrary combinations of every field inflate the row count without adding signal.

## Choose the test level

Pick the cheapest level that exercises the real owner of the risk. The level is part of the test's justification; record it.

| Level | Owns | Use when |
|---|---|---|
| Unit | A deterministic rule, parser, policy or transition | The risk is local and collaborators can stay real or be represented without recreating the logic |
| Contract | A maintained request/response/event/schema between independent parts | Producer and consumer evolve separately |
| Integration | Persistence, routing, serialization, framework wiring, queues | Correctness depends on a real boundary |
| End-to-end | Deployed wiring of a critical journey | The wiring itself is the risk; keep the set small |
| Property-based | Invariants across a broad input space | Parsers, serializers, ordering, transformations or state machines |
| Migration | Old data through new code and back | A data, API or format change is in scope |

An in-memory substitute does not own the behavior when the production engine's constraints, isolation or transaction semantics are the subject. Use the lightest realistic environment that preserves the risk.

## Black-box first

Probe the documented entry point the way an untrusted consumer would, before trusting the maker's internal tests. A suite that drives private seams can stay green while the public behavior is wrong. Confirm the observable response, the persisted state and any side effect for each black-box probe. Keep the maker's tests only where they add white-box signal; their internal assertions still need independent reading.

## Coverage versus confidence

Line or branch coverage shows which code executed; it does not show whether the assertions distinguish correct from incorrect behavior. A high-coverage suite can assert the wrong value, mirror the implementation, or never reach the failure mode at the boundaries. Report coverage only as a discovery aid, and report confidence as a judgement grounded in criterion coverage, adversarial coverage and the mutation question: would a realistic bug make at least one mapped test fail?

## Worked mapping

```text
| Criterion | Test | Result | Evidence |
```

becomes, for a criterion "C2 · a refused install leaves the destination unchanged":

```text
| C2 a refused install leaves destination unchanged | black-box: no-force install over a conflicting user file; snapshot full destination before/after | FAIL | receipts/c2_install.log |
```

The row is `FAIL` because the receipt shows a file added despite the refusal, even though the exit code was nonzero. One nonzero-exit assertion would have hidden it.