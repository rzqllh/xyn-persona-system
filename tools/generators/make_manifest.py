"""Update consolidated project SHA-256 manifest.

Writes manifests/MANIFEST.json. Ignores .git, __pycache__, and temporary test outputs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]


def build_manifest_dict() -> dict[str, str]:
    manifest = {}
    for f in sorted(ROOT.rglob("*")):
        if not f.is_file():
            continue
        p = f.relative_to(ROOT).as_posix()
        # Skip manifests, git, caches, Node artifacts, build/runtime temp outputs, and SQLite WAL/SHM files
        if (
            p in ("manifests/MANIFEST.json", "all_visual_specs_dump.json", "docs/EXECUTOR_APPLY_AND_RINNE_QA_v3.md")
            or p.startswith("docs/screenshots/")
            or (p.startswith("XYN_Upgrade_Execution_Pack_v1.0/evidence/AGY_") and p.endswith("_RAW.txt"))
            or any(
                part in f.parts
                for part in (".git", "__pycache__", ".pytest_cache", "build", ".playwright-mcp", ".runs", ".venv", "venv", "node_modules")
            )
            or f.name == ".coverage"
            or f.name.startswith(".coverage.")
            or f.suffix in (".pyc", ".db", ".db-wal", ".db-shm", ".sqlite-wal", ".sqlite-shm", ".bak", ".log", ".tgz")
        ):
            continue
        manifest[p] = hashlib.sha256(f.read_bytes()).hexdigest()
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="verify manifest without rewriting")
    args = parser.parse_args(argv)

    current = build_manifest_dict()
    out_file = ROOT / "manifests" / "MANIFEST.json"
    out_file.parent.mkdir(parents=True, exist_ok=True)

    if args.check:
        if not out_file.exists():
            print("MANIFEST ERROR: manifests/MANIFEST.json missing")
            return 1
        recorded = json.loads(out_file.read_text(encoding="utf-8"))
        mismatches = []
        for path, sha in current.items():
            if path not in recorded:
                mismatches.append(f"UNRECORDED: {path}")
            elif recorded[path] != sha:
                mismatches.append(f"HASH_MISMATCH: {path}")
        for path in recorded:
            if path not in current:
                mismatches.append(f"DELETED: {path}")
        if mismatches:
            print(f"MANIFEST VERIFICATION FAILED: {len(mismatches)} discrepancies\n" + "\n".join(mismatches[:15]))
            return 1
        print(f"MANIFEST VERIFIED: {len(current)} files match SHA-256")
        return 0

    out_file.write_text(json.dumps(current, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"MANIFEST WRITTEN: {len(current)} files recorded in manifests/MANIFEST.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
