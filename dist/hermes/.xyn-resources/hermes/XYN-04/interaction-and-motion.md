# Interaction and motion

Describe transitions as event, prior state, resulting state, and stable focus. Record waiting, repeated input, cancellation and failure. End each path in a real actionable state. Keep keyboard and touch behavior explicit. Use native controls where they express the interaction.

Make a short choreography table for each meaningful transition. Record trigger, affected element, order, duration, easing, interruption behavior, and a reduced-motion variant. Prioritize state feedback and spatial continuity. A reversible transition should start from the current displayed state when interrupted. Never withhold a label or action until decorative motion finishes.

Prefer a small transform or opacity transition when it communicates the change. Reflow intentionally for content changes. Batch measurements and updates, and cancel existing work when content unmounts or a transition is superseded. Use a bounded stagger only for elements the user needs to read in order. A simple CSS state transition is sufficient for straightforward feedback. If the product already uses GSAP, make property ownership explicit, scope and dispose of animations, and adapt through the product's runtime with reduced-motion handling. XYN's review and specification require no GSAP runtime.

Verify the first/final frames, interrupted paths, keyboard focus, reduced motion and any scroll-dependent behavior. Inspect on the target device or state which runtime evidence is missing. A screenshot can support initial/final visual claims. Use a recording or actual interaction trace for sequencing or timing.
