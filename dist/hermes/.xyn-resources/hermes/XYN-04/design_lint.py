"""Audit CSS and markup against selected design gates before visual review.

The check list adapts Hallmark's gates and craft notes (MIT, see
upstream/hallmark/LICENSE) into a static subset. It reads values as authored
and does not render, so contrast, viewport and screenshot findings stay with
the browser and independent QA.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys

CSS_SUFFIXES = {".css", ".scss", ".sass", ".less"}
MARKUP_SUFFIXES = {".html", ".htm", ".vue", ".svelte", ".astro", ".jsx", ".tsx"}
SKIP_DIRS = {".git", "node_modules", "dist", "build", ".next", "vendor"}
COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
CSS_FENCE = re.compile(r"```(?:css)?\n(.*?)```", re.DOTALL)
RULE = re.compile(r"([^{}@;]+)\{([^{}]*)\}")
KEYFRAME = re.compile(r"@keyframes\s+[\w-]+")
KEYFRAME_BLOCK = re.compile(r"@keyframes\b(.*?)\n(?:[^{}]*\{[^{}]*\}\s*\n)*\}", re.DOTALL)
REDUCED = re.compile(r"prefers-reduced-motion\s*:\s*reduce")
TRANSITION_ALL = re.compile(r"transition(?:-property)?\s*:[^;{}]*\ball\b", re.IGNORECASE)
DECLARATION = re.compile(r"(?:^|;)\s*([a-z-]+)\s*:")
LAYOUT_NAMES = {"width", "height", "top", "left", "margin", "padding"}
TRACKED_EM = 0.03
TRACKED_PX = 0.5
COLOR_LITERAL = re.compile(
    r"(?:^|[\s:,])(#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)|oklch\([^)]*\))"
)
BUZZWORDS = re.compile(
    r"\b(seamless(?:ly)?|robust|empower(?:ing)?|supercharge|effortless(?:ly)?|unleash"
    r"|next-generation|world-class|best-in-class|industry-leading|mission-critical"
    r"|future-proof|revolutionary|cutting-edge|game-chang(?:er|ing))\b",
    re.IGNORECASE,
)
PLACEHOLDER = re.compile(r"\b(Acme|Nexus|Jane Doe|John Doe|Lorem ipsum)\b", re.IGNORECASE)
CLICHE = re.compile(r"built for the modern|in today'?s (?:landscape|world)", re.IGNORECASE)
EM_DASH = re.compile(r"[\u2014\u2013]")
STOCK_ACTION = re.compile(r">\s*(?:get started|learn more|book a demo)\s*<", re.IGNORECASE)
TESTIMONIAL = re.compile(r"<blockquote\b|<cite\b", re.IGNORECASE)
STAT = re.compile(r"<(?:span|div|p)\b[^>]*class=[\"'][^\"']*\bstat(?:s|-value|-number)?\b[^\"']*[\"']", re.IGNORECASE)
LOGO_WALL = re.compile(r"<(?:div|ul|section)\b[^>]*class=[\"'][^\"']*\blogos?\b[^\"']*[\"']", re.IGNORECASE)
STATUS_DOT = re.compile(r"<span\b[^>]*class=[\"'][^\"']*(?:status|live|dot)[^\"']*[\"'][^>]*>\s*</span>", re.IGNORECASE)
EYEBROW = re.compile(
    r"<(?:p|span|div)\b[^>]*class=[\"'][^\"']*(?:eyebrow|kicker|overline|pretitle)[^\"']*[\"'][^>]*>[^<]{1,60}</",
    re.IGNORECASE,
)
ARROW_LINK = re.compile(r">[^<]{1,60}[\u2192\u27a1\u2794]\s*<")

GATES = {
    "H1": ("REFLEX", "stock display face; a themed display face is the fix"),
    "H10A": ("FAIL", "transition: all, or a layout property animated"),
    "H19": ("FAIL", "placeholder, buzzword, cliche or stock action copy"),
    "H27": ("FAIL", "motion with no prefers-reduced-motion fallback"),
    "H29": ("REFLEX", "gradient text, blur wash or radial glow"),
    "H34": ("FAIL", "overflow-x not clipped on html and body"),
    "H46A": ("FAIL", "invented metric, testimonial or logo wall (confirm the source)"),
    "H54": ("FAIL", "eyebrow or kicker before a heading"),
    "H62": ("FAIL", "content hidden at rest until a script reveals it"),
    "H63": ("FAIL", "arrow glued to link text or decorative status dot"),
    "H67": ("FAIL", "uppercase or tracked small label"),
    "HEX": ("NOTE", "literal colour outside a token block"),
}


def line_at(text: str, offset: int) -> int:
    return text.count("\n", 0, max(offset, 0)) + 1


def declarations(body: str) -> list[tuple[str, str]]:
    pairs = []
    starts = [match.start(1) for match in DECLARATION.finditer(body)]
    for index, start in enumerate(starts):
        end = body.find(";", start)
        part = body[start:end if end >= 0 else len(body)]
        name, sep, value = part.partition(":")
        if sep:
            pairs.append((name.strip().lower(), value.strip()))
    return pairs



def css_blocks(path: pathlib.Path, text: str) -> list[str]:
    if path.suffix.lower() in {".css", ".scss", ".sass", ".less"}:
        return [COMMENT.sub("", text)]
    return [COMMENT.sub("", group) for group in CSS_FENCE.findall(text)]


def token_spans(css: str) -> list[tuple[int, int]]:
    spans = []
    for match in re.finditer(r":(?:root|host|theme[\w-]*)\s*\{", css, re.IGNORECASE):
        depth, index = 0, match.end() - 1
        while index < len(css):
            if css[index] == "{":
                depth += 1
            elif css[index] == "}":
                depth -= 1
                if depth == 0:
                    break
            index += 1
        spans.append((match.end(), index))
    return spans


def in_span(offset: int, spans: list[tuple[int, int]]) -> bool:
    return any(start <= offset < end for start, end in spans)


def tracked(value: str) -> bool:
    match = re.match(r"(-?\d*\.?\d+)\s*(em|rem|px)", value)
    if not match:
        return False
    amount, unit = float(match.group(1)), match.group(2)
    return {"em": amount > TRACKED_EM, "rem": amount * 16 > TRACKED_PX * 16, "px": amount > TRACKED_PX}[unit]


def check_css(css: str, path: pathlib.Path, text: str, base: int = 0) -> list[dict]:
    findings: list[dict] = []
    anchors: dict[str, int] = {}
    has_reduced = bool(REDUCED.search(css))
    tokens = token_spans(css)

    def anchor(needle: str) -> int:
        if needle not in anchors:
            found = css.find(needle)
            anchors[needle] = base + (found if found >= 0 else 0)
        return anchors[needle]

    def add(gate: str, offset: int, detail: str) -> None:
        verdict, message = GATES[gate]
        findings.append({
            "gate": gate, "verdict": verdict, "file": str(path),
            "line": line_at(text, offset), "detail": detail, "message": message,
        })

    is_keyframes = bool(KEYFRAME.search(css))
    if is_keyframes and not has_reduced:
        add("H27", anchor(KEYFRAME.search(css).group(0)), "keyframes with no reduced-motion query")

    for match in TRANSITION_ALL.finditer(css):
        add("H10A", base + match.start(), match.group(0).strip()[:80])

    for frame in KEYFRAME_BLOCK.findall(css):
        for name, _value in declarations(frame):
            if name.split("-")[0] in LAYOUT_NAMES:
                add("H10A", anchor(f"{name}:"), f"keyframes animate {name}")

    for match in re.finditer(COLOR_LITERAL, css):
        if not in_span(match.start(1), tokens):
            add("HEX", base + match.start(1), match.group(1)[:40])
            break

    overflow = {}
    for selector, body in RULE.findall(css):
        selector = selector.strip()
        kind = selector.rsplit(" ", 1)[-1].lower()
        pairs = declarations(body)
        names = {name for name, _ in pairs}

        for name, value in pairs:
            if name.startswith("transition") and re.search(r"\b(width|height|top|left|margin|padding)(-[\w]+)?\b", value):
                add("H10A", base + max(css.rfind(body), 0), f"{selector[:50]} transition animates layout: {value[:50]}")
        if (names & {"opacity", "visibility", "transform"}) and (
            re.search(r"opacity\s*:\s*0(?:\.0+)?\s*(?:;|})", body) or re.search(r"visibility\s*:\s*hidden", body)
        ):
            if ".js" not in selector and not selector.startswith(("@", "from", "to")) and "%" not in selector:
                add("H62", base + max(css.rfind(body), 0), f"{selector[:60]} hidden at rest")
        if (any(name.startswith("animation") for name in names) or "transform" in body) and not has_reduced:
            add("H27", base + max(css.rfind(body), 0), f"{selector[:60]} motion with no reduced-motion fallback")
        if any(name == "text-transform" and value == "uppercase" for name, value in pairs):
            add("H67", base + max(css.rfind(body), 0), f"uppercase on {selector[:60]}")
        for name, value in pairs:
            if name == "letter-spacing" and tracked(value):
                add("H67", base + max(css.rfind(body), 0), f"tracking {value} on {selector[:50]}")
        if any(name == "font-family" and re.match(r"['\"]?(Inter|Roboto|Open Sans|Poppins|Lato)\b", value) for name, value in pairs):
            add("H1", base + max(css.rfind(body), 0), f"stock display face on {selector[:50]}")
        if any(name == "background-clip" and "text" in value for name, value in pairs):
            add("H29", base + max(css.rfind(body), 0), f"gradient text on {selector[:50]}")
        for name, value in pairs:
            if name == "overflow-x":
                overflow[kind] = value
    if not all(overflow.get(selector) in {"clip", "hidden"} for selector in ("html", "body")):
        missing = [selector for selector in ("html", "body") if overflow.get(selector) not in {"clip", "hidden"}]
        add("H34", base, f"overflow-x not clipped on {', '.join(missing)}")
    return findings


def check_markup(text: str, path: pathlib.Path) -> list[dict]:
    findings: list[dict] = []

    def add(gate: str, match: re.Match | None, detail: str) -> None:
        if match is None:
            return
        verdict, message = GATES[gate]
        findings.append({
            "gate": gate, "verdict": verdict, "file": str(path),
            "line": line_at(text, match.start()), "detail": detail, "message": message,
        })

    add("H54", EYEBROW.search(text), "eyebrow or kicker class before content")
    add("H19", BUZZWORDS.search(text), BUZZWORDS.search(text).group(0) if BUZZWORDS.search(text) else "")
    add("H19", PLACEHOLDER.search(text), PLACEHOLDER.search(text).group(0) if PLACEHOLDER.search(text) else "")
    add("H19", CLICHE.search(text), CLICHE.search(text).group(0) if CLICHE.search(text) else "")
    add("H19", STOCK_ACTION.search(text), STOCK_ACTION.search(text).group(0) if STOCK_ACTION.search(text) else "")
    add("H46A", TESTIMONIAL.search(text), "quote element; confirm the testimonial is real")
    add("H46A", LOGO_WALL.search(text), "logo wall; confirm each logo is authorised")
    add("H46A", STAT.search(text), "stat block; confirm the number is supplied")
    add("H63", STATUS_DOT.search(text), "decorative status dot")
    add("H63", ARROW_LINK.search(text), "arrow glued to link text")
    return findings


def audit_file(path: pathlib.Path) -> list[dict]:
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix.lower() in CSS_SUFFIXES:
        return check_css(text, path, text)
    findings = check_markup(text, path)
    for match in CSS_FENCE.finditer(text):
        findings.extend(check_css(match.group(1), path, text, base=match.start(1)))
    return findings


def iter_files(target: pathlib.Path) -> list[pathlib.Path]:
    if target.is_file():
        return [target]
    files = []
    for path in sorted(target.rglob("*")):
        if path.is_file() and not SKIP_DIRS.intersection(part.lower() for part in path.parts):
            if path.suffix.lower() in CSS_SUFFIXES | MARKUP_SUFFIXES:
                files.append(path)
    return files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Static design gate audit. Rendering checks stay manual.")
    parser.add_argument("target", nargs="+", help="CSS or markup file, or a directory")
    parser.add_argument("--quiet", action="store_true", help="Hide NOTE findings")
    args = parser.parse_args(argv)
    findings: list[dict] = []
    for raw in args.target:
        path = pathlib.Path(raw)
        if not path.exists():
            print(f"missing target: {raw}", file=sys.stderr)
            return 2
        for item in iter_files(path):
            findings.extend(audit_file(item))
    findings.sort(key=lambda finding: (finding["file"], finding["line"], finding["gate"]))
    if args.quiet:
        findings = [finding for finding in findings if finding["verdict"] != "NOTE"]
    for finding in findings:
        print(f"{finding['verdict']:<6} {finding['gate']:<5} {finding['file']}:{finding['line']}  {finding['detail']}")
    fails = sum(finding["verdict"] == "FAIL" for finding in findings)
    reflexes = sum(finding["verdict"] == "REFLEX" for finding in findings)
    notes = sum(finding["verdict"] == "NOTE" for finding in findings)
    files = sum(len(iter_files(pathlib.Path(raw))) for raw in args.target)
    print(f"{len(findings)} findings: {fails} FAIL, {reflexes} REFLEX, {notes} NOTE across {files} files")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())

