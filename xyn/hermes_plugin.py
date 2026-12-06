"""Stage a detached Hermes gateway plugin from prebuilt XYN resources."""
from __future__ import annotations

import argparse
from pathlib import Path

from .competencies import RESOURCE_DIR, bundle_entry
from .state import InstallError, checked_path, file_bytes

_REPOSITORY = Path(__file__).resolve().parents[1]
_PLUGIN = "integrations/hermes/plugin/xyn-orchestrator"
_BUNDLE = f"{RESOURCE_DIR}/hermes"
_RUNTIME_FILES = (
    "core/__init__.py",
    "core/hermes_transport.py",
    "core/governance/governance.json",
    "personas/registry.json",
    "xyn/__init__.py",
    "xyn/competencies.py",
    "xyn/state.py",
)


def stage_plugin(repository: Path, destination: Path) -> None:
    """Write a fresh staging directory and preserve the source bytes."""
    repository = repository.resolve()
    destination = destination.absolute()
    parent = destination.parent.resolve()
    if destination.exists() or destination.is_symlink():
        raise InstallError("Gateway stage already exists")
    destination = parent / destination.name

    files = {
        name: f"{_PLUGIN}/{name}"
        for name in ("plugin.yaml", "__init__.py", "xyn_bridge.py", "owner-allowlist.example.json")
    }
    files.update({f"_runtime/{name}": name for name in _RUNTIME_FILES})
    for module in ("evidence", "governance", "qa", "routing"):
        source = checked_path(repository, f"core/{module}")
        for path in sorted(source.glob("*.py")):
            name = path.relative_to(repository).as_posix()
            files[f"_runtime/{name}"] = name

    dist = checked_path(repository, "dist/hermes")
    bundle = checked_path(dist, _BUNDLE)
    for path in sorted(bundle.rglob("*")):
        if "__pycache__" in path.relative_to(bundle).parts:
            continue
        name = path.relative_to(dist).as_posix()
        if not checked_path(dist, name).is_dir():
            files[name] = f"dist/hermes/{name}"
    for number in range(1, 22):
        entry = bundle_entry("hermes", f"XYN-{number:02d}")
        if entry not in files:
            raise InstallError(f"Missing generated Hermes competency entry: {entry}; build adapters first")
    glossary_rel = "dist/hermes/GLOSSARY.md"
    if not checked_path(repository, glossary_rel).is_file():
        raise InstallError(f"Missing generated Hermes glossary: {glossary_rel}; build adapters first")
    files["GLOSSARY.md"] = glossary_rel

    payload = {}
    for name, source in files.items():
        data = file_bytes(checked_path(repository, source))
        if data is None:
            raise InstallError(f"Missing gateway package file: {source}")
        payload[name] = data

    destination.mkdir()
    for name, data in payload.items():
        target = checked_path(destination, name)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as handle:
            handle.write(data)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New staging directory")
    args = parser.parse_args()
    try:
        stage_plugin(_REPOSITORY, args.destination)
    except (InstallError, OSError) as exc:
        parser.exit(1, f"Unable to stage Hermes plugin: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
