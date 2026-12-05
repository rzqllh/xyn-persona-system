"""Review pinned upstream references without loading or executing them at runtime."""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
UPSTREAM = ROOT / "upstream"
SHA = re.compile(r"[0-9a-f]{40}\Z")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*\Z")
MAX_BYTES = 1_000_000


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def path_parts(path: str) -> tuple[str, ...]:
    parts = tuple(path.split("/"))
    if any(piece in {"", ".", ".."} or ":" in piece or "\\" in piece for piece in parts):
        raise ValueError(f"Invalid source path: {path!r}")
    if any(piece.endswith((".", " ")) or piece.lower() == ".git" for piece in parts):
        raise ValueError(f"Invalid source path: {path!r}")
    return parts


def fetch(repository: str, sha: str, path: str) -> bytes:
    names = repository.split("/")
    if len(names) != 2 or any(not NAME.fullmatch(name) for name in names) or not SHA.fullmatch(sha):
        raise ValueError("Expected a GitHub owner/repo and a full commit SHA")
    encoded = "/".join(urllib.parse.quote(part, safe="") for part in path_parts(path))
    url = f"https://raw.githubusercontent.com/{repository}/{sha}/{encoded}"
    with urllib.request.urlopen(url, timeout=25) as response:
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES or b"\0" in data:
        raise ValueError(f"Refusing non-text or oversized source: {path}")
    data.decode("utf-8")
    return data


def check(manifest: dict) -> int:
    expected = set()
    upstreams = manifest["sources"]
    if manifest["schema_version"] != 1 or not upstreams:
        raise ValueError("Unsupported or empty upstream manifest")
    for slug, source in upstreams.items():
        if not NAME.fullmatch(slug) or not SHA.fullmatch(source["commit"]):
            raise ValueError(f"Invalid pinned source: {slug}")
        if not source["files"] or not any(record["kind"] == "license" for record in source["files"].values()):
            raise ValueError(f"Source lacks files or license texts: {slug}")
        for path, record in source["files"].items():
            relative = ("licenses" if record["kind"] == "license" else "sources", slug, *path_parts(path))
            targets = [relative]
            for alias in record.get("aliases", ()):
                alias_parts = path_parts(alias)
                if alias_parts[0] not in {"sources", "licenses"}:
                    raise ValueError(f"Invalid snapshot alias path: {alias!r}")
                targets.append(alias_parts)
            for target in targets:
                file = UPSTREAM.joinpath(*target)
                expected.add(PurePosixPath(*target).as_posix())
                if file.resolve() != file or not file.is_file() or digest(file.read_bytes()) != record["sha256"]:
                    raise ValueError(f"Missing, redirected or changed snapshot file: {file.relative_to(UPSTREAM)}")
    actual = {
        file.relative_to(UPSTREAM).as_posix()
        for folder in ("sources", "licenses")
        for file in (UPSTREAM / folder).rglob("*")
        if file.is_file() or file.is_symlink()
    }
    if extra := actual - expected:
        raise ValueError(f"Unrecorded snapshot files: {', '.join(sorted(extra))}")
    print(f"Verified {len(upstreams)} upstreams and {len(expected)} snapshot files.")
    return 0


def latest(repository: str) -> str:
    names = repository.split("/")
    if len(names) != 2 or any(not NAME.fullmatch(name) for name in names):
        raise ValueError("Expected a GitHub owner/repo")
    result = subprocess.run(
        ["git", "ls-remote", f"https://github.com/{repository}.git", "HEAD"],
        check=True, capture_output=True, text=True, timeout=30,
    )
    match = re.fullmatch(r"([0-9a-f]{40})\s+HEAD\s*", result.stdout)
    if match is None:
        raise ValueError(f"Could not determine default branch HEAD for {repository}")
    return match[1]


def compare(slug: str, source: dict, revision: str | None, show_diff: bool) -> int:
    repository = source["repository"]
    candidate = revision or latest(repository)
    print(f"{repository}: {source['commit']} -> {candidate}")
    if candidate == source["commit"]:
        return 0
    changed = 0
    for path, record in sorted(source["files"].items()):
        try:
            new = fetch(repository, candidate, path)
        except urllib.error.HTTPError as exc:
            if exc.code != 404:
                raise
            print(f"REMOVED OR MOVED [{record['kind']}] {path}")
            changed += 1
            continue
        if digest(new) == record["sha256"]:
            continue
        changed += 1
        print(f"REVIEW [{record['kind']}] {path}")
        if show_diff:
            group = "licenses" if record["kind"] == "license" else "sources"
            old = UPSTREAM.joinpath(group, slug, *path_parts(path)).read_text(encoding="utf-8")
            lines = difflib.unified_diff(
                old.splitlines(), new.decode("utf-8").splitlines(), f"pinned/{path}", f"candidate/{path}", lineterm="",
            )
            print("\n".join(lines))
    print(f"{changed} tracked paths changed. Review new paths, licensing, and security upstream before repinning.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="verify local hashes and inventory without network")
    review = commands.add_parser("compare", help="review changes on tracked paths without modifying the snapshot")
    review.add_argument("source")
    review.add_argument("--revision", help="full candidate commit SHA, defaults to upstream HEAD")
    review.add_argument("--diff", action="store_true", help="include unified text diffs")
    args = parser.parse_args()
    try:
        manifest = json.loads((UPSTREAM / "manifest.json").read_text(encoding="utf-8"))
        if args.command == "check":
            return check(manifest)
        if args.revision and not SHA.fullmatch(args.revision):
            raise ValueError("Candidate revision must be a full lowercase Git commit SHA")
        return compare(args.source, manifest["sources"][args.source], args.revision, args.diff)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        print(f"Upstream review failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

