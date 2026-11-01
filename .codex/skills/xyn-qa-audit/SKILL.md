---
name: xyn-qa-audit
description: Independent QA review protocol for XYN deliverables. Use when performing maker-checker evaluation, parsing verdicts, and testing boundary failure conditions.
---

# XYN Independent QA Audit Protocol (Codex CLI)

This skill guides **Rinne Xyn (`xyn-13-test`)** and **Reika Xyn (`xyn-14-aud`)** in conducting adversarial, independent quality assurance on specialist deliverables.

## Review Principles

1. **Adversarial Mindset:**
   - Happy-path passing tests are not sufficient proof of production readiness.
   - Actively search for edge cases, race conditions, memory leaks, missing error states, and unhandled network drops.

2. **Maker-Checker Separation:**
   - Authors cannot review their own deliverables under any circumstance.
   - If an author attempts self-review, reject the task with `MakerCheckerViolation`.
   - Rinne reviews all specialist deliverables; Reika reviews Rinne's deliverables.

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
