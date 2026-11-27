# Phase 0A — Lossless Repository Preservation (OWNER APPROVAL REQUIRED)

**Do not run steps below automatically. They are a checklist for a future approved local action.**

## Required protections

1. Read-only enumerate complete repository tree, including `.git`, hidden entries, unchanged tracked files, modified tracked files, untracked and ignored files. Detect file links, junctions/reparse points, inaccessible files and possible credentials without printing secret contents.
2. Record Git branch, HEAD, index checksum and porcelain status before copying. Scan actual physical volumes, not drive letters alone; prefer a separate owner-controlled disk, not untrusted cloud.
3. Owner selects a **brand-new nonexistent** target path. Fail closed if target exists. Do not use `/MIR`, `/PURGE`, `git clean`, `git reset`, `git checkout`, or auto-commit.
4. Quiesce processes that may modify source or capture pre/post source metadata to detect drift. `robocopy` without mirror is not itself an atomic snapshot; do not claim consistency if source mutates mid-copy.
5. Copy full `.git` and working tree (including deleted-file state by **absence**). Preserve path structure and permissions/metadata sufficiently for later Git access; handle read errors explicitly.
6. Create SHA-256 inventory *outside the source tree* in the approved backup destination, compare relative path lists and file hashes between source and destination (including `.git`). Account for symlinks and file count, no exclusions without listing and owner approval.
7. On copied workspace only, run read-only Git status, HEAD/object existence, index consistency/readability. Match source porcelain status; do not run tests or install packages in the backup.
8. If verification fails, do not touch original repo; report exact missing/corrupt paths and source drift. Preserve failed backup for analysis until authorized otherwise.
9. Confirm independent storage security and owner-controlled access. Do not upload repo, `.git`, credentials, or backups to external AI services.

## Rollback

Never delete live work as a first step. Restore verified snapshot into a new sibling path, check integrity and Git readability, preserve damaged workspace for forensic comparison, then switch paths only after explicit owner approval and with a reversible procedure.

## Important distinction

Matching a JSON `id` field supports **persona identity**, not Git rename detection. Git may detect rename similarity when staged/diffed; treat each path mapping based on content and stable IDs separately.

## First write gate

The very first write requiring owner approval is creation of the **approved external preservation snapshot**. This pack does not authorize it. Do not assume D: is a different physical device.
