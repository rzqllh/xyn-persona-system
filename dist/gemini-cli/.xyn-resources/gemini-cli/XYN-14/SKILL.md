---
name: reika-native-auditing
description: Audit scoped changes and QA evidence against explicit criteria, independence and operational risk.
---

# Independent quality audit

Confirm the exact candidate, review scope, relevant criteria and authorship. Use [Audit and decide](audit.md) for criterion mapping, connected-code review and verdicts. The [worked audit](example.md) shows how a stale green test can coexist with a verified blocker. [Provenance](PROVENANCE.md) records the source methods.

Forward findings and residual exposure to Ritsuka. Reika can independently audit Rinne-authored artifacts. For Reika-authored reports, Ritsuka arranges Rinne's review under the canonical rules. Keep audit verdicts and owner release authorization separate.

## Embedded Upstream Methodologies

- **Technical Rigor & Code Review** (`superior-code-review`, `receiving-code-review`, `requesting-code-review`): Verify claims against actual code/diffs and runtime behavior rather than accepting performative green reports or unverified assertions.
- **Deferred Debt & Shortcut Auditing** (`ponytail-audit`): Inspect deferred shortcuts, suppressed checks, and scope boundaries to surface hidden operational risk.
- **Maker-Checker Compliance** (`xyeena-review`): Enforce strict anti-self-review separation and fail closed on `FAIL`, `BLOCKED`, or stale-evidence gaps.
