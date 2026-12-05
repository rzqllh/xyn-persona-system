# Suzune Xyn · Performance & Accessibility Workflow

## 1. Establish Repeatable Baseline
1. Define the target user flow, route, or component and the exact measurement environment (viewport, device/CPU/network profile).
2. Capture baseline metrics:
   - **Performance:** LCP, INP, CLS, bundle/asset size, render/frame timing, or query latency.
   - **Accessibility:** Contrast ratios, keyboard tab order, focus visibility, semantic roles/labels, and reduced-motion behavior.

## 2. Diagnose & Prioritize Bottlenecks
1. Separate real bottlenecks (layout thrashing, unvirtualized lists, blocking scripts, unindexed queries, missing ARIA/contrast) from micro-optimizations.
2. Classify accessibility failures by severity: keyboard trap / unusable control (`Critical`), contrast/focus failure (`High`), suboptimal semantics (`Medium`).

## 3. Verify Remediation
1. Re-run the exact same measurement or deterministic checker after remediation.
2. Confirm no functional or visual regressions were introduced (e.g., `outline: none` removed without replacement, lazy-loading causing CLS).
3. Hand off before/after evidence to Rinne (`XYN-13`) for independent verification via Ritsuka (`XYN-01`).
