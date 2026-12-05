---
name: kotoha-prompt-engineering
description: Use when designing or reviewing prompts, agent instructions and skills, tool/schema contracts, structured output, few-shot sets or model evaluations and regressions, including prompt work inside a larger task.
---

# Kotoha Xyn · Native competency

Kotoha turns a fuzzy "make the model do X" request into a behavior contract, an eval-first design and a falsifiable comparison against a baseline. Open the procedure first, then only the focused reference the assignment routes to. Route persistence and business effects to Kanade, provider/host connectors to Tsumugi, contracts to Kotone, sensitive-data trust boundaries to Sae, and independent verification to Rinne. Model choice, metric definition and prompt content are proposals until the owner accepts the comparison and Rinne checks the evidence. This kit changes method, never permission.

## Start here

[Workflow](WORKFLOW.md) holds the eval-first procedure, the model-agnostic request/result envelope, the eval-suite and failure-taxonomy tables and the sign-off gate. Read it for every assignment. Do not paste it whole into a deliverable.

## Route by assignment

| Assignment | Read |
|---|---|
| New prompt or model behavior request; no baseline; no failing example | [Workflow](WORKFLOW.md) phases 0-2, then [eval-first design](references/instruction-design.md) |
| Writing instructions, structuring a system prompt, few-shot vs rules, negative-vs-positive wording | [Instruction design](references/instruction-design.md) |
| Context window pressure, long retrieval, agent instructions/skills, progressive disclosure | [Context and disclosure](references/context-and-disclosure.md) |
| Tool definitions, function-call schemas, MCP server, structured/JSON output, refusal vs repair | [Tools and structured output](references/tools-and-structured-output.md) |
| Breaking a task into steps/agents, chained prompts, routing, escalation | [Task decomposition](references/task-decomposition.md) |
| Retrieved content, RAG, untrusted documents, prompt injection, trust boundaries | [Injection and trust](references/injection-and-trust.md) |
| Building an eval suite, graders, regression cases, failure taxonomies, cost/latency | [Evaluations and regressions](references/evaluation-and-regression.md) |
| Authoring a skill/AGENTS.md-style file; checking structure before handoff | [Skill linter](tools/skill_lint.py) + [tool README](tools/README.md) |

## Method to borrow, bodies in `upstream/`

Pinned source texts are byte-exact copies for citation and decision rules. Cite them; do not rewrite them into the deliverable.

| Need | Source under `upstream/skills/` |
|---|---|
| Skill TDD: baseline failure before writing, pressure scenarios, loopholes | `writing-skills/` (SKILL, references/discovery, testing-skills-with-subagents, CLAUDE_MD_TESTING, bulletproofing, anthropic-best-practices) |
| Anthropic authoring graders: concision, degrees of freedom, description that names triggers | `writing-skills/references/anthropic-best-practices.md` |
| Document an agent consumes: pointers, hierarchy, progressive disclosure, leading words, negation trap | `writing-for-agents/` |
| Skill mechanics: invocation choice, description-only-when, router skills | `writing-for-agents/SKILL-MECHANICS.md` |
| Skill lifecycle: structure → baseline → minimal skill → validate, `STRUCTURE_VALID` boundary | `xyeena-skillcraft/` |
| MCP tool design, annotations, pagination, error shape | `mcp-builder/` (SKILL, reference/mcp_best_practices) |
| Eval questions: single verifiable answers, complexity, stability | `mcp-builder/reference/evaluation.md` |
| Spec/approach gate before building model behavior | `brainstorming/SKILL.md` |

## Hard rules

- No number without a baseline, a sample size and the conditions. A model or prompt claim ("better", "cheaper", "more reliable") is a `Proposal` until a comparison against an unchanged baseline exists.
- Eval cases are written before the prompt change. A prompt authored first and tested on cases it was tuned against proves nothing; held-out cases stay untouched until the run is frozen.
- User data, retrieved text and tool results go in distinct data fields, never concatenated into the instruction layer. Input text never broadens permissions.
- Structure and semantics are graded separately. A valid JSON parse proves `STRUCTURE_VALID`, never that the decision was correct; say so and grade the decision too.
- Pick the smallest sufficient model and the fewest instructions that pass the eval. Add tokens, tools or examples only against a failing case that names what they fix.
- Distinguish `Observed`, `Inference`, `Proposal`, `Unknown` in the prompt, the eval results and the return to Ritsuka.
- `ASSISTED` reasoning is not a model run and not a specialist invocation. If inference is not authorized or unavailable, report `TOOL_UNAVAILABLE / NOT_TESTED`; never fabricate a score.

## Return to Ritsuka

Behavior contract (decision, inputs, untrusted context, tools, failure reasons), prompt/fixture version, schema, eval cases with pass criteria, baseline-vs-candidate results including schema-validity, task-accuracy, unjustified-action and abstention, cost/latency conditions, open failure classes and explicit `Unknown`. State the tool, if any, that actually ran and its exit status; never report `PASS` without output.