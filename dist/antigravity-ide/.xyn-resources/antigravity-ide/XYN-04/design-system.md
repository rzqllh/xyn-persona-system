# Design system and architecture

A design system is the contract between design intent and implementation. Specify it in three layers so implementation can reuse and review can audit it. Cite the upstream rule from `upstream/skills/design-system/` (token architecture, component specs, states) rather than paraphrasing it loosely.

## Three-layer tokens

Record primitive, semantic and component tokens with the role each serves and where it is allowed to appear.

- **Primitive** - raw scale values: colour ramps, spacing scale, type scale, radii, shadows. No intent, only available values.
- **Semantic** - role tokens that name use: `surface`, `on-surface`, `action`, `on-action`, `danger`, `focus-ring`, `border`. Components consume these.
- **Component** - per-component tokens that resolve to semantic tokens (`button-action`, `button-on-action`, `field-border`). Use only when a component genuinely diverges; otherwise reference the semantic layer.

Rules: one canonical name per role; no literal value in component code that is not a token; a divergence that several screens need is fixed at the token layer, not per screen. When a token moves between layers, record the migration so old references are not silently orphaned. See `upstream/skills/design-system/references/token-architecture.md` and `primitive-tokens.md`, `semantic-tokens.md`, `component-tokens.md`.

## Component specification

For each component, specify: purpose and when to use it, anatomy (parts and required labels), tokens per part, all states, and the allowed variants - nothing invented beyond the product.

- States: rest, hover, focus-visible, active/pressed, selected, disabled, loading, error, empty where relevant. Specify the focus ring against the actual surface.
- Variants: size, density, emphasis, surface. A variant exists only when a real product task needs it.
- Content: label rules, maximum length, locale and long-string behavior, and what happens to layout when the label grows.

See `upstream/skills/design-system/references/component-specs.md` and `states-and-variants.md`.

## Responsive architecture

Define composition regions and the order they survive at each supported width; breakpoints exist where a composition fails, not on a device list. Pair this with `superior-responsive/references/responsive-composition-patterns.md` and `viewport-input-and-safe-areas.md`, and verify narrow, dense, long-translated, zoomed and coarse-pointer states.

## Validate authored tokens and usage

- `design_lint.py` reads authored CSS/markup for structural gates (for example transitions on layout properties, missing reduced-motion, hidden-at-rest content, untokenised colour). Run it on the artifact before visual review; it does not render, so contrast and viewport claims stay with the contrast gate and the browser.
- `design-md/export_css.py reference-case/DESIGN.md` derives CSS custom properties from the `DESIGN.md` front matter and errors on collisions or unsupported formats. Use it to check that the documented token set is internally consistent.
- The upstream `design-system/scripts/validate-tokens.cjs` is copied byte-exact for citation; it is a Node tool and is not executed offline by this kit.

## Architecture boundary

Visual direction and component contracts belong here. Component implementation, data flow and state storage belong to Hibiki; native mobile composition to Ayumi; rendering and accessibility audit to Suzune. Hand off with the token set, the states and the responsive matrix, then verify the implementation against them under the same evidence conditions.