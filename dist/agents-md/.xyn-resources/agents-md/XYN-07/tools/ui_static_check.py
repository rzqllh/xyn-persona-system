"""Static UI integrity checks for HTML/CSS fixtures (stdlib only, Python 3.10+).

Heuristic source analysis, not a rendered-DOM audit. For component frameworks,
check a fixture that reproduces the server-rendered or captured HTML; dynamic
states that exist only after hydration need a browser run (documented, unverified
here without Playwright).

Usage:
    py -3.10 ui_static_check.py PATH [PATH ...] [--json] [--strict] [--list-rules]

Exit codes: 0 = no errors, 1 = errors (or --strict and warnings), 2 = usage.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from html.parser import HTMLParser

HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
TEXT_INPUT_TYPES = {"", "text", "email", "tel", "url", "password", "search", "number"}
VOID_TAGS = {"br", "img", "input", "meta", "link", "hr", "source", "area", "col", "embed", "track", "wbr", "base"}
STATE_WORDS = re.compile(r"loading|empty|error|retry|pending|skeleton|aria-busy|no results", re.I)
TOUCH_MEDIA = re.compile(r"@media[^{]*(pointer:\s*coarse|hover:\s*none|max-width|max-height|width\s*<=)", re.I)
INTERACTIVE_ROLES = {"button", "link", "checkbox", "switch", "menuitem", "tab", "option", "radio"}


class Node:
    __slots__ = ("tag", "attrs", "parent", "children", "texts", "order")

    def __init__(self, tag: str, attrs: list[tuple[str, str | None]], parent: "Node | None", order: int) -> None:
        self.tag = tag
        self.attrs = {k: (v if v is not None else "") for k, v in attrs}
        self.parent = parent
        self.children: list[Node] = []
        self.texts: list[str] = []
        self.order = order

    def attr(self, name: str) -> str:
        return self.attrs.get(name, "")

    def walk(self):
        yield self
        for child in self.children:
            yield from child.walk()


class Doc(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("#document", [], None, -1)
        self.cur = self.root
        self.count = 0

    def handle_starttag(self, tag, attrs):
        self.count += 1
        node = Node(tag, attrs, self.cur, self.count)
        self.cur.children.append(node)
        if tag not in VOID_TAGS:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        self.count += 1
        self.cur.children.append(Node(tag, attrs, self.cur, self.count))

    def handle_endtag(self, tag):
        node = self.cur
        while node.parent is not None and node.tag != tag:
            node = node.parent
        if node.parent is not None:
            self.cur = node.parent

    def handle_data(self, data):
        self.cur.texts.append(data)


def norm(value: str | None) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def parse(html: str) -> Doc:
    doc = Doc()
    doc.feed(html)
    doc.close()
    return doc


def text_tree(node: Node) -> str:
    parts: list[str] = []

    def visit(n: Node) -> None:
        if n.tag in ("script", "style", "template"):
            return
        parts.append(" ".join(n.texts))
        for c in n.children:
            visit(c)

    visit(node)
    return norm(" ".join(parts))


def hidden_at(node: Node) -> bool:
    cur: Node | None = node
    while cur is not None and cur.tag != "#document":
        if "hidden" in cur.attrs or cur.attr("aria-hidden") == "true":
            return True
        cur = cur.parent
    return False


def by_id(root: Node, ident: str) -> Node | None:
    if not ident or " " in ident:
        return None
    for node in root.walk():
        if node.attr("id") == ident:
            return node
    return None


def focusable(node: Node) -> bool:
    if hidden_at(node):
        return False
    if node.tag in ("input", "select", "textarea"):
        return node.attr("type") not in ("hidden", "submit", "reset", "button", "image")
    if node.tag in ("button", "a", "summary"):
        return node.tag != "a" or bool(node.attr("href"))
    if node.attr("contenteditable") == "true":
        return True
    tabindex = node.attr("tabindex")
    return bool(re.fullmatch(r"-?\d+", tabindex.strip()))


RULES = {
    "landmark-main": ("error", "page has no <main> or role=main landmark"),
    "landmark-main-duplicate": ("error", "more than one main landmark"),
    "heading-h1-multiple": ("error", "more than one <h1>"),
    "heading-first-not-h1": ("warning", "first heading is not <h1>"),
    "heading-skip": ("warning", "heading level skips downward by more than one"),
    "heading-empty": ("error", "heading has no text"),
    "img-alt-missing": ("error", "<img> has no alt attribute"),
    "img-alt-filename": ("warning", "alt text looks like a filename or dimension"),
    "label-missing": ("error", "form control has no accessible name"),
    "label-for-target": ("error", "<label for> points to a missing id"),
    "input-hint-missing": ("warning", "free-text input has no placeholder, hint or aria-describedby"),
    "input-autocomplete-missing": ("warning", "email/tel/password input lacks autocomplete"),
    "aria-ref-missing": ("error", "aria-labelledby/aria-describedby points to a missing id"),
    "tab-selected-missing": ("error", "role=tab lacks aria-selected"),
    "tab-controls-missing": ("warning", "role=tab lacks aria-controls"),
    "tabpanel-label-missing": ("warning", "tabpanel lacks aria-labelledby"),
    "dialog-name-missing": ("error", "<dialog>/role=dialog lacks accessible name"),
    "dialog-modal-hint-missing": ("warning", "role=dialog lacks aria-modal or data-focus-trap"),
    "click-non-interactive": ("error", "onclick on a non-interactive, keyboard-unreachable element"),
    "skip-link-target": ("error", "same-page link target does not exist"),
    "tabindex-positive": ("warning", "positive tabindex overrides DOM focus order"),
    "dialog-before-opener": ("warning", "visible dialog precedes its opener in DOM order"),
    "tap-target-small": ("warning", "CSS size below 24px (WCAG 2.2 target minimum)"),
    "touch-padding-missing": ("info", "touch media rule sizes controls without expanding hit area"),
    "state-coverage-missing": ("info", "no loading/empty/error marker found in a data view"),
}


def check_html(html: str) -> list[dict]:
    doc = parse(html)
    root = doc.root
    nodes = list(root.walk())
    findings: list[dict] = []

    def add(rule: str, node: Node | None = None, detail: str = "") -> None:
        severity, help_text = RULES[rule]
        line, snippet = (line_of(html, node) if node is not None else (None, ""))
        findings.append(
            {"rule": rule, "severity": severity, "line": line, "snippet": snippet, "detail": f"{help_text}{': ' + detail if detail else ''}"}
        )

    mains = [n for n in nodes if n.tag == "main" or n.attr("role") == "main"]
    if not mains:
        add("landmark-main")
    elif len(mains) > 1:
        add("landmark-main-duplicate", mains[1])

    headings = [n for n in nodes if n.tag in HEADING_TAGS]
    h1s = [n for n in headings if n.tag == "h1"]
    if len(h1s) > 1:
        add("heading-h1-multiple", h1s[1])
    if headings and headings[0].tag != "h1":
        add("heading-first-not-h1", headings[0])
    prev = 0
    for h in headings:
        level = int(h.tag[1])
        if not text_tree(h):
            add("heading-empty", h, f"<{h.tag}>")
        if prev and level > prev + 1:
            add("heading-skip", h, f"h{prev} -> {h.tag}")
        prev = level

    for img in (n for n in nodes if n.tag == "img"):
        if "alt" not in img.attrs:
            add("img-alt-missing", img, img.attr("src") or "(no src)")
        elif re.search(r"(^|[/\\])[^/\\]+\.(png|jpe?g|gif|webp|svg|avif)$", img.attr("alt"), re.I) or re.search(r"\d+x\d+", img.attr("alt")):
            add("img-alt-filename", img, f"alt='{img.attr('alt')}'")

    controls = [
        n
        for n in nodes
        if n.tag in ("input", "select", "textarea") and n.attr("type") not in ("hidden", "submit", "reset", "button", "image")
    ]
    seen_name: set[int] = set()
    for ctrl in controls:
        name_node = label_for(root, ctrl)
        if name_node is None:
            add("label-missing", ctrl, f"<{ctrl.tag}> {ctrl.attr('name') or ctrl.attr('id') or '?'}")
            continue
        if name_node.tag == "label":
            seen_name.add(id(name_node))
        if ctrl.tag == "input" and ctrl.attr("type") in TEXT_INPUT_TYPES:
            if not (ctrl.attr("placeholder") or ctrl.attr("aria-describedby") or ctrl.attr("autocomplete")):
                add("input-hint-missing", ctrl, f"'{text_tree(name_node)}'")
        if ctrl.tag == "input" and ctrl.attr("type") in ("email", "tel", "password") and not ctrl.attr("autocomplete"):
            add("input-autocomplete-missing", ctrl, f"type={ctrl.attr('type') or 'text'}")
    for label in (n for n in nodes if n.tag == "label"):
        target = label.attr("for")
        if target and by_id(root, target) is None:
            add("label-for-target", label, f"for='{target}'")
        elif not target and id(label) not in seen_name:
            add("label-for-target", label, "label without for and without a wrapped control")

    for node in nodes:
        for attr in ("aria-labelledby", "aria-describedby"):
            refs = node.attr(attr)
            if refs and not all(by_id(root, token) for token in refs.split()):
                add("aria-ref-missing", node, f"{attr}='{refs}'")
        role = node.attr("role")
        if role == "tab":
            if "aria-selected" not in node.attrs:
                add("tab-selected-missing", node)
            panel = by_id(root, node.attr("aria-controls"))
            if not node.attr("aria-controls"):
                add("tab-controls-missing", node)
            elif panel is not None and not panel.attr("aria-labelledby"):
                add("tabpanel-label-missing", panel)
        if role in ("dialog", "alertdialog") or node.tag == "dialog":
            if not (node.attr("aria-label") or node.attr("aria-labelledby") or node.tag == "dialog"):
                add("dialog-name-missing", node)
            if role in ("dialog", "alertdialog") and not (node.attr("aria-modal") == "true" or node.attr("data-focus-trap")) and not hidden_at(node):
                add("dialog-modal-hint-missing", node, f"role={role}")
        if node.attr("onclick") and not focusable(node) and role not in INTERACTIVE_ROLES and node.tag not in ("button", "input", "select", "textarea", "summary", "label"):
            add("click-non-interactive", node, f"<{node.tag}>")
        tabindex = node.attr("tabindex").strip()
        if re.fullmatch(r"\d+", tabindex) and int(tabindex) > 0:
            add("tabindex-positive", node, f"tabindex={tabindex}")
    for anchor in (n for n in nodes if n.tag == "a" and n.attr("href").startswith("#") and len(n.attr("href")) > 1):
        target = anchor.attr("href")[1:]
        if target != "top" and by_id(root, target) is None:
            add("skip-link-target", anchor, f"href='{anchor.attr('href')}'")

    dialogs = [n for n in nodes if n.tag == "dialog" or n.attr("role") in ("dialog", "alertdialog")]
    for dialog in dialogs:
        if "hidden" in dialog.attrs or dialog.attr("aria-hidden") == "true":
            continue
        if dialog.tag == "dialog" or any(t.texts and ("showModal" in " ".join(t.texts) or "show(" in " ".join(t.texts)) for t in nodes if t.tag == "script"):
            continue
        opener = next(
            (
                n
                for n in nodes
                if n.order < dialog.order and n.tag not in ("label",)
                and focusable(n)
                and (n.attr("aria-haspopup") in ("dialog", "true") or n.attr("onclick") or n.attr("data-opens") == dialog.attr("id"))
            ),
            None,
        )
        if opener is not None:
            add("dialog-before-opener", dialog, f"opener <{opener.tag}{' id=' + opener.attr('id') if opener.attr('id') else ''}> precedes an open dialog")

    data_views = [n for n in nodes if n.tag in ("table", "ul", "ol") and len([c for c in n.children if c.tag in ("tr", "li")]) >= 1]
    searchable = "\n".join(n.attr("id") + " " + n.attr("class") + " " + " ".join(n.texts) for n in nodes if n.tag in ("script",))
    if data_views and not (STATE_WORDS.search(html) or STATE_WORDS.search(searchable)):
        add("state-coverage-missing", data_views[0])
    return findings


def label_for(root: Node, ctrl: Node) -> Node | None:
    if ctrl.attr("aria-label") or ctrl.attr("aria-labelledby") or ctrl.attr("title"):
        return Node("aria", [], ctrl, -1)
    ident = ctrl.attr("id")
    if ident:
        for node in root.walk():
            if node.tag == "label" and node.attr("for") == ident:
                return node
    parent = ctrl.parent
    while parent is not None and parent.tag != "#document":
        if parent.tag == "label":
            return parent
        parent = parent.parent
    return None


_TAG_CACHE: dict[int, re.Pattern[str]] = {}


def line_of(html: str, node: Node) -> tuple[int | None, str]:
    pattern = _TAG_CACHE.get(id(html))
    if pattern is None:
        pattern = re.compile(r"<([a-zA-Z][\w:-]*)(\s[^<>]*)?>", re.S)
        _TAG_CACHE.clear()
        _TAG_CACHE[id(html)] = pattern
    seen = 0
    for match in pattern.finditer(html):
        if match.group(1).lower() != node.tag:
            continue
        seen += 1
        if seen == node.order:
            return html.count("\n", 0, match.start()) + 1, norm(match.group(0))[:160]
    return None, ""


def declarations(css: str) -> list[tuple[str, str, str]]:
    out: list[tuple[str, str, str]] = []
    stripped = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for block in re.finditer(r"([^{}@]+)\{([^{}]*)\}", stripped):
        selector = norm(block.group(1))
        for decl in block.group(2).split(";"):
            if ":" in decl:
                prop, _, val = decl.partition(":")
                out.append((selector, prop.strip().lower(), val.strip()))
    return out


def px(value: str) -> float | None:
    match = re.fullmatch(r"(\d+(?:\.\d+)?)px", value.strip())
    return float(match.group(1)) if match else None


def check_css(css: str) -> list[dict]:
    findings: list[dict] = []
    declared = declarations(css)
    hidden_selectors = {
        selector
        for selector, prop, val in declared
        if prop == "clip" and val.replace(" ", "").startswith("rect(0")
    } | {
        selector
        for selector, prop, val in declared
        if prop == "position" and val == "absolute"
        and any(s == selector and p == "width" and px(v) is not None and px(v) <= 1 for s, p, v in declared)
    }
    hidden_selectors |= {
        selector
        for selector, prop, val in declared
        if prop == "class" and "sr-only" in val or "visually-hidden" in selector
    }
    is_hidden_selector = lambda selector: any(part in hidden_selectors for part in re.split(r"\s*[,]\s*|\s+", selector))
    for selector, prop, val in declared:
        if prop in ("width", "height", "min-height", "min-width") and not is_hidden_selector(selector):
            size = px(val)
            if size is not None and 0 < size < 24:
                findings.append({"rule": "tap-target-small", "severity": "warning", "line": None, "snippet": f"{selector} {{ {prop}: {val} }}", "detail": RULES["tap-target-small"][1]})
    small = {s for s, p, v in declared if p in ("width", "height", "min-height") and px(v) is not None and px(v) < 24}
    touch_sized = bool(small)
    for match in re.finditer(r"(@media[^{]*)\{((?:[^{}]*\{[^{}]*\})*)\s*\}", css, re.S):
        if not TOUCH_MEDIA.search(match.group(1)):
            continue
        inner = match.group(2)
        pads = [px(v) for s, p, v in declarations(inner) if p.startswith("padding") and px(v) is not None]
        sizes = [px(v) for s, p, v in declarations(inner) if p in ("width", "height", "min-height", "min-width") and px(v) is not None]
        if touch_sized and not any(p >= 4 for p in pads):
            findings.append({"rule": "touch-padding-missing", "severity": "info", "line": None, "snippet": norm(inner)[:160], "detail": RULES["touch-padding-missing"][1]})
    return findings


def check_file(path: pathlib.Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    suffix = path.suffix.lower()
    found: list[dict] = []
    if suffix in (".html", ".htm"):
        found = check_html(text) + check_css(text)
    elif suffix == ".css":
        found = check_css(text)
    for item in found:
        item["file"] = str(path)
    return found


def targets(paths: list[str]) -> list[pathlib.Path]:
    out: list[pathlib.Path] = []
    for raw in paths:
        path = pathlib.Path(raw)
        if path.is_dir():
            out.extend(sorted(p for p in path.rglob("*") if p.suffix.lower() in (".html", ".htm", ".css")))
        elif path.is_file():
            out.append(path)
        else:
            raise SystemExit(f"path not found: {raw}")
    return out


def render(findings: list[dict]) -> str:
    lines: list[str] = []
    for f in findings:
        where = f"{f['file']}:{f['line']}" if f["line"] else f["file"]
        lines.append(f"{where}: {f['severity']} {f['rule']} {f['detail']}")
        if f["snippet"]:
            lines.append(f"    {f['snippet']}")
    counts = {s: sum(1 for f in findings if f["severity"] == s) for s in ("error", "warning", "info")}
    lines.append(f"summary: {counts['error']} error, {counts['warning']} warning, {counts['info']} info")
    return "\n".join(lines)


def main(argv: list[str] | None = None, stream=None) -> int:
    out = stream or sys.stdout
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--json", action="store_true", help="emit JSON")
    ap.add_argument("--strict", action="store_true", help="warnings fail the run")
    ap.add_argument("--list-rules", action="store_true")
    args = ap.parse_args(argv)
    if args.list_rules:
        for rule, (severity, text) in RULES.items():
            print(f"{rule:28} {severity:8} {text}", file=out)
        return 0
    if not args.paths:
        ap.error("at least one path is required")
    findings: list[dict] = []
    for path in targets(args.paths):
        findings.extend(check_file(path))
    print(json.dumps(findings, indent=2, ensure_ascii=False) if args.json else render(findings), file=out)
    failed = any(f["severity"] == "error" for f in findings) or (args.strict and any(f["severity"] == "warning" for f in findings))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

