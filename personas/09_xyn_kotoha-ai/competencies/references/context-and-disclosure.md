# Context budgeting and progressive disclosure

Source rules: [writing for agents](../upstream/skills/writing-for-agents/SKILL.md) (two loads, hierarchy, disclosure, sprawl), [skill mechanics](../upstream/skills/writing-for-agents/SKILL-MECHANICS.md) (invocation choice, router), [discovery](../upstream/skills/writing-skills/references/discovery.md) (third-person trigger descriptions).

## Model the running context

Budget every segment that competes for the window on every turn:

| Segment | Always loaded? | Notes |
|---|---|---|
| System/governance instructions | Yes | Highest priority; never concatenate user text into it |
| Task instructions / prompt template | Yes | The prime pruning target |
| Tool definitions | Yes (usually) | Each tool costs schema tokens even when unused |
| Retrieved context | Per call | Select the smallest relevant slice; measure it |
| User data | Per call | Distinct field; do not summarize away fields the decision needs |
| Working reasoning | Per step | Keep out of the consumer-facing output |
| Output | Per call | Bound it; a schema with unbounded arrays is an output budget leak |

When the input approaches the window, the failure mode is silent truncation: the model drops the *earliest* material, which is often the instructions or the critical evidence. Prefer selecting less context over truncating it, and test what happens at the boundary.

## Two loads: context vs cognitive

Always-loaded material spends **context load** (tokens and attention every turn). Material only a human knows to reach for spends **cognitive load** (you are the index). Minimize context load; spend cognitive load only where human judgment matters. A pointer line escapes context load at the price of its own line; material with no pointer rides entirely on the human.

## Information hierarchy

Put, in order of immediacy: in-file steps (what to do, in order) → in-file reference consulted on demand → disclosed reference behind a pointer. The branch is the disclosure test: inline what *every* branch needs; disclose what only *some* branches reach. Sprawl (a long file of all-live lines) is cured by the ladder, not by trimming words.

## Progressive disclosure for prompts and agents

- **Skill/AGENTS.md**: keep the entrypoint a short pointer plus a route table; push depth into reference files, each named by a trigger.
- **System prompt**: branch-specific behavior (say, a refund policy used only by one request type) goes behind a runtime selector, not into the always-loaded prompt.
- **Retrieval**: send the model the top-k *relevant* chunks with provenance, not the whole document. More context is not more accuracy; irrelevant context dilutes attention and adds cost.
- **Tool definitions**: expose the few tools the task needs; summarize and paginate large return values.

## Pointers that fire

A pointer is a reference held in context that names out-of-context material and encodes the condition for reaching it. Its wording, not its target, decides whether the agent reaches it. Front-load the leading word, give one trigger per distinct branch, and cut identity the body already carries. A must-have target behind a weak pointer is a variance bug: sharpen the wording first; inline the material only if sharpening fails.

## Measuring

State a representative input size (p50 and p95) per task class and measure it on real samples. Track both tokens and cost across model tier. A context plan that was never measured is a `Proposal`; a measured reduction with an unchanged eval score is `Observed`.

## Pitfalls

- Summarizing retrieved data before the decision needs it; the summary loses the evidence quote the validator checks.
- Repeating the same instruction in system, task and example "for safety"; duplication inflates salience past its real rank and costs on every turn.
- Restating what the environment already exposes (config, `--help` output); let the environment be the source of truth.
- Hiding a step's later steps only "logically"; disclosure works only across a real context boundary (a handoff or a separate call).