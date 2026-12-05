#!/usr/bin/env python3
"""Structural linter for SKILL.md-style agent instruction files.

Checks frontmatter, naming, trigger wording, size budget, placeholder text,
second-person instruction voice, broken relative links and required sections.

Exit codes: 0 = no errors, 1 = errors found, 2 = unreadable input.
Structural only: a clean run proves format, not that the instruction works.
That requires the behavioral evaluation described in ../WORKFLOW.md.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

DEFAULT_MAX_BYTES = 16384
DESCRIPTION_MAX = 500
NAME_MAX = 64
KEBAB = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TRIGGER = re.compile(r"\buse when\b|\bactivate when\b", re.IGNORECASE)
SECOND_PERSON = re.compile(r"\byou(?:'ll|'re|'ve|'d)?\b|\byour\b|\byourself\b", re.IGNORECASE)
PLACEHOLDERS = re.compile(r"\b(?:TODO|TBD|XXX|FIXME)\b|\[(?:fill[- ]?in|insert|your [^\]]*|placeholder|to[- ]?do)\]|lorem ipsum", re.IGNORECASE)
SECTION_HINT = re.compile(r"\b(route|routing|workflow|procedure|process|steps?)\b", re.IGNORECASE)
SECTION_ONLY = re.compile(r"^(?:route|routing|workflow|procedure|process|steps?)\b", re.IGNORECASE)
FENCE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE = re.compile(r"`[^`]*`")
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")


def split_frontmatter(text):
    """Return (fields, body, error). Minimal YAML: top-level `key: value` lines."""
    if not text.startswith("---"):
        return {}, text, "missing frontmatter: file must start with a '---' block"
    lines = text.splitlines()
    if lines[0].strip() != "---":
        return {}, text, "invalid frontmatter: first line is not '---'"
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        return {}, text, "invalid frontmatter: no closing '---'"
    fields = {}
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        match = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", raw)
        if not match:
            return {}, text, "invalid frontmatter line: %r" % raw.strip()
        value = match.group(2).strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        fields[match.group(1)] = value
    return fields, "\n".join(lines[end + 1:]), None


def mask_code(body):
    """Return (1-based line number, line) pairs with fenced code blanked."""
    masked = []
    in_fence = False
    for number, line in enumerate(body.splitlines(), start=1):
        if FENCE.match(line):
            in_fence = not in_fence
            masked.append((number, ""))
            continue
        masked.append((number, "" if in_fence else line))
    return masked


def resolve_target(base_dir, target):
    target = target.strip()
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1]
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("#"):
        return None
    target = target.split("#", 1)[0].split("?", 1)[0]
    if not target:
        return None
    return os.path.normpath(os.path.join(base_dir, target))


def lint(text, path, max_bytes=DEFAULT_MAX_BYTES):
    findings = []

    def add(rule, severity, line, message):
        findings.append({"rule": rule, "severity": severity, "line": line, "message": message})

    fields, body, fm_error = split_frontmatter(text)
    if fm_error:
        add("FM-001", "error", 1, fm_error)
    else:
        name = fields.get("name", "")
        description = fields.get("description", "")
        if not name:
            add("NAME-001", "error", "frontmatter", "missing required 'name'")
        elif not KEBAB.match(name):
            add("NAME-002", "error", "frontmatter", "name %r is not kebab-case ([a-z0-9-])" % name)
        elif len(name) > NAME_MAX:
            add("NAME-003", "error", "frontmatter", "name is %d chars; max is %d" % (len(name), NAME_MAX))
        if not description:
            add("DESC-001", "error", "frontmatter", "missing required 'description'")
        else:
            if not TRIGGER.search(description):
                add("DESC-002", "error", "frontmatter", "description names no trigger ('Use when ...')")
            if len(description) > DESCRIPTION_MAX:
                add("DESC-003", "warning", "frontmatter",
                    "description is %d chars; keep near or below %d" % (len(description), DESCRIPTION_MAX))

    size = len(text.encode("utf-8"))
    if size > max_bytes:
        add("SIZE-001", "error", "file",
            "file is %d bytes (~%d tokens); budget is %d bytes" % (size, (size + 3) // 4, max_bytes))

    masked = mask_code(body)
    in_section = False
    headings = 0
    section_seen = False
    for number, line in masked:
        heading = re.match(r"^(#{1,6})\s+(.*)$", line)
        if heading:
            headings += 1
            if SECTION_HINT.search(heading.group(2)):
                section_seen = True
            if len(heading.group(1)) <= 2 and SECTION_ONLY.search(heading.group(2).strip()):
                in_section = True
            placeholder = PLACEHOLDERS.search(line)
            if placeholder:
                add("PLACE-001", "error", number, "placeholder text %r in heading" % placeholder.group(0))
            continue
        if not line.strip():
            continue
        placeholder = PLACEHOLDERS.search(line)
        if placeholder:
            add("PLACE-001", "error", number, "placeholder text %r" % placeholder.group(0))
        if in_section:
            hit = SECOND_PERSON.search(INLINE_CODE.sub("", line))
            if hit:
                add("VOICE-001", "warning", number,
                    "second-person %r in instruction body; prefer imperative" % hit.group(0))
        for match in LINK.finditer(INLINE_CODE.sub("", line)):
            resolved = resolve_target(os.path.dirname(os.path.abspath(path)), match.group(1))
            if resolved is not None and not os.path.exists(resolved):
                add("LINK-001", "error", number, "broken relative link: %s" % match.group(1))

    if headings == 0:
        add("SEC-001", "error", 1, "body has no headings")
    if not section_seen:
        add("SEC-002", "error", 1, "missing 'Route' or 'Workflow'/procedure section heading")
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(description="Structural linter for SKILL.md-style files.")
    parser.add_argument("path", help="Markdown skill file to lint")
    parser.add_argument("--json", action="store_true", help="emit machine-readable findings")
    parser.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES,
                        help="size budget in bytes (default %d)" % DEFAULT_MAX_BYTES)
    args = parser.parse_args(argv)
    try:
        with open(args.path, "r", encoding="utf-8") as handle:
            text = handle.read()
    except (OSError, UnicodeDecodeError) as exc:
        print("skill_lint: cannot read %s: %s" % (args.path, exc), file=sys.stderr)
        return 2
    findings = lint(text, args.path, args.max_bytes)
    errors = sum(1 for item in findings if item["severity"] == "error")
    warnings = len(findings) - errors
    if args.json:
        print(json.dumps({"path": args.path, "errors": errors, "warnings": warnings,
                          "findings": findings}, indent=2))
    else:
        for item in findings:
            print("%-7s %s  line %s: %s" % (item["severity"].upper(), item["rule"], item["line"], item["message"]))
        status = "PASS" if errors == 0 else "FAIL"
        print("%s: %d error(s), %d warning(s) in %s" % (status, errors, warnings, args.path))
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())