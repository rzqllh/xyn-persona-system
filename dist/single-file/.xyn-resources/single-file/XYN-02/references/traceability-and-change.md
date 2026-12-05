# Traceability and change

Traceability is the property that lets Ritsuka, an engineer and Rinne answer "why does this row exist, what proves it, and what changed?" without re-reading everything. This reference defines the ID scheme, the coverage map, supersession and the volatility rule.

## ID scheme

| Prefix | Owner | Stable for |
|---|---|---|
| `R-NN` | Yukari | The life of the requirement row in this spec. |
| `AC-NN` | Yukari | The life of the acceptance criterion. |
| `OD-N` | Decision owner | Until the owner settles it; then keep it as `Resolved` with reference. |
| `A-NN` | Yukari | Ambiguity log entry. |
| `NFR-NN` | Yukari | The life of the non-functional row. |
| `EX-NN` | Yukari | Explicit exclusion (`Out`) so exclusions are traceable too. |

Rules: IDs are positive integers, unique, never reused within a spec, and rendered zero-padded or not—consistently. A superseded ID is never reused for a new meaning. A spec that reorders rows must not renumber them.

## The coverage map

Build and attach the map before sign-off:

| Source (evidence locator) | Requirements | Acceptance | Handoff / status |
|---|---|---|---|
| Ticket T-104 | R-01, R-02 | AC-01, AC-02, AC-03 | Kotone (contract), Rinne (QA) |
| Owner statement 2026-11-20 | R-03 | AC-04 | Owner policy: OD-2 |

Detect and fix the four coverage defects:

- **Orphan requirement**: `R-NN` with no literal source. Demote to `Proposal` or attach evidence.
- **Orphan source**: a cited source with no mapped row. Either add a row, add an `EX-NN` exclusion with reason, or remove the claim that it was addressed.
- **Orphan criterion**: `AC-NN` linking an unknown or superseded `R-NN`.
- **Silent threshold**: a measurable outcome in an AC that no rule row states (for example latency asserted only in the test, never as a requirement), so it will neither be tracked nor renegotiated.

The linter enforces these mechanically for files it parses; the traceability map is the human-readable version and carries handoff owners.

## Changes after approval

Every change is one of these, recorded explicitly:

| Change | Action |
|---|---|
| Same behavior, clarified wording | Edit the cell, add a note "clarified YYYY-MM-DD", no new ID; verify lint still passes. |
| Behavior meaningfully changed | Mark `R-NN` **Superseded by R-MM**, keep the old text and decision reference, add `R-MM` with new acceptance; re-check affected ACs and traceability. |
| Behavior removed | Move to `EX-NN` with reason and decision link; do not delete the row. |
| Threshold changed | Treat as a behavior change on the NFR/rule row, with the owner decision named. |
| Open decision resolved | Update `OD-N` to `Resolved`, cite the decision, adjust affected rows and acceptance criteria in one change. |
| New scope | New row, new source. Do not fold it silently into an existing row. |

Rejected by policy: silent edits to an approved `Required` row, renumbering, deleting a row "because it is ugly now", and rewriting a superseded row into the new meaning. Each of these erases the reason the project's history exists.

## Volatility

Some requirements are volatile while a related policy is undecided; asking for final phrasing is not always the job. Use a volatility marker:

- The requirement is `Required` because the release depends on the invariant; the *policy value* in it is `Volatile` and linked to `OD-N`.
- The engineer's implementing task must be phrased to read the policy from the owning config or contract, not to hardcode the current provisional value.
- The acceptance criterion notes which piece is provisional and which is invariant.

This is different from guessing. The provisional value is visible, owned and changeable; the invariant is fixed and tested. Never present a provisional value as settled.

## Handoff mapping

Hand the matrix with explicit destinations:

- Business rule and threshold owners to the domain/engineer; design implications to Miori; interface/contract changes to Kotone; storage/retention to Tamaki; security and privacy to Sae; acceptance to Rinne or Reika.

Each handoff names row IDs and the remaining open decisions that touch those rows. A handoff that says "see spec" without row references creates exactly the ambiguity this discipline prevents.

## Exit

Traceability table is complete; no orphan requirement, source or AC; superseded rows preserved with links; every `OD-N` update touches its linked rows; handoffs name row IDs and unresolved decisions when present. Lint output (or `TOOL_UNAVAILABLE`) is attached to the return to Ritsuka.
