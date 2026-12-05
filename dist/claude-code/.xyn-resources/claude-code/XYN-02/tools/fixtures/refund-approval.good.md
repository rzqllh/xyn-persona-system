# Refund approval specification — good fixture

Fictional case for the linter. Terms: a *refund* is a pending customer refund in a queue; an *approval* is the lead's decision to process it.

## Requirements

| ID | Source | Priority | Rule | Acceptance |
|---|---|---|---|---|
| R-01 | Owner example 2026-11-20; support lead | Required | An authorized lead assigned to the queue can approve a pending refund; one recorded decision is stored and processing is started asynchronously. | AC-01, AC-05 |
| R-02 | Owner statement; clerks have view access | Required | Viewing the queue stays available to clerks; approval is limited to an authorized lead in the queue scope. | AC-02 |
| R-03 | Finance policy draft | Required | An approval stores the reason (1-500 characters) and the authenticated approver identifier exactly once. | AC-03, AC-04 |

## Acceptance criteria

### AC-01 Approve a pending refund

- Given refund `F-9` is pending in queue `Q-2` assigned to lead `L-7`
- When `L-7` approves `F-9` with reason "duplicate charge"
- Then exactly one decision row stores approver `L-7` and reason "duplicate charge"
- And the response reports the recorded decision even if processing is still pending

### AC-02 Clerk attempts approval

- Given clerk `C-3` can view queue `Q-2`
- When `C-3` submits an approval for `F-9`
- Then the request is denied with no decision row and no processing item created
- And `C-3` can still view the queue

### AC-03 Reason is recorded once

- Given refund `F-10` is pending in `Q-2`
- When `L-7` approves `F-10` with reason "wrong item"
- Then exactly one decision row contains the reason and approver identifier

### AC-04 Missing reason is rejected

- Given refund `F-11` is pending in `Q-2`
- When `L-7` approves `F-11` without a reason
- Then the request is rejected with a validation error and no decision row exists

### AC-05 Retry after a dropped response

- Given `L-7` approved `F-9` and the response was lost
- When `L-7` retries the same approval for `F-9`
- Then the existing decision is returned and no second decision or processing item exists
