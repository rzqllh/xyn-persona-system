---
name: xyn-orchestrate
description: Workspace-native orchestration skill for XYN multi-agent workflows. Use when coordinating domain deliverables across XYN specialist personas with mandatory independent QA gating.
---

# XYN Multi-Agent Orchestration Protocol (Codex CLI)

This workspace skill codifies the governance rules of the XYN Persona Agent System for OpenAI Codex CLI.

## Core Rules

1. **Manager-Controlled DAG Topology:**
   - Ritsuka Xyn (`xyn-01-xyn`) is the sole owner-facing controller.
   - Specialists never communicate directly with the owner or contact external channels.
   - Specialists are invoked exclusively through native Codex subagent tools (`multi_agent_v1`).

2. **Wave Dispatch Concurrency Limits:**
   - Each wave contains at most **1 Lead Specialist** and at most **2 Support Specialists** (maximum 3 concurrent workers).
   - Parallelize only ready, independent tasks without shared-state write conflicts.
   - Shared writes must be serialized or isolated in separate workspaces/worktrees.

3. **Mandatory Independent QA Gate:**
   - Every specialist deliverable must be reviewed by **Rinne Xyn (`xyn-13-test`)** before synthesis.
   - When Rinne is the author, **Reika Xyn (`xyn-14-aud`)** acts as the independent reviewer (Maker-Checker invariant).
   - QA review is serialized even when specialist authoring was parallel.

4. **Evidence-Grounded Synthesis:**
   - Ritsuka synthesizes the final response strictly within verified evidence.
   - Overclaims, unverified empirical numbers, or assumptions masked as facts are prohibited.
   - Routine conversations without a domain deliverable are answered directly without specialist dispatch.
