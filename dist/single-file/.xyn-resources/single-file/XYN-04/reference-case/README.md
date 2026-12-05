# Worked case and gates

A portable design decision at one viewport, with two local standard-library tools and one derivative check. The pair is intentionally small: `before.html` is a plausible-looking page that fails contrast, and `after.html` is the corrected composition. Both are fictional and demonstrate the method; they are not evidence about any real product.

## Files

- `before.html` - low-contrast page (`text`/`muted`/`on-action` pairs fail 4.5:1), wide fixed layout.
- `after.html` - content-first advisory: named station and window, two boarding points, a native disclosure for the timetable, focus ring against the canvas.
- `DESIGN.md` - exact token values with intent and use constraints.
- `check_contrast.py` - WCAG relative-luminance check for the documented text pairs (`text/canvas`, `muted/canvas`, `on-action/accent`).
- `../design-md/export_css.py` - derives CSS custom properties from `DESIGN.md` and fails on collision or unsupported syntax.

## Reproduce it (from the repository root)

```text
py -3.13 personas/04_xyn_miori-designer/competencies/reference-case/check_contrast.py personas/04_xyn_miori-designer/competencies/reference-case/before.html
py -3.13 personas/04_xyn_miori-designer/competencies/reference-case/check_contrast.py personas/04_xyn_miori-designer/competencies/reference-case/after.html
py -3.13 personas/04_xyn_miori-designer/competencies/design_lint.py personas/04_xyn_miori-designer/competencies/reference-case/after.html
py -3.13 personas/04_xyn_miori-designer/competencies/design-md/export_css.py personas/04_xyn_miori-designer/competencies/reference-case/DESIGN.md
```

`check_contrast.py` exits `1` on any failing pair and prints one `PASS`/`FAIL` line per pair with the ratio and minimum. `design_lint.py` exits `1` on `FAIL` findings only; `REFLEX` and `NOTE` are advisory. Run both: structural gates and contrast are different checks, and neither substitutes for rendering.

Verbatim output of the latest run is recorded under `## Executed evidence` in [PROVENANCE.md](../PROVENANCE.md). A change to any of these scripts, the case files or the derivation script changes the expected output and must be re-recorded.