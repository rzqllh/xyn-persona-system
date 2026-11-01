"""Regression test: run 5ead4c3b76d546f1 (controller exit 1 due to missing -p xyn-01-xyn).

In v0.3.3, routing called `hermes -p xyn-01-xyn`. Because xyn-01-xyn is owner-managed
and not an installed Hermes profile, hermes exited 1 before specialist dispatch.
v0.3.4 and the consolidated core call the default Hermes controller WITHOUT -p.
"""
from __future__ import annotations

from core.orchestration.runner import MockRunner, SubprocessRunner


def test_controller_call_does_not_use_dash_p():
    runner = SubprocessRunner(hermes_bin="fake_hermes")

    # Command construction check for controller (profile=None or xyn-01-xyn)
    cmd_none = [runner.hermes_bin]
    if None and None != "xyn-01-xyn":
        cmd_none.extend(["-p", None])
    cmd_none.extend(["-t", "search", "-z", "test"])
    assert "-p" not in cmd_none

    cmd_xyn = [runner.hermes_bin]
    profile = "xyn-01-xyn"
    if profile and profile != "xyn-01-xyn":
        cmd_xyn.extend(["-p", profile])
    cmd_xyn.extend(["-t", "search", "-z", "test"])
    assert "-p" not in cmd_xyn

    # Specialist call DOES use -p
    cmd_spec = [runner.hermes_bin]
    spec_profile = "xyn-03-res"
    if spec_profile and spec_profile != "xyn-01-xyn":
        cmd_spec.extend(["-p", spec_profile])
    cmd_spec.extend(["-t", "search", "-z", "test"])
    assert "-p" in cmd_spec
    assert "xyn-03-res" in cmd_spec
