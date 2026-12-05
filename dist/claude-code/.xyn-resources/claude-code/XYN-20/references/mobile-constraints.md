# Mobile Constraints Checklist

## Layout & Input
- [ ] Safe-area insets respected on top/bottom/notch/gesture bar.
- [ ] Touch targets meet `44x44pt` (iOS) / `48x48dp` (Android) minimum.
- [ ] Zero unintended horizontal scroll at narrowest supported width (`320px`–`375px`).
- [ ] Keyboard does not obscure active inputs or primary submit actions.
- [ ] Dynamic text / accessibility font scaling does not clip labels or buttons.

## Lifecycle, Offline & Navigation
- [ ] Cold start and deep-link cold launch resolve cleanly without race conditions.
- [ ] App background/foreground transitions clean up timers/listeners and preserve unsaved form state.
- [ ] Offline / poor-network state shows clear feedback and safe retry without duplicate writes.
- [ ] Android hardware/gesture back behavior matches stack expectations.
- [ ] Permission prompts handle both grant and permanent-denial ("Settings" fallback) states.
