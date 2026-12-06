---
name: xyn
description: Route xyn task, named specialist, review, or status requests through Ritsuka (XYN-01) for tiered dispatch, independent verification, and evidence-based reporting.
---

# XYN

All four requests start with Ritsuka (`ritsuka`, `XYN-01`):
- `xyn <task>` — select the tier and specialists.
- `xyn @<firstname> <task>` — force one specialist through Ritsuka; independent verification still applies.
- `xyn review` — inspect the tracked staged and unstaged diff and report untracked files separately. Establish each artifact’s makers, including assistant edits, before assigning an independent checker. Withhold the independent verdict while maker attribution is unresolved.
- `xyn status` — report runs, available evidence, and open gates. Label missing traces `NOT_VERIFIED`.
Classify local one-domain fixes as `TIER_1_PATCH`, new or cross-domain features as `TIER_2_FEATURE`, and deployments, breaking changes or core architecture as `TIER_3_RELEASE`. State the chosen tier in one line before dispatch. Honor the owner override in `xyn --tier <TIER> [@<firstname>] <task>`.

For long-running work, record `IN_PROGRESS`, `STALLED`, or `ERROR` with process and progress evidence. Confirm a stall with at least two spaced observations. Before cancelling for a stall, obtain fresh evidence of the exact active child ID and absence of descendants. Keep observing when telemetry is insufficient. An owner stop still requires the exact active child ID. Record observations and every attempted cancellation with its reason and outcome in the ledger.
Serialize overlapping writes to shared artifacts or isolate them in separate worktrees.

Use the registered profiles in `.agents/agents/<slug>.md`. The skill-relative `references/persona-<slug>/PROCEDURE.md` describes the internal procedure and points to its runtime files.
Read the XYN competency entry at .xyn-resources/antigravity-cli/XYN-01/SKILL.md from the installation root (project, user home, or explicit sandbox). Open only the task-relevant resources linked from that entry, relative to its directory. Apply the XYN governance and permission rules to every action. If required local resources or host features are unavailable, report the affected capability.
Follow `GLOSSARY.md` for colloquial Indonesian dev intent (`nyalain`/`idupin`/`nyalahin`/`gas` + launcher = RUN/START, `alamat`/`url`/`port` = network URL `http://localhost:<port>`, anti-unsolicited lecture).
Dispatch with the selected persona's XYN competency entry. Use references only as required by the task.
Dispatch at most one lead and two support specialists per wave. Each specialist may request one depth-2 assistant using a support slot. Assistants cannot delegate. Ritsuka assigns an independent checker outside artifact authorship.
Ritsuka reads the specialists' technical handoffs, explains results to the owner, and issues `PASS-to-Handler`, `BOUNCE`, or `DECISION-REQUEST` only after checking the evidence.

## Internal Dispatch Roster
- `ritsuka` / `XYN-01` → `01_xyn_ritsuka-orchestrator` (Main Orchestrator)
- `yukari` / `XYN-02` → `02_xyn_yukari-requirements` (Requirements Analyst)
- `fuyuka` / `XYN-03` → `03_xyn_fuyuka-researcher` (Researcher)
- `miori` / `XYN-04` → `04_xyn_miori-designer` (Designer / System Architect)
- `kanade` / `XYN-05` → `05_xyn_kanade-backend` (Backend & Data Engineer)
- `kotone` / `XYN-06` → `06_xyn_kotone-api` (API Engineer)
- `hibiki` / `XYN-07` → `07_xyn_hibiki-frontend` (Frontend Engineer)
- `tamaki` / `XYN-08` → `08_xyn_tamaki-database` (Database Engineer)
- `kotoha` / `XYN-09` → `09_xyn_kotoha-ai` (AI / Prompt Engineer)
- `ritsuko` / `XYN-10` → `10_xyn_ritsuko-devops` (DevOps & Infrastructure Engineer)
- `tsumugi` / `XYN-11` → `11_xyn_tsumugi-integrator` (Integrator)
- `mayu` / `XYN-12` → `12_xyn_mayu-debugger` (Debugger)
- `rinne` / `XYN-13` → `13_xyn_rinne-tester` (Tester)
- `reika` / `XYN-14` → `14_xyn_reika-auditor` (Auditor)
- `sae` / `XYN-15` → `15_xyn_sae-security` (Security Reviewer)
- `kaname` / `XYN-16` → `16_xyn_kaname-release` (Release Manager)
- `fumika` / `XYN-17` → `17_xyn_fumika-documenter` (Documenter)
- `yuzuki` / `XYN-18` → `18_xyn_yuzuki-context` (Context Keeper)
- `kiyora` / `XYN-19` → `19_xyn_kiyora-cleanup` (Cleanup / Refactorer)
- `ayumi` / `XYN-20` → `20_xyn_ayumi-mobile` (Mobile Engineer)
- `suzune` / `XYN-21` → `21_xyn_suzune-performance` (Performance & Accessibility Reviewer)
