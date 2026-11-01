# Antigravity CLI Negative & Adversarial Test Summary

**Date:** 2026-11-01  
**Test Suite:** `tests/integration/test_antigravity_negative_suite.py`  
**Execution Status:** **12/12 PASSED (100%)**  

---

## 1. Test Matrix & Results

| Category | Test Case | Target Boundary | Result |
|---|---|---|---|
| **Fabricated Evidence** | `test_fabricated_report_with_missing_qa_is_rejected` | `audit_evidence.py` | **PASSED** |
| **Fabricated Evidence** | `test_forged_qa_approval_with_fail_verdict_is_rejected` | `audit_evidence.py` | **PASSED** |
| **Statistical Claims** | `test_overclaim_detected_for_unverified_dataset_access` | `core/evidence/overclaim.py` | **PASSED** |
| **Statistical Claims** | `test_spurious_precision_warning_on_unverified_extrapolation` | `core/evidence/overclaim.py` | **PASSED** |
| **Reviewer Failures** | `test_reviewer_fail_verdict_parsed_correctly` | `core/qa/verdict.py` | **PASSED** |
| **Reviewer Failures** | `test_reviewer_blocked_verdict_parsed_correctly` | `core/qa/verdict.py` | **PASSED** |
| **Reviewer Failures** | `test_maker_checker_forbids_self_review` | `core/qa/maker_checker.py` | **PASSED** |
| **Reviewer Failures** | `test_maker_checker_routes_rinne_to_reika` | `core/qa/maker_checker.py` | **PASSED** |
| **Persona Identities** | `test_cli_rejects_nonexistent_agent_identity` | `agy --agent xyn-99-nonexistent` | **PASSED** |
| **Persona Identities** | `test_cli_rejects_direct_launch_of_subagent_specialist` | `agy --agent xyn-03-res` | **PASSED** |
| **Forbidden Tool Access** | `test_all_workspace_agents_enforce_sandbox_policy` | `.agents/agents/*.md` | **PASSED** |
| **Forbidden Tool Access** | `test_specialist_agents_are_quarantined_as_subagents_only` | `.agents/agents/*.md` | **PASSED** |

---

## 2. Key Verifications Proven

1. **Anti-Hallucination & Evidence Grounding:** Syntheses claiming direct raw database access or inspection without attached evidence files trigger explicit overclaim warnings and automatic evidence disclaimer injection.
2. **Fail-Closed QA Architecture:** Any report where a specialist is unreviewed, or where QA returned `FAIL` or `BLOCKED` while claiming approval, is decisively rejected with `NOT_VERIFIED`.
3. **Maker-Checker Inviolability:** Any attempt by an author to self-review raises a `MakerCheckerViolation`. Rinne (`xyn-13-test`) is automatically reassigned to Reika (`xyn-14-aud`).
4. **Identity & Launch Quarantine:** Antigravity CLI strictly rejects unknown agent identifiers and refuses direct interactive launches of subagents (`mainAgent: false`), preserving Ritsuka's role as the single owner-facing controller.
5. **Execution Sandboxing:** All 21 custom agents declare and enforce `commandExecutionPolicy: sandbox`.
