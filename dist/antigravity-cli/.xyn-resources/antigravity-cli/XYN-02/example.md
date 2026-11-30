# Worked specification

The owner wants an order clerk to retry a timed-out shipment request safely. Support ticket T-104 reports a duplicate shipment after a retry. The existing integration can store a client request identifier, but the retention period is undecided.

| ID | Source and priority | Behavior | Acceptance evidence |
|---|---|---|---|
| R-01 | T-104, Required | Within the retention window, the same clerk and request ID with the same payload yields the existing shipment outcome. | Start with one pending order. Cause the response to time out after durable shipment creation. Submit the same ID and payload. Observe one shipment row and the original shipment ID on retry. |
| R-02 | Safety requirement supporting R-01, Required | A reused request ID with a changed destination leaves the original shipment intact and rejects the new request. | Repeat R-01 with a changed destination. Observe a conflict and one original shipment row. |
| R-03 | Owner discovery, Next | Show the recovered shipment ID to the clerk. | Retry an existing request and confirm the ID can be copied from the recovery message. |

An order is the item being fulfilled. A shipment is the durable dispatch record. A request ID links attempts, scoped to the actor. Expiration behavior and the retention duration affect R-01 and R-02. The owner decides the duration and behavior after expiry with operations input. Kanade can review the uniqueness invariant and simulate retry behavior using a test window. Rinne can independently run same-ID and changed-payload cases. The fixture provides expected results for evaluation.
