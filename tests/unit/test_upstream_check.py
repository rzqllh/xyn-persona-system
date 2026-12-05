from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from tools.maintenance import upstream


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write_snapshot_file(root: Path, relative: str, content: bytes) -> str:
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    return _sha256(content)


def _sample_manifest(license_sha: str, ref_sha: str, aliases: list[str] | None = None) -> dict:
    lic_record: dict[str, object] = {"kind": "license", "sha256": license_sha}
    if aliases is not None:
        lic_record["aliases"] = aliases
    return {
        "schema_version": 1,
        "sources": {
            "example-src": {
                "commit": "0" * 40,
                "files": {
                    "LICENSE": lic_record,
                    "SKILL.md": {"kind": "reference", "sha256": ref_sha},
                },
            }
        },
    }


def test_real_upstream_manifest_check_passes() -> None:
    manifest = json.loads((upstream.UPSTREAM / "manifest.json").read_text(encoding="utf-8"))
    assert upstream.check(manifest) == 0


def test_check_verifies_alias_files_and_hashes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    snap = tmp_path / "upstream"
    (snap / "sources").mkdir(parents=True)
    (snap / "licenses").mkdir(parents=True)
    lic_bytes = b"MIT License\n"
    ref_bytes = b"# Example\n"
    lic_sha = _write_snapshot_file(snap, "licenses/example-src/LICENSE", lic_bytes)
    _write_snapshot_file(snap, "licenses/alias-pkg/LICENSE.txt", lic_bytes)
    ref_sha = _write_snapshot_file(snap, "sources/example-src/SKILL.md", ref_bytes)

    manifest = _sample_manifest(lic_sha, ref_sha, aliases=["licenses/alias-pkg/LICENSE.txt"])
    monkeypatch.setattr(upstream, "UPSTREAM", snap)

    assert upstream.check(manifest) == 0

    # Tampering with the alias file must fail hash verification.
    (snap / "licenses/alias-pkg/LICENSE.txt").write_bytes(b"tampered\n")
    with pytest.raises(ValueError, match="Missing, redirected or changed snapshot file"):
        upstream.check(manifest)


def test_check_still_rejects_unrecorded_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    snap = tmp_path / "upstream"
    (snap / "sources").mkdir(parents=True)
    (snap / "licenses").mkdir(parents=True)
    lic_sha = _write_snapshot_file(snap, "licenses/example-src/LICENSE", b"MIT\n")
    ref_sha = _write_snapshot_file(snap, "sources/example-src/SKILL.md", b"# Ref\n")
    _write_snapshot_file(snap, "licenses/extra/LICENSE.txt", b"extra\n")

    manifest = _sample_manifest(lic_sha, ref_sha)
    monkeypatch.setattr(upstream, "UPSTREAM", snap)

    with pytest.raises(ValueError, match=r"Unrecorded snapshot files: licenses/extra/LICENSE\.txt"):
        upstream.check(manifest)


def test_check_rejects_invalid_alias_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    snap = tmp_path / "upstream"
    (snap / "sources").mkdir(parents=True)
    (snap / "licenses").mkdir(parents=True)
    lic_sha = _write_snapshot_file(snap, "licenses/example-src/LICENSE", b"MIT\n")
    ref_sha = _write_snapshot_file(snap, "sources/example-src/SKILL.md", b"# Ref\n")

    manifest = _sample_manifest(lic_sha, ref_sha, aliases=["skills/example-src/LICENSE"])
    monkeypatch.setattr(upstream, "UPSTREAM", snap)

    with pytest.raises(ValueError, match="Invalid snapshot alias path"):
        upstream.check(manifest)
