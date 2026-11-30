"""Export the supported DESIGN.md front matter tokens as CSS custom properties."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

NAME = r"[A-Za-z0-9][A-Za-z0-9_-]*"
MAPPING = re.compile(rf"( *)({NAME}):(?: +(.+))?")
QUOTED = re.compile(r"""(["'])([^"'\\]+)\1(?: +#.*)?""")
REFERENCE = re.compile(rf"\{{({NAME}(?:\.{NAME})+)\}}")
HEX = re.compile(r"#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})")
NUMBER = r"-?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)"
DIMENSION = re.compile(rf"{NUMBER}(?:px|em|rem)")
YAML_FENCE = re.compile(r"\s*(?:`{3,}|~{3,})\s*ya?ml(?:\s|$)", re.IGNORECASE)
CSS_GROUPS = {"colors": "color", "spacing": "spacing", "rounded": "rounded"}
DOCUMENT_KEYS = {"version", "name", "description", "omitted", "typography", "motion", "components"}
MAX_REFERENCE_CHAIN = 64

TokenPath = tuple[str, ...]


def read_frontmatter(source: str) -> dict[TokenPath, str]:
    lines = source.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("Expected a leading YAML front matter fence")
    try:
        boundary = lines.index("---", 1)
    except ValueError:
        raise ValueError("Missing closing YAML front matter fence") from None
    if any(YAML_FENCE.match(line) for line in lines[boundary + 1:]):
        raise ValueError("Fenced YAML token blocks are outside this export format")

    tokens: dict[TokenPath, str] = {}
    seen: set[TokenPath] = set()
    groups: set[TokenPath] = set()
    section = group = ""
    for number, line in enumerate(lines[1:boundary], start=2):
        line = line.rstrip()
        if not line or line.lstrip(" ").startswith("#"):
            continue
        if section in DOCUMENT_KEYS and line.startswith(" "):
            continue

        match = MAPPING.fullmatch(line)
        if not match:
            raise ValueError(f"Line {number}: expected a simple key and single-line value")
        indent, name, raw = match.groups()
        raw = "" if raw is None or raw.startswith("#") else raw
        if not indent:
            section, group = name, ""
            if section in DOCUMENT_KEYS:
                path = (section,)
            elif section in CSS_GROUPS and not raw:
                path = (section,)
                groups.add(path)
            else:
                raise ValueError(f"Line {number}: unsupported key or group value {name!r}")
        elif section in CSS_GROUPS and indent == "  ":
            group = "" if raw else name
            path = (section, name)
            if group:
                groups.add(path)
        elif section in CSS_GROUPS and indent == "    " and group and raw:
            path = (section, group, name)
        else:
            raise ValueError(f"Line {number}: unsupported indentation or nesting")

        if path in seen:
            raise ValueError(f"Line {number}: duplicate token or section {'.'.join(path)}")
        seen.add(path)
        if len(path) > 1 and raw:
            if raw.startswith(('"', "'")):
                quoted = QUOTED.fullmatch(raw)
                if not quoted:
                    raise ValueError(f"Line {number}: expected a simple quoted token value")
                value = quoted[2]
            else:
                value = raw.partition(" #")[0].rstrip()
                if value.startswith("{"):
                    raise ValueError(f"Line {number}: quote token references")
            tokens[path] = value

    used_groups = {path[:-1] for path in tokens}
    used_groups.update((path[0],) for path in tokens)
    if empty_groups := groups - used_groups:
        raise ValueError(f"Empty token group {'.'.join(min(empty_groups))}")
    if not tokens:
        raise ValueError("No color, spacing or rounded tokens to export")
    return tokens


def resolve_token(tokens: dict[TokenPath, str], path: TokenPath) -> str:
    visited = {path}
    value = tokens[path]
    while reference := REFERENCE.fullmatch(value):
        target = tuple(reference[1].split("."))
        if target in visited:
            raise ValueError(f"Circular token reference from {'.'.join(path)}")
        if target not in tokens:
            raise ValueError(f"Unknown or non-exported token {reference[1]} from {'.'.join(path)}")
        if len(visited) >= MAX_REFERENCE_CHAIN:
            raise ValueError(f"Token reference chain too long from {'.'.join(path)}")
        visited.add(target)
        value = tokens[target]
    return value


def export_css(source: str, prefix: str | None = None) -> str:
    if prefix is not None and not re.fullmatch(NAME, prefix):
        raise ValueError("Prefix must start with an ASCII letter or digit and use letters, digits, '_' or '-'")
    tokens = read_frontmatter(source)
    declarations: dict[str, str] = {}
    for path in sorted(tokens):
        category, *segments = path
        name = "-".join((CSS_GROUPS[category], *segments))
        if prefix is not None:
            name = f"{prefix}-{name}"
        if name in declarations:
            raise ValueError(f"CSS custom property collision for --{name}")
        value = resolve_token(tokens, path)
        if category == "colors":
            if not HEX.fullmatch(value):
                raise ValueError(f"{'.'.join(path)}: expected a quoted hexadecimal color")
            value = value.lower()
        elif not DIMENSION.fullmatch(value) and not (category == "spacing" and re.fullmatch(NUMBER, value)):
            raise ValueError(f"{'.'.join(path)}: expected a compatible px, em or rem dimension or spacing number")
        declarations[name] = value
    return ":root {\n" + "".join(f"  --{name}: {value};\n" for name, value in declarations.items()) + "}\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("design", type=Path, help="Path to a UTF-8 DESIGN.md")
    parser.add_argument("--prefix", help="Optional CSS custom property prefix")
    options = parser.parse_args()
    try:
        css = export_css(options.design.read_text(encoding="utf-8-sig"), options.prefix)
    except (OSError, UnicodeError, ValueError) as exc:
        parser.exit(2, f"Cannot export DESIGN.md: {exc}\n")
    print(css, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
