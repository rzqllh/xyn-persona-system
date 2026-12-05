# Frontend failure cases

Trace each symptom to the layer that owns it before editing.

| Symptom | Check first | Useful reproduction |
|---|---|---|
| Duplicate submit or duplicate mutation | Form state, pending guard, and mutation ownership | Submit twice quickly while the first request is pending |
| Stale results after changing filters | Request identity, abort signal or epoch, and cache key | Delay the first response, issue a second query, then resolve them in reverse order |
| Lost filters after reload or share | URL serialization and parsing | Set filters, reload, and open the copied URL in a clean session |
| Broken layout or clipped content | Grid/flex constraints, intrinsic sizing, and breakpoint composition | Use narrow width, zoom, long text, and dense records |
| Keyboard trap or lost focus | Native semantics and overlay lifecycle | Open, navigate, close, then verify focus returns to the opener |
| Hydration mismatch | Server/client data source, locale, time, and nondeterministic markup | Compare server-rendered output with the first client render |
| Layout shift or long task | Media sizing, measured render cost, and synchronous layout work | Record a representative browser trace before proposing an optimization |

For each case, capture expected and actual behavior, revision, runtime, inputs, and a deterministic reproduction. Change one variable per experiment. Distinguish trigger, cause, and amplifier. Do not treat sleep, retry, or error suppression as a root-cause repair.

Static fixtures can test the detector's stated rules, but they do not reproduce framework hydration, real request scheduling, browser focus management, or production performance.
