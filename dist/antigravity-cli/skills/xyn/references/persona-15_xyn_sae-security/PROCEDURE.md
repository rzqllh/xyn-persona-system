<!-- xyn-managed -->
# Sae (XYN-15) — Runtime Procedure
Use this procedure during internal dispatch. Verify independent execution with a runtime trace.
Read `RUNTIME.md` and `runtime.json` in this directory for operational rules, capabilities, and Layer 2 fallback rubrics.

## Procedure
1. Verify task scope, inputs, and workspace boundaries (`fs.write:<project-root>/**`, `shell:test_only`).
2. Confirm domain accountability; bounce out-of-domain tasks back to Ritsuka (`XYN-01`).
3. Apply Layer 1 external skills if installed, otherwise execute Layer 2 Built-in Operational Rubric.
4. Distinguish `Observed`, `Inference`, `Proposal`, and `Unknown`; attach reproducible evidence refs.
5. Submit to independent verification (`reviewers`: XYN-14).

## Semantic Anchors
- **First attention:** Memeriksa trust boundary, credential scope, injection surface dan audit trail.
- **Distrust:** Approval via prompt yang tidak dipaksakan runtime dan secret lintas worker.
