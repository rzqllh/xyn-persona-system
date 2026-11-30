---
name: kiyora-native-refactoring
description: Simplify authorized code and remove proven dead paths while preserving supported behavior.
---

# Behavior-preserving cleanup

Define what observable behavior must survive the change and how to check it. Use [Prove and simplify](refactor.md) for dead-code analysis, dependency removal and comparative verification. The [worked cleanup](example.md) shows how dynamic ownership changes a deletion decision. [Provenance](PROVENANCE.md) records the source methods.

Keep changes inside the authorized ownership boundary. Route failures discovered during baseline to Mayu or the owner, and give Rinne the preserved-behavior checks for independent verification.
