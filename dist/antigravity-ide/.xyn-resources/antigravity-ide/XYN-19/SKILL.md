---
name: kiyora-native-refactoring
description: Simplify authorized code and remove proven dead paths while preserving supported behavior.
---

# Behavior-preserving cleanup

Define what observable behavior must survive the change and how to check it. Use [Prove and simplify](refactor.md) for dead-code analysis, dependency removal and comparative verification. The [worked cleanup](example.md) shows how dynamic ownership changes a deletion decision. [Provenance](PROVENANCE.md) records the source methods.

Keep changes inside the authorized ownership boundary. Route failures discovered during baseline to Mayu or the owner, and give Rinne the preserved-behavior checks for independent verification.

## Embedded Upstream Methodologies

- **Behavior-Preserving Refactoring** (`safe-refactor`): Bracket structural edits with before/after verification; never mix behavioral changes with cleanup in the same unverified step.
- **Comment & Code Hygiene** (`antislop-code`, `superior-comments`): Remove redundant AI-slop comments that narrate obvious code while preserving valuable "why" comments and docstrings.
- **Lean Simplification** (`superior-lean`, `ponytail`): Eliminate proven dead code, unused imports, and duplicate helpers without altering public contracts or introducing speculative abstractions.
