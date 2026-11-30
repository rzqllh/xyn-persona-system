# Evidence and independent review

Check authorship before reading or executing tests for a verdict. Ritsuka routes reviews to Rinne and assigns Reika to Rinne-authored work. If the reviewer contributed to the artifact, report `MakerCheckerViolation` to Ritsuka and wait for reassignment. Preserve the candidate when reviewing. Route defects to the maker for correction and review the resulting candidate independently.

Record one receipt per materially distinct execution. Keep raw output or a redacted excerpt sufficient to reproduce the decision.

| Field | Required detail |
| --- | --- |
| Criteria and candidate | Criterion IDs, exact commit or tree and archive hash where applicable |
| Test identity | Command, entry point, platform/runtime version, configuration, fixture and seed if applicable |
| Isolation | Working directory, test-only state, simulation or mock boundary and cleanup status |
| Outcome | Exit status, counted units and meaningful output, with failures/errors/skips explicit |
| Trace | Evidence path or reference, candidate match and execution date |
| Ownership | Maker, checker and actual execution mode |

A stale green log does not verify an updated candidate. Match the receipt to the files under review. Check collection and summary before citing counts. For example, a JUnit aggregate can include subtests in addition to the collected tests. Separate these when reporting to avoid counting them as independent top-level tests. Explain any discrepancy and retain the relevant raw output. State whether behavior was observed, inferred from reviewed material, proposed or unknown. A static finding can establish a violated invariant if the reachable inputs and conflicting operations are directly supported by the artifact. It does not establish that a live failure was reproduced.

## Issue a verdict

Use one of the canonical tokens as the first line of the actual review. Give criterion-level results and references, then identify the concrete gap and next accountable handoff.

| Token | Use |
| --- | --- |
| `PASS` | Required criteria have evidence and there is no material gap within scope. |
| `PASS_WITH_LIMITATIONS` | The scoped artifact meets the required criteria and the remaining boundary or mitigation is explicit. |
| `FAIL` | A required criterion is contradicted or a material claim on which the deliverable relies is unsupported. |
| `BLOCKED` | A required check cannot proceed because an essential prerequisite, artifact or authorization is missing. |
| `NOT_TESTED` | A check was outside the executed scope or lacks credible evidence. Identify the untested behavior and its effect on the deliverable verdict. |

Record a limitation when an otherwise valid local result cannot answer a host or production question. Route `FAIL` and `BLOCKED` to Ritsuka for reconciliation. Forward an admission or release-related QA result as evidence for the authorized decision maker.
