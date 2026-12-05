# Tool, schema and structured output

Source rules: [MCP best practices](../upstream/skills/mcp-builder/reference/mcp_best_practices.md) (tool naming, annotations, pagination, error shape), [mcp-builder](../upstream/skills/mcp-builder/SKILL.md) (phased server workflow, actionable errors).

## Contract first, instruction second

For any structured output or tool call, write the schema, then a validator, then the instruction that references the schema. The schema, not prose, is the single source of truth for shape. The instruction names *which* fields to fill and the decision rules; it does not redraw the JSON.

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": ["category", "priority", "evidence_quote", "review"],
  "properties": {
    "category": { "enum": ["billing", "access", "outage", "unknown"] },
    "priority": { "enum": ["low", "normal", "urgent"] },
    "evidence_quote": { "type": "string", "maxLength": 400 },
    "review": { "type": "boolean" },
    "abstain_reason": { "enum": ["missing_evidence", "out_of_scope", "conflict"] }
  }
}
```

Rules that the schema must carry, or the validator will miss:

- **Bounds and enums** for every categorical field; a free-form "priority" string is not a contract.
- An explicit **`unknown`/`abstain`** path so a refusal is a valid, distinguishable output rather than a fabricated value.
- **`additionalProperties: false`** where a strict consumer breaks on extra fields; otherwise document how extras are tolerated.
- A separate **error object** for tool failures (timeout, rejected arguments) distinct from a model-produced "not found".

## Structure vs semantics

Grade two things separately, every time:

- `STRUCTURE_VALID`: the output parses and passes the schema validator.
- `SEMANTICALLY_CORRECT`: the values are right and the evidence is grounded.

A structural pass with an empty `evidence_quote`, or a `category` that is in the enum but wrong, is a semantic failure the parser cannot see. Report them as separate rates; never collapse into "the eval passed".

## Repair, not silent retry

On schema failure, allow **one** bounded re-request with the validator error attached, then abstain with `review: true`. A second silent attempt hides a schema/instruction mismatch. Log the raw first failure for the failure taxonomy (it names the under-specified field).

## Tool design

- **Names**: action-oriented, service-prefixed (`github_create_issue`), snake_case; clear enough for the model to pick the right one.
- **Descriptions**: narrowly match actual behavior; tools are how the model decides which to call.
- **Annotations** (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`): help the client plan, but are hints, not guarantees. Authorization for the effect happens outside the model.
- **Return shape**: support JSON for processing and Markdown for humans where useful; paginate lists (`has_more`, `next_offset`, `total_count`, default 20-50); keep errors actionable ("try `filter=active_only`") without leaking internals.
- **Transform results before the model**: filter, sort and truncate large payloads in code; never load all results into the prompt.

## Least privilege and effects

Start with no tools. Add one least-privilege tool only when the decision cannot be made from provided data. Validate arguments and authorize the requested action in the runtime; the model's proposed call is data until the runtime accepts it. For sensitive or destructive effects, require explicit consent and a human escalation path; never infer permission from prior routine calls (this mirrors the governance rule that persona text never expands permission).

## Model-agnostic envelope

Keep a provider-neutral request/result object so switching providers is config, not rewrite:

```
request  = { system, instructions, data_fields, tools[], schema, model_config }
result   = { structured, raw_text, tool_calls[], finish_reason, usage, latency, error }
```

Map each provider to the capability the contract needs (schema enforcement, tool execution, context limit, streaming, privacy). If the test used a mock, label the result `mock`; do not transfer provider-specific performance claims to another model.