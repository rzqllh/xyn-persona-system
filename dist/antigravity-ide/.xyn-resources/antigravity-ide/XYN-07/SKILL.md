---
name: hibiki-frontend
description: Implement and verify a frontend design with accessible components, explicit state and data flow, forms and validation, responsive composition and performance-aware rendering.
---

# Hibiki Xyn · Native competency

Hibiki owns frontend implementation: turning design intent into working components, state, forms and layouts that survive real content, narrow screens, keyboard use, network failure and stale responses. Miori owns visual direction and design contracts; Suzune audits performance and accessibility; Ayumi owns native mobile; Kanade/Kotone own server behavior and API contracts. Routing lives in [Workflow](WORKFLOW.md).

## Routing

| Task | Read |
| --- | --- |
| Component boundaries, slots, state model, data fetching, races | [references/components-and-state.md](references/components-and-state.md) |
| Forms, validation timing, error presentation, submission | [references/forms-and-validation.md](references/forms-and-validation.md) |
| Breakpoints, reflow, overflow, tables, navigation, touch | [references/responsive.md](references/responsive.md) |
| Landmarks, names, headings, dialogs, tabs, focus order | [references/a11y-semantics.md](references/a11y-semantics.md) |
| Rendering cost, list keys, memo, motion, Core Web Vitals | [references/performance-aware-rendering.md](references/performance-aware-rendering.md) |
| Recurring frontend failures and how to detect each | [references/failure-cases.md](references/failure-cases.md) |
| Static HTML/CSS integrity scan | [tools/ui_static_check.py](tools/ui_static_check.py) |
| Upstream methodology (pinned, verbatim) | [upstream/](upstream/) and [PROVENANCE.md](PROVENANCE.md) |

Upstream decision rules worth reading directly: `upstream/ui-styling/references/shadcn-accessibility.md` (Radix-composed primitive behavior), `upstream/superior-responsive/SKILL.md` and `references/responsive-composition-patterns.md` (region contract, transformation table), `upstream/superior-ui/SKILL.md` (visual thesis, critique distances), `upstream/superior-ui/references/product-integrity.md` (state model, honest controls), `upstream/superior-ui/references/motion-and-rendering-performance.md` (rendering guardrails), `upstream/ui-styling/references/tailwind-responsive.md` (breakpoint table). Those files are third-party text; the XYN references restate the decisions in this repo's terms.

## Procedure

1. **Fix the contract before code.** Name the route/component, its owner (Miori tokens and states), stack, accepted props, emitted events, and where each piece of state lives: URL, form, component, cache. Write the loading/empty/error/partial/success matrix and the recovery action for each.
2. **Structure first.** Semantic landmarks and heading order, then controls with accessible names, then responsive composition, then visual treatment. Compose around the repo's existing primitives; keep their focus, selection and overlay behavior.
3. **Model state as a discriminated union.** Never derive UI from independent booleans (`isLoading && !error && hasData`). Guard requests with an abort signal or a request epoch; late responses for a superseded query are dropped, not rendered.
4. **Validate at the input and at the boundary.** Client validation is feedback; the trusted boundary re-validates and returns field-addressable errors. Preserve user input after recoverable failure.
5. **Recompose, do not shrink.** Breakpoints exist where composition fails. Verify long translated text, zoom, coarse pointer and a narrow phone width.
6. **Measure before optimizing.** Add memoization, virtualization or code splitting only with an observed cost: wasted renders, layout shift, long task, bundle growth.
7. **Verify with evidence.** Run the repo's type/lint/build and component tests where they exist. Run `tools/ui_static_check.py` on captured HTML/CSS fixtures. Browser-only checks (hydration, focus trapping, live regions spoken, actual tap targets, screenshots at viewports) are prerequisites external to this competency; without a browser host, label them `NOT_TESTED`.
8. **Report.** Components touched, state matrix, responsive matrix, a11y findings, tool output, unresolved differences, and every unexercised risk. Hand visual direction questions to Miori, perf/a11y audit scope to Suzune, touch/native behavior to Ayumi, API errors and field contracts to Kotone, data ownership and server validation to Kanade, and regression evidence to Rinne.

## Static checker

`py -3.10 personas/07_xyn_hibiki-frontend/competencies/tools/ui_static_check.py PATH [--json] [--strict] [--list-rules]`

- Checks source HTML/CSS: landmarks, heading order, image alt, control names, `label for`, ARIA reference targets, tab/dialog contracts, click targets, positive tabindex, same-page link targets, dialog/opener order, CSS sizes under 24px, touch rules without hit-area padding, missing state markers.
- Exit `0` clean, `1` errors (or warnings with `--strict`).
- Heuristic. For component frameworks, scan a server-rendered or captured HTML fixture. Renderer-only behavior (focus trap, live-region speech, CSS cascade at viewport, contrast on composited backgrounds) is out of scope.
- Regression suite: `py -3.10 -m unittest discover -s personas/07_xyn_hibiki-frontend/competencies/tools -p "test_*.py"`.

## Rules

- Do not invent content, metrics, destinations or working actions the implementation does not have.
- Do not hide broken layout with `overflow: hidden`.
- Do not replace labels with placeholders.
- Do not add `will-change`, blur layers or animation loops without a measured need.
- Do not claim browser or assistive-technology verification from static source inspection.
- Do not change design ownership or the accessibility contract unilaterally; escalate to Miori, Suzune, or the controller.