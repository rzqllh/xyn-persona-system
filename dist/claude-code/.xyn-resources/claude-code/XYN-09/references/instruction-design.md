# Instruction design

Source rules: [anthropic best practices](../upstream/skills/writing-skills/references/anthropic-best-practices.md) (degrees of freedom, concision, descriptions), [writing for agents](../upstream/skills/writing-for-agents/SKILL.md) (leading words, negation), [discovery](../upstream/skills/writing-skills/references/discovery.md) (trigger-only descriptions).

## One contract, one order

Write the instruction top-down by priority: role and hard constraints, then the decision and its inputs, then output format, then examples. A reader that stops early must still have the constraints. Put the highest-cost failure first; a late rule loses to an early pattern.

A workable skeleton:

1. **Job**: one sentence naming the decision and its consumer.
2. **Trusted inputs** and **untrusted inputs**, labelled as separate fields.
3. **Rules**: positive, ordered, each tied to a failure it prevents.
4. **Output schema**: fields, bounds, enums, `unknown`/`abstain` reason.
5. **Edge behavior**: what to do on missing evidence, conflicting inputs, out-of-range values.
6. **Examples**: only boundary cases and counterexamples.

## Match degrees of freedom to fragility

From the Anthropic reference: high freedom (prose instructions) where several approaches work; medium (pseudocode/template) where a preferred pattern exists; low (exact script, few parameters) where a sequence must be followed. Structured output and tool calls are low-freedom by nature; encode them in a schema, not in prose. A classic error is a long prose paragraph describing a JSON shape — the schema is the contract, the prose duplicates it and drifts.

## Positive phrasing

State the target behavior; the banned one then never enters context. "Write one-line comments" beats "don't write multi-line comments", because negation drags the forbidden behavior into attention. Keep a prohibition only as a hard guardrail that cannot be phrased positively ("never expose credentials"), and pair it with the positive target.

## Few-shot vs rules

| Use rules when | Use few-shot when |
|---|---|
| The boundary is expressible ("urgent if `P1` appears in the subject") | The boundary is a judgment call across many shapes |
| Cost/latency matter and examples are long | One example settles an ambiguity faster than prose |
| The behavior must be auditable | The output format is intricate and a template helps |

Rules for few-shot:

- Each example earns its tokens against a failing case; delete examples the baseline already passes.
- Pair each positive example with a counterexample near the boundary ("this *looks* urgent but is not: here's why").
- Keep examples byte-identical across runs; examples that drift are prompt changes.
- Watch imbalance: many happy-path examples and no refusal example trains the model to never refuse. Include at least one correct refusal.
- Label roles correctly. A user-turn example that says "do X" can be imitated as an instruction; a system-turn instruction is a rule.

## Leading words and compact guidance

A single token the model already associates with the behavior ("tight", "red", "triage") anchors a region of behavior cheaper than a sentence. Apply it for repeated concepts, and route via the same word in the pointer/description so the agent reaches the material reliably.

## Descriptions and triggers

For a skill or a tool, the description exists to decide *when to reach it*, not to summarize what it does. A description that summarizes the workflow becomes the shortcut the model follows instead of reading the body. Start with the trigger ("Use when…"), list the distinct branches, and stop. The linter flags a missing trigger and an over-long description.

## Diff discipline

Every prompt change is a version. Record the failing case it targets, the expected observable change, and the eval rerun. A prompt edited in place with no version has no comparison and therefore no evidence.