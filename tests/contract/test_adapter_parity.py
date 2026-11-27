"""Contract test: deterministic adapter parity across all 21 personas."""
from __future__ import annotations

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]


def test_adapter_parity_check():
    """Ensure generated adapters on disk exactly match canonical personas."""
    script = ROOT / "tools" / "generators" / "build_adapters.py"
    res = subprocess.run(
        [sys.executable, str(script), "--check"],
        capture_output=True,
        text=True,
        cwd=str(ROOT),
    )
    assert res.returncode == 0, f"Adapter parity check failed:\n{res.stdout}\n{res.stderr}"
    assert "VERIFY " in res.stdout and "deterministic adapters" in res.stdout
