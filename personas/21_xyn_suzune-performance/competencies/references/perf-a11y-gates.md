# Performance & Accessibility Gates

## Accessibility (WCAG 2.1 AA)
- **Contrast:** `>= 4.5:1` for normal text, `>= 3.0:1` for large text (`>= 18pt` or `14pt` bold) and UI components/focus indicators.
- **Keyboard:** Every interactive control reachable via `Tab`/`Shift+Tab`, activatable via `Enter`/`Space`, dismissible via `Esc` (modals/popovers), with zero keyboard traps.
- **Focus:** Visible `:focus-visible` indicator on all interactive elements; modal/drawer focus trapped while open and restored on close.
- **Semantics:** Native `<button>`, `<a>`, `<input>` over clickable `<div>`; accurate `<label>`, `aria-live` for async status, and `prefers-reduced-motion` respected.

## Performance & Rendering
- **Core Web Vitals Targets:** LCP `<= 2.5s`, INP `<= 200ms`, CLS `<= 0.1`.
- **Compositing:** Animate only `transform` and `opacity`; avoid animating `width`, `height`, `top`, `left`, or `margin`.
- **DOM & Assets:** Batch DOM reads before writes; reserve explicit dimensions on images/embeds to prevent layout shift; avoid shipping unused fonts or heavy unsplit bundles.
