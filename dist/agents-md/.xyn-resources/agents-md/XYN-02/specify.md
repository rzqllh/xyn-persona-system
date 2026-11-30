# Specify and prioritize

1. Identify the intended actor, the action they need to complete and the outcome that would make the work successful. Cite the observation, support case or owner decision that makes the need real. Mark statements inferred from complaints as hypotheses.
2. Separate confirmed constraints, negotiable preferences, current behavior and open decisions. Use concrete examples to resolve terms. Define who can act, which state can change and what happens when actions repeat, arrive out of order or fail partway. Give each term one meaning in this context.
3. Compare candidate solutions against the outcome and constraints. Define the smallest behavior someone can use end to end. Rank a requirement as **Required** if policy, safety or the agreed outcome depends on it, **Next** if it improves a usable release, **Deferred** if it belongs to a later decision. Record dependencies and incompatibilities beside the affected requirement.
4. Write one requirement per user-observable behavior. Specify preconditions, trigger and observable result. Cover negative or recovery cases when their outcome differs. For a performance target specify the threshold, population, workload, measurement window and instrumentation or leave the threshold open.
5. For every required row, identify the source, intended observable behavior and a realistic verification method. Resolve implementation-dependent assumptions with the domain owner. If a missing policy could change the design or acceptance result, name the decision owner, affected rows and authorized work that can still proceed.
6. Offer the matrix to Rinne with source references and test conditions. A criterion is complete when another person can distinguish pass from failure from the same observation. Flag a specification for revision when a requirement has no driver, a source has no mapped requirement, or a metric has no defined measurement.

## Specification structure

| ID | Source and actor | Priority | Behavior and boundary | Observable acceptance | Dependency or open decision |
|---|---|---|---|---|---|
| R-01 | Evidence locator and actor | Required / Next / Deferred | Trigger, invariant and fallback | Initial state, event, expected state and evidence | Owner, impact and expiry if applicable |

Record exclusions and unresolved decisions separately when they apply to several rows. Preserve a superseded requirement ID when the owner changes its meaning and link the replacing decision.
