# Task decomposition

Source rules: [writing for agents](../upstream/skills/writing-for-agents/SKILL.md) (split by sequence vs invocation; completion criteria), [skill mechanics](../upstream/skills/writing-for-agents/SKILL-MECHANICS.md) (when a separate invocation earns its context load), [brainstorming](../upstream/skills/brainstorming/SKILL.md) (approach choice before build).

## Decide whether to split

A single prompt holds one decision well. Split only when one of these is true, and name which:

| Reason | Signal | Cost of splitting |
|---|---|---|
| Independent decisions | Several decisions that do not share context (extract vs. classify vs. summarize) | More calls, more latency |
| Localizable failure | A wrong answer is hard to attribute to one step | Each hop needs a contract |
| Context pressure | Inputs no longer fit after honest budgeting | Lost context between steps |
| Different trust levels | A step must never see untrusted text | Trust boundary must be enforced in code |
| Different model tiers | One step is cheap/deterministic, another needs reasoning | Two configs to keep in sync |

When a single-step baseline passes the eval, a chain is a `Proposal`; do not adopt it as an "improvement" without a paired comparison.

## Shape the split

- **Router**: a first call classifies the request and selects a branch. Test the router separately; a router error propagates to every branch. Keep the set of routes small and the unknown route explicit.
- **Chained prompts**: each step consumes a typed input and emits a typed output. The edge is the contract; validate it before the next step.
- **Single agent with tools**: one prompt, several tools. Prefer when the decision is coherent and tools are the right granularity; watch context accumulation across turns.
- **Subagents**: separate contexts for independent subtrees. Each subagent gets its task, its tools and its evidence contract; return structured results, not transcripts.

## Completion criteria per step

Each step ends on a checkable bound ("every evidence quote is a substring of the source", "every modified record is accounted for"), not "understanding reached". A vague bound invites premature completion as attention slips to the next step. Where a later step tempts rushing the current one, hide the later steps across a real context boundary (a handoff or a separate call), not by prose.

## Interfaces between steps

Define for each edge: input type, output schema, failure signal (valid `abstain`/`error`), retry policy (transient only), and what the downstream does on a failure. A step that silently substitutes a default on failure turns a visible abstention into a hidden wrong answer.

## Picking the model tier per step

Map each step to the cheapest tier that passes its eval: deterministic extraction → code; classification → small model with schema; multi-step reasoning → larger model. A larger model on a deterministic step buys nothing and costs more; record the pairing.

## Pitfalls

- Decomposing to "look sophisticated" when one call passes the eval.
- A router whose routes overlap so the model flip-flops across repetitions.
- Passing the full previous transcript to the next step; pass the typed result and the evidence it needs.
- Retrying a step whose failure was semantic (wrong answer), not transient (timeout); retries inflate cost and hide the bug.