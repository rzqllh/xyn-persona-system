# ADR-002: Controller Launch Contract & SOUL Preservation

## Status
Accepted

## Context
In `XYN-Gateway-Orchestration-v0.3.3`, the bridge attempted to launch the controller via `hermes -p xyn-01-xyn`. On the owner's Windows machine, this triggered exit code 1 because `xyn-01-xyn` is owner-managed and intentionally excluded from Hermes profiles by `Install-Xyn-v2.ps1` to prevent overwriting the owner's active main SOUL.

## Decision
Adopt **controller-prompt orchestration** on the existing main Hermes default profile without passing `-p xyn-01-xyn`.
The controller prompt injects canonical Ritsuka context (`RITSUKA_CONTEXT`) into routing and synthesis tasks while executing on the host's default profile. Actual specialist profiles (`xyn-02` through `xyn-21`) continue to execute with explicit `-p xyn-*` flags.

## Consequences
- Prevents exit code 1 crashes on installations where `xyn-01-xyn` is not an installed CLI profile.
- Preserves the owner's live main SOUL, credentials, and settings without modification.
- Maintained as an explicit regression test in `tests/regression/test_regression_controller_profile.py`.
