# Edge cases and failure behavior

Enumerate edge behavior from the rule, with a stated outcome. "Engineer decides" is acceptable only when the consequence is genuinely implementation-local and an AC can still observe the outcome. When the outcome affects money, authorization, audit or the promise made to the user, it is a requirement or an open decision.

## Derive the edge set

For each rule row, walk these axes and ask "what is the observable outcome?":

1. **Identity**: same actor, different actor, same item, different item, reused identifier.
2. **Repeat**: submit twice, retry after timeout, double-click, replay after reconnect.
3. **Order**: two actors act at once; later request arrives first; expiry crosses a pending request.
4. **Partial failure**: store succeeds, notification fails; approval recorded, processing fails; response dropped after durable commit.
5. **Authorization**: actor not permitted, actor permitted for another tenant/queue/record, permission revoked mid-action.
6. **Data boundaries**: empty, very large, unicode, missing reason, invalid state transition, record archived/deleted mid-action.
7. **Time**: expiry boundary inclusive/exclusive, time-zone boundary, clock skew, leap-day or DST if relevant.
8. **Recovery**: undo, cancel, compensating action, "find my result" after ambiguous outcome.
9. **Accessibility**: rejection and error paths are perceivable and operable (keyboard, screen reader, contrast), not only the happy path.
10. **Migration**: existing records or clients during rollout; old approvals during a policy change.

Skip any axis that cannot change an observable outcome for this rule; do not list edges for completeness theatre.

## The retry / timeout contract

A request that can be retried is a specification problem before it is a code problem. The row must answer:

- What is the retry identity? A caller-supplied request ID, or a derived key? What scope?
- What does the original attempt return on replay: the original outcome, the current state, or a conflict?
- What happens if the payload changed under the same identity? (Reject and keep the original effect is the default safe answer; anything else needs owner approval.)
- What does the actor see if the response was dropped but the effect committed?
- How long is the identity retained, and what is the behavior after expiry? (This is usually an open decision.)

Each answer that affects money, duplicate effects or audit becomes a rule row or `OD-*`, not a footnote.

## Partial failure and acknowledgement honesty

Separate the acknowledgement from the completion. A response may truthfully say "decision recorded" while processing is still pending, still to fail, or unknown. Specify:

- The states the user can observe, and which of them is terminal.
- What is shown when processing fails after approval: it must not read as success.
- What an operator can query to distinguish pending, failed, completed and unknown.
- What can be repaired or retried, and what must be reconciled.

Presenting a failed or pending transition as complete is a class of defect this spec must exclude explicitly in an AC.

## Authorization and scope

- Denial must be consistent in message and status so existence is not leaked where policy forbids it.
- A permission check on the view path is not a check on the action path; state each separately when they differ.
- Cross-scope access (other tenant, other queue, archived) is its own branch with its own expected outcome.
- Audit records must capture the authenticated actor and scope, not a display name that can change.

## Open decisions from edges

When an edge outcome is policy-owned, do not guess. Write `OD-N` with owner, affected row and allowed work. Example: "apply to approvals submitted before the new policy ships" is a migration policy question for finance, not a technical default.

## Exit

For each `Required` rule, the relevant axes are answered with observable outcomes, or linked to an `OD-*` with the allowed partial work. Each answer with user or stakeholder consequence has an `AC-NN`, including at least one negative or recovery criterion.
