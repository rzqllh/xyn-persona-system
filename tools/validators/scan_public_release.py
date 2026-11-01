"""Public Source Hygiene and Secret Preflight Scanner.

Scans the repository to ensure no private credentials, auth tokens, .env files,
or forbidden keys are present in the project.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]

FORBIDDEN_BASENAMES = {".env", "auth.json", "config.yaml", "MEMORY.md", "owner-allowlist.json"}
FORBIDDEN_EXTENSIONS = {".pem", ".key", ".pfx", ".p12", ".db", ".bak", ".log", ".last", ".sqlite", ".sqlite3"}
CHECK_EXTENSIONS = {".md", ".txt", ".json", ".py", ".ps1", ".toml", ".yml", ".yaml", ".csv"}

SECRET_PATTERNS = [
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("OpenAI style secret", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{24,}\b")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private key content", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
]

ABSOLUTE_PATH_PATTERN = re.compile(r"\b[A-Za-z]:\\Users\\[A-Za-z0-9_\-\.\\]+", re.I)

EXCLUDED_FILES = {
    "tools/validators/scan_public_release.py",
}


def scan_repo() -> list[str]:
    errors = []
    scanned = 0

    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()

        # Skip git and caches
        if any(part in path.parts for part in (".git", "__pycache__", ".pytest_cache")):
            continue

        if path.is_symlink():
            errors.append(f"Unsafe symlink present: {rel}")
            continue

        if path.name in FORBIDDEN_BASENAMES or path.suffix.lower() in FORBIDDEN_EXTENSIONS:
            errors.append(f"Forbidden file present: {rel}")
            continue

        if path.stat().st_size > 3_000_000:
            errors.append(f"File exceeds 3MB limit: {rel}")
            continue

        if path.suffix.lower() not in CHECK_EXTENSIONS or rel in EXCLUDED_FILES:
            continue

        try:
            content = path.read_text("utf-8")
        except UnicodeDecodeError:
            errors.append(f"Non-UTF-8 file: {rel}")
            continue

        scanned += 1

        # Check for hardcoded absolute machine paths in code/config (docs allowed for reports)
        if not rel.startswith("docs/") and ABSOLUTE_PATH_PATTERN.search(content):
            errors.append(f"Hardcoded absolute machine path in code: {rel}")

        for label, pat in SECRET_PATTERNS:
            if pat.search(content):
                errors.append(f"{label} detected in: {rel}")

        # Check for hardcoded credential assignments
        if path.suffix in {".json", ".toml", ".yaml", ".yml"}:
            if re.search(
                r"""(?:api_key|access_token|secret_key)\s*[=:]\s*["'](?:sk-|ghp_|AKIA)[A-Za-z0-9_-]{12,}""",
                content,
                re.I,
            ):
                errors.append(f"Possible hardcoded credential assignment in: {rel}")

    return errors, scanned


def main(argv=None):
    errors, count = scan_repo()
    if errors:
        print(f"SECURITY SCAN FAILED: {len(errors)} violations found:")
        for e in errors[:25]:
            print(f"  - {e}")
        return 1
    print(f"SECURITY SCAN PASSED: {count} source files scanned, no credentials detected.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
