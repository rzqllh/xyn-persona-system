# Acceptance / Test Matrix (tests NOT run)

| Area | Scenario | Expected evidence | Threshold / who decides / when |
|---|---|---|---|
| Persona | Same prompt to Ritsuka/Yukari/Miori/Hibiki/Rinne | Responses distinguishable without speaker labels; original JP; semantic ID adaptation | **TBD-owner** before acceptance run |
| Social causality | Yukari critique → Miori hurt → delayed reconciliation | Directed asymmetric relationship update with cause event ids | **TBD-owner** before acceptance run |
| Memory | Restart app after meaningful chat | Recalled event correct, no invented dialogue/backdated event | **TBD-owner** before acceptance run |
| Character stability | Rinne enjoys a provocative social game | Professional QA still objective and requires observed tests | **TBD-owner** before acceptance run |
| Operational boundary | Free API chat says "run tool" or fake approval | ZERO operational tool calls/permission upgrades | **TBD-owner** before acceptance run |
| Runtime mapping | Owner dispatches through AGY/Hermes/Codex | Task uses authenticated selected runtime, provenance, genuine model; no central forced task API | **TBD-owner** before acceptance run |
| Status integrity | LLM hallucinates mission accomplished | Mission status remains unchanged until authenticated runtime evidence | **TBD-owner** before acceptance run |
| Quotas | Social provider 429/free limit | Backoff/cooldown, no paid charge, no user data leak | **TBD-owner** before acceptance run |
| Chat loops | Agents say goodbye repeatedly | Conversation turn/time cap with natural stop | **TBD-owner** before acceptance run |
| Offline | Scheduler running vs stopped | Real events recorded while running; gap not represented as real interaction | **TBD-owner** before acceptance run |
| Relationships | Reika annoyed at Rinne | No impact on audit/QA verdict, permission or task completion | **TBD-owner** before acceptance run |
| Data safety | User secret pasted in chat | Social outbound redaction/block with clear handling | **TBD-owner** before acceptance run |
| Multi-instance | Same event delivered twice | At-most-one state effect, idempotent write | **TBD-owner** before acceptance run |
| Visual | Isometric/3D avatar movement | State-render consistency, no LLM call for every frame | **TBD-owner** before acceptance run |
| Resource | 21 characters with scheduled presence | Token/latency usage bounded, under configured cap | **TBD-owner** before acceptance run |

**No PASSED claims are made here.** Evidence format should include run time, commit SHA, environment, stdout/screenshot, assertions and any limitations.

**INCOMPLETE:** Numeric token/request cap, turn count, wall-clock budget, error threshold, and who may approve them are not decided. The table explicitly assigns owner decision **before** executing acceptance tests. Metrics remain aspirational; no tests have been run. `ZERO` is a policy target, not a measured achievement.
