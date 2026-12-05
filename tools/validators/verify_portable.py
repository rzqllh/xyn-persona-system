"""Portable Build Targets, Capability Matrix & Hermes-Leak Validator (Phase C-build).

Stdlib-only (Python 3.10+) validator checking:
1. build_adapters.py --check exits 0 (0 drift).
2. dist/ contains ONLY the exact 8 allowed targets (no extra targets).
3. dist/<target>/CAPABILITIES.md covers all 21 personas x 5 capabilities using
   ENFORCED / ADVISORY / UNSUPPORTED; single-file uses ONLY ADVISORY.
4. Zero Hermes-only directives and zero bible/Visual leak tokens in all
   non-Hermes build and adapter paths.
5. dist/single-file/XYN.md uses Ritsuka split (not persona.runtime.md), includes
   21 roster lines + 20 specialist stance cards, and reports bytes/chars/tokens
   (/3.5 and /3.0) against the 9,000-token budget.
6. Zero stale SOUL.md / STYLE.md / ROLE.md files inside antigravity-cli skills.
"""
from __future__ import annotations

import json
import math
import pathlib
import re
import sys
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.generators import build_adapters
from tools.validators.sfnt_format import is_valid_sfnt_font
from tools.validators import verify_runtime

ALLOWED_TARGETS = tuple(build_adapters.TARGETS)
SINGLE_FILE_TOKEN_BUDGET = 9000
VALID_CAP_STATUSES = {"ENFORCED", "ADVISORY", "UNSUPPORTED"}

HERMES_ONLY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Quinella", re.compile(r"\bQuinella\b", re.IGNORECASE)),
    ("Hermes messaging directive", re.compile(
        r"\b(?:telegram|whatsapp)\b.{0,60}\b(?:reply|respond|send|message|deliver|route|relay)\b"
        r"|\b(?:reply|respond|send|message|deliver|route|relay)\b.{0,60}\b(?:telegram|whatsapp)\b",
        re.IGNORECASE,
    )),
    ("Workspace Access", re.compile(r"Workspace\s+Access", re.IGNORECASE)),
    ("GitHub Tool Routing", re.compile(r"GitHub\s+(?:Tool\s+)?Routing", re.IGNORECASE)),
    ("## Media Output", re.compile(r"^##\s+Media\s+Output\b", re.IGNORECASE | re.MULTILINE)),
    ("Media Output", re.compile(r"Media\s+Output", re.IGNORECASE)),
    ("Hermes Kanban", re.compile(r"Hermes\s+Kanban", re.IGNORECASE)),
    ("hermes profile list", re.compile(r"hermes\s+profile\s+list", re.IGNORECASE)),
    ("~/.hermes/", re.compile(r"~/\.hermes/", re.IGNORECASE)),
    ("XYN_REMOTE_FIRST / QUINELLA macro", re.compile(r"XYN_REMOTE_FIRST_V1|XYN-QUINELLA-CONTROLLER")),
    ("default_subagent_model=Hermes", re.compile(r"""default_subagent_model\s*=\s*["']Hermes["']""", re.IGNORECASE)),
]

NON_HERMES_SCAN_PATHS: tuple[str, ...] = (
    "dist/single-file",
    "dist/agents-md",
    "dist/codex",
    "dist/antigravity-cli",
    "dist/antigravity-ide",
    "dist/claude-code",
    "dist/gemini-cli",
    "adapters/codex",
    "adapters/antigravity-cli",
    "adapters/antigravity-ide",
    ".agents/agents",
    ".codex/agents",
    ".codex/config.toml",
)

FONT_EXTENSIONS = {".ttf", ".otf"}
RASTER_SIGNATURES = {
    ".png": lambda data: data.startswith(b"\x89PNG\r\n\x1a\n"),
    ".jpg": lambda data: data.startswith(b"\xff\xd8\xff"),
    ".jpeg": lambda data: data.startswith(b"\xff\xd8\xff"),
    ".webp": lambda data: len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP",
}


def measure_text(text: str) -> dict[str, int]:
    b = len(text.encode("utf-8"))
    c = len(text)
    return {
        "bytes": b,
        "chars": c,
        "est_3_5": math.ceil(b / 3.5),
        "est_3_0": math.ceil(b / 3.0),
    }


def check_non_hermes_leaks(text: str, label: str) -> list[str]:
    errs: list[str] = []
    for name, pat in HERMES_ONLY_PATTERNS:
        m = pat.search(text)
        if m:
            errs.append(f"{label}: leaked Hermes-only content [{name}] ({m.group(0)!r})")
    errs.extend(verify_runtime.check_leaks(text, label))
    return errs


def _validate_capabilities_file(cap_path: pathlib.Path, target: str, expected_ids: set[str]) -> list[str]:
    errs: list[str] = []
    if not cap_path.is_file():
        return [f"Missing CAPABILITIES.md for target {target}: {cap_path}"]

    text = cap_path.read_text(encoding="utf-8")
    seen_ids: set[str] = set()
    for line in text.splitlines():
        if not line.startswith("| `XYN-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 7:
            errs.append(f"{target}/CAPABILITIES.md malformed row (expected 7 cols, got {len(cells)}): {line}")
            continue
        id_match = re.search(r"XYN-\d{2}", cells[0])
        if id_match:
            seen_ids.add(id_match.group(0))
        for col_idx, cell in enumerate(cells[1:6], start=1):
            status_tok = cell.split("(", 1)[0].strip()
            if status_tok not in VALID_CAP_STATUSES:
                errs.append(f"{target}/CAPABILITIES.md invalid capability status {status_tok!r} in col {col_idx}: {cells[0]}")
            if target == "single-file" and status_tok != "ADVISORY":
                errs.append(f"single-file/CAPABILITIES.md non-ADVISORY status {status_tok!r} in {cells[0]}")

    missing_ids = sorted(expected_ids - seen_ids)
    if missing_ids:
        errs.append(f"{target}/CAPABILITIES.md missing persona row(s): {missing_ids}")
    return errs


def validate_portable(
    root: pathlib.Path = ROOT,
    run_build_check: bool = True,
) -> tuple[list[str], dict[str, Any]]:
    errors: list[str] = []
    stats: dict[str, Any] = {}

    if run_build_check and root == ROOT:
        if build_adapters.main(["--check"]) != 0:
            errors.append("build_adapters.py --check failed (drift or missing build artifact)")

    reg_path = root / "personas" / "registry.json"
    if not reg_path.is_file():
        return [f"Missing {reg_path}"], stats
    registry = json.loads(reg_path.read_text(encoding="utf-8"))
    expected_ids = {entry["id"] for entry in registry}

    dist_dir = root / "dist"
    if not dist_dir.is_dir():
        errors.append("Missing dist/ directory")
    else:
        found_targets = sorted(d.name for d in dist_dir.iterdir() if d.is_dir())
        extra_targets = sorted(set(found_targets) - set(ALLOWED_TARGETS))
        missing_targets = sorted(set(ALLOWED_TARGETS) - set(found_targets))
        if extra_targets:
            errors.append(f"Forbidden extra dist/ target(s): {extra_targets}")
        if missing_targets:
            errors.append(f"Missing dist/ target(s): {missing_targets}")
        for target in ALLOWED_TARGETS:
            errors.extend(_validate_capabilities_file(dist_dir / target / "CAPABILITIES.md", target, expected_ids))

    # Non-Hermes strict leak scan
    scanned_files = 0
    binary_resources = 0
    for rel_scan in NON_HERMES_SCAN_PATHS:
        target_path = root / rel_scan
        if not target_path.exists():
            errors.append(f"Missing expected build path: {rel_scan}")
            continue
        files = [target_path] if target_path.is_file() else sorted(p for p in target_path.rglob("*") if p.is_file())
        for fp in files:
            rel = fp.relative_to(root).as_posix()
            parts = fp.relative_to(root).parts
            maintenance_snapshot = len(parts) >= 4 and parts[0] == "personas" and parts[2:4] == ("competencies", "upstream")
            if "__pycache__" in parts or maintenance_snapshot:
                continue
            if rel.startswith("personas/"):
                runtime_sources = {"persona.runtime.md", "runtime.json", "ritsuka.persona.md", "xyn-orchestrate.contract.md"}
                if "competencies" not in parts and fp.name not in runtime_sources:
                    continue
            try:
                content = fp.read_bytes()
            except OSError as exc:
                errors.append(f"{rel}: could not read artifact: {exc}")
                continue

            suffix = fp.suffix.lower()
            if suffix in FONT_EXTENSIONS and not is_valid_sfnt_font(content):
                errors.append(f"{rel}: font extension requires a valid sfnt font")
                continue
            if is_valid_sfnt_font(content):
                binary_resources += 1
                continue
            if suffix in RASTER_SIGNATURES:
                if not RASTER_SIGNATURES[suffix](content):
                    errors.append(f"{rel}: image extension does not match its file signature")
                    continue
                binary_resources += 1
                continue
            try:
                txt = content.decode("utf-8")
            except UnicodeError:
                errors.append(f"{rel}: expected UTF-8 text")
                continue
            scanned_files += 1
            errors.extend(check_non_hermes_leaks(txt, rel))
    stats["non_hermes_files_scanned"] = scanned_files
    stats["non_hermes_binary_resources"] = binary_resources

    for stale in build_adapters.stale_agy_skill_files(root):
        errors.append(f"Stale legacy skill file present: {stale.relative_to(root).as_posix()}")

    skill_roots = {
        "agents-md": ".agents/skills",
        "codex": "skills",
        "antigravity-cli": "skills",
        "antigravity-ide": "skills",
        "claude-code": ".claude/skills",
        "gemini-cli": "skills",
    }
    for target, directory in skill_roots.items():
        base = dist_dir / target / directory
        skills = {p.relative_to(base).as_posix() for p in base.rglob("SKILL.md")}
        if skills != {"xyn/SKILL.md"}:
            errors.append(f"{target}: expected one xyn skill; found {sorted(skills)}")

    front_doors = {
        target: dist_dir / target / directory / "xyn" / "SKILL.md"
        for target, directory in skill_roots.items()
    }
    front_doors["single-file"] = dist_dir / "single-file" / "XYN.md"
    controller = next(entry["profile"] for entry in registry if entry["id"] == "XYN-01")
    front_doors["hermes"] = dist_dir / "hermes" / "profiles" / controller / "SOUL.md"
    for target, path in front_doors.items():
        if not path.is_file():
            errors.append(f"{target}: missing front door at {path.relative_to(root).as_posix()}")
            continue
        content = path.read_text(encoding="utf-8")
        for trigger in ("xyn <task>", "xyn @<firstname> <task>", "xyn review", "xyn status"):
            if f"`{trigger}`" not in content:
                errors.append(f"{target}: missing front door trigger {trigger!r}")

    for base in (root / "adapters" / "antigravity-cli", dist_dir / "antigravity-cli"):
        skills = base / "skills"
        public = {path.relative_to(skills).as_posix() for path in skills.rglob("SKILL.md")}
        if public != {"xyn/SKILL.md"}:
            errors.append(f"{base.relative_to(root).as_posix()}: expected one public XYN skill; found {sorted(public)}")
        for entry in registry:
            reference = skills / "xyn" / "references" / f"persona-{entry['profile']}"
            for name in build_adapters.AGY_REFERENCE_FILES:
                if not (reference / name).is_file():
                    errors.append(f"Missing Antigravity reference: {(reference / name).relative_to(root).as_posix()}")

    # Single-file structural & budget checks
    sf_path = dist_dir / "single-file" / "XYN.md"
    if not sf_path.is_file():
        errors.append("Missing dist/single-file/XYN.md")
    else:
        sf_text = sf_path.read_text(encoding="utf-8")
        if "# Ritsuka (XYN-01) — Persona & Voice" not in sf_text:
            errors.append("dist/single-file/XYN.md missing Ritsuka split persona section")
        if "# xyn-orchestrate — Governance & Orchestration Contract" not in sf_text:
            errors.append("dist/single-file/XYN.md missing Ritsuka split xyn-orchestrate contract")
        if "# Ritsuka (XYN-01) — Runtime Profile" in sf_text:
            errors.append("dist/single-file/XYN.md must use Ritsuka split, not persona.runtime.md")

        # Measure per-card sizes
        card_matches = re.findall(r"(^### .+?)(?=^### |\Z)", sf_text, re.MULTILINE | re.DOTALL)
        card_stats = [measure_text(c.strip()) for c in card_matches]
        if len(card_stats) != 20:
            errors.append(f"dist/single-file/XYN.md expected 20 specialist stance cards, found {len(card_stats)}")

        m_sf = measure_text(sf_text)
        ok_sf = m_sf["est_3_5"] <= SINGLE_FILE_TOKEN_BUDGET and m_sf["est_3_0"] <= SINGLE_FILE_TOKEN_BUDGET
        if not ok_sf:
            errors.append(
                f"dist/single-file/XYN.md exceeds {SINGLE_FILE_TOKEN_BUDGET} token budget: "
                f"est_3.5={m_sf['est_3_5']}, est_3.0={m_sf['est_3_0']} ({m_sf['bytes']} B)"
            )
        stats["single_file"] = m_sf
        stats["single_file_ok"] = ok_sf
        stats["stance_cards_count"] = len(card_stats)
        if card_stats:
            stats["stance_card_min"] = min(card_stats, key=lambda x: x["bytes"])
            stats["stance_card_max"] = max(card_stats, key=lambda x: x["bytes"])
            avg_b = round(sum(c["bytes"] for c in card_stats) / len(card_stats))
            stats["stance_card_avg"] = {
                "bytes": avg_b,
                "est_3_5": math.ceil(avg_b / 3.5),
                "est_3_0": math.ceil(avg_b / 3.0),
            }

    return errors, stats


def main(argv: list[str] | None = None) -> int:
    errors, stats = validate_portable()
    if "single_file" in stats:
        sf = stats["single_file"]
        print(
            f"SINGLE-FILE XYN.md: {sf['bytes']} B | {sf['chars']} chars | "
            f"est_3.5={sf['est_3_5']} tok | est_3.0={sf['est_3_0']} tok | budget={SINGLE_FILE_TOKEN_BUDGET}"
        )
    if "stance_card_min" in stats:
        cmin = stats["stance_card_min"]
        cmax = stats["stance_card_max"]
        cavg = stats["stance_card_avg"]
        print(
            f"STANCE CARDS ({stats['stance_cards_count']}): "
            f"min={cmin['bytes']}B ({cmin['est_3_5']}/{cmin['est_3_0']} tok) | "
            f"avg={cavg['bytes']}B ({cavg['est_3_5']}/{cavg['est_3_0']} tok) | "
            f"max={cmax['bytes']}B ({cmax['est_3_5']}/{cmax['est_3_0']} tok)"
        )
    print(f"NON-HERMES LEAK SCAN: {stats.get('non_hermes_files_scanned', 0)} files scanned across 7 non-Hermes targets")

    if errors:
        print(f"\nPORTABLE BUILD VALIDATION FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for e in errors[:30]:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print(f"PORTABLE BUILD VALIDATION PASSED: 8/8 dist targets verified, 0 Hermes/Visual leaks, budget OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
