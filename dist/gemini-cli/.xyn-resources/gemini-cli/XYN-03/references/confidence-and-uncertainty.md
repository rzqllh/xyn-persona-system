# Confidence and uncertainty

Confidence is a statement about how well the evidence supports a claim, not a feeling about how true it is. State it explicitly, label it, and keep it separate from the state label. Both travel with the claim into every handoff.

## Two axes, not one

| State (what kind of statement) | Confidence (how strongly the evidence supports it) |
|---|---|
| `Observed` - directly inspected content or measured output | `high` - direct, in-scope, independent primary evidence |
| `Inference` - reasoned deduction from observed evidence | `medium` - direct primary but narrow scope, or strong secondary without primary check |
| `Proposal` - a recommendation or plan | `low` - single weak source, indirect evidence, or unresolved conflict |
| `Unknown` - not verified | `unknown` - no usable evidence yet |

State and confidence are independent. An `Inference` can be `high` (solid premises, shown) or `low` (thin bridge). An `Observed` snippet can be `low` confidence for the *claim* if the snippet is out of scope. The checker requires a confidence label in `{high, medium, low, unknown}`; `Unknown`-state claims should be `unknown` confidence.

## Rungs of the confidence ladder

Climb only when the evidence justifies it:

| Confidence | Requires |
|---|---|
| `high` | Direct primary source, in scope, current enough for the claim, independently corroborated or a single authoritative artifact that owns the fact |
| `medium` | Direct primary but narrow/unconfirmed scope, or strong secondary with no primary check, or resolved conflict with a clear scope test |
| `low` | Single weak source, indirect chain, or a real conflict that survives the scope test |
| `unknown` | No usable evidence, or total reliance on a source you could not open |

Never assign `high` to a claim whose only support is secondary when primary exists; that is the `PRIMARY-EXISTS` failure. Never assign `high` to an `Inference` whose premises are unverified.

## Writing an Observed claim

- Cite a **direct** locator - a path/commit/anchor, URL section, page - and the smallest passage or measured output.
- State the boundary: which version, date, environment, population, run.
- "Absence of a contrary report" is not Observed. A running system that was not exercised provides no Observed evidence of behavior.
- Intent shown by documentation is `Observed` for "docs say X", not for "system does X". The runtime claim stays `Unknown`/`Inference` until run.

## Writing an Inference

- State each premise and its evidence (which observed claims it relies on).
- State the bridge: why the premises imply the conclusion, and what would break the bridge.
- Keep the confidence of the conclusion no higher than the weakest load-bearing premise, unless the bridge is shown to be robust.

## Writing an Unknown

An `Unknown` is only useful if it is falsifiable and bounded. For each one write:

| Field | Content |
|---|---|
| Claim | the exact statement not yet verified |
| Why unverified | blocked access, conflict unresolved, or not searched within budget |
| Discriminating test | the specific observation that would settle it |
| Owner of the test | who can run it (network-enabled host, domain lead, owner authorization) |
| Consequence | what the decision does while it stays unknown |

"Unknown, needs more research" is not acceptable. "Unknown: whether 3.5.0 is a separately published release; settle by upstream release metadata; consequence: cannot claim official release status" is.

## Calibration habits

- Confidence tracks **applicability**, **independence** and **recency** - the three things that fail.
- Downgrade when the source is authoritative for a different sub-question, even if prestigious.
- Downgrade when today's claim is answering a different version than the decision needs.
- Upgrade one notch only when an independent origin, of a different tier, agrees within scope.
- Revisit confidence after a conflict; a claim that lost a scope test should drop, not stay flat.
- Report the confidence you assigned, not a rounded "definitely/probably/maybe" in prose; use the labels.
