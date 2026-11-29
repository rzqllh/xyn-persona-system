"""Cross-process checks for the Phase E governance CLI."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class GateCliTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="xyn-gate-")
        self.addCleanup(temp.cleanup)
        self.workspace = Path(temp.name)
        self.environment = {**os.environ, "PYTHONPATH": str(ROOT)}

    def invoke(self, *args, direct=False):
        entry = [str(ROOT / "xyn.py")] if direct else ["-m", "xyn"]
        return subprocess.run(
            [sys.executable, "-B", *entry, "gate", *args],
            cwd=self.workspace,
            env=self.environment,
            text=True,
            capture_output=True,
            timeout=20,
            check=False,
        )

    def successful_output(self, result):
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
        return json.loads(result.stdout)

    def route(self):
        return self.successful_output(self.invoke("route", "--tier", "patch", "--task", "Review fixture"))

    def evidence(self, run, *, exit_code="0"):
        result = self.successful_output(self.invoke(
            "log-evidence", "--run", run, "--cmd", "echo unexpected > command-ran.txt",
            "--exit", exit_code, "--summary", "Inspect fixture", direct=True,
        ))
        self.assertEqual(result["run_id"], run)
        self.assertFalse((self.workspace / "command-ran.txt").exists())
        return result["evidence_id"]

    def check(self, run, verdict):
        return self.invoke("check-verdict", "--run", run, "--verdict", verdict)

    def test_governance_run_survives_processes_and_accepts_verdict_file_and_inline_json(self):
        route = self.route()
        self.assertEqual(route["tier"], "TIER_1_PATCH")
        self.assertEqual(route["task"], "Review fixture")
        self.assertTrue(route["stages"])
        run = route["run_id"]
        evidence_id = self.evidence(run)
        inline = json.dumps({"verdict": "PASS", "evidence_id": evidence_id})
        verdict_file = self.workspace / "verdict file.json"
        verdict_file.write_text(inline, encoding="utf-8")

        for source in (inline, str(verdict_file)):
            with self.subTest(source=source):
                checked = self.successful_output(self.check(run, source))
                self.assertIs(checked["accepted"], True)
                self.assertIs(checked["release_authorized"], False)

    def test_verdict_fails_closed_on_missing_foreign_failed_or_blocked_evidence(self):
        run = self.route()["run_id"]
        other_run = self.route()["run_id"]
        self.assertNotEqual(run, other_run)
        foreign = self.evidence(other_run)
        failed = self.evidence(run, exit_code="3")
        evidence_id = self.evidence(run)

        for payload in (
            {"verdict": "PASS"},
            {"verdict": "PASS", "evidence_id": foreign},
            {"verdict": "PASS", "evidence_id": failed},
            {"verdict": "BLOCKED", "evidence_id": evidence_id},
            {"verdict": "BOUNCE", "evidence_id": evidence_id},
            {"verdict": "PASS-to-Handler", "evidence_id": evidence_id},
        ):
            with self.subTest(payload=payload):
                checked = self.check(run, json.dumps(payload))
                self.assertEqual(checked.returncode, 1, checked.stderr or checked.stdout)
                self.assertNotIn("Traceback", checked.stderr)
                if checked.stdout:
                    self.assertIs(json.loads(checked.stdout)["accepted"], False)

    def test_malformed_verdict_and_missing_workspace_ledger_fail_cleanly(self):
        missing = self.check("missing", '{"verdict":"PASS"}')
        self.assertEqual(missing.returncode, 1, missing.stdout)
        self.assertIn("no governance ledger", missing.stderr)
        self.assertFalse((self.workspace / ".xyn").exists())

        run = self.route()["run_id"]
        for source in ('{"verdict":', "[]"):
            with self.subTest(source=source):
                checked = self.check(run, source)
                self.assertEqual(checked.returncode, 1, checked.stdout)
                self.assertNotIn("Traceback", checked.stderr)
                self.assertIn("xyn: ", checked.stderr)
