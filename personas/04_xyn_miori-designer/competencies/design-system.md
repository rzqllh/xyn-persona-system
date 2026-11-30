# Design system and architecture

## System contract

Model the hierarchy as primitives → semantic roles → component tokens. Reference the semantic roles from components. Keep values inspectable, group theme overrides at the role layer, and resolve aliases to a concrete type without cycles. Specify names, values, units, intended use, forbidden combinations and fallbacks. Put a human explanation beside machine-readable token definitions. A `DESIGN.md` can express both. Use the repository's existing format where one exists.

1. **Color.** Supply foreground/background pairs for body, secondary text, action, focus, error and disabled states. Include non-color cues for meaning. Verify normal text at 4.5:1 and large text at 3:1 under WCAG AA, except where the criterion excludes the content. Check required control and graphical boundaries at 3:1 against adjacent colors. Treat gradients and overlays as separate states and sample the least favorable location.
2. **Type.** Set a readable body baseline, line heights, and functional type roles. Size display text in relation to content and viewport. Test actual glyphs, long labels, numbers, ligatures, and zoom. Use a stable fallback stack with appropriate script coverage. Avoid loading multiple decorative faces to manufacture hierarchy.
3. **Composition.** Derive column count, measures and priority from task and content. Use a consistent spacing rhythm and align related content. Let the longest required row determine when to change layout. Keep reading and tab order coherent through reflow. Include rules for small container widths, localization, and text scaling.
4. **Components.** For each component declare anatomy, semantics, actions, and properties. Map applicable default, hover, focus, active, disabled, loading, empty, error, and success states. State how keyboard inputs, labels, descriptions, focus return and announcements work. Cover asynchronous answers and disabled reasons.
5. **Evolution.** Identify the source of truth, consumer contract, change owner and compatibility impact. Distinguish value adjustments from renamed, split or retired tokens. Include an adoption example and an acceptance check that Hibiki or Ayumi can reproduce. Keep canonical persona palettes scoped to their own surfaces.

Hand over resolved tokens, example states, a breakpoint rationale, accessibility criteria, and a known-limit list. Review the user-visible artifact independently from the token definitions.
