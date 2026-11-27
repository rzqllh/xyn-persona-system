# Single Authoritative World — Event, Location and Time Contract

## Single source of truth

One authoritative local world state produces mini-dorm, chat, and Observatory projections. Presentation does not control physics, cognition, memory or task authority. World events are accepted **after validation and atomic commit**, not when LLM proposes text.

## Essential entities

`CharacterIdentity`, `PersonalityState`, `CharacterPresence`, `WorldLocation`, `SocialIntent`, `InteractionSession`, `WorldEvent`, `CharacterMemory`, `RelationshipState`, `SocialGroup`, `PrivacyConsent` plus a **separate** operational evidence domain.

## World invariants

1. One physical location per character at a time; asynchronous remote chat allowed.
2. A move requires feasible route/transition, current state version and exclusive activity slot.
3. Physical co-presence does not imply sharing every private conversation.
4. Only authorized observers/participants know the event; account for visibility and acoustics.
5. A request can be repeated but a committed event ID/idempotency key can be applied only once.
6. If LLM response arrives against outdated world state, revalidate or discard—do not retroactively falsify history.
7. Time uses host local clock for scheduling, monotonic scheduling within a live session, explicit offline intervals.
8. When host stopped, simulation stops: no fabricated offline conversations or completed tasks.
9. World core does not require network inference for ambient activity: reading, idle, walking, resting and quiet companionship.
10. No social influence on operational auth, QA, ability, routing or release.

## Event lifecycle

`proposed_intent → opportunity_checked → participant_acceptance_if_needed → validated → committed → published → perceived → memory_updated`

Rejection/timeout/stale proposal are logged as intent attempts only when appropriate and never presented as accepted dialogue.

## Concurrency and storage

Prefer serial authoritative commit of social/world events with optimistic state version and durable SQLite transactions, separate from protected operational evidence storage. Avoid distributed event infrastructure before benchmarks prove necessary. Backups and restore checks are part of acceptance.

## Communication channels

General, dorm, group, private character DM, owner interaction; owner Observatory read access to simulation history distinct from in-world character access; viewing privately is not an in-world social event. Message privacy is not absolute against external LLM processing when content is forwarded: privacy gate mandatory.

## Minimal vertical slice

Ritsuka, Yukari, Miori, Hibiki; Shared Lounge, Creative Studio, Game Lounge; Shared Chat + Character DM, with world state, persistence and no real operational task dispatch from Academy UI in first slice.
