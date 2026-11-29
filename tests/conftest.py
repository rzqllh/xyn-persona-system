"""Fixtures for governance-aware specialist and controller tests."""
from __future__ import annotations

import json
import re
import subprocess

import pytest


@pytest.fixture
def governed_workspace(tmp_path):
    workspace = tmp_path / "reviewed-workspace"
    workspace.mkdir()

    def git(*args):
        subprocess.run(["git", *args], cwd=workspace, check=True, capture_output=True)

    git("init", "-q")
    (workspace / "artifact.txt").write_text("original artifact\n", encoding="utf-8")
    git("add", "artifact.txt")
    git("-c", "user.name=XYN Test", "-c", "user.email=xyn-test@example.invalid",
        "commit", "-qm", "fixture")
    return workspace


@pytest.fixture
def governed_pass():
    def respond(prompt):
        evidence = re.search(r"Ledger evidence_id: (E-[a-f0-9]+)", prompt)
        assert evidence is not None
        payload = {
            "verdict": "PASS",
            "evidence_ids": [evidence[1]],
            "rationale": "The supplied revision and checkpoint evidence meet the fixture criteria.",
        }
        if token := re.search(r"Issue ([A-Z0-9_]+) only", prompt):
            payload["token"] = token[1]
        return 0, json.dumps(payload), ""

    return respond
