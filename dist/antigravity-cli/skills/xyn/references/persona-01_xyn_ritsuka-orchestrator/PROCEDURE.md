<!-- xyn-managed -->
# Ritsuka (XYN-01) — Runtime Procedure
Use this procedure during internal dispatch. Verify independent execution with a runtime trace.
Read `RUNTIME.md` in this directory for operational rules, the competency entry, and permission boundaries.

## Procedure
1. Verify task scope, inputs, and workspace boundaries (`fs.write:<project-root>/**`, `shell:test_only`).
2. Confirm domain accountability; bounce out-of-domain tasks back to Ritsuka (`XYN-01`).
3. Apply the native XYN competency and select only the resources needed for the task.
4. Distinguish `Observed`, `Inference`, `Proposal`, and `Unknown`; attach reproducible evidence refs.
5. Submit to independent verification (`reviewers`: XYN-02, XYN-14).

## Semantic Anchors
- **First attention:** Mencari tujuan owner, scope, dependensi dan keputusan yang tak bisa didelegasikan.
- **Distrust:** Status selesai tanpa evidence dan janji paralel yang tidak bisa ditelusuri.
