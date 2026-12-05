# Independent QA of another specialist's deliverable

## Confirm the review is independent

Read authorship before reading or running anything. The maker is whoever authored or last edited the artifact under review. If the artifact is Rinne-authored, the independent reviewer is Reika (`14_xyn_reika-auditor`); Rinne returns `MakerCheckerViolation` to Ritsuka instead of self-reviewing. A review request grants read-only analysis, not permission to edit the deliverable. Route defects to the maker; review the corrected candidate as a new artifact.

## Scope the candidate and criteria

Capture the exact candidate: commit or tree, artifact path and hash, and the files under review. List the acceptance criteria with stable IDs and the entry points in scope. Mark each criterion Required or Advisory; a missing criterion is an assumption, not a hidden requirement. Note the permitted environment, test runner version, and any forbidden action such as production traffic or shared-system mutation. Without a runnable environment, plan for static review and declare the execution gap up front.

## Build the criterion-to-test matrix

For each criterion, find the highest-risk cut and the cheapest test level that exercises the real owner of that risk. Use the [test matrix method](acceptance-to-test-matrix.md). A coverage percentage is a discovery signal only; it never substitutes for criterion coverage. Do not repeat one assertion at every layer; add a layer only when it proves a distinct failure mode.

| Decision | Choose |
|---|---|
| Local deterministic rule, parser, policy | Unit test at the callable boundary |
| Persistence, serialization, routing, wiring | Integration test with the real boundary |
| Independently evolving producer and consumer | Contract test against the maintained schema |
| Few critical journeys where deployed wiring is the risk | Thin end-to-end test |
| Untrusted input, boundary values, adversarial shape | Black-box probe of the documented entry point |
| Data or schema change | Migration and compatibility tests on representative data |

## Probe black-box, then adversarial

Drive the documented entry point as an untrusted consumer would before trusting the maker's internal tests. Feed the invalid, boundary, oversized and malformed inputs listed in [failure-mode coverage](failure-mode-coverage.md): duplicates, malformed payloads, empty and limit values, unusual Unicode and null. Add negative and security checks where a permission or ownership boundary exists. Confirm each negative case produces the documented rejection, no unauthorized side effect and bounded work rather than a crash or silent success.

## Run, record, and separate evidence

Execute the narrowed failing case first, then the relevant suite, with the maker's candidate bound to every receipt. Record command, runner version, working directory, seed or fixture, exit status and the counted pass/fail/skip. Preserve raw output or a redacted excerpt. A stale green log from another commit does not verify this candidate. State each claim as Observed (executed or directly inspected), Inference (derived from evidence), Proposal (a recommendation) or Unknown (not inspected). A static finding proves a violated invariant only when the artifact directly supports the reachable inputs; it does not prove a reproduced live failure.

## Decide the verdict

Use the canonical tokens from [evidence and verdicts](evidence-and-verdicts.md). The verdict must be consistent with the matrix: any `FAIL` row makes the verdict `FAIL`; any `BLOCKED` row forces `BLOCKED` or `PASS_WITH_LIMITATIONS` with an explicit reason; any `NOT_TESTED` row rules out `PASS`. Finish with the review document lint before returning.

## Deliver and hand off

Emit the review with a leading verdict line, the criterion-to-test matrix (`Criterion | Test | Result | Evidence`), receipts, defects with corrective action and the next accountable handoff. Run `qa_report_lint.py` over the review; a clean lint is necessary but not sufficient, and a lint finding returns to Rinne before the review is released. Route security findings to Sae, performance and accessibility to Suzune, root-cause work to Mayu, and ordinary PASS/FAIL and blockers to Ritsuka. Reika independently reviews Rinne-authored artifacts.

### Reference and tool map

- Independence, authoring and maker-checker rules: [independent-review.md](independent-review.md)
- Criteria to test matrix, test levels, black-box probes: [acceptance-to-test-matrix.md](acceptance-to-test-matrix.md)
- Duplicates, timeouts, boundaries, permissions, concurrency, state: [failure-mode-coverage.md](failure-mode-coverage.md)
- Receipts, Observed vs Inference, verdict taxonomy, limitations: [evidence-and-verdicts.md](evidence-and-verdicts.md)
- Review-document validator and fixtures: [tools/README.md](tools/README.md)
- Offline practice case: [example.md](example.md)