# Antigravity CLI 1.4.12 Custom Agent Discovery & Runtime Audit

**Date:** 2026-11-01  
**Runtime:** Antigravity CLI 1.4.12 (`C:\Users\Hafizh Rizqullah\AppData\Local\agy\bin\agy.exe`)  
**Workspace:** `C:\Users\Hafizh Rizqullah\Documents\Code\_sandbox\persona-agent-project`  

---

## 1. Specifications & Discovery Rules Verified

1. **Workspace Hierarchy Discovery:**
   - Antigravity CLI searches `.agents/agents/` at the repository root.
   - Markdown agents (`*.md`) with YAML frontmatter are parsed by `cortex.customizations.CustomizationSet.GetAllAgents`.
2. **YAML Frontmatter Fields:**
   - `name`: Unique identifier matching profile ID (e.g., `xyn-01-xyn`).
   - `description`: Role description and routing contract.
   - `mainAgent: true` $\to$ Exposes agent as an entry point for CLI sessions (`agy agents`, `agy --agent <name>`).
   - `subagent: true` $\to$ Registers agent into subagent registry for native `invoke_subagent` calls.
   - `model: inherit` $\to$ Inherits parent model configuration.
   - `commandExecutionPolicy: sandbox` $\to$ Enforces strict command sandboxing.
3. **Controller Contract Alignment:**
   - `xyn-01-xyn` is configured with `mainAgent: true, subagent: false`. It is discovered as the single owner-facing controller.
   - All 20 specialists (`xyn-02-req` through `xyn-21-perf`) are configured with `mainAgent: false, subagent: true`. They are quarantined from direct CLI launch and accessible only via Ritsuka's controller coordination through `invoke_subagent`.

---

## 2. Live Runtime Evidence

1. **CLI Agent Listing:**
   ```powershell
   PS> agy agents
   xyn-01-xyn
   ```
2. **Direct Controller Execution:**
   ```powershell
   PS> agy --agent xyn-01-xyn -p "Halo, siapa kamu?"
   Gua Ritsuka Xyn (atau Quinella di chat). Peran gua pegang kendali koordinasi di sistem XYN...
   ```
3. **Quarantine of Specialist Direct Launch:**
   ```powershell
   PS> agy --agent xyn-03-res -p "Halo"
   error: unknown agent "xyn-03-res" (available: xyn-01-xyn)
   ```
4. **Live Subagent Dispatch:**
   - Successfully dispatched `xyn-03-res` (conversation: `a3537c6a-2b98-42ea-934c-a3567eb90f6c`).
   - Successfully dispatched `xyn-13-test` (conversation: `00704325-5505-4cad-8cb6-8de60643b33d`).
   - Successfully dispatched concurrent wave: `xyn-04-des` (`cf27bcba-425a-45f1-9f67-69dc9091d8c7`), `xyn-07-fe` (`41100627-19a2-4154-ad2b-b539e6263ac8`), `xyn-21-perf` (`31e369bc-c510-4284-b69a-0463e70e0709`).
   - Successfully dispatched serialized multi-target review: `xyn-13-test` (`ffda157f-d58a-4992-bf43-db6b66257883`).
