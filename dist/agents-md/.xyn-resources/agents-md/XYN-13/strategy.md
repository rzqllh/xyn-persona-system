# Test strategy

Record the criterion, entry point, setup, action and expected observable result for each case. Include the invariant after failure and the state a retry can safely start from. Use the smallest seam that exposes the behavior. Choose a unit test for local rules, a contract test for protocol or persistence boundaries and a thin end-to-end case for the path users take. A passing mock can establish the caller's response to a dependency result. Exercise the real boundary separately when its behavior is material.

## Design a regression

1. Capture the failing behavior through the relevant entry point. Make the smallest fixture that preserves the original symptom. Seed random inputs and record the seed if replay matters.
2. Run a focused assertion on the baseline and inspect the failure. A setup failure, timeout, missing package or assertion on the wrong state does not establish a regression. For an already-fixed baseline, use an authorized prior candidate or a reversible local fault to demonstrate that the assertion detects the defect.
3. Run the same assertion after the smallest behavior change. Verify the external response and any affected persisted state, file bytes or side effects.
4. Refactor with the regression in place. Rerun the focused case and the related contract or suite before describing the result. Preserve the baseline and candidate identities with both runs.

## Map coverage to risk

| Risk | What to exercise | What to observe |
| --- | --- | --- |
| Input boundary | Representative valid, missing, malformed and limit values | Documented response, preserved state and bounded work |
| State or retry | Normal transition, repeated request and failure before/after commit | State transition, visible side effect count and remaining retry path |
| Concurrent work | Two callers paused at the same meaningful boundary with explicit barriers | Invariant holds for allowed schedules, without relying on sleep |
| Compatibility | Old state or data through the current entry point | Existing callers still receive the expected result |
| Scope or cleanup | Allowed, denied and interrupted operation | Changes only within the authorized location, with cleanup checked |
| User journey | One representative success and focused recovery cases | User-visible UI, persisted intent and meaningful failure feedback |

Start with one case per materially different branch or boundary and add cases for combinations that can change the outcome. Track the cases against the acceptance criteria. A coverage percentage can point to untested branches. It cannot replace criterion coverage or predict the failure rate in production.

## Keep runs isolated

Use fresh temporary directories, a fresh database or transaction, and per-test browser contexts as appropriate. Inject time, randomness and external responses through the normal supported seams. Use deterministic fixtures and deny external egress for offline evaluation. Preserve the failing seed, trace or state before cleanup. Restore touched state even when assertions fail. A pass on retry leaves the initial failure in the record. Classify the fluctuation and investigate its cause before citing a reliable result.

## Browser path

Browser checks require a locally available Playwright runner and a compatible browser binary. Start only an authorized local application in test configuration. Wait for its readiness endpoint or application marker, then prefer role, name and stable test IDs for user actions. Wait for the specific visible or persisted result using Playwright's assertions. For example, after retrying a save, expect one visible saved row and verify that a fresh route load still shows one row. Capture a targeted trace or screenshot on failure, redact private values and close the context and process. Use injected local responses for failure cases. If the runner or browser is absent, report that limitation and use component or contract checks for the behaviors they cover. Keep the browser result untested.

## Evaluate structured output

Start with fixed input/output pairs, then add missed boundary and invalid cases. Declare the output schema and acceptance predicates before reading results. Use deterministic assertions for schema, allowed values and evidence references. For judgments that need interpretation, describe a rubric with allowed outcomes, review borderline cases independently and save representative counterexamples. Record the model and settings if inference is used. Keep providers and tool calls stubbed for offline runs and keep runtime claims conditional on real execution evidence.
