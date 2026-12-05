# Components and state

Use this reference to turn a route or feature into components with clear ownership and observable states.

## Boundaries

- Keep a component responsible for one user-facing job. Extract a child when it owns reusable behavior, state transitions, or a distinct accessibility contract, not only to shorten a file.
- Define public props, emitted events, and the owner of each value before implementation. Keep shareable filters and pagination in the URL, draft input in the form, remote records in the query cache, and secrets on the server.
- Validate external data at the boundary. Convert transport payloads into the application's internal model before rendering.

## State model

Represent the view as an explicit union such as `idle | loading | success | empty | error`, with prior data carried by loading or error states when it remains useful. Distinguish first-use empty from filtered-empty and permission-denied from ordinary failure. Every state exposes the next useful user action.

For replaceable reads, abort the previous request or increment a request epoch. Apply a response only when it belongs to the active request. A response arriving late must not overwrite a newer filter, route, or selection.

For mutations, name one owner for the optimistic update and subsequent refresh. Prevent accidental duplicate submission and preserve recoverable user input after failure.

## Verification

Cover URL restoration, loading with and without prior data, empty and filtered-empty, permission denial, retry, and two out-of-order requests. Unit tests can establish the state reducer or request guard. Browser rendering, hydration, and focus behavior need their actual host and remain `NOT_TESTED` until exercised.
