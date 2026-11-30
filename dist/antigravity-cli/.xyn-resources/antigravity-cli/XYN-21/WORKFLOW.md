# Performance and accessibility measurement

## Set a fair baseline

Define affected route or interaction, build identity, device/browser, input/data, cache, throttling and sampling conditions. Take multiple runs and record raw results, spread and exact measurement method. Distinguish controlled lab results from field data. For web field measurements use p75 of representative visits by relevant device class. Current Core Web Vitals good thresholds are LCP ≤ 2.5 s, INP ≤ 200 ms and CLS ≤ 0.1. Treat lab traces as diagnosis, not field percentiles.

## Find and verify the bottleneck

| Symptom | Inspect | Check after mitigation |
|---|---|---|
| Late visual completion | Navigation, network/resource waterfall, main-thread work, render-blocking assets and actual largest element. | Same cold/warm and network conditions; ensure critical media is prioritized without starving other work. |
| Slow interaction | Input delay, handler processing, presentation delay, long tasks, state renders and layout. | Observe the same real input; check other interactions and focus behavior. |
| Layout shift | Late media dimensions, font swaps, dynamic content and animations. | Record layout shifts and verify responsive states and long text. |
| High memory/CPU | Compare allocation, event subscriptions, timers, animation and node cleanup over repeated interaction. | Verify resource use stops growing and animations respect reduced motion. |
| Large bundles | Compare loaded bytes and execution by entry point, unused features and routes. | Verify navigation still works and performance doesn't move cost to another affected route. |

Use controlled before/after tests and name confidence limits. Prefer minimal evidence-driven changes. Reserve geometry for late content, avoid forced layouts, and isolate expensive work. For motion, prefer compositor-friendly properties when appropriate and stop work when hidden. Check visual/functional regressions when optimizations change timing.

## Accessibility and evidence

Check semantic roles/names/values, keyboard operation, visible focus, meaningful order, screen-reader announcements, error descriptions, normal and large text contrast, zoom/reflow, target size and reduced motion. Use the applicable WCAG version and level; identify the exact criterion, affected state, user impact and evidence. Use automated tools to augment manual test coverage. If a screen reader or device is unavailable, report what remains unmeasured.

A fixture is a searchable catalog with late image layout shifts, route input lag and an inaccessible filter dialog. Record conditions and before traces, implement justified fixes, re-measure the same route and verify keyboard/reduced-motion/zoom and screen-reader checks available on the test host. Compare reported values, keep raw evidence and report any regression.

Return a reproducible checklist, baseline and follow-up evidence, prioritized findings, and impacts not measured. Coordinate UI changes with Hibiki/Miori, device constraints with Ayumi and independent acceptance with Rinne. Release tokens require actual evidence and authorized gate action.
