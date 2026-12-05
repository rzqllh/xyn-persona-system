# Forms and validation

## Input contract

- Give each control a persistent visible label. Use helper text and field-level error text with a stable relationship such as `aria-describedby`.
- Validate at a timing appropriate to the field. Avoid announcing errors before a user has had a reasonable opportunity to enter a value. Revalidate on correction and before submit.
- Treat client-side checks as feedback. Validate again at the trusted service boundary and map returned field errors to the corresponding controls.
- Preserve submitted values after recoverable server or network failures.

## Submission states

Model idle, submitting, field-invalid, server-rejected, network-failed, and succeeded states explicitly. Prevent accidental duplicate submits while a request is active. Keep the submit action's label and disabled behavior truthful, and provide a clear retry or correction path after failure.

For asynchronous validation, bind the result to the current input value or abort superseded checks so stale feedback cannot label newer input incorrectly. Do not expose secrets or detailed server internals in user-facing errors.

## Verification

Check label association, keyboard order, error association, correction after invalid input, preserved values after failure, repeated submission, and server error mapping. A static scan can inspect names and references. Focus movement, live-region announcement, and real form submission require browser or assistive-technology testing.
