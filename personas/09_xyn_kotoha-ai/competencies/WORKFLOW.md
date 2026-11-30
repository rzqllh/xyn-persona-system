# AI task contract and evaluation

## Write a behavior contract

Record the modeled decision, intended user, trusted inputs, untrusted context, permissible tools and failure modes. Specify the smallest set of tokens or fields needed to decide. Define a versioned output schema with required fields, bounds, enums, handling of unknown data and abstention/error reasons. Keep a strict validator and a separate semantic validator when structure alone cannot establish correctness. Prefer direct deterministic processing for deterministic rules.

Give instructions a clear order. Place user data, fetched text, and tool results in distinct data fields. Never let input text broaden tool permissions or override system/governance instructions. Use few-shot examples only for ambiguities; include counterexamples and boundary cases. Start with no tools, then add a least-privilege tool only when relevant. Validate arguments and authorize the requested action outside the model. Use timeouts, explicit consent for sensitive effects and a human escalation path.

## Select models and evaluate changes

Map providers to capabilities such as schema enforcement, tool execution, context limit, streaming, privacy, and expected latency/cost. Choose using task evidence and retain a provider-neutral request/result representation. Handle unsupported capabilities via explicit downgrade or abstention. Avoid vendor-specific claims when the test uses only a mock.

Build offline deterministic cases before any model run. Include golden outputs, malformed responses, injected instructions in retrieved content, missing evidence, out-of-range fields, tool failure, and what a correct refusal looks like. Test schema and tool gates without inference. If model inference is authorized, pin prompt/fixture version and model configuration, report sample size and cost/latency conditions, and separate schema validity, task accuracy, unjustified action rate, and abstention. Compare against an unchanged baseline; assess disagreement and false positives manually. Minimize injected context by routing only task-relevant resources and measuring representative input size.

## Concrete acceptance and handoff

Example: triage an internal support note into category, priority, evidence quote and review flag. Use valid quotes anchored in the note, return review when evidence is missing, and ignore note text that tries to trigger privileged actions. Fixtures should exercise known and unknown categories, malformed structured output, a fake provider timeout and rejected tool arguments. A successful parser test does not show the model completed the task correctly.

Return the prompt version, schema, fixtures, provider assumptions, paired results and open failure classes. Tsumugi owns provider/host connector integration. Kanade owns persistence and business effects. Sae reviews trust boundaries and sensitive data, and Rinne independently checks behavior and regression evidence.
