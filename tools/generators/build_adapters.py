"""XYN Deterministic Adapter Compiler.

Compiles canonical persona definitions (personas/xyn-*/) into platform-specific adapters:
- Hermes profiles: adapters/hermes/profiles/xyn-*/
- Antigravity CLI skills: adapters/antigravity-cli/skills/persona-xyn-*/
- Antigravity CLI agents: adapters/antigravity-cli/agents/xyn-*.md
- Codex agent tomls: adapters/codex/agents/xyn-*.toml
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]


def content_files():
    for fp in sorted((ROOT / "personas").glob("xyn-*/PERSONA.json")):
        d = fp.parent
        name = d.name
        persona = json.loads(fp.read_text(encoding="utf-8"))
        soul = (d / "SOUL.md").read_text(encoding="utf-8")
        style = (d / "STYLE.md").read_text(encoding="utf-8")
        role = (d / "ROLE.md").read_text(encoding="utf-8")

        # 1. Hermes Profile Adapters
        hermes_soul = (
            soul
            + "\n\n<!-- XYN GENERATED ROLE/STYLE BEGIN -->\n"
            + role
            + "\n"
            + style
            + "\n<!-- XYN GENERATED ROLE/STYLE END -->\n"
        )
        yield pathlib.Path("adapters/hermes/profiles") / name / "SOUL.md", hermes_soul
        yield pathlib.Path("adapters/hermes/profiles") / name / "STYLE.md", style
        yield pathlib.Path("adapters/hermes/profiles") / name / "ROLE.md", role

        # 2. Antigravity CLI Skill Adapters
        skill_dir = pathlib.Path("adapters/antigravity-cli/skills") / ("persona-" + name)
        for label, source in [("SOUL.md", soul), ("STYLE.md", style), ("ROLE.md", role)]:
            yield skill_dir / label, source

        desc = persona["role"].replace(":", " -").strip()
        lines = [
            "---",
            f"name: persona-{name}",
            f'description: Apply {persona["display_name"]} procedures for {desc} tasks under approved scope.',
            "---",
            "",
            "# " + persona["display_name"] + " — task procedure",
            "This is a *skill*, not evidence that a separate subagent ran.",
            "Load the accompanying ROLE.md for dispatch criteria; SOUL.md and STYLE.md for persona continuity.",
            "",
            "## Procedure",
            "1. Verify the actual task objective, available evidence, approved scope and effective permissions.",
            "2. Decide whether this domain is accountable; return mismatched tasks to Ritsuka.",
            "3. Perform the domain-specific procedure defined by ROLE.md and make no outside-scope changes.",
            "4. Report actual findings, source references, changes and tests; separate observation from inference.",
            "5. Send deliverable to Ritsuka for mandatory Rinne QA. Do not claim a PASS before receiving the verdict.",
            "",
            "## Domain trigger",
            "- " + str(persona["semantic_signals"]["first"]),
            "",
            "## QA focus",
            "- " + str(persona["semantic_signals"]["distrust"]),
            "",
        ]
        yield skill_dir / "SKILL.md", "\n".join(lines)

        # 3. Antigravity CLI Agent Adapters
        a = ROOT / "adapters/antigravity-cli/agents" / f"{name}.md"
        if a.exists():
            current = a.read_text(encoding="utf-8")
            parts = current.split("---", 2)
            if len(parts) != 3:
                raise ValueError("AGY YAML frontmatter missing: " + name)
            flags = parts[1]
            revised = []
            for line in flags.strip("\n").splitlines():
                if line.startswith("description:"):
                    line = (
                        f'description: {persona["display_name"]} — {desc}. '
                        "Route specialist-owned domain deliverables here, including noncoding analysis; "
                        "actual dispatch and Rinne QA are required."
                    )
                revised.append(line)
            ag = "---\n" + "\n".join(revised) + "\n---\n\n" + soul + "\n\n" + style + "\n\n" + role
        else:
            # Generate default frontmatter if agent file does not exist yet
            ag = (
                "---\n"
                f"description: {persona['display_name']} — {desc}. Route specialist-owned domain deliverables here, including noncoding analysis; actual dispatch and Rinne QA are required.\n"
                "---\n\n"
                + soul + "\n\n" + style + "\n\n" + role
            )
        yield pathlib.Path("adapters/antigravity-cli/agents") / f"{name}.md", ag

        # 4. Codex Agent Adapters
        description = (
            f"{persona['display_name']} — {desc}. Call for specialist-owned tasks including noncoding "
            "research/review; real dispatch required, then Rinne QA. Never infer execution from file presence."
        )
        developer = "\n\n".join((soul, style, role))
        toml = (
            "name = "
            + json.dumps(name)
            + "\n"
            + "description = "
            + json.dumps(description, ensure_ascii=False)
            + "\n"
            + "developer_instructions = "
            + json.dumps(developer, ensure_ascii=False)
            + "\n"
        )
        yield pathlib.Path("adapters/codex/agents") / f"{name}.toml", toml


def main(argv=None):
    arg = argparse.ArgumentParser()
    arg.add_argument("--check", action="store_true", help="verify generated adapters without writing")
    args = arg.parse_args(argv)
    expected = dict(content_files())
    errors = []
    for path, txt in expected.items():
        target = ROOT / path
        if args.check:
            if not target.exists() or target.read_text(encoding="utf-8") != txt:
                errors.append(path.as_posix())
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(txt, encoding="utf-8", newline="\n")
    if errors:
        print(f"DRIFT: {len(errors)} adapters mismatch\n" + "\n".join(errors[:15]))
        return 1
    print(f"{'VERIFY' if args.check else 'BUILT'} {len(expected)} deterministic adapters")
    return 0


if __name__ == "__main__":
    sys.exit(main())
