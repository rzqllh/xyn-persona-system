# Miori browser evidence

The Harbor Line reference case tests whether a rider can identify a station closure and find replacement bus boarding directions. The [initial mock](../../../personas/04_xyn_miori-designer/competencies/reference-case/before.html) and [refinement](../../../personas/04_xyn_miori-designer/competencies/reference-case/after.html) are local HTML fixtures.

## Captures

| Viewport | Initial | Refined | Refined with disclosure open and keyboard focus |
| --- | --- | --- | --- |
| Desktop 1280 × 840 | [PNG](evidence/desktop-before.png) | [PNG](evidence/desktop-after.png) | [PNG](evidence/desktop-after-keyboard-open.png) |
| Emulated mobile 390 × 760 | [PNG](evidence/mobile-before.png) | [PNG](evidence/mobile-after.png) | [PNG](evidence/mobile-after-keyboard-open.png) |

Chrome 158.0.8127.37 on Windows rendered both pages from disk in a fresh temporary profile with device scale 1 and reduced motion enabled. DevTools blocked HTTP and HTTPS requests from the page. Captures were taken after load, font readiness, and two animation frames.

At 390 CSS pixels, the initial layout was 1,200 pixels wide and the action occupied x=515–685. The refinement fit the 390-pixel viewport and its disclosure action occupied x=20–306. The refined heading names the station and closure, and the closed state shows both boarding points. At both viewports Tab focused the summary with a visible outline, Space opened the disclosure, and a pointer click closed it.

The local [contrast checker](../../../personas/04_xyn_miori-designer/competencies/reference-case/check_contrast.py) measures the CSS token pairs in the fixtures. Run the following from the reference-case directory.

```text
python -B check_contrast.py
python -B check_contrast.py before.html
```

The refined fixture measured 14.29:1, 7.29:1, and 10.72:1 and exited 0. The initial fixture measured 2.33:1, 2.33:1, and 4.02:1 and exited 1 as expected. The evidence covers one Chromium engine, one mock task, and two emulated viewports.
