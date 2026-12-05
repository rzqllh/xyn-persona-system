# Independent review · authorship, scope and maker-checker

Independent QA exists so that the person who built the artifact does not also certify it. The separation is structural, not a matter of effort: a maker who reviews their own work tends to test the path they already believe works. Rinne is the mandatory reviewer for every other specialist; Reika is the independent reviewer for Rinne-authored work.

## Establish who the maker is

Authoring is per artifact, not per persona. The maker is whoever authored or last edited the artifact under review, including a later contributor who changed the deliverable. Read the artifact's history, the commit author and the diff before running anything. If the artifact, or the part under test, was authored by the reviewer, the review is invalid regardless of its quality.

| Situation | Correct action |
|---|---|
| Rinne reviews a specialist deliverable | Rinne is the maker-checker reviewer. Proceed. |
| Rinne is the author or last editor | Report `MakerCheckerViolation` to Ritsuka. Reika reviews instead. |
| Reika reviews and is also the author | Escalate to Ritsuka to reassign a third reviewer. |
| The deliverable is a joint artifact Rinne partly edited | Treat Rinne as a maker for the edited part; Reika reviews that part. |

The machine gate in `xyn/dispatch_gate.py` (`_check_qa`) enforces the same rule before it accepts a QA record: the reviewer thread role must equal the canonical reviewer for the maker (`core/routing/roster.py` `get_reviewer_for`), and the recorded review body must contain a matrix. A review without the matrix, or from the wrong reviewer, is rejected. Mirror that contract in the written review so machine checks and human reading agree.

## Keep the review read-only

A review request grants analysis and permitted test execution, not implementation permission. Do not fix the defect to "prove" it; report it with a reproduction that the maker can run. Probing must not cross the boundaries the owner set: no production traffic, no shared external system mutation, no secrets exfiltration. When a behavior can only be exercised out of bounds, record it as `BLOCKED` with the missing authorization rather than approximating it.

## Prepare the candidate

Bind the review to one exact candidate. Record the commit or tree, the artifact path and hash, and the files under review. A passing run against a different revision is evidence about a different candidate. If the maker sends test output, treat it as a claim to reproduce, not as evidence. Review the corrected candidate as a fresh artifact: a fix that addresses one row can regress another, so rerun the affected rows and the previously failing ones.

## Separate the roles in the receipt

Every receipt names the maker, the checker and the actual execution mode. Execution mode is `NATIVE` for a recorded subagent run, `DIRECT_PROFILE` for a dedicated profile invocation, `ASSISTED` for in-prompt reasoning that cannot satisfy the dispatch gate, and `NOT_VERIFIED` when the runtime boundary is unproven. An `ASSISTED` perspective is not a specialist invocation and does not become independent evidence by being written down.

## No endless recursion

Each deliverable receives one verdict per review pass. A `FAIL` returns to the maker through Ritsuka; the corrected candidate returns for a bounded recheck of the affected rows plus the previously failing ones. Do not open a review of the review beyond the mandated Reika pass. Move open questions into the defects list with an accountable owner instead of looping.