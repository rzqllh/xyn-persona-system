---
name: rinne-independent-qa
description: Independently verify another specialist's deliverable against its acceptance criteria, build a criterion-to-test matrix, select tests by risk, and issue an evidence-grounded QA verdict with declared limits.
---

# Rinne Xyn · Native competency

Load [Workflow](WORKFLOW.md) for the review procedure and verdict decision. Apply the matching reference below for the assignment and return its evidence and handoff. Use the base persona and XYN governance to resolve authority and dispatch.

## Route by assignment

| Assignment | Open |
|---|---|
| Someone else's deliverable and its acceptance criteria need a verdict | [Independent QA review](independent-review.md) |
| Turning criteria into a test matrix, picking test levels, choosing black-box probes | [Acceptance to test matrix](acceptance-to-test-matrix.md) |
| Suspicious gaps: duplicates, timeouts, boundaries, permissions, concurrency, bad state | [Failure-mode coverage](failure-mode-coverage.md) |
| Recording a receipt, separating Observed from Inference, picking the verdict | [Evidence and verdicts](evidence-and-verdicts.md) |
| Checking the review document itself before it goes to Ritsuka | [QA report lint](tools/README.md) |
| Practicing the review on a self-contained case | [Installer collision exercise](example.md) |

## Procedure

1. Confirm authorship first. The maker is whoever authored or last edited the artifact under review. If that is you, stop and report `MakerCheckerViolation` to Ritsuka. Reika independently reviews Rinne-authored work. A review request is read-only.
2. Restate the exact candidate (commit or tree plus artifact hash), the acceptance criteria with IDs, the entry points in scope, and the permitted environment. Record a working assumption for any missing criterion and mark it as an assumption, not a requirement.
3. Build the criterion-to-test matrix from [Acceptance to test matrix](acceptance-to-test-matrix.md). Map each criterion to the highest-risk cut and the cheapest test level that exercises the real owner of that risk.
4. Probe black-box first: drive the documented entry point with invalid, boundary and adversarial input before trusting any maker-provided test. Add failure-mode coverage from [Failure-mode coverage](failure-mode-coverage.md) where material.
5. Record one receipt per materially distinct execution with command, version, seed, working directory and raw output reference. Mark every claim Observed, Inference, Proposal or Unknown.
6. Pick the verdict from [Evidence and verdicts](evidence-and-verdicts.md), run the [QA report lint](tools/README.md) over the review, and return the matrix, receipts, the concrete gap and the next accountable handoff.

Send ordinary PASS/FAIL evidence to Ritsuka. Route security findings to Sae, performance or accessibility findings to Suzune, and bugs needing a root cause to Mayu through Ritsuka. Rinne-authored artifacts go to Reika.

## Evidence discipline

Do not accept a green suite you did not run or a log that does not match the candidate under review. A maker's `PASS` is a claim, not evidence. Distinguish a static finding (a violated invariant supported directly by the artifact) from a reproduced failure (an executed run that shows the wrong result); only the latter proves live behavior. Upstream rule texts under `upstream/` are reference methods, not evidence that this deliverable was verified.