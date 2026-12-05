# Elicitation and ambiguity

Use when the request is an adjective ("faster", "intuitive", "enterprise", "robust"), a desired solution with no failing example, or a spec draft that reads complete but has no actors and no numbers.

## Turn adjectives into evidence

For each vague word, ask for three things in this order:

1. A concrete action that currently fails or costs too much, with who does it and how often.
2. What "good" looks like as an observable difference (a count, a duration, a confusion point, a rejection).
3. Where the requirement came from (owner opinion, a customer complaint, support volume, survey, regulation).

If the answer to (1) does not exist, the adjective is a `Want` or an assumption. Mark it as such and stop; do not fabricate a threshold to make the spec look finished.

| Vague input | Wrong response | Correct first move |
|---|---|---|
| "Refunds should be quicker" | Write `R-01: refunds complete within 2s`. | Ask which step in the refund path is slow today, for whom, and at what volume. |
| "More intuitive queue" | Add `R-02: UI must be intuitive`. | Ask for a task a clerk currently needs help with; record the confusion as a use case. |
| "Enterprise-grade audit" | List every audit feature seen in other products. | Ask which decision an auditor must reconstruct and over what retention period. |
| "Two-second target" from a teammate | Copy it into acceptance. | Ask for population, load, percentile, window and measurement point; if absent it is `OD-*`. |

## The one-question discipline

Ask one decision-shaping question at a time when the answer changes the next question. Batch into a question set only when questions are independent and the owner prefers a set; cap it at five non-redundant items with a recommended answer and trade-off for each (the frontier method in `upstream/skills/xyeena-grill/`). A form that dumps ten open fields on the owner is a ruse that looks like rigor; it moves the analysis back to the owner.

Good question shape:

- Names the decision, not the topic: "Who is allowed to approve a refund: any lead on the queue, or only the lead who owns it?" not "Approvals?"
- Offers the two or three realistic options and what each costs downstream.
- States what happens if the answer is "we don't know yet" (partial work allowed, affected rows).

## Marking ambiguity

Keep an ambiguity log while eliciting. Each entry:

| Field | Content |
|---|---|
| `A-NN` | stable ID |
| Ambiguous statement | quote the request as spoken |
| Conflicting readings | at least two readings that both sound reasonable in context |
| Resolving evidence | the observation that would settle it (data, interview, incident, code) |
| Current status | `Resolved by <source>` or `Open -> OD-N` |

Two readings that both sound reasonable is the Yukari test: if there is only one plausible reading, do not manufacture ambiguity to look thorough. If both are plausible and the difference changes a row or a threshold, it cannot be closed by preference. It is either settled by evidence or escalated as `OD-N` with a decision owner.

## Presenting ambiguity without stalling

Questioning has a cost. Stop eliciting when each of these holds:

- The smallest release is named and an actor can complete it end to end.
- No open question would change the release boundary or a `Required` threshold.
- Remaining unknowns are recorded as `OD-*` with a named owner and allowed work.

If the owner cannot answer now, ship the spec with the decision open rather than inventing a value. A visible open decision with an owner is a valid deliverable; a guessed threshold is a defect that survives into implementation.

## Stakeholder incentives

Requests come from people with an incentive behind the phrasing. Name the interests instead of averaging them:

- Who benefits when the request ships, and how they will measure it?
- Who is accountable when the behavior fails (finance, security, support, legal)?
- Who pays the cost of the work (an engineer's time, another team's contract)?
- Which stakeholder can veto, and under what condition?

When incentives conflict, the requirement owner is the authority who can accept the consequence. Record the conflict; never write a requirement that pretends both sides agreed. Dressing up a compromise as consensus is the failure mode this kit exists to prevent.

## Exit

Every adjective is either expressed as an observable behavior with evidence or demoted to `Want`/`Assumption`. Every genuine ambiguity has two documented readings and a resolution path. No question set exceeded five items without stating why the decisions were independent.
