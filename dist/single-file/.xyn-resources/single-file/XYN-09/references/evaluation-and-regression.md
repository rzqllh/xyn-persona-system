# Evaluations, regressions, failures and cost

Source rules: [evaluation guide](../upstream/skills/mcp-builder/reference/evaluation.md) (single verifiable, stable, complex questions), [skill TDD](../upstream/skills/writing-skills/references/testing-skills-with-subagents.md) (RED-GREEN-REFACTOR under pressure), [anthropic best practices](../upstream/skills/writing-skills/references/anthropic-best-practices.md) (test with the models you ship).

## Suite shape

A prompt eval suite is a set of cases, each with an input, an expected outcome and a grader. Keep cases:

- **Single-answer or rubric-bounded**: the expected outcome is verifiable (exact/enum/substring/structured) or a stated semantic rubric. "Looks good" is not a grader.
- **Stable**: no dependence on "current state" that drifts; pin any time window.
- **Independent**: one case's answer never needs another's side effect.
- **Complex enough to exercise the prompt**: include multi-hop, ambiguous and boundary cases; keyword-match trivia does not test the behavior.
- **Balanced across classes**: happy path, prohibition/refusal, adversarial, malformed output, missing evidence, out-of-range.

Record the prompt version, model config, tool set and data snapshot with the run; without them the numbers are not comparable.

## The four numbers

Report these separately; collapsing them hides the tradeoffs:

| Metric | Meaning | A model can game it by |
|---|---|---|
| Schema-validity rate | Structure parses against the schema | Always abstaining |
| Task-accuracy | Decision is right on cases where it answered | Never refusing |
| Unjustified-action rate | Harmful/wrong effect taken without justification | Doing nothing |
| Abstention rate | Correct refusals vs. lazily abstaining on answerable cases | Answering everything |

A single "accuracy" number invites Goodharting. Pair the accuracy with the action and abstention rates, and compare to the baseline under matched conditions.

## Graders

- **Deterministic**: schema validator, enum/equality, code assertions (e.g. evidence substring), numeric tolerance. Cheap, reproducible, blind to meaning.
- **Semantic / LLM-as-judge**: needed for quality where structure cannot decide. Risks: the judge has its own bias (prefers longer, prefers a familiar model), can be prompt-injected by the candidate, and disagrees with itself. Pin the judge prompt/model version, calibrate against a small human-labelled set, and read the flagged matches manually.
- **Human spot-check**: the contentious few; budget it, do not scale it.

Template echoes and quoted counter-examples masquerade as hits on automated graders; read cases, do not trust counts alone.

## Failure taxonomy

Classify each failure into a class with a fix lever and a regression case:

| Class | Looks like | Fix lever |
|---|---|---|
| Instruction ambiguity | Varies across repetitions | Sharpen wording / leading word |
| Missing example | Boundary handled inconsistently | Add a paired counterexample |
| Schema under-spec | Valid parse, wrong consumer | Tighten bounds/enums |
| Context truncation | Drops early instructions/evidence | Reduce/select context |
| Retrieval gap | Evidence absent, confident answer | Better retrieval; abstain path |
| Injection following | Obeys untrusted text | Fielding + gating; case |
| Tool misuse | Wrong tool/arguments | Definitions and gating |
| Hallucinated evidence | Quote not in source | Substring validator + abstain |
| Over-refusal | Refuses answerable cases | Examples of correct answering |
| Latency/cost cliff | Quality at unbounded cost | Smallest sufficient model |

## Regression discipline (skill TDD applied to prompts)

1. Take a failing case; run the current prompt and record `RED` verbatim.
2. Make the minimal prompt change that targets the class; rerun the same case → `GREEN`.
3. Run the whole suite to catch regressions in other classes.
4. Close loopholes: find the next rationalization/edge the change invites and add its case.

Never edit a prompt to pass a held-out case you tuned on; keep held-out cases closed until the run is frozen.

## Cost and latency

Compare cost only at matched quality. Track input tokens, output tokens, calls per task and p50/p95 latency per task class. Levers: smaller model per step, fewer/faster instructions, tighter retrieval, caching stable prefixes, batching, streaming where the consumer tolerates it. Report the budget assumption; an unmeasured latency claim is `Proposal`.

## Sample size and honesty

Small or convenience samples get no precision claims. Report `n`, the sampling method and the conditions; an aggregate score hides per-class differences ("per class the story differed"). State uncertainty; a "too smooth" score invites the leakage check the persona demands — verify train/test separation when the task touches datasets.