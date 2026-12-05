# Refund approval specification — defect fixture

Same case as the good fixture, degraded with realistic authoring defects. The expected linter findings are listed in `README.md`.

## Requirements

| ID | Source | Priority | Rule | Acceptance |
|---|---|---|---|---|
| R-01 | Owner example | Required | Refunds should be approved quickly and reliably by a lead. | AC-01 |
| R-01 | Ticket T-104 | Required | A lead in the queue can approve a pending refund. | As a lead, approve one refund. |
| R-02 |  | Must | An approval stores the reason and approver identifier. | AC-03 |
| R-03 | Finance policy draft | Required | An approval expiry policy applies after a duration owned by the queue. | AC-02 |

## Acceptance criteria

### AC-01 Approve quickly

- Given a refund
- When a lead approves
- Then it is faster and the decision is queued

### AC-03 Reason recorded

- Given refund `F-10` is pending
- When lead `L-7` approves with reason "wrong item"
- Then exactly one decision row stores the reason.

### AC-09 Undefined requirement

- Given a request `R-42` exists
- When the lead retries
- Then one decision exists.

## Open decisions

| ID | Decision | Owner | Impact |
|---|---|---|---|
| OD-1 |  |  | Expiry affects R-03 |
