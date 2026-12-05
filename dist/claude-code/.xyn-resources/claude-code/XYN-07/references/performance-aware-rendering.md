# Performance-aware rendering

Measure the observed bottleneck before adding memoization, virtualization, code splitting, or animation machinery. Name the measurement and the user-facing cost it represents, such as an excessive render, long task, layout shift, or bundle growth.

## Rendering practices

- Keep list keys stable and based on record identity.
- Reserve media and async content dimensions to limit layout shifts.
- Prefer transform and opacity for motion when they fit the effect. Respect reduced-motion preferences and clean up listeners, observers, timers, and animation contexts on unmount.
- Avoid repeated synchronous layout reads mixed with writes. Batch measurements when layout data is genuinely required.
- For large lists, virtualize only after representative data shows that rendering cost warrants it. Preserve keyboard navigation and screen-reader context in the virtualized result.
- Split code at meaningful route or feature boundaries, then verify loading and failure states for the split resource.

## Evidence

Capture a baseline and a comparable post-change measurement using the real route and representative content. Report the environment, sample, and limitations. A checklist or static scan is not a performance measurement.
