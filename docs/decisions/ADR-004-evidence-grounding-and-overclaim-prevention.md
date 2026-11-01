# ADR-004: Evidence Grounding and Overclaim Prevention

## Status
Accepted

## Context
LLMs frequently hallucinate having "verified primary source documents", "inspected raw survey records", or "read internal reports" when answering hypothetical or conceptual comparison tasks. Without verification checks, synthesis responses mislead users into believing unverified claims are empirical facts.

## Decision
Implement an automated evidence boundary scanner (`core.evidence.overclaim`):
1. Detect ungrounded empirical claims (e.g., claiming to have inspected raw data or original reports when no primary evidence is attached).
2. Detect missing conditional disclosures on hypothetical tasks (such as survey size comparisons).
3. If unverified claims or missing disclosures are detected, append an explicit limitation disclosure notice to the final synthesis:
   `> **[Catatan Bukti / Limitation Note]**: Analisis ini bersifat konseptual/statistik berbasis asumsi yang diberikan, tanpa verifikasi terhadap dataset/laporan lapangan mentah yang sebenarnya.`

## Consequences
- Protects truth-in-evidence invariants.
- Ensures honest communication with human operators.
- Distinguishes valid conditional reasoning from unverified empirical claims.
