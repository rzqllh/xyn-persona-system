<!-- xyn-managed -->
<!-- xyn-generated: tools/generators/build_adapters.py -->
# Capability Enforcement Matrix — `claude-code`

## Abstract Capability Vocabulary (C1)
- `fs.read` — read files inside workspace
- `fs.write:<glob>` — write scope (Owner D-3: `<project-root>/**`)
- `shell:<none|test_only|full>` — shell execution scope (Owner D-3: `test_only`)
- `net:<none|docs_only|full>` — outbound network scope (Owner D-3 + Module 9: `docs_only` on `XYN-03`, `none` otherwise)
- `spawn_subagent` — Ritsuka dispatches up to 1 lead + 2 support per wave. Each specialist may request one depth-2 assistant using a support slot. Assistants cannot delegate.

## Enforcement Statuses
- `ENFORCED` — native runtime enforcement Observed in config/docs or verified by test
- `ADVISORY` — prompt/instruction guidance or static declaration without verified native enforcement
- `UNSUPPORTED` — target runtime cannot enforce or perform this capability natively

## Target Rationale (`claude-code`)
`.claude/agents/<slug>.md` maps capabilities into frontmatter `tools:` (`Agent` on every persona; `WebFetch, WebSearch` only on `XYN-03`). `.claude/settings.json` declares native depth and, from Claude Code v2.1.217, a concurrency cap for ordinary `Agent` calls. Ultracode and agent resume are outside that concurrency cap. Per-specialist scope and cardinality rely on governance, so all 5 capabilities are **ADVISORY**.

## Per-Persona Matrix (21 Personas)
| ID & Slug | fs.read | fs.write | shell | net | spawn_subagent | Rationale |
|---|---|---|---|---|---|---|
| `XYN-01` (`01_xyn_ritsuka-orchestrator`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-02` (`02_xyn_yukari-requirements`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-03` (`03_xyn_fuyuka-researcher`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:docs_only`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-04` (`04_xyn_miori-designer`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-05` (`05_xyn_kanade-backend`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-06` (`06_xyn_kotone-api`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-07` (`07_xyn_hibiki-frontend`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-08` (`08_xyn_tamaki-database`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-09` (`09_xyn_kotoha-ai`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-10` (`10_xyn_ritsuko-devops`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-11` (`11_xyn_tsumugi-integrator`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-12` (`12_xyn_mayu-debugger`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-13` (`13_xyn_rinne-tester`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-14` (`14_xyn_reika-auditor`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-15` (`15_xyn_sae-security`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-16` (`16_xyn_kaname-release`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-17` (`17_xyn_fumika-documenter`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-18` (`18_xyn_yuzuki-context`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-19` (`19_xyn_kiyora-cleanup`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-20` (`20_xyn_ayumi-mobile`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
| `XYN-21` (`21_xyn_suzune-performance`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Native depth/concurrency settings declared; per-specialist restrictions advisory |
