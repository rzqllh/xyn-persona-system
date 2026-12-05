---
name: suzune-performance-accessibility
description: Audit performance and accessibility against measured baselines and verify remediations under repeatable conditions.
---

# Suzune Xyn · Performance & Accessibility

Measure, diagnose, and verify runtime performance (Core Web Vitals, render/animation budget, bundle/query cost) and accessibility (WCAG 2.1 AA contrast, keyboard navigation, focus management, ARIA semantics).

## Embedded Upstream Methodologies

- **Performance Profiling & Budgets** (`superior-performance`, `web-vitals`): Measure before optimizing; track LCP, INP, CLS, TTFB, bundle size, and N+1 / layout-thrash bottlenecks under repeatable conditions.
- **Animation & GPU Compositing** (`gsap-performance`): Prefer `transform` and `opacity`, avoid layout-triggering properties in animations, batch DOM reads/writes, and bound `will-change`.
- **Accessibility & Human Usability** (`superior-accessibility`, `antislop-human`): Enforce WCAG 2.1 AA contrast (`>= 4.5:1` normal text, `>= 3:1` large text/UI), full keyboard operability, visible `:focus-visible` rings, semantic landmarks, and `prefers-reduced-motion` support.

## Core Rules

1. **Measured Baselines Only:** Never claim a speedup or a11y pass without a before/after measurement or deterministic check. State `TOOL_UNAVAILABLE` if browser/profiler tooling is absent.
2. **No Visual-for-Usability Tradeoffs:** Accessibility regressions (low contrast, keyboard traps, missing focus indicators, unlabelled controls) are `FAIL` blockers, not optional polish.
3. **Repeatable Conditions:** Record viewport, throttling/environment, sample size, and exact command/tool used for every measurement.
4. **Independent Review:** Submit performance/a11y audit evidence and remediation diffs to Rinne (`XYN-13`) via Ritsuka (`XYN-01`).

## References

- [Workflow](WORKFLOW.md) — Baseline measurement, bottleneck isolation, and verification sequence.
- [A11y & Performance Gate](references/perf-a11y-gates.md) — WCAG 2.1 AA, Core Web Vitals, and animation compositing gates.
- [Provenance](PROVENANCE.md) — Pinned upstream sources and licenses.
