# Harbor Line service advisory

This is a fictional, local reference case. The task is to let a rider tell whether East Quay is accessible during a closure and choose the replacement bus. Compare the [initial mock](before.html) and the [refinement](after.html). Open both locally in a browser with the same viewport, theme, font availability and zoom. Use 1280 × 840 and a 390 × 760 emulated device. Capture screenshots after document load and any layout stabilization. Label each capture with its observed viewport and state.

## Direction and tradeoff

The mock represents an operator repeating the same template across alerts. It gives a decoration and the text “More information” more emphasis than route, time and next step. It also uses a fixed-width canvas that can move essential content outside the narrow viewport. A printed notice would group place and date clearly, while a map-heavy direction would help geographic discovery. The chosen direction is a short posted station notice with a small timetable. It preserves the operator's operational detail while keeping the destination and boarding information together.

## Review

1. Confirm the closure heading gives route and location, then find the next valid boarding point. On a narrow viewport confirm the route, stop and direction appear before the disclosure.
2. Compare the header, action and timetable across viewports. Open the native disclosure with a pointer and with the keyboard. Verify the focus indicator and that the summary communicates what opens.
3. Read the color and component rationale in [DESIGN.md](DESIGN.md). Run `python check_contrast.py` from this directory for the specified foreground and background pairs. Use `python check_contrast.py before.html` to reproduce the mock's contrast failure.
4. Run `python check_contrast.py` to measure the actual refined page tokens and `python check_contrast.py before.html` to confirm the initial page fails. Keep the unadorned, instant disclosure for reduced motion. If animated for the product, document start/end state, interruption, focus and reduced-motion behavior before implementation. This case includes no animation.

The browser is needed for rendered evidence and actual interaction. Python 3.10 or newer is needed only for the optional static contrast check. No framework, upstream source, remote fonts or images are needed. The mock and refinement are fixtures rather than passenger information.
