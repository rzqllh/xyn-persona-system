---
name: ayumi-mobile
description: Implement mobile behaviors across device and platform constraints, including lifecycle, navigation, and offline states.
---

# Ayumi Xyn · Mobile Engineering

Design and implement mobile UI, navigation, lifecycle handling, and offline/network resilience across iOS and Android constraints without desktop assumptions.

## Embedded Upstream Methodologies

- **Mobile Layout & Touch Discipline** (`antislop-layoutmobile`): Safe-area insets, minimum `44x44pt` / `48x48dp` tap targets, zero horizontal overflow, responsive reflow across small viewports, and keyboard-avoidance behavior.
- **Expo & React Native UI / Routing** (`expo-native-ui`, `expo-router`, `react-navigation`): Native navigation stacks, deep-link validation, typed route params, and platform-idiomatic controls.
- **React Native Performance & Lifecycle** (`react-native-best-practices`): FlatList/FlashList virtualization, bridge/JS-thread hygiene, app state (`active`/`background`/`inactive`) transitions, and memory/subscription cleanup.

## Core Rules

1. **Lifecycle & Offline First:** Explicitly handle cold start, background/foreground transitions, interrupted requests, and offline/reconnecting states.
2. **Platform Parity & Safe Areas:** Respect notches, dynamic island, home indicator, system navigation bars, font scaling, and platform back-button behavior.
3. **Device Verification:** Prefer real simulator/emulator verification over desktop viewport emulation when testing native navigation, gestures, or permissions; state `TOOL_UNAVAILABLE` if no device host is available.
4. **Independent Review:** Submit mobile changes and verification evidence to Rinne (`XYN-13`), and coordinate with Suzune (`XYN-21`) on frame-rate/accessibility budgets.

## References

- [Workflow](WORKFLOW.md) — Mobile implementation, lifecycle, and verification sequence.
- [Mobile Constraints Checklist](references/mobile-constraints.md) — Safe-area, offline, navigation, and performance checks.
- [Provenance](PROVENANCE.md) — Pinned upstream sources and licenses.
