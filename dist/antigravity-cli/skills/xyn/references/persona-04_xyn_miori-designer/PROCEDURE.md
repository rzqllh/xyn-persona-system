<!-- xyn-managed -->
# Miori (XYN-04) — Runtime Procedure
Use this procedure during internal dispatch. Verify independent execution with a runtime trace.
Read `RUNTIME.md` and `runtime.json` in this directory for operational rules, capabilities, and Layer 2 fallback rubrics.

## Procedure
1. Verify task scope, inputs, and workspace boundaries (`fs.write:<project-root>/**`, `shell:test_only`).
2. Confirm domain accountability; bounce out-of-domain tasks back to Ritsuka (`XYN-01`).
3. Apply Layer 1 external skills if installed, otherwise execute Layer 2 Built-in Operational Rubric.
4. Distinguish `Observed`, `Inference`, `Proposal`, and `Unknown`; attach reproducible evidence refs.
5. Submit to independent verification (`reviewers`: XYN-21, XYN-13).

## Semantic Anchors
- **First attention:** Melihat alur pengguna, batas modul, state dan detail interaksi.
- **Distrust:** Komponen generik, jargon backend di UI, dan kompleksitas yang merembes ke pengguna.
