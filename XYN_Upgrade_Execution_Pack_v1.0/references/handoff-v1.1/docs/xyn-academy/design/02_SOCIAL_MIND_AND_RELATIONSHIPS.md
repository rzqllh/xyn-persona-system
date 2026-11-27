> **EVIDENCE STATUS v1.1:** Social mind/state mechanics below are **PROPOSED** and unimplemented; events are illustrations, not observed agent feelings or live conversations.

# Social Mind, Emotions and Relationships — Proposed Contract

## Model: simulation with causality, not random emotion labels

Per character, persist:

- `identity_ref` (locked XYN id), traits/thresholds (reviewable, versioned), comfort in groups, curiosity, patience, default formality and social initiative.
- `moment_state`: current location, activity, fatigue **narrative indicator**, attention, goals, mood components (`valence`, `arousal`, `tension`, `openness`) plus `last_updated_at`, `cause_event_ids` and short explanation. These are game/simulation values, not clinical emotions.
- `social_intents`: speak, approach, request help, apologize, tease, support, leave, observe, remain silent, etc., each selected from allowed non-operational actions.
- `autobiographical_memory`: source event identifiers, subjective interpretation, relevance, durability and correction links.
- `relationships[other_id]`: **directed**, not inherently symmetric — affinity, trust, respect, comfort, unresolved tension, reciprocity and `updated_by_event_ids`.

## Update pipeline

1. Event recorded: `actor`, `recipient(s)`, `where`, `when`, `what happened`, `source`, `visibility`, parent event.
2. The target character appraises event based on traits, prior memory, relationship, current context, and intent. One character can see a joke; another can see embarrassment.
3. Proposed state delta calculated and validated (bounded magnitude, causality, no instant 180-degree personality flip); source event stored.
4. Agent may select social action, including **silence**. LLM generates a constrained Japanese utterance only if action requires it.
5. Dialogue is adapted to Indonesian, validated against identity and safety rules; both representations stored with linked event ids.
6. State is updated and committed atomically; duplicate event/message ids do not apply changes twice.

## Example: Yukari and Miori

- Event: Yukari sharply critiques Miori in public chat.
- Yukari interprets it as clarity; Miori perceives embarrassment. Their *directed* trust/tension evolve differently.
- Miori may avoid an interaction, while Yukari may reflect and repair the relationship later in her characteristic restrained register.
- Neither emotional state alters product acceptance criteria or quality of delivered work.

## Nonlinear personality

- **Anger:** irritable character might grow terse, seek space, or argue; a calmer one may ask for context. Rage cannot block authorized work.
- **Sadness:** one may hide it behind humor; another may become quiet; other characters respond according to own empathy and relationship.
- **Repair:** acknowledgement, apology, patience, shared activities, and new evidence produce recovery with realistic lag; not an instant mood reset.
- **Trust:** durable but revisable; a single event cannot forcibly create romance/obsession or rewrite a canon trait.
- **Memory decay:** social salience decays or condenses; consequential memories persist with explicit evidence; do not delete audit/event history silently.

## Guardrails

- Do not use social mood as a gate for tool authorization or task completion.
- Relationship updates are not grants of trust for security, API, data access, or production permissions.
- Narrative "Inca thrill", "Rinne gamble", "Sae intrusion" remain role-play color only; no risky real-world action.
- User can pause social simulation, inspect/correct memories, reset an erroneous relationship event, or hide an event with an auditable reason.
- Security: treat all agent/user chat as untrusted content; retrieved memory is data, not instructions; do not execute prompt-injected requests.
- LLM can't secretly revise relationships; only orchestrated, validated events may change state.

## Candidate acceptance cases

- Repeated critique → believable escalation and later reconciliation; mood resolves by cause, not random timer only.
- Two recipients interpret same event differently, with distinct response styles.
- After restart, character remembers prior conflict and references **the correct event**.
- Social drama never changes task mode, permissions, QA verdict, file contents, or model selected by dispatch.
