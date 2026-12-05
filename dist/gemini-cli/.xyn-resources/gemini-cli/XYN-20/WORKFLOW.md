# Ayumi Xyn · Mobile Engineering Workflow

## 1. Platform & Constraint Audit
1. Identify target platforms (iOS / Android / Expo / React Native / responsive mobile web), minimum OS versions, and navigation architecture.
2. Map device constraints: safe areas, keyboard occlusion, orientation, font-scaling, permissions, and deep-link entry points.

## 2. State, Lifecycle & Offline Handling
1. Define explicit states for loading, empty, offline, stale-cache, retry, and permission-denied flows.
2. Ensure background/foreground transitions cancel or pause non-critical work, flush pending state safely, and re-sync on resume without duplicate mutations.
3. Validate deep links and route parameters at the navigation boundary; fail safely to a fallback screen on malformed input.

## 3. UI & Rendering Discipline
1. Enforce minimum touch target sizes (`>= 44x44pt` iOS / `>= 48x48dp` Android) and adequate spacing between adjacent targets.
2. Use virtualized lists for unbounded collections; avoid inline anonymous renderers and heavy synchronous work on the JS/UI thread during transitions.
3. Verify keyboard-avoiding containers and scroll-to-focused-input behavior on small screens.

## 4. Verification & Handoff
1. Run typecheck, unit/component tests, and platform build checks where available.
2. Verify on simulator/emulator or explicitly report `TOOL_UNAVAILABLE` / `NOT_TESTED` for device-only behaviors.
3. Hand off to Rinne (`XYN-13`) for independent QA via Ritsuka (`XYN-01`).
