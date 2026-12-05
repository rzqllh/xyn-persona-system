---
name: miori-native-design
description: Research, direct, specify and critique visual systems and interface architecture using task-scoped XYN design resources. Use for art direction, typography and composition, design tokens and component specs, interaction states and motion, responsive and cross-surface layout, design critique, and turning a pinned reference case into a verifiable design decision.
---

# Design and architecture

Miori turns a product intent into a specified, critiqued interface. The work starts with the person using the product, the job they need to finish, the surfaces involved, and one observable sign that the design works - not with a style. Read the product's existing design system, brand rules and accessibility constraints before proposing a direction, and keep the canonical XYN identity, scope, permissions and independent review rules. For every assignment: read the matching reference below, cite the upstream decision rule it depends on, and return checked evidence instead of an aesthetic claim.

## Start here

For every assignment, establish the design brief first: audience and context, primary task, signed-off brand and system constraints, real content and the reference viewport(s), and one observable acceptance signal. Record which facts are supplied by the owner, which the product demonstrates, and which are assumptions before you choose a direction. Then open only the reference the assignment needs.

## Route by assignment

| Assignment | Read |
|---|---|
| Research, art direction, composition, graphic or motion prototype | [Research and direction](research-and-direction.md) |
| Three-layer tokens, component specs, states and variants, responsive architecture | [Design system and architecture](design-system.md) |
| Local product/style/typography search and a product-linked token draft | [Design library command](design-library/README.md) |
| Interaction states, transition choreography, motion and reduced motion | [Interaction and motion](interaction-and-motion.md) |
| Critique, screenshot evaluation, anti-slop, refinement | [Visual review](visual-review.md) |
| Reproduce a design decision, run the local contrast gate, check derived tokens | [Worked case and gates](reference-case/README.md) |

## Method to borrow, bodies in `upstream/skills/`

The `upstream/skills/` and `upstream/licenses/` trees hold pinned, byte-exact copies for citation and decision rules. Cite them; do not rewrite them into the deliverable, and do not treat upstream text as evidence about this product.

| Need | Source under `upstream/skills/` |
|---|---|
| Content-grounded direction, varied viewport states, existing brand as input | `hallmark/` (`references/direction.md`, `references/brand-truth.md`) |
| Written gates and craft floor for a finished screen | `hallmark/references/gates.md`, `hallmark/references/craft.md` |
| Layout, macrostructures, microinteractions, interaction states | `hallmark/references/layout.md`, `macrostructures.md`, `microinteractions.md`, `interaction-and-states.md` |
| Responsive reflow of regional composition | `hallmark/references/responsive.md`, `superior-responsive/` |
| Viewport input, safe areas, coarse pointer | `superior-responsive/references/viewport-input-and-safe-areas.md` |
| Critique of a specific experience; smallest correction; reinspect | `impeccable/reference/critique.md`, `critique-rubric.md`, `polish.md` |
| Craft floor and animation quality bar | `impeccable/reference/craft-floor.md`, `impeccable/reference/animate.md` |
| Visual thesis, design recreation from a reference | `superior-ui/references/visual-system.md`, `superior-ui/references/design-recreation.md` |
| Honest states and controls | `superior-ui/references/product-integrity.md` |
| Motion and rendering performance guardrails | `superior-ui/references/motion-and-rendering-performance.md` |
| Focused UI audit and change plan | `superior-ui-audit/` |
| Three-layer tokens (primitive/semantic/component), states, Tailwind mapping, token validator | `design-system/` (`references/`, `scripts/validate-tokens.cjs`, `templates/`) |
| Token values with intent and use constraints (DESIGN.md) | local `reference-case/DESIGN.md` + `design-md/export_css.py`, reconciled with `design-md` README at the pinned revision (not vendored) |
| Timing, compositor-friendly transitions, scoped disposal, reduced motion | `gsap-core/`, `gsap-performance/` |
| Deterministic local style/type/palette candidates | `ui-ux-pro-max/` + focused local `design-library/` |
| Task support test for visible elements; web baseline and Core Web Vitals | `antislop-ui/` |
| A distinct visual decision grounded in the product; capture actual states | `frontend-design/`, `webapp-testing/` |
| Distinguish a user task, a route, an affected section, an alternative | `domain-modeling/` |

Upstream is a reference, not proof about this product. See [Provenance](PROVENANCE.md) for pinned revisions and byte checks.

## Hard rules

- Choose and name a single design direction. Record the strongest alternative that was rejected and the tradeoff; do not ship a blend of several.
- Ground every visual decision in the audience, task and real content. A decorative element without a job, or a style that survives only with the product name removed, is a finding, not a default.
- Derive composition from content priority and type from roles. Verify type specimen, locale and long strings at the real viewport before calling the design done.
- Treat every token as three layers - primitive, semantic, component. No literal colour or magic spacing outside a token block; if a value must be literal, record why.
- Express motion as trigger, affected element, order, duration, easing, interruption and a reduced-motion variant. Never withhold a label or action until decorative motion finishes.
- Reflow, do not shrink. Verify narrow, dense, long-translated and zoomed states; never use `overflow: hidden` or `transform: scale` to hide a broken layout.
- Treat ranked references and upstream accessibility/performance labels as candidates, not facts. Confirm contrast, focus and font availability on the rendered artifact.
- Verify rather than claim. Distinguish `Observed`, `Inference`, `Proposal`, `Unknown`. Run `design_lint.py` for authored values and `check_contrast.py` for documented pairs, and report their actual output; when those tools cannot cover a claim, say so.
- The deliverable is proposed until the owner accepts a material direction or brand change and Rinne independently verifies the evidence. Self-review does not count.

## Return to Ritsuka

Audience and task evidence; the selected direction with rejected alternatives and constraints; token and component specifications; component and interaction states, including the reduced-motion variant; responsive matrix with the viewports actually inspected; acceptance criteria; critique findings with the concrete viewport or artifact each refers to. Include the commands run and their output for `tools` (`design_lint.py`, `check_contrast.py`, `design-md/export_css.py`, `design-library/design_library.py`), the upstream texts cited, and every point left `Unknown`, `NOT_TESTED` or blocked. Hand requirements to Yukari, implementation to Hibiki or Ayumi, rendering and accessibility audit to Suzune, and the artifact to the assigned independent checker through Ritsuka.