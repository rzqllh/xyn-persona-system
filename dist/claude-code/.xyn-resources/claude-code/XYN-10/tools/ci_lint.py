"""Static safety lint for GitHub Actions workflows. Standard library only, no network.

Run from the repository root:

    py -3.13 personas/10_xyn_ritsuko-devops/competencies/tools/ci_lint.py .github/workflows
    py -3.13 personas/10_xyn_ritsuko-devops/competencies/tools/ci_lint.py --json path/to/workflows

Exit codes: 0 = no errors (warnings allowed), 1 = at least one error, 2 = bad invocation.
See README.md for the deliberately limited YAML subset this reads and the rules it cannot see.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

SHA_REF = re.compile(r"[0-9a-f]{40}\Z")
VERSION_TAG = re.compile(r"v?\d+(?:\.\d+)*(?:[.\-+][A-Za-z0-9.\-+]*)?\Z", re.IGNORECASE)
EVENT_INJECTION = re.compile(r"\$\{\{\s*(?:github\.event\b|inputs\.)")
SECRET_INTERP = re.compile(r"\$\{\{\s*secrets\.")
SECRET_REF = re.compile(r"\$\{\{\s*secrets\.[^}\s]+")
SET_X = re.compile(r"\bset\s+-[A-Za-z]*x[A-Za-z]*\b")
PR_HEAD = re.compile(r"github\.(?:event\.pull_request\.head\.(?:sha|ref|label)|head_ref)\b")
WRITE_ALL = re.compile(r"-{3}\Z")


@dataclass
class Entry:
    line: int
    text: str
    indent: int
    blank: bool


@dataclass
class Step:
    line: int
    keys: dict = field(default_factory=dict)
    run_lines: list = field(default_factory=list)


@dataclass
class Job:
    id: str
    line: int
    keys: dict = field(default_factory=dict)
    steps: list = field(default_factory=list)


@dataclass
class Workflow:
    path: str
    keys: dict = field(default_factory=dict)
    jobs: list = field(default_factory=list)
    events: set = field(default_factory=set)


@dataclass
class Finding:
    severity: str
    rule: str
    path: str
    line: int
    message: str


def split_comment(text: str) -> str:
    quote = ""
    previous = ""
    for index, char in enumerate(text):
        if quote:
            if char == quote:
                quote = ""
        elif char in {"'", '"'}:
            quote = char
        elif char == "#" and (index == 0 or previous in {" ", "\t"}):
            return text[:index]
        previous = char
    return text


def scalar(rest: str) -> str:
    value = split_comment(rest).strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def key_name(text: str) -> str:
    return text.split(":", 1)[0].strip().strip("'\"")


def has_key(text: str) -> bool:
    return ":" in split_comment(text) and not text.lstrip().startswith("${{")


def block_scalar(rest: str) -> bool:
    stripped = rest.strip()
    return stripped[:1] in {"|", ">"} and not stripped.startswith("${{")


def read_lines(path: Path) -> list:
    entries = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = line.replace("\t", "  ")
        stripped = line.lstrip(" ")
        entries.append(Entry(number, stripped.rstrip(), len(line) - len(stripped), not stripped.strip()))
    return entries


def group_children(block: list) -> list:
    groups = []
    if not block:
        return groups
    child = min(item.indent for item in block)
    current = None
    for item in block:
        if item.indent == child:
            current = []
            groups.append(current)
        if current is not None:
            current.append(item)
    return groups


def mapping_keys(items: list) -> dict:
    keys = {}
    for item in items:
        if item.indent == 0 and not item.blank and not item.text.startswith("-") and has_key(item.text):
            keys[key_name(item.text)] = (item.line, item.text)
    return keys



def block(entries: list, key: str) -> list:
    """Entries directly under the first top-level ``key:`` block."""
    start = None
    for index, item in enumerate(entries):
        if item.indent == 0 and has_key(item.text) and key_name(item.text) == key:
            start = index
            break
    if start is None:
        return []
    body = []
    for item in entries[start + 1:]:
        if item.indent == 0 and not item.blank:
            break
        body.append(item)
    return body


def parse_events(on_block: list) -> set:
    events = set()
    if not on_block:
        return events
    first = next((item for item in on_block if not item.blank), None)
    if first is None:
        return events
    tail = split_comment(first.text).partition(":")[2].strip() if first.indent == 0 else ""
    if first.indent > 0 or tail.startswith("["):
        if tail.startswith("["):
            events.update(part.strip().strip("'\"") for part in split_comment(tail).strip("[]").split(",") if part.strip())
        if first.indent > 0:
            events.update(key_name(item.text.lstrip("- ")) for item in on_block if not item.blank)
        elif tail and not tail.startswith("["):
            events.add(tail.strip("'\""))
        return events
    if tail and not tail.startswith("["):
        events.add(tail.strip("'\""))
        return events
    for item in on_block:
        if item.blank:
            continue
        events.add(key_name(item.text.lstrip("- ")))
    return events


def parse_steps(items: list) -> list:
    steps = []
    current = None
    key_indent = None
    run_indent = None
    for item in items:
        if item.blank or item.text.startswith("#"):
            continue
        if item.text.startswith("- ") or item.text == "-":
            current = Step(item.line)
            steps.append(current)
            key_indent = item.indent + 2
            run_indent = None
            body = item.text[1:].strip()
            if has_key(body):
                name = key_name(body)
                current.keys[name] = (item.line, body)
                if name == "run":
                    run_indent = key_indent
                    rest = body.partition(":")[2]
                    if not block_scalar(rest):
                        current.run_lines.append((item.line, scalar(rest)))
            continue
        if current is None:
            continue
        if run_indent is not None and item.indent > run_indent:
            current.run_lines.append((item.line, item.text))
            continue
        run_indent = None
        if key_indent is not None and item.indent == key_indent and has_key(item.text):
            name = key_name(item.text)
            current.keys[name] = (item.line, item.text)
            if name == "run":
                run_indent = key_indent
                rest = item.text.partition(":")[2]
                if not block_scalar(rest):
                    current.run_lines.append((item.line, scalar(rest)))
    return steps


def split_jobs(items: list):
    """Yield ``(head, subtree)`` for each job, where subtree is the job's indented body."""
    heads = [item for item in items if not item.blank and not item.text.startswith("#") and item.indent
             == min(entry.indent for entry in items if not entry.blank)]
    for position, head in enumerate(heads):
        end = heads[position + 1].line if position + 1 < len(heads) else None
        body = [item for item in items if item.line > head.line and (end is None or item.line < end)]
        yield head, body


def parse_jobs(items: list) -> list:
    jobs = []
    if not items:
        return jobs
    for head, body in split_jobs(items):
        tail = split_comment(head.text).partition(":")[2].strip()
        if not has_key(head.text) or tail:
            continue
        keys = {}
        steps = []
        steps_key = next(((item.line, item.text) for item in body if has_key(item.text)
                          and key_name(item.text) == "steps"), None)
        for item in body:
            if item.blank or item.text.startswith("#") or not has_key(item.text):
                continue
            if steps_key is not None and item.line >= steps_key[0]:
                break
            keys[key_name(item.text)] = (item.line, item.text)
        if steps_key is not None:
            keys["steps"] = steps_key
            step_indent = next(item.indent for item in body if item.line == steps_key[0])
            step_items = [item for item in body if item.line > steps_key[0] and item.indent >= step_indent]
            steps = parse_steps(step_items)
        jobs.append(Job(key_name(head.text), head.line, keys, steps))
    return jobs


def parse_workflow(path: Path) -> Workflow:
    entries = read_lines(path)
    top = [item for item in entries if item.indent == 0]
    return Workflow(
        path=str(path),
        keys=mapping_keys(top),
        jobs=parse_jobs(block(entries, "jobs")),
        events=parse_events(block(entries, "on")),
    )


def action_problem(reference: str):
    if not reference or reference.startswith("./") or reference.startswith("docker://"):
        return None
    if "@" not in reference:
        return ("error", f"`uses: {reference}` has no `@ref`; pin a full 40-char commit SHA or an image digest")
    ref = reference.rpartition("@")[2]
    if SHA_REF.fullmatch(ref):
        return None
    if ref.startswith("refs/heads/") or ref.startswith("refs/"):
        return ("error", f"`uses: {reference}` tracks ref `{ref}`; pin a full 40-char commit SHA")
    if not VERSION_TAG.fullmatch(ref):
        return ("error", f"`uses: {reference}` uses branch or mutable ref `{ref}`; pin a full 40-char commit SHA")
    return ("warning", f"`uses: {reference}` uses version tag `{ref}`; pin a full 40-char commit SHA")


def analyze(workflow: Workflow) -> list:
    findings = []

    def add(severity, rule, line, message):
        findings.append(Finding(severity, rule, workflow.path, line, message))

    pr_target = "pull_request_target" in workflow.events
    events_line = workflow.keys.get("on", (0, ""))[0]
    jobs_line = workflow.keys.get("jobs", (0, ""))[0]
    workflow_permissions = workflow.keys.get("permissions")
    if workflow_permissions is None:
        add("warning", "permissions.workflow", events_line,
            "no top-level `permissions:`; every job inherits the repository or organization token default")
    if pr_target and workflow_permissions is None:
        add("error", "permissions.pr_target_write_all", events_line,
            "`pull_request_target` without explicit `permissions:` keeps the default (often write) token")
    if not workflow.jobs:
        add("warning", "jobs.empty", jobs_line, "no `jobs:` entries were parsed by the subset reader")

    for job in workflow.jobs:
        if "timeout-minutes" not in job.keys:
            add("error", "job.timeout", job.line, f"job `{job.id}` has no `timeout-minutes`; runner time is unbounded")
        job_permissions = job.keys.get("permissions")
        if job_permissions is None and workflow_permissions is None:
            add("warning", "permissions.job", job.line,
                f"job `{job.id}` inherits the default token scope; declare `permissions:` here or at workflow level")
        if pr_target and job_permissions is not None:
            value = split_comment(job_permissions[1].partition(":")[2]).strip().strip("-\"'")
            if value == "write-all":
                add("error", "permissions.pr_target_write_all", job_permissions[0],
                    f"`pull_request_target` job `{job.id}` grants write-all to a token that can reach target-repo secrets")
        for step in job.steps:
            uses = step.keys.get("uses")
            if uses is not None:
                problem = action_problem(scalar(uses[1].partition(":")[2]))
                if problem:
                    add(problem[0], "uses.ref", uses[0], problem[1])
            ref = step.keys.get("ref")
            if pr_target and ref is not None and PR_HEAD.search(scalar(ref[1].partition(":")[2])):
                add("error", "pr_target.head_checkout", ref[0],
                    "PR head is checked out inside `pull_request_target`; untrusted code then runs with target-repo secrets")
            if "run" not in step.keys:
                continue
            run_text = "\n".join(text for _, text in step.run_lines)
            for line, text in step.run_lines:
                if EVENT_INJECTION.search(text):
                    add("error", "run.injection", line,
                        "`${{ github.event.* }}` or `${{ inputs.* }}` inside `run:` is script injection; pass via `env:` and use a shell variable")
                if SECRET_INTERP.search(text):
                    add("error", "secret.echo", line,
                        "secret expanded inside `run:`; it becomes part of the logged command line")
                if SET_X.search(text) and SECRET_REF.search(run_text):
                    add("error", "secret.set_x", line,
                        "`set -x` in a step that references a secret; xtrace prints the expanded value")
    return findings
def collect(target: Path) -> list:
    if target.is_file():
        candidates = [target]
    elif target.is_dir():
        candidates = sorted(set(target.glob("*.yml")) | set(target.glob("*.yaml")))
    else:
        raise FileNotFoundError(f"no such file or directory: {target}")
    return [parse_workflow(path) for path in candidates]


def display(path: str, base: Path) -> str:
    try:
        return Path(path).resolve().relative_to(base).as_posix()
    except ValueError:
        return Path(path).as_posix()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Lint GitHub Actions workflows for common delivery dangers.")
    parser.add_argument("target", nargs="?", default=".github/workflows",
                        help="workflow file or directory (default: .github/workflows)")
    parser.add_argument("--json", action="store_true", help="emit a JSON report instead of text")
    parser.add_argument("--workdir", default=".", help="base directory for reported file names")
    args = parser.parse_args(argv)
    try:
        workflows = collect(Path(args.target))
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ci_lint: {exc}", file=sys.stderr)
        return 2
    base = Path(args.workdir).resolve()
    findings = []
    for workflow in workflows:
        workflow.path = display(workflow.path, base)
        findings.extend(analyze(workflow))
    errors = sum(1 for item in findings if item.severity == "error")
    warnings = sum(1 for item in findings if item.severity == "warning")
    if args.json:
        report = {
            "tool": "ci_lint",
            "schema": 1,
            "workflows": len(workflows),
            "errors": errors,
            "warnings": warnings,
            "findings": [asdict(item) for item in findings],
        }
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        for item in findings:
            print(f"{item.path}:{item.line}: {item.severity}: [{item.rule}] {item.message}")
        print(f"\n{len(workflows)} workflow(s) scanned: {errors} error(s), {warnings} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
