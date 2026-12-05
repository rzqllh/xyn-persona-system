# Release Checklist & Rollback Protocol

## Release Gate Matrix

| Gate | Requirement | Evidence Required |
|---|---|---|
| Scope & Changelog | Every included change traced to commits; breaking changes flagged | Commit log + changelog diff |
| Build & Drift | Deterministic build succeeds with `--check` exit 0 | Build command output |
| Checksums | SHA-256 manifest matches all packaged artifacts | Manifest verification output |
| Secret & Leak Scan | Zero credentials, internal tokens, or target-specific leaks | `scan_public_release.py` + `verify_portable.py` |
| Regression Suite | Full test suite passes on frozen candidate | Fresh pytest summary + JUnit/log |
| Independent QA | Rinne (`XYN-13`) verdict on candidate packet | Signed QA verdict |
| Rollback Plan | Known-good baseline + exact revert/restore steps | Rollback runbook section |
| Owner Gate | Explicit Handler authorization (`release_authorized`) | Owner decision (never self-granted) |

## Rollback Packet Template

- **Candidate:** `<tag / commit SHA / tree SHA>`
- **Previous Known-Good:** `<tag / commit SHA>`
- **Trigger Criteria:** `<health check / error threshold / migration failure>`
- **Immediate Revert Steps:** `<exact commands>`
- **Data / Migration Impact:** `<reversible / forward-fix required>`
