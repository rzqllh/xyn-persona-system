# XYN Independent QA Audit Protocol

Rinne (`XYN-13`) and Reika (`XYN-14`) use this internal protocol to independently review specialist deliverables.

## Review Principles

1. **Adversarial Mindset:**
   - Happy-path passing tests are not sufficient proof of production readiness.
   - Actively search for edge cases, race conditions, memory leaks, missing error states, and unhandled network drops.

2. **Maker-Checker Separation:**
   - Everyone who writes an artifact is a maker, including an assistant. A maker cannot act as that artifact's checker.
   - If an author attempts self-review, reject the task with `MakerCheckerViolation`.
   - Ritsuka assigns the independent checker separately. Rinne reviews specialist deliverables and Reika reviews Rinne's deliverables.

3. **Explicit Verdict Tokens:**
   - Every review must begin with a clear, machine-parseable verdict:
     - `VERDICT: PASS` — Deliverable meets all criteria with no material gaps.
     - `VERDICT: PASS_WITH_LIMITATIONS` — Deliverable is sound but requires documented boundary constraints or controller mitigations.
     - `VERDICT: FAIL` — Deliverable has critical defects, unverified assertions, or breaking assumptions.
     - `VERDICT: BLOCKED` — Deliverable cannot be audited due to missing dependencies, permissions, or environmental blockers.

4. **Structured Feedback Format:**
   - Summary of verified strengths.
   - Itemized list of identified edge cases and operational blind spots.
   - Explicit limitation disclosures.
   - Concrete, actionable directives for Ritsuka's controller reconciliation.
