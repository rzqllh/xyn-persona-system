# Prompt and evaluation workflow

Method for taking a request that is part product goal, part prompt fiddling and part hope, and returning a contract-backed, eval-grounded recommendation to Ritsuka. Each phase has an exit artifact. Do not leave a phase on prose confidence; leave it by writing the artifact that the exit condition names. Phases interleave on small tasks, but every artifact must exist before sign-off (last table).

Honesty bar first: every claim in this workflow is one of `Observed` (a parser result, a logged run, a file inspected), `Inference` (a deduction from evidence) or `Proposal` (a design suggestion). A number is `Observed` only with the sample and the conditions attached.

## 0. Frame the task

Recover the decision, not the prompt. Write one line each:

- **Decision**: what the model decides or produces, and what a consumer does with it.
- **Actor and authority**: who invokes it, with what permission, on whose data.
- **Inputs**: trusted (system/governance), user data, and untrusted context (retrieved text, tool results, attachments). Keep these three lands distinct from the start; the separation in phase 4 depends on it.
- **Determinism**: is the output checked by a rule (schema, enum, threshold) or by judgment? Rule-light, judgment-heavy output needs a semantic grader; pure rules should be code, not a model call.
- **Failure budget**: what a wrong output costs (silent wrong answer vs. refused answer vs. extra latency), because it decides which errors the eval weights.

Handle vagueness the way the brainstorming gate does (`upstream/skills/brainstorming/SKILL.md`): pick the approaches first, size the design, then get approval of the design before touching the prompt. The owner's "make it smarter" is not an acceptance condition; convert it to the decision and the failure cost or record it as an open question.

Exit: a `Contract` block. If the decision cannot be named, hand it back to Ritsuka (likely a Yukari requirements task) instead of writing a prompt.

## 1. Eval-first sketch

Before writing a single instruction, define how the behavior will be measured:

1. **Target behavior** in observable terms, in the form of a small set of eval cases, each with a single verifiable outcome or a stated semantic rubric.
2. **Prohibition cases**: inputs where the correct response is a refusal, an abstention, escalation or a `review` flag, not a confident answer.
3. **Adversarial cases**: untrusted text carrying instructions, malformed tool output, missing evidence, boundary and out-of-range values, unknown category.
4. **Graders**, one per case class: deterministic (parse, exact/enum match, regex-free schema check, code assertions) versus semantic (rubric with pass criteria) versus human spot-check for the contentious few. Automated counts overstate success on semantic graders; read the flagged matches.
5. **Baseline**: the unchanged current prompt/model, or the deterministic rule-based path, or "no system prompt". A baseline that is not comparable (different model, data, temperature or tools) is not a baseline.

Exit: a `Cases` table with at least one happy, one prohibition and one adversarial case, and a named grader per case. If the task has no measurable failure, say so; do not manufacture metrics on a convenience sample.

## 2. Design the prompt (eval-driven)

Design order, each choice tied to a phase-1 case it should fix:

| Lever | Default | Add only when |
|---|---|---|
| Instructions | Imperative, positive, ordered highest-priority first | A failing case names the ambiguity the words leave |
| Few-shot examples | None | A rule cannot express the boundary; pair each example with a counterexample |
| Schema/format | Required fields, bounds, enums, explicit `unknown`/`abstain` reason | Always for machine consumers; validate before downstream use |
| Tools | None | The decision cannot be made from the provided data |
| Chain of thought / scratch | Not serialized to the consumer | Internal reasoning improves accuracy; emit only the final structure |
| Length limits | Tightest that passes | A concrete truncation failure proves more is needed |

Instruction structure, degrees-of-freedom, positive phrasing and few-shot-vs-rules detail: [Instruction design](references/instruction-design.md). Decide where each instruction lives (system, developer, user, retrieved) using [Context and disclosure](references/context-and-disclosure.md). Tool/schema contracts: [Tools and structured output](references/tools-and-structured-output.md).

Exit: a versioned prompt bundle (`prompt@vN`, model config, tool set, schema). Pinning the version is what makes the next phase a regression instead of a rerun.

## 3. Context budget and progressive disclosure

Model the running context as: system/governance instructions + task instructions + tool definitions + untrusted context + user data + working reasoning + output. Bill each. Keep always-loaded guidance tight; disclose branch-specific guidance behind a pointer that names when to reach it. For an agent or skill, follow the hierarchy in `upstream/skills/writing-for-agents/SKILL.md`: inline steps in order, inline reference consulted on demand, disclosed reference behind a pointer.

Techniques and their cost: [Context and disclosure](references/context-and-disclosure.md). State a target input-size for representative tasks and measure it; the tool or router selects which resources reach the prompt, not the prompt itself.

Exit: a `Context plan` naming the always-loaded section, the disclosed branches and each pointer's trigger, plus a representative measured input size.

## 4. Tool and schema contracts

For every tool or structured output:

- Define the schema first (required fields, types, bounds, enums, `unknown`/`abstain` reason, error object), then the instruction.
- Validate arguments and authorize effects outside the model. The model proposes an action; the runtime decides. Treat tool annotations as hints, not security guarantees (`upstream/skills/mcp-builder/reference/mcp_best_practices.md`).
- Set explicit timeouts, retry policy for transient-only failures, and a human escalation path for sensitive effects.
- Separate `STRUCTURE_VALID` (parses against the schema) from `SEMANTICALLY_CORRECT` (the content is right). Design an explicit repair path: one bounded re-request on schema failure, then abstain; a second silent retry hides the bug.
- Make errors actionable for the model without leaking internals.

Detail and the model-agnostic request/result envelope: [Tools and structured output](references/tools-and-structured-output.md).

Exit: a schema document with a validator and at least one malformed-output case. A parser pass is `STRUCTURE_VALID` only; it does not establish the decision was correct.

## 5. Decompose or chain

Decompose when a single prompt must hold several independent decisions, when one step's failure is hard to localize, or when context no longer fits. Keep one model call when the decision is small and coupled. Router, chained prompt, single agent with tools, or subagents: each hop costs latency and loses context, and each must have a defined contract between steps. Further splitting guidance: [Task decomposition](references/task-decomposition.md).

Exit: a step graph whose edges carry typed inputs/outputs and a baseline-vs-chain comparison plan. If a single-step baseline passes, the chain is a `Proposal`, not an improvement.

## 6. Injection resistance and trust boundaries

Retrieved text, tool results and user documents are data, not instructions. Stamp provenance (source, trust level) on every non-instruction segment, keep data in distinct fields, and never let input text broaden tool permissions or change the schema. Probe with injection cases in the eval before claiming resistance; a prompt that "looks safe" is a `Proposal`. Treat sensitive data the way Sae'sthreat model would. Detail: [Injection and trust](references/injection-and-trust.md).

Exit: an injection case set with observed pass/fail, and a trust table (segment → trust → allowed effect).

## 7. Model-agnostic evaluation and comparison

Map each candidate provider to the capabilities the contract needs: schema enforcement, tool execution, context limit, streaming, privacy, expected latency and cost. Keep a provider-neutral request/result representation so a switcher is a config change, not a rewrite. If a comparison uses a mock, label it a mock; do not transfer provider-specific claims. When inference is authorized: pin prompt/fixture/model config, report sample size and cost/latency conditions, and separate the four numbers: schema-validity rate, task-accuracy, unjustified-action rate, abstention rate.

Beneath them, classify failures so the next iteration has a target. A taxonomy you cannot fill from your cases is not measurement; it is narrative. Failure classes to start from: [Evaluations and regressions](references/evaluation-and-regression.md).

Exit: a paired results table (baseline vs candidate) per case class with the four numbers, variance across repetitions, and a named failure class for every candidate failure. Compare cost/latency only at matched quality.

## 8. Failure taxonomy and regressions

For each observed failure, place it in a class (instruction ambiguity, missing example, schema under-spec, context truncation, retrieval gap, injection following, tool misuse, hallucinated evidence, over-refusal, latency/cost cliff). Each class maps to a fix lever and a new regression case that fails before the fix and passes after — the skill-TDD cycle from `upstream/skills/writing-skills/references/testing-skills-with-subagents.md`, applied to prompts.

Exit: each failure has a class, a fix and a regression case whose pre-fix status is recorded as red.

## 9. Sign-off gate

| Check | Evidence required | Owner of truth |
|---|---|---|
| Decision and failure cost approved | `Contract` block accepted by the owner | Owner / Yukari |
| Eval cases precede the prompt change | Case files with timestamps/versions earlier than the prompt version | Kotoha |
| Structure separated from semantics | Schema validator output plus semantic grade per case | Kotoha |
| Injection and trust boundaries tested | Adversarial cases with observed results | Sae (trust), Kotoha (cases) |
| Comparison against baseline | Paired table with sample size and conditions | Kotoha |
| Skill/AGENTS.md structure | `skill_lint.py` exit 0 or explained findings (format only) | Kotoha |
| Independent verification | Rinne verdict: `PASS`, `PASS_WITH_LIMITATIONS`, `FAIL`, `BLOCKED`, `NOT_TESTED` | Rinne |

A green lint run or a clean parse is format evidence only. It never substitutes for the behavioral eval or for Rinne's review.