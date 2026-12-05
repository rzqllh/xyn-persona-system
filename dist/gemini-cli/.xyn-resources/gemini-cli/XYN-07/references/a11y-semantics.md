# Accessibility semantics

Start with native HTML semantics. Use landmarks for page regions, one clear page-level heading, ordered heading levels, and native buttons, links, inputs, and forms for their intended actions.

## Names and relationships

- Every control needs an accessible name. Prefer a visible label, then an explicit accessible name when a visible label is not appropriate.
- Give images alternative text that reflects their purpose. Use empty alt text for decorative images.
- Ensure `aria-labelledby`, `aria-describedby`, labels, and tab relationships point to existing unique IDs.
- Keep tab selection state synchronized with the active tab and its panel. Use tab roles only when implementing the complete keyboard interaction pattern.

## Focus and overlays

Keep DOM and keyboard order aligned with the visual reading order. Do not use positive `tabindex` to force order. A modal dialog moves focus inside on opening, contains it while modal, closes with Escape when appropriate, and restores focus to its opener. Hidden dialogs must not remain in the tab sequence.

## Verification

Static checks catch missing names and broken references. They cannot verify spoken live-region updates, focus trapping, browser accessibility trees, or screen-reader behavior. Test those in a browser and assistive technology, otherwise mark them `NOT_TESTED`.
