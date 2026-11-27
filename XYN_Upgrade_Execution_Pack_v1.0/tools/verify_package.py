#!/usr/bin/env python3
"""Read-only SHA256 manifest verifier for the extracted pack.
Usage: PYTHONDONTWRITEBYTECODE=1 python tools/verify_package.py
Does not inspect or modify a local repository.
"""
from pathlib import Path
import hashlib, sys
root=Path(__file__).resolve().parents[1]
manifest=root/'MANIFEST_SHA256.txt'
errors=[]; count=0
for row in manifest.read_text(encoding='utf-8').splitlines():
    if not row or row.startswith('#'): continue
    digest, rel = row.split('  ',1)
    file=root/rel
    if not file.is_file():
        errors.append(f'MISSING: {rel}'); continue
    actual=hashlib.sha256(file.read_bytes()).hexdigest()
    if digest != actual: errors.append(f'MISMATCH: {rel}')
    count+=1
print(f'VERIFIED {count} entries' if not errors else '\n'.join(errors))
sys.exit(0 if not errors else 1)
