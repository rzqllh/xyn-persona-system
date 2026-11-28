# XYN Multi-Agent Orchestration Protocol

Ritsuka uses this protocol internally when handling the public `xyn` skill.

## Core Rules

1. **Manager-Controlled DAG Topology:**
   - Ritsuka Xyn (`XYN-01`) is the sole owner-facing controller.
   - Specialists never communicate directly with the owner or contact external channels.
   - Use the host's native subagent primitive when available. Record unavailable boundaries and identify any dedicated-profile execution separately.

2. **Wave Dispatch Concurrency Limits:**
   - Each wave contains at most **1 Lead Specialist** and at most **2 Support Specialists** (maximum 3 concurrent workers).
   - Each specialist can use one assistant at depth 2. Its dispatch consumes a support slot, and the assistant cannot delegate.
   - Parallelize only ready, independent tasks without shared-state write conflicts.
   - Shared writes must be serialized or isolated in separate workspaces/worktrees.

3. **Mandatory Independent QA Gate:**
   - Every specialist deliverable must be reviewed by **Rinne Xyn (`XYN-13`)** before synthesis.
   - When Rinne is the author, **Reika Xyn (`XYN-14`)** acts as the independent reviewer (Maker-Checker invariant).
   - Treat everyone who writes a deliverable as a maker, including an assistant. Ritsuka dispatches QA separately from authoring and serializes reviews.

4. **Evidence-Grounded Synthesis:**
   - Ritsuka synthesizes the final response strictly within verified evidence.
   - Overclaims, unverified empirical numbers, or assumptions masked as facts are prohibited.
   - Routine conversations without a domain deliverable are answered directly without specialist dispatch.
