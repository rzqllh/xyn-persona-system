# Social LLM Gateway — Free-provider Pool (PROPOSED)

**Owner decision:** ANY suitable free API may power non-task social conversations. **No fixed primary vendor** has been approved. Do not bind social state to a vendor, model identifier, or account subscription.

## Data-class gate — mandatory and pending owner privacy decision

- **BLOCKED:** Owner social conversations and other identifiable/private social chat **must not be transmitted to any external free provider** before the owner explicitly approves provider and retention/training terms (see `08_SECURITY_PRIVACY_AND_GOVERNANCE.md` and `planning/03_OPEN_DECISIONS.md`). The existence of a chat UI does not grant consent.
- **PROPOSED:** Separate class `WORK_PRIVATE` (owner work messages, source code, CI, secrets, operational logs; never route to social free providers) from `OWNER_SOCIAL_PRIVATE` (owner↔character social messages; external inference gated pending consent) and `FICTIONAL_PUBLIC_SOCIAL` (non-sensitive synthetic dialog, still subject to outbound check).
- **BLOCKED:** If consent is absent or revoked, free-provider generation for owner private chats is disabled/deferred, **not silently downgraded to a different provider**.

## Provider-neutral abstraction

`SocialInferenceRequest` (conceptual data): persona id, social turn intent, Japanese-first voice constraints, relevant event ids, selected authorized memories, other speaker ids, world context, input/output token budget, target locale. Responses contain structured speaker/dialogue, optional sentiment/intent *proposal*, language tags, model/provider provenance, usage, error and latency metadata.

The router must track per-provider/model limitations including current eligibility, quotas, daily caps, latency, Japanese quality, structured-output reliability, privacy terms, and cost. Choose a currently eligible **free** path per request; if none are available, queue/defer the social turn instead of switching to a billed endpoint. Never assume `free` means no logging, no training, unlimited RPM, or a perpetual guarantee.

### Candidate connectors for later evaluation

| Provider | Why consider | Research / decision status |
|---|---|---|
| GroqCloud | Fast inference and API-compatible endpoints for multi-character chat | Candidate; test JP voice/limits, current terms |
| Google Gemini Developer API Free | Multilingual capabilities / free usage for some models | Candidate; audit current training/data terms |
| Cerebras inference | Fast serving for selected models | Candidate; trial/free eligibility may change |
| OpenRouter free models | Dynamic menu of models; can abstract selection | Candidate; verify rate limits and changing availability |
| Cloudflare Workers AI | Edge integration / daily free allocation | Candidate; verify model and quota |
| Self-hosted Ollama/llama.cpp | Fallback without paid external API when hardware available | Local infra may have operating costs; optional |

## Budgeting

- Scheduler determines *when* dialogue is needed; don't invoke every persona every tick.
- One call can compose a bounded interaction turn; restrict participant count, turn length, concurrency, per-day tokens and unproductive replies.
- Quota errors → exponential backoff with cooldown and per-provider circuit breaker. Deduplicate events and retries.
- Message safety and redaction check **before** outbound requests. **BLOCKED:** `WORK_PRIVATE` never leaves for social inference; `OWNER_SOCIAL_PRIVATE` only after explicit consent and provider/retention approval; secrets, private repo, CI and raw work excluded in every case.
- API secrets server-side only; no browser-leaked credentials, committed `.env`, or unapproved key registration.
- Provider swap must not invalidate memory: persist text/events/metadata independently of embeddings, and keep embedding model/version tracked if retrieval is added.

## Quality assessment

Use fixed scenario transcripts for JP→ID fidelity, persona voice consistency, emotional causality, repetition avoidance, turn-taking, safety, memory grounding, and cost. Compare 2+ providers under *same* context. No provider is declared "best" until measured in the target environment.

## Out of scope

- Making social provider the owner-task model.
- Proxying AGY/Codex/Hermes subscription auth into a generic LLM API.
- Exposing social model to local terminal or filesystem tools.
