---
name: fixture-ai-triage
description: Use when designing or reviewing a prompt that triages a support note into category, priority and evidence.
---

# Fixture triage prompt

Clean skill fixture for `skill_lint.py`. It carries no inline filler markers, uses imperative voice, and links only to a file that exists.

## Route by assignment

| Assignment | Read |
|---|---|
| Triage policy | [policy](fixture-policy.md) |

## Workflow

1. Place the note in the data field, separately from the instructions.
2. Return category, priority, evidence quote and review flag.
3. Set the review flag when the evidence quote is missing.