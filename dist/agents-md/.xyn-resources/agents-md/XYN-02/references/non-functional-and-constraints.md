# Non-functional requirements and constraints

An NFR that is not measurable is a wish wearing a requirement's clothes. Keep it as `Want`/`OD-*` until it has a metric and a measurement point, then give it a `Required`/`Next` row and an AC like any other requirement. Do not invent numbers to fill the cell.

## The NFR completeness tuple

Every NFR row must carry all seven, or it links the `OD-*` that owns the missing one:

| Element | Question it answers | Failure if missing |
|---|---|---|
| Metric | What is measured (p95 latency, error rate, availability, recall)? | "Faster" without unit. |
| Threshold | What value counts as meeting it? | Gives a target with no edge. |
| Population | Which requests/users/tenants/cases count? | Percentile over the wrong traffic. |
| Load | How many concurrent users, requests per second, items in scope? | A target that only holds at idle. |
| Window | Over what period or peak (p95 over 5 min at peak hour, availability per calendar month)? | A target achieved only during a quiet minute. |
| Measurement point | Where it is measured (client-side, gateway, service, store, end-to-end)? | Each party "meets" their local number. |
| Evidence type | Load test, soak, error-budget report, audit query, manual review? | A written claim with no run. |

The NFR linter rule in `tools/spec_lint.py` flags rows whose `Rule` or `Acceptance` contain unmeasured performance/quality words such as `fast`, `quick`, `reliable`, `secure`, `intuitive`, `scalable`, `highly available`, `99.9%` without a measurement clause.

## Category checklist

Use only the categories that the release depends on; do not pad. For each, write the tuple or the open decision.

- **Performance/latency.** Define interactive vs asynchronous paths separately. "Approval commits" and "refund worker completes" are different thresholds.
- **Throughput/capacity.** Items per hour, concurrent approvers, queue depth, backfill size. State whether the number is expected peak or measured baseline.
- **Availability.** Target over which interval and which dependencies count. Beware SLA on a dependency the system does not own; it becomes an assumption.
- **Reliability/recovery.** Retry semantics, idempotency, the maximum tolerated duplicate effect, and the recovery time after ambiguous timeout.
- **Security/privacy.** Authentication, authorization scope, PII minimization in reasons, retention of approver identity, logging redaction. Often policy-owned.
- **Audit/retention.** What must be reconstructable, by whom, for how long, and what tampering or deletion is prohibited.
- **Accessibility.** WCAG version and the level invoked, plus the specific flows in scope. Accessibility of an error and denial message is part of acceptance, not a design-only concern.
- **Compatibility/migration.** Existing clients, existing records, existing approvals during rollout, and the transition window.
- **Cost/budget.** Only if a stated budget exists; otherwise it is a constraint owner records, not a requirement Yukari invents.
- **Localization/formatting.** Only where the release depends on it (currency, locale in approval reason, time zone in expiry).

## Constraints vs preferences

A constraint is fixed by an authority with a reference: regulation, contract, plan tier, an existing API the client cannot change, a hardware floor. Record the owner and source. A preference is the requester's, rank `Next` at most unless it carries a consequence. Do not let a constraint hide: if a row cannot satisfy a constraint, that is a conflict, not an implementation detail.

## Writing the NFR row

```
| ID | Source | Priority | Rule | Acceptance | Open |
| NFR-01 | Owner example; operations baseline | Required | Approving a pending request from the queue must be acknowledged within 800 ms p95 over 5-minute windows at 50 concurrent approvers, measured at the service gateway; processing remains asynchronous. | Load test at 50 concurrent approvers, 20-minute run; p95 gateway latency for approve endpoint is <= 800 ms; acknowledgements reference the recorded decision even when processing is still pending. | OD-3: operations must confirm 50 is peak. |
```

If operations has not confirmed the load, the row links `OD-*` and keeps the unresolved part visible rather than silently choosing a convenient number.

## Failure states worth a row

- Timeout during approval commit: the actor must be able to find the result without creating a second approval.
- Processing failure after approval: the acknowledgement must not claim completion.
- Clock skew or expiry boundary: define inclusive/exclusive and which clock.
- Partial access (tenant scope, archived record): denial must be consistent and non-leaky.
- Large queue/viewport: the requirement states what must remain truthful at scale, not the UI technique.

## Exit

Every performance/security/availability word in the deliverable is either fully measured or attached to an `OD-*` with owner and affected rows. The NFR lint rule passes. The load, population and window that the owner expects are stated in the release scope.
