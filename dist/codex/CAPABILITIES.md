<!-- xyn-managed -->
<!-- xyn-generated: tools/generators/build_adapters.py -->
# Capability Enforcement Matrix — `codex`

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

## Target Rationale (`codex`)
`config.toml` declares `sandbox_mode = "workspace-write"` and `[agents] max_concurrent_threads_per_session = 3, max_depth = 2`. The depth setting applies to the V1 runtime. Because native Codex CLI execution of per-persona globs, `shell:test_only`, network filters, and spawn rules is not live-tested in this repo, all 5 capabilities are marked **ADVISORY**.

## Per-Persona Matrix (21 Personas)
| ID & Slug | fs.read | fs.write | shell | net | spawn_subagent | Rationale |
|---|---|---|---|---|---|---|
| `XYN-01` (`01_xyn_ritsuka-orchestrator`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-02` (`02_xyn_yukari-requirements`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-03` (`03_xyn_fuyuka-researcher`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:docs_only`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-04` (`04_xyn_miori-designer`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-05` (`05_xyn_kanade-backend`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-06` (`06_xyn_kotone-api`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-07` (`07_xyn_hibiki-frontend`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-08` (`08_xyn_tamaki-database`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-09` (`09_xyn_kotoha-ai`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-10` (`10_xyn_ritsuko-devops`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-11` (`11_xyn_tsumugi-integrator`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-12` (`12_xyn_mayu-debugger`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-13` (`13_xyn_rinne-tester`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-14` (`14_xyn_reika-auditor`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-15` (`15_xyn_sae-security`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-16` (`16_xyn_kaname-release`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-17` (`17_xyn_fumika-documenter`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-18` (`18_xyn_yuzuki-context`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-19` (`19_xyn_kiyora-cleanup`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-20` (`20_xyn_ayumi-mobile`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
| `XYN-21` (`21_xyn_suzune-performance`) | ADVISORY (`fs.read`) | ADVISORY (`fs.write:<project-root>/**`) | ADVISORY (`shell:test_only`) | ADVISORY (`net:none`) | ADVISORY (`spawn_subagent`) | `config.toml` workspace-write + concurrency cap declared; live CLI per-persona limits unverified |
