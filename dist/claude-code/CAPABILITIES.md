<!-- xyn-managed -->
<!-- xyn-generated: tools/generators/build_adapters.py -->
# Capability Enforcement Matrix — `claude-code`

## Abstract Capability Vocabulary (C1)
- `fs.read` — read files inside workspace
- `fs.write:<glob>` — write scope (Owner D-3: `<project-root>/**`)
- `shell:<none|test_only|full>` — shell execution scope (Owner D-3: `test_only`)
- `net:<none|docs_only|full>` — outbound network scope (Owner D-3 + Module 9: `docs_only` on `XYN-03`, `none` otherwise)
- `spawn_subagent` — subagent delegation authority (`XYN-01` only)

## Enforcement Statuses
- `ENFORCED` — native runtime enforcement Observed in config/docs or verified by test
- `ADVISORY` — prompt/instruction guidance or static declaration without verified native enforcement
- `UNSUPPORTED` — target runtime cannot enforce or perform this capability natively

## Target Rationale (`claude-code`)
`.claude/agents/<slug>.md` maps capabilities into frontmatter `tools:` (`Agent` only on `XYN-01`; `WebFetch, WebSearch` only on `XYN-03`). Because live Claude Code runtime enforcement is not verified in this repo and `shell:test_only` / `<project-root>/**` are prompt-level, all 5 capabilities are marked **ADVISORY**.

## Per-Persona Matrix (21 Personas)
| ID & Slug | fs.read | fs.write | shell | net | spawn_subagent | Rationale |
|---|---|---|---|---|---|---|
| `XYN-01` (`01_xyn_ritsuka-orchestrator`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-02` (`02_xyn_yukari-requirements`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-03` (`03_xyn_fuyuka-researcher`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:docs_only`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-04` (`04_xyn_miori-designer`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-05` (`05_xyn_kanade-backend`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-06` (`06_xyn_kotone-api`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-07` (`07_xyn_hibiki-frontend`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-08` (`08_xyn_tamaki-database`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-09` (`09_xyn_kotoha-ai`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-10` (`10_xyn_ritsuko-devops`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-11` (`11_xyn_tsumugi-integrator`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-12` (`12_xyn_mayu-debugger`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-13` (`13_xyn_rinne-tester`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-14` (`14_xyn_reika-auditor`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-15` (`15_xyn_sae-security`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-16` (`16_xyn_kaname-release`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-17` (`17_xyn_fumika-documenter`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-18` (`18_xyn_yuzuki-context`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-19` (`19_xyn_kiyora-cleanup`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-20` (`20_xyn_ayumi-mobile`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
| `XYN-21` (`21_xyn_suzune-performance`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent:none`) | Frontmatter `tools:` mapped from `runtime.json`; live Claude Code enforcement unverified |
