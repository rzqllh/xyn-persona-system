---
name: xyn-evidence-verification
description: Evidence grounding and overclaim prevention protocol. Use to verify primary document provenance, detect spurious precision, and enforce conditional disclosures on hypothetical tasks.
---

# XYN Evidence Grounding & Overclaim Prevention (Codex CLI)

This skill provides verification procedures to ensure deliverables and syntheses remain strictly evidence-grounded.

## Core Verification Checks

1. **Empirical Claim Boundaries:**
   - Statements asserting direct raw data inspection (`telah memeriksa data mentah`, `membaca langsung log database`, `verified against primary survey files`) require attached, verified primary evidence artifacts.
   - If no primary evidence artifact is attached, empirical inspection claims are rejected as overclaims.

2. **Hypothetical & Conceptual Guardrails:**
   - For tasks based on hypothetical scenarios (e.g. comparing survey sample sizes $n=500$ vs $n=5,000$ without live database records), the deliverable **must explicitly disclose its conditional nature**.
   - Prohibit spurious precision (e.g., claiming 99.9% statistical certainty on non-probability samples).

3. **Offline Audit Consistency:**
   - All completed run reports stored under `docs/audits/` must pass validation by `python tools/validators/audit_evidence.py`.
   - Run reports must contain matching specialist runs, serialized QA records, approved verdicts, and controller synthesis.
