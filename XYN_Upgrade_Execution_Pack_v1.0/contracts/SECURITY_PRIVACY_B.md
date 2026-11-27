# Privacy-B, Security & Runtime Trust Boundary

## Expressly approved external social processing

Allowed at **Gemini Free** only after server-side guard:
- Safe fictional character-to-character social messages.
- Non-sensitive, **non-personal** owner social messages explicitly approved for this provider.
- Minimal allowed fictional social context needed for each request.

**Not** allowed to Gemini Free: owner personally identifying or sensitive information, private owner memories, work tasks/projects, source code, repository files/paths/logs, internal prompts, credentials, tokens, CI data, operational outputs/evidence, protected chat. Never treat chat-channel label as permission.

Owner acknowledged Free Service terms described earlier (including possible provider use for product improvement and human review); authorization is content-limited and revocable. Store locally; distinguish local persistence from data actually sent externally.

## Mandatory privacy gateway before any outbound call

```
trusted social message from authenticated owner or world event
  -> source/data classification by origin and field provenance
  -> construct strict allowlisted outbound schema (not wholesale prompt log)
  -> validate no operational/protected fields or cross-domain references
  -> check consent, quota and policy
  -> invoke Gemini from tool-less least-privilege process
  -> validate response schema, moderation, stale world state and injection risk
  -> commit accepted event; otherwise no historical event
```

- Failure or ambiguous classification => **block**, log minimal non-secret reason, surface remediation; no blind regex-only sanitization and retry.
- Negative tests must use mock transport; assert **no outbound call** for secrets, disguised code, private owner data, repo content, fake consent, prompt injection, stale owner scope or unknown memory provenance.
- Secrets server side only. Never expose API keys to browser, character memory, social provider context or logs.
- No fallback to paid inference, another provider, extra keys or model without owner approval.
- All inbound AI outputs are untrusted. No execute, shell, HTTP tools, PR creation, deploy or task dispatch from Social Plane.

## Operational governance boundary

Ritsuka is the sole operational controller; relevant specialists route dynamically; Rinne mandatory QA; Reika independent audit when required; owner approvals must be checked at **actual side-effect call sites**. Presence of `ApprovalStore` code alone is not enforcement.

`AUTONOMY OFF` controls operational task actions. Social-world automatic scheduling in its **tool-less simulation** is compatible only if no operational effects can occur. Simulated mood, affection and faction membership must not change tool authorization, specialist competency, QA verdict or security policy.

## External-data hazard

Free provider requests can leave the machine. Local storage does NOT make provider inference private. Avoid sending partial work summaries or user-specific project names even when an instruction asks for 'just a recap'.

## Security gates

SEC-01 actual call-site authorization coverage; SEC-02 privacy gateway mock-deny suite; SEC-03 provenance and minimal context; SEC-04 no social-to-operational execution; SEC-05 no model-origin event commit without validation; SEC-06 deterministic idempotency; SEC-07 owner delete/export controls; SEC-08 no sensitive logs; SEC-09 abort if quota exhausted.
