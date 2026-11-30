# Mobile behavior across platforms

## Define the supported experience

Read the app's stack and Miori's design intent. Identify devices, minimum OS, native/PWA/web targets, offline expectations, permission requests and accessibility requirements. Pick the existing approach that meets requirements, accounting for native modules or platform-specific APIs. Split shared behavior from platform details at a narrow interface. Use a native bridge or dependency only for an observed need and document its maintenance cost.

## Implement navigation, lifecycle and recovery

| Surface | Implementation and evidence |
|---|---|
| Navigation | Map routes, authenticated deep links and restore/back behavior. Verify the user can return after subroutes and system navigation, including Android back. Bound restored state and validate route data. |
| Layout and input | Respect safe areas, platform system UI and keyboard insets. Use adaptive constraints instead of device widths. Check large text, orientation changes, screen-reader reading order, gestures with accessible alternatives and target sizes. |
| Lifecycle | Separate foreground, background, resumed and killed states. Cancel or suspend transient work as appropriate. Restore durable state and reconcile server changes on resume. Never assume timed background execution. |
| Network and offline | Show explicit offline/stale state. Defer safe retries with bounds. Persist only minimum scoped data. For offline writes, queue an idempotent operation, protect at rest, and define resolution and sign-out cleanup. |
| Permissions | Request permission in context when needed. Explain the optional feature and support denial/revocation without breaking unrelated features. Distinguish unavailable hardware and permanently denied settings. |
| Performance | Profile on representative lower-tier targets. Bound list rendering, media sizes, background work and animation. Verify reduced motion and prevent stale responses after navigation. |

Use unit/component tests for state and adapters, and run device or simulator checks for lifecycle, keyboard, permissions, safe area, gestures and accessibility where supported. Do not equate PWA/offline fixtures with native support; specify storage/push/background differences by target. For Expo builds, document which behavior needs native build/runtime support and separate it from JavaScript-only changes. Report device or OS gaps.

## Acceptance and handoff

Fixture: an offline-capable draft screen restores the current draft after background/resume, keeps usable navigation and keyboard behavior, queues a safe save when offline, recovers after reconnect, and allows the user to proceed after denying notification permission. Verify narrow/wide layout, large text, and sign-out cleanup. Device checks need observable platform, model or simulator, OS and build.

Return platform and capability matrix, code/fixtures, lifecycle and offline behavior, screenshot/test evidence and known constraints. Coordinate design and tokens with Miori, backend retries with Kanade, integration with Tsumugi, profiling/accessibility with Suzune and verification with Rinne.
