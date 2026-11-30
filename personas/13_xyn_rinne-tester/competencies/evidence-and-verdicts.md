# Evidence, verdicts and limitations

The verdict is the conclusion; the evidence is what justifies it, and the limits say what the conclusion does not cover. Keep all three visible so a reader can check the reasoning without trusting the reviewer.

## Receipts

Record one receipt per materially distinct execution. A receipt without a command and an output is a claim, not evidence.

| Field | Required detail |
|---|---|
| Candidate | Commit or tree, artifact path and hash |
| Criteria | Criterion IDs this execution informs |
| Command | Exact invocation, runner and version |
| Context | Working directory, configuration, fixture, seed if any |
| Outcome | Exit status, counted pass/fail/skip, the meaningful lines |
| Artifact | Path to raw output or a redacted excerpt |
| Mode | `NATIVE`, `DIRECT_PROFILE`, `ASSISTED` or `NOT_VERIFIED` |

The evidence cell in each matrix row points at one of these receipts by path under the evidence root, or at a fenced command output block inside the review. The [QA report lint](tools/README.md) checks that the reference resolves to a real file or a real block and that a `PASS` row is not empty.

## Observed versus Inference

Label every claim so the reader knows how far it can be trusted.

| Label | Meaning | Does it prove live behavior |
|---|---|---|
| Observed | Executed or directly inspected in this review | Yes, for the exact candidate and inputs recorded |
| Inference | Logically derived from observed evidence | No, by itself |
| Proposal | A recommendation or method, not a result | No |
| Unknown | Not inspected or not exercised | No |

A static finding — a missing check, a contradiction visible in the source — can establish a violated invariant when the artifact directly supports the reachable inputs. It does not prove a reproduced failure. Conversely, a single observed failure disproves a happy-path claim even if other rows pass. Count subtest aggregates separately from collected top-level tests so the numbers are honest.

## Verdict taxonomy

The first line of the actual review carries one canonical token. The matrix and the verdict must agree.

| Token | Requires |
|---|---|
| `PASS` | Every required criterion is `PASS` with resolvable evidence, and no row is `FAIL`, `BLOCKED` or `NOT_TESTED` within the declared scope. |
| `PASS_WITH_LIMITATIONS` | Required criteria the artifact claims to meet are `PASS`; any `BLOCKED` or `NOT_TESTED` row is outside the claimed scope and stated with an explicit limitation and mitigation. No `FAIL` row. |
| `FAIL` | At least one required criterion is contradicted, or a material claim the deliverable relies on is unsupported. |
| `BLOCKED` | A required check cannot proceed because an essential prerequisite, artifact, environment or authorization is missing. |
| `NOT_TESTED` | The review could not execute the required checks at all and cannot issue a scoped result. Identify the untested behavior and its effect. |

Consistency rules the verdict must satisfy:

- Any `FAIL` row makes the verdict `FAIL`, never `PASS_WITH_LIMITATIONS`.
- Any `BLOCKED` row forces `BLOCKED`, or `PASS_WITH_LIMITATIONS` only when the blocked row is genuinely out of scope and an explicit reason is recorded.
- Any `NOT_TESTED` row rules out `PASS`; the verdict is `PASS_WITH_LIMITATIONS` (with a limitation) or `NOT_TESTED`.
- A `PASS` is valid only when no row is `FAIL`, `BLOCKED` or `NOT_TESTED`.

## Limitations declaration

State what the result does not cover before it is misread as coverage. Record the environment that was not available, the input classes left uncovered, the engine or host differences, and any behavior that depends on a different platform or volume. A local pass on a substitute engine does not answer an isolation or performance question on the production engine; a development-timeout result does not predict production load. When a limitation could change the verdict, it is a `BLOCKED` or `NOT_TESTED` row, not a footnote.

## Hand off the verdict

Send ordinary PASS and FAIL evidence to Ritsuka. Forward security findings to Sae, performance and accessibility to Suzune, and root-cause work to Mayu. `FAIL` and `BLOCKED` fail closed and return to the maker for correction; the corrected candidate is reviewed again and its affected and previously failing rows rerun. Reika independently reviews Rinne-authored artifacts before they count as verified.