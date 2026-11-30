# Frontend implementation and fidelity

Load [Skill](SKILL.md) for routing; this file is the branch-level procedure.

## Establish the implementation contract

Start with Miori's design intent, component inventory, tokens, interaction states, reference viewport(s) and expected responsive behavior. If direction is missing, make the smallest reversible assumption, state it, and flag anything that needs Miori's decision (new variant, new token, changed hierarchy).

Record before coding:

- route and components, each with its single responsibility and public props/events;
- state ownership per data: URL (shareable filters, tab, pagination), form local (input draft, touched), server cache (list/detail data), cross-tree (theme, session), server-only (secrets, privileged fetch);
- the state matrix: initial, loading (with or without prior content), empty (first use vs filtered), partial/stale, permission denied, validation, error with retry, success;
- existing primitives for focus, overlays, selection, i18n that must not regress.

Functional acceptance (state transitions, keyboard path, race handling) and visual acceptance (composition, hierarchy, token use) are separate passes.

## Implement component, state and data boundaries

1. **Structure.** Semantic landmarks, one `h1`, ordered headings, native controls. See [a11y semantics](references/a11y-semantics.md). Overlays: focus moves in, is contained, Escape closes, focus returns to the opener.
2. **State.** Discriminated union, not boolean soup. Loading keeps prior content marked `aria-busy` or shows a stable skeleton with reserved space. Each state shows the user's available action.
3. **Data.** Validate external payloads at the boundary. Abort or epoch-guard superseded requests. Independent requests run in parallel. Post-mutation refresh has one named owner. Server secrets stay server-side.
4. **Forms.** Labels persist, validation near the field and at the trusted boundary, field-addressable errors from the API, duplicate submit prevented. See [forms and validation](references/forms-and-validation.md).
5. **Responsive.** Token roles over ad-hoc values. Breakpoints where composition fails; verify narrow, expected and wide widths, long translated text, zoom, coarse pointer. See [responsive](references/responsive.md).
6. **Rendering.** Transform/opacity for motion, reduced-motion honored, list keys stable, no measure-less memoization, media has intrinsic size. See [performance-aware rendering](references/performance-aware-rendering.md).

## Verify and hand off

Exercise: main path; keyboard and focus journey; loading, empty, error and retry; a rapid-navigation race (second filter or route change before the first resolves); reduced motion; narrow and wide layouts with long content.

Run the repo's type/lint/build and component tests where available, plus the static checker on captured fixtures. Browser-only checks are legitimate prerequisites; without a browser host report them as `NOT_TESTED`, not as passing. With screenshots, compare the same route, states and viewport against design references and record differences in [design recreation terms](upstream/superior-ui/references/design-recreation.md).

Fixture pattern (filterable work queue in `fixtures/`): URL filter restoration, loading and empty rows, retry after rejection, focus restoration after a detail dialog, no stale result after a fast second filter, narrow layout readability.

Return components touched, token/intent mapping, state and interaction evidence, static-check output and unresolved differences. Send design questions to Miori, perf/a11y audit scope to Suzune, mobile touch/native behavior to Ayumi, contract/error-shape disputes to Kotone or Kanade, and regression evidence to Rinne. Do not change design ownership, accessibility contracts or default frameworks without the owner's decision.

## Failure triage

For recurring failures (double submit, stale render, hydration mismatch, keyboard trap, overflow, layout shift), use [failure cases](references/failure-cases.md) to locate the owner layer before patching the symptom.