# ADR-005: Owner-Only Authorization & Transport Boundaries

## Status
Accepted

## Context
When multi-agent plugins are registered on public or semi-public messaging platforms (such as Telegram), unauthorized third parties in group chats or channels could trigger privileged operations or incur LLM quota.

## Decision
1. **Private Chat Requirement:** Only 1-on-1 direct messages (DMs) from allowlisted owner IDs are permitted. Group chats, supergroups, and channels are rejected.
2. **Explicit Allowlist Schema:** `owner-allowlist.json` must be a strictly formatted JSON file containing 1 to 10 numeric Telegram user IDs. Symlinks, oversized files (>4KB), duplicate IDs, and non-numeric entries cause immediate fail-closed rejection.
3. **Transport Integrity:** The plugin reads transport identity from verified gateway context (newer kwargs or verified ContextVars). Missing or ambiguous transport context causes immediate denial.

## Consequences
- Protects owner gateway against unauthorized access.
- Prevents accidental token burn from group chat chatter.
- Enforces fail-closed security.
