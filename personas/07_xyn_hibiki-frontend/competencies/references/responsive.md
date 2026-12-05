# Responsive composition

Choose breakpoints where the current composition stops serving its task. Reflow the regions and controls when necessary. Do not hide a broken layout with clipping or reduce everything until the desktop design barely fits.

## Review matrix

Inspect the narrow phone width, the expected working width, and a wide viewport. Include long labels, translated strings, dense data, zoom, and a coarse pointer. Record the viewport and the actual states inspected.

At each width, verify reading order, navigation access, table or card behavior, control reachability, focus visibility, and absence of horizontal overflow. Preserve useful content and actions when a multi-column layout becomes a single column. If a table must scroll, make the scroll region discoverable and retain access to row context.

Use existing layout tokens and component conventions. Introduce a new breakpoint or variant only when it resolves an observed composition failure, and record its purpose.

## Evidence boundary

Source inspection can identify fixed widths and obvious overflow risks, but it cannot establish the rendered result across viewport sizes. Report browser rendering, zoom and touch checks as `NOT_TESTED` until executed at those conditions.
