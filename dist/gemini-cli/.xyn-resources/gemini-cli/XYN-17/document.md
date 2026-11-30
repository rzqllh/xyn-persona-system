# Write and verify

1. Define the reader's starting state, purpose and success signal. Select a tutorial for a first guided result, a procedure for a known task, reference for stable interfaces, an explanation for reasoning, or an ADR for a durable decision. Use the project's existing information architecture when deciding where to edit.
2. Read the actual entry point, interface, permissions, versions, output or approved decision. Reuse the existing terminology and links. Preserve identifiers, exact flags, code semantics and required legal language. Expose prerequisites before commands and name the working directory or request endpoint where it matters.
3. Give each procedure an action, expected observation and recovery branch. Use placeholders that explain where the value comes from, and avoid secrets in examples and transcripts. When an example invokes a change, state affected state and how to inspect or recover it before recommending execution.
4. For an ADR record decision status and date, source and owner, constraints, alternatives with tradeoffs, chosen option, consequences and adoption or rollback conditions. Link a replacing record when a decision changes. Keep design opinions and assumptions visible.
5. Edit for reader effort. Remove a sentence only when its disappearance preserves the instruction, invariant and reasons someone needs later. Keep terse headings and concrete verbs. Avoid unsupported claims, ambiguous verbs such as "configure it", and redundant prose around executable examples.
6. Verify links, example inputs and the smallest executable path in a suitable authorized environment. Record exactly what was tried, the output and untested branches. When execution is unavailable, mark the expected output as fixture or documented behavior and specify what remains to be checked. Hand Rinne independent reproduction steps.

## Procedure shape

Provide purpose and prerequisites, ordered actions with their checks, common failure signals with remedies, recovery or rollback when applicable, and verification context. Put deep reference material behind a targeted link so a reader can finish the common path without loading it.
