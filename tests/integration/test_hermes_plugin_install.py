"""Exercise the registered Hermes entrypoint from a detached staged package."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

REPOSITORY = Path(__file__).resolve().parents[2]
BUNDLE = Path(".xyn-resources/hermes")
MIORI_REFERENCE = BUNDLE / "XYN-04/visual-review.md"


def _probe(root: Path) -> None:
    """Run in isolated Python outside the checkout, with Hermes process calls stubbed."""
    sys.modules["core"] = types.ModuleType("core")
    sys.modules["xyn"] = types.ModuleType("xyn")
    spec = importlib.util.spec_from_file_location(
        "installed_gateway_plugin", root / "__init__.py", submodule_search_locations=[str(root)],
    )
    plugin = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = plugin
    spec.loader.exec_module(plugin)

    context = Mock()
    plugin.register(context)
    name, = context.register_command.call_args.args
    assert name == "xyn"
    command = context.register_command.call_args.kwargs["handler"]
    prompts = []

    def fake_hermes(argv, **kwargs):
        assert kwargs["shell"] is False
        assert argv[-2:] == ["--query-file", "-"]
        prompt = kwargs["input"]
        prompts.append(prompt)
        if "machine-parsed routing" in prompt:
            response = json.dumps({
                "specialists": [{"profile": "xyn-04-des", "objective": "Critique the layout",
                                 "competency": "visual-review"}],
                "parallel": False,
            })
        elif "ARTIFACT EVIDENCE ID: " in prompt:
            line, = (line for line in prompt.splitlines() if line.startswith("ARTIFACT EVIDENCE ID: "))
            response = json.dumps({"verdict": "PASS", "evidence_ids": [line.split(": ", 1)[1]],
                                   "rationale": "The scoped critique addresses the brief."})
        elif "-p" in argv:
            assert argv[1:3] == ["-p", "04_xyn_miori-designer"]
            assert argv[argv.index("-t"):][:2] == ["-t", "search"]
            response = "The central heading needs a clearer relationship to its controls."
        else:
            response = "Clarify the visual grouping between the title and its controls."
        return subprocess.CompletedProcess(argv, 0, response, "")

    reports = root.parent / "reports"

    def run_task():
        previous = set(reports.glob("XynPersonaRuns/xyn-*.json"))
        answer = command("Critique the visual grouping in this design brief.", platform="local")
        recorded, = set(reports.glob("XynPersonaRuns/xyn-*.json")) - previous
        return answer, json.loads(recorded.read_text(encoding="utf-8"))

    bridge = sys.modules[f"{spec.name}.xyn_bridge"]
    with (
        patch.dict(os.environ, {"LOCALAPPDATA": str(reports)}),
        patch.object(bridge.shutil, "which", return_value=str(root / "hermes.exe")),
        patch.object(bridge.subprocess, "run", side_effect=fake_hermes) as process,
    ):
        answer, trace = run_task()
        invocation, = (
            item for item in trace["specialists"][0]["competency_invocations"]
            if item["requested_profile"] == "04_xyn_miori-designer"
        )
        assert trace["state"] == "COMPLETED", trace
        assert "Clarify the visual grouping" in answer, answer
        assert invocation["root_scope"] == "installed", invocation
        assert invocation["selection"] == "visual-review", invocation
        assert invocation["requested_profile"] == "04_xyn_miori-designer", invocation
        assert [item["path"] for item in invocation["resources"]] == [
            (BUNDLE / "XYN-04/SKILL.md").as_posix(), MIORI_REFERENCE.as_posix(),
        ]
        for item in invocation["resources"]:
            data = (root / item["path"]).read_bytes()
            assert item == {"path": item["path"], "sha256": hashlib.sha256(data).hexdigest(),
                            "byte_count": len(data)}, item
            assert data.decode("utf-8") in prompts[1]
        assert process.call_count == 6, [a[:3] for a, _ in process.call_args_list]

        process.reset_mock()
        (root / ".xyn-resources").rename(root / ".xyn-resources-missing")
        _, trace = run_task()
        assert trace["state"] == "BLOCKED", trace
        assert "Native competency unavailable for XYN-01" in trace["error"], trace
        process.assert_not_called()


class TestDetachedHermesPlugin(unittest.TestCase):
    def test_registered_entrypoint_uses_installed_bytes_and_blocks_without_bundle(self):
        from xyn.hermes_plugin import stage_plugin

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "plugins" / "xyn-orchestrator"
            root.parent.mkdir()
            stage_plugin(REPOSITORY, root)
            glossary_bytes = (REPOSITORY / "dist/hermes/GLOSSARY.md").read_bytes()
            self.assertEqual((root / "GLOSSARY.md").read_bytes(), glossary_bytes)
            canonical_glossary = (REPOSITORY / "docs/GLOSSARY.md").read_text(encoding="utf-8")
            self.assertEqual(
                (root / "GLOSSARY.md").read_text(encoding="utf-8").removeprefix("<!-- xyn-managed -->\n"),
                canonical_glossary,
            )
            source_bytes = (REPOSITORY / "dist/hermes" / MIORI_REFERENCE).read_bytes()
            self.assertEqual((root / MIORI_REFERENCE).read_bytes(), source_bytes)
            # Exercise exact-byte hashes on Windows-style line endings, too.
            (root / MIORI_REFERENCE).write_bytes(source_bytes.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
            proc = subprocess.run(
                [sys.executable, "-I", "-S", str(Path(__file__).resolve()), str(root)],
                cwd=directory, capture_output=True, encoding="utf-8", timeout=30, check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)


if __name__ == "__main__":
    _probe(Path(sys.argv[1]))
