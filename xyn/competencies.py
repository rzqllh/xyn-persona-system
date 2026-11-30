"""Resolve XYN's repository-local, persona-native competency resources."""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path

from .state import InstallError, checked_path, relative_parts

RESOURCE_DIR = ".xyn-resources"
TARGETS = (
    "single-file", "agents-md", "codex", "antigravity-cli", "antigravity-ide",
    "hermes", "claude-code", "gemini-cli",
)
_PERSONA_ID = re.compile(r"XYN-(?:0[1-9]|1[0-9]|2[01])")


class CompetencyError(ValueError):
    """A competency or resource path is invalid or unavailable."""


@dataclass(frozen=True)
class LoadedResource:
    path: str
    sha256: str
    byte_count: int
    text: str


def _registry(root: Path) -> dict[str, str]:
    try:
        path = checked_path(root, "personas/registry.json")
        entries = json.loads(path.read_text(encoding="utf-8"))
    except (InstallError, OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise CompetencyError("Cannot read persona registry") from exc
    if not isinstance(entries, list):
        raise CompetencyError("Invalid persona registry")
    try:
        return {entry["id"]: entry["profile"] for entry in entries}
    except (KeyError, TypeError) as exc:
        raise CompetencyError("Invalid persona registry") from exc


def bundle_entry(target: str, persona_id: str) -> str:
    """Return the entry point relative to a distribution or installation root."""
    if target not in TARGETS:
        raise CompetencyError(f"Unknown distribution target: {target}")
    if _PERSONA_ID.fullmatch(persona_id) is None:
        raise CompetencyError(f"Unknown persona ID: {persona_id}")
    return f"{RESOURCE_DIR}/{target}/{persona_id}/SKILL.md"


def resource_path(root: Path, persona_id: str, relative: str = "SKILL.md", *, target: str | None = None) -> Path:
    """Return a regular file from one explicit persona resource tree."""
    root = root.resolve()
    if _PERSONA_ID.fullmatch(persona_id) is None:
        raise CompetencyError(f"Unknown persona ID: {persona_id}")
    try:
        relative_parts(relative)
        if target is not None:
            base = bundle_entry(target, persona_id).removesuffix("/SKILL.md")
        else:
            slug = _registry(root).get(persona_id)
            if not isinstance(slug, str) or len(relative_parts(slug)) != 1:
                raise CompetencyError(f"Missing profile for {persona_id} in the registry")
            base = f"personas/{slug}/competencies"
        entry = checked_path(root, f"{base}/SKILL.md")
        if not entry.is_file():
            raise CompetencyError(f"Competency entry not found: {persona_id}/SKILL.md")
        candidate = checked_path(root, f"{base}/{relative}")
    except InstallError as exc:
        raise CompetencyError(str(exc)) from exc
    if not candidate.is_file():
        raise CompetencyError(f"Competency resource not found: {persona_id}/{relative}")
    return candidate


def load_resource(
    root: Path, persona_id: str, relative: str = "SKILL.md", *,
    target: str | None = None, max_bytes: int | None = None,
) -> LoadedResource:
    """Read text and fingerprint the same bytes under the selected persona root."""
    root = root.resolve()
    path = resource_path(root, persona_id, relative, target=target)
    try:
        with path.open("rb") as handle:
            data = handle.read(-1 if max_bytes is None else max_bytes + 1)
        if max_bytes is not None and len(data) > max_bytes:
            raise CompetencyError(f"Competency resource exceeds {max_bytes} bytes: {persona_id}/{relative}")
        content = data.decode("utf-8")
    except (OSError, UnicodeError) as exc:
        raise CompetencyError("Cannot read competency resource as UTF-8 text") from exc
    if relative == "SKILL.md" and not content.strip():
        raise CompetencyError(f"Empty competency entry for {persona_id}")
    return LoadedResource(path.relative_to(root).as_posix(), hashlib.sha256(data).hexdigest(), len(data), content)


def read_resource(root: Path, persona_id: str, relative: str = "SKILL.md", *, target: str | None = None) -> str:
    resource = load_resource(root, persona_id, relative, target=target)
    return resource.text.replace("\r\n", "\n").replace("\r", "\n")
