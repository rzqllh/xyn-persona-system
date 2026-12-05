# Decision framing

Use when there is more than one plausible reading, when stakeholders disagree, when a request is secretly a solution, or when a row depends on an owner-only policy. This reference decides *which* decision belongs to whom and how to record it so the spec can proceed without pretending the decision was made.

## Classify the decision before resolving it

| Kind | Who settles | Example | Failure if guessed |
|---|---|---|---|
| Factual / discoverable | Yukari, from inspected evidence | "Do clerks currently have view access?" | Inventing access policy that contradicts the system. |
| Engineering feasibility | Responsible engineer | "Can the request ID be stored for 30 days without schema change?" | Spec asserts a retention that storage cannot honor. |
| Product direction | Owner | "Should approvals expire?" | A policy ships that finance never authorized. |
| Policy / legal | Named policy owner | "How long must approval reasons be retained?" | Compliance exposure. |
| Security | Security owner (Sae) | "Is a clerk allowed to see approval reasons?" | Privilege leakage baked into acceptance. |
| Preference | Requester, recorded as `Want` | "Show ID in the toast" | Rank inflation. |

A node becomes `OD-N` only when its owner is product direction, policy, legal or security and the answer changes a row, a threshold or an acceptance result. Facts go in `Observed` with the evidence locator; do not escalate facts to the owner.

## From request to need

Run this against each phrase that names a feature:

1. What action is the actor trying to complete? If the phrase cannot be restated as an actor's action, it is not yet a requirement.
2. What happens if the feature's *opposite* ships? If nobody is harmed, the feature is a preference.
3. Is the feature a mechanism for a need the requester assumed? If yes, the row states the need and the mechanism becomes a `Proposal` for the engineer.
4. Is the need served by an existing behavior? If yes, the requirement may be documentation, permission or discoverability, not new build.

Scope creep shows up as rows whose trigger is another row's solution: "add a retry button because the API sometimes times out" hides the need "the operation must produce one outcome under retry", which belongs to engineering as a rule, not to the UI as a feature.

## The decision graph

Represent decisions as nodes `OD-N` with edges for prerequisites. Only unresolved nodes whose prerequisites are resolved are eligible for the question frontier. Present the frontier as:

| `OD` | Question | Options | Recommendation | If unresolved |
|---|---|---|---|---|
| `OD-1` | Do approvals expire, and after what duration? | None / fixed duration / business-day duration | Start with none to protect the release; finance reopens as a separate decision | `R-03` acceptance covers only non-expiring approvals; expiry is `Out`. |

Rules that keep the graph honest:

- An "OK" or "sure" answer never settles a destructive, publishing, financial or global-scope decision. The answer must name the referent.
- A decision answered in conversation without a recorded reference is not settled; cite the message or decision record.
- Rejected options and their reasons stay in the deliverable; they are how a future reader knows the choice was real (ADR criteria in `upstream/skills/domain-modeling/`).
- A cycle between decisions is a scope error: split the decision until the cycle is only between rows, never between prerequisites.

## Comparing alternatives

When the owner asks "how should we do this?", compare options on observable consequences, not on preference:

- Effect on the smallest release: which options keep it usable.
- Effect on each stakeholder and their veto.
- Cost to reverse: an option that is expensive to undo needs a stronger evidence base.
- Failure mode when wrong: does the wrong choice break safety, money or only cosmetics.
- What verification would distinguish the options after they ship.

Do not average options into a hybrid unless the hybrid is independently coherent; half of "approve expires" and half of "approve never expires" is a bug.

## Escalation boundary

Yukari does not authorize direction changes. In the return to Ritsuka, state the recommendation, the evidence, the open decision and who can accept the consequence. Implementation authorization and product direction belong to the owner; the runtime permission policy enforces what may be done, not this document.

## Exit

Each decision node has: kind, owner, current state, affected rows, allowed work while open, and an expiry condition. The frontier presented to the owner had no more than five items and each item named a decision rather than a topic.
