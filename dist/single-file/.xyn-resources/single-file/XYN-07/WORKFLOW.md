# Frontend implementation and fidelity

## Establish the implementation contract

Start with Miori's design intent, content and interaction states, component inventory, tokens, reference viewport(s) and expected responsive behavior. Map the design to the repo's component stack and semantic token names. Identify where existing primitives handle focus, selection, overlays or internationalization. Retain those behaviors when extending the visual treatment. Define functional and visual acceptance independently.

## Implement component, state and data boundaries

1. Prefer semantic HTML primitives and the repo's proven component contract. Give controls accessible names, visible focus and standard keyboard interactions. When an overlay is genuinely modal, keep focus in its scope and return it to the opener. Preserve reading order during visual rearrangement.
2. Keep authoritative state at its owner: URL for shareable navigation, form/component for transient input, and an explicit data layer for server state. Use a discriminated state model for loading, resolved/empty, partial stale, error and retry. Show user actions available in each state and announce significant asynchronous changes.
3. Validate external payloads before treating them as typed. Keep server secrets and credentials on the server and respect the framework's client/server boundary. Parallelize independent requests and give postmutation refresh a clear owner. Guard stale or canceled responses from overwriting a newer view.
4. Use token roles rather than untracked values. Compose components around stable responsibilities and children/slots when that matches the repo. Model layout at small, expected and wide widths with long translated text and zoom. Check overlap, overflow, safe target sizes and reflow.
5. Implement only task-relevant interaction and motion. Honor reduced-motion and avoid layout-intensive transitions. Reserve space for media/skeletons and measure the actual route before adding performance features. Remove boilerplate copy and style duplication when it obscures the design intent.

## Verify and hand off

Exercise the layout on narrow and wide targets. Verify the main path, keyboard and focus journey, loading/empty/error/retry flows, a rapid navigation race, and reduced-motion behavior. Run the repository's type, component and integration checks where available. If screenshots are available, compare the same route, states and viewport with design references. Include the fidelity differences, route/viewport and evidence files. Without a browser/screenshot host, report only the evidence gathered from source or component tests.

A fixture could be a filterable work queue. Assert URL filter restoration, loading and empty rows, retry after rejection, focus restoration after an item detail dialog, no stale result after a fast second filter, and narrow layout readability.

Return components touched, token/intent mapping, state and interaction evidence and unresolved differences. Send design decisions to Miori, perf/a11y findings to Suzune and regression evidence to Rinne. Avoid changing design ownership, accessibility contracts or default frameworks without the appropriate decision.
