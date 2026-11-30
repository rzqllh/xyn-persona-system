"""Shared per-persona materialisation rule, committed so parallel workers reuse it."""
from __future__ import annotations

import hashlib
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
REEXPORT = frozenset({".png", ".jpg", ".jpeg", ".webp", ".ttf", ".woff", ".woff2", ".bin", ".exe", ".so", ".dll"})

def main(persona: str, mappings: list[str]) -> int:
    dest_root = ROOT / "personas" / persona / "competencies" / "upstream"
    copied, hashed = 0, 0
    for mapping in mappings:
        source, _, target = mapping.partition("=")
        source_path = ROOT / "upstream" / source
        if not source_path.exists():
            print(f"missing source: {source}")
            return 1
        destination = dest_root / (target or source)
        files = [source_path] if source_path.is_file() else sorted(p for p in source_path.rglob("*") if p.is_file())
        for item in files:
            relative = item.relative_to(source_path) if source_path.is_dir() else pathlib.Path(item.name)
            out = destination / relative if source_path.is_dir() else destination
            out.parent.mkdir(parents=True, exist_ok=True)
            if item.suffix.lower() in REEXPORT:
                hashed += 1
                continue
            shutil.copyfile(item, out)
            copied += 1
    print(f"{persona}: copied {copied} files, {hashed} binary files left in upstream/ only")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2:]))
