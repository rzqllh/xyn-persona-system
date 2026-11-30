# Refund approval specification

Author-side response to the [evaluation brief](evaluation-input.md). Acceptance rows are proposed test cases.

| ID | Source and priority | Behavior | Acceptance |
|---|---|---|---|
| R-01 | Owner example, required | A support lead can approve an existing eligible request from their queue. Approval commits once and starts asynchronous processing. | As a lead assigned to the queue, approve one eligible request. Observe one approved transition, an acknowledgement of the recorded decision and a single work item. Observe pending processing if the refund worker has yet to complete. |
| R-02 | Owner names support lead and clerks have view access, required | Keep queue viewing for clerks. Restrict approval to an authorized lead in scope. | As a clerk call approve for the same request. Verify access is denied and the request, work items and audit records are unchanged. Confirm existing read access. |
| R-03 | Finance, required | Store the approval reason and authenticated approver identifier exactly once for the recorded decision. | Submit a lead approval with reason and verify one durable record contains both fields. Submit a distinct eligible request without a reason and verify validation prevents an approval and processing. |
| R-04 | Timeout and retry conditions, required | Repeating a recorded approval returns its current state and preserves one decision and one processing item. | Commit the approval while dropping its response. Retry and observe the existing decision, one audit record and one processing item. Verify a processing failure cannot be presented as complete. |

The minimum usable release is the lead approval path through queue, authorization, recorded approval and asynchronous acknowledgement. R-02 through R-04 protect that path. A clerk's view access remains part of the existing baseline. No new refund eligibility policy is established.

Finance owns approval expiry. Clarify duration, clock reference and treatment of queued work before committing expiry semantics. Reporting's two-second target remains unaccepted. The owner needs to define the measurement boundary, load, percentile and window before adding a performance criterion. This case verifies author-side specification behavior. Finance, engineering and Rinne can independently validate assumptions and acceptance feasibility.
