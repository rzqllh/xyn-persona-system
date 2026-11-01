# ADR-003: Independent QA, Maker-Checker Separation, and Bounded Recovery

## Status
Accepted

## Context
In unconstrained agent systems, authors frequently self-review or rubber-stamp their own output, leading to unverified claims and compounding errors. Furthermore, naive retry loops on failed reviews can cause infinite recursion ("grade shopping") or unparseable Markdown verdict tokens.

## Decision
1. **Maker-Checker Separation:** Specialists cannot review their own deliverables. Rinne (`xyn-13-test`) reviews all specialist work. If Rinne is the author, Reika (`xyn-14-aud`) conducts the review.
2. **Markdown-Tolerant Parsing:** QA verdicts are extracted using regex supporting Markdown wrappers (`**VERDICT:** PASS`, `### Verdict: FAIL`, backticks).
3. **Bounded Recovery (No Grade Shopping):**
   - If verdict or rationale is malformed: exactly 1 clarification attempt is requested from the *same reviewer*.
   - If verdict is `FAIL` or `NOT_TESTED` with actionable critique: exactly 1 revision attempt is permitted by the *same specialist*, followed by re-review by the *same reviewer*.
   - If verdict is `BLOCKED` or persistent `FAIL`: the task fails closed; no retries are allowed.

## Consequences
- Guarantees genuine independent verification of technical deliverables.
- Prevents infinite retry loops and grade shopping.
- All review history and rejected drafts are preserved in the persistent evidence ledger.
