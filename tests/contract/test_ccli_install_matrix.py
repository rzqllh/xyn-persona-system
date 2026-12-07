"""Offline C-cli acceptance matrix for Windows and WSL."""
from __future__ import annotations

from collections import Counter
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / "dist"
TARGETS = (
    "single-file", "agents-md", "codex", "antigravity-cli",
    "antigravity-ide", "hermes", "claude-code", "gemini-cli",
)
STATUSES = ("ENFORCED", "ADVISORY", "UNSUPPORTED")
MARKER_START = b"<!-- xyn-managed:start -->"
MARKER_END = b"<!-- xyn-managed:end -->"


def installed_path(target: str, scope: str, path: Path) -> Path:
    """Expected host paths, independently defined from the source file paths."""
    top = path.parts[0]
    if top == ".xyn-resources":
        return path
    if target == "codex" and scope != "user" and top == "skills":
        return Path(".agents") / path
    if target == "codex" and (scope == "user" or top in {"agents", "config.toml"}):
        return Path(".codex") / path
    if target == "antigravity-cli" and top in {"agents", "skills"}:
        return Path(".agents") / path
    if target == "antigravity-ide" and top in {"rules", "skills", "README.md"}:
        return Path(".agents") / path
    if target == "claude-code" and scope == "user" and top in {"CLAUDE.md", "CAPABILITIES.md", "GLOSSARY.md"}:
        return Path(".claude") / path
    if target == "gemini-cli" and (scope == "user" or top == "skills"):
        return Path(".gemini") / path
    return path


def state(root: Path, *, directory_mtime: bool = True) -> dict[str, tuple[int | None, str | None]]:
    return {
        path.relative_to(root).as_posix(): (
            path.stat().st_mtime_ns if directory_mtime or path.is_file() else None,
            hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None,
        )
        for path in root.rglob("*")
    }


@contextmanager
def sandbox(label: str):
    parent = Path(os.environ.get("XYN_MATRIX_TMPDIR", tempfile.gettempdir())).resolve()
    base = Path(tempfile.mkdtemp(prefix="xyn-ccli-cell-", dir=parent)).resolve()
    assert base.parent == parent
    try:
        project = base / "workspace with spaces"
        home = base / "sandbox-home"
        destination = base / "hermes destination"
        for directory in (project, home, destination):
            directory.mkdir()
        env = os.environ.copy()
        env.update(
            HOME=str(home), USERPROFILE=str(home),
            APPDATA=str(home / "AppData" / "Roaming"),
            LOCALAPPDATA=str(home / "AppData" / "Local"),
            XDG_CONFIG_HOME=str(home / "xdg-config"),
            XDG_DATA_HOME=str(home / "xdg-data"),
            XDG_CACHE_HOME=str(home / "xdg-cache"),
            XDG_STATE_HOME=str(home / "xdg-state"),
            XDG_RUNTIME_DIR=str(home / "xdg-runtime"),
            XDG_DATA_DIRS=str(home / "xdg-data-dirs"),
            XDG_CONFIG_DIRS=str(home / "xdg-config-dirs"),
            PYTHONPATH=str(ROOT), PYTHONNOUSERSITE="1",
            PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8", PYTHONUTF8="1",
        )
        yield base, project, home, destination, env
    finally:
        assert base.resolve().parent == parent and base.name.startswith("xyn-ccli-cell-")
        for attempt, backoff in enumerate((0.25, 0.5, 1.0, None), start=1):
            try:
                shutil.rmtree(base)
                assert not base.exists()
                print(f"[{label}] CLEAN {base}", flush=True)
                break
            except PermissionError as exc:
                if backoff is None:
                    raise
                print(f"[{label}] cleanup retry {attempt}/3, lock owner unknown, {exc}", flush=True)
                time.sleep(backoff)


class PortableInstallMatrix(unittest.TestCase):
    def invoke(self, label, project, env, *args, expected=0, script=False):
        entry = [str(ROOT / "xyn.py")] if script else ["-m", "xyn"]
        command = [sys.executable, "-B", *entry, *args]
        result = subprocess.run(
            command, cwd=project, env=env, capture_output=True,
            encoding="utf-8", errors="strict",
        )
        print(
            f"[{label}] {args!r} -> exit {result.returncode}\n"
            f"stdout:\n{result.stdout}stderr:\n{result.stderr}",
            flush=True,
        )
        if expected is None:
            self.assertNotEqual(result.returncode, 0)
        else:
            self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def assert_native_formats(self, path: Path, raw: bytes):
        if path.suffix == ".json":
            self.assertIsInstance(json.loads(raw), dict, path)
        if path.suffix != ".md" or not raw.startswith(b"---"):
            return
        # The shipped frontmatter schema is a flat mapping of YAML scalars.
        lines = raw.decode("utf-8").splitlines()
        self.assertEqual(lines[0], "---", path)
        close = lines.index("---", 1)
        fields = {}
        for line in lines[1:close]:
            key, separator, value = line.partition(": ")
            self.assertTrue(separator and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", key), path)
            self.assertNotIn(key, fields, path)
            self.assertTrue(value.strip(), path)
            if value.startswith('"'):
                scalar = json.loads(value)
                self.assertIsInstance(scalar, str, path)
            else:
                self.assertNotRegex(value, r"^[-?:,\[\]{}#&*!|>'%@\x60]|:(?:\s|$)|\s#", path)
                scalar = {"true": True, "false": False}.get(value, value)
            fields[key] = scalar
        self.assertTrue({"name", "description"} <= fields.keys(), path)
        self.assertIsInstance(fields["name"], str, path)
        self.assertRegex(fields["name"], r"^[A-Za-z0-9_-]+$", path)
        self.assertIsInstance(fields["description"], str, path)
        self.assertTrue(fields["description"].strip(), path)
        if "tools" in fields:
            self.assertIsInstance(fields["tools"], str, path)
            for tool in fields["tools"].split(","):
                self.assertRegex(tool.strip(), r"^[A-Za-z][A-Za-z0-9_]*$", path)
        for key in ("mainAgent", "subagent"):
            if key in fields:
                self.assertIsInstance(fields[key], bool, path)

    def assert_install(self, target, scope, destination):
        expected = {
            installed_path(target, scope, source.relative_to(DIST / target)): source
            for source in (DIST / target).rglob("*")
            if source.is_file()
        }
        ledger_path = destination / ".xyn" / "installed.json"
        record = json.loads(ledger_path.read_bytes())["targets"][target]
        expected_names = {path.as_posix() for path in expected}
        self.assertEqual(set(record["files"]), expected_names)
        self.assertEqual(
            {p.relative_to(destination).as_posix() for p in destination.rglob("*") if p.is_file()},
            expected_names | {".xyn/installed.json"},
        )
        for path, source in expected.items():
            raw = (destination / path).read_bytes()
            self.assertEqual(raw, source.read_bytes(), str(path))
            if path.parts[0] != ".xyn-resources":
                self.assert_native_formats(path, raw)
            entry = record["files"][path.as_posix()]
            self.assertEqual(entry["marker"], "xyn-managed")
            self.assertEqual(entry["sha256"], hashlib.sha256(raw).hexdigest(), str(path))

    def assert_capabilities(self, text, target, scope):
        table = (DIST / target / "CAPABILITIES.md").read_text(encoding="utf-8")
        rows = [line for line in table.splitlines() if line.startswith("| \x60XYN-")]
        counts = Counter(re.findall(r"\|\s+(ENFORCED|ADVISORY|UNSUPPORTED) \(", "\n".join(rows)))
        self.assertEqual(len(rows), 21)
        self.assertEqual(sum(counts.values()), 21 * 5)
        summary = " ".join(f"{name}={counts[name]}" for name in STATUSES)
        self.assertIn(f"{scope} {target}: {summary}", text)

    def test_all_targets_and_scopes(self):
        for target in TARGETS:
            for scope in ("project", "user"):
                label = f"{target}/{scope}"
                with self.subTest(target=target, scope=scope), sandbox(label) as cell:
                    base, project, home, hermes, env = cell
                    args = ("--target", target, "--scope", scope)
                    doctor_args = ("--scope", scope)
                    destination = project if scope == "project" else home
                    doctor_scope = scope
                    if target == "hermes":
                        args += ("--dest", str(hermes))
                        doctor_args = ("--dest", str(hermes))
                        destination = hermes
                        doctor_scope = "dest"

                    original = state(base)
                    self.assertIn("Dry run:", self.invoke(label, project, env, "install", *args, "--dry-run"))
                    self.assertEqual(state(base), original)

                    self.invoke(label, project, env, "install", *args)
                    self.assert_install(target, scope, destination)
                    for candidate in (project, home, hermes):
                        if candidate != destination:
                            self.assertEqual(state(candidate), {})

                    doctor_output = self.invoke(label, project, env, "doctor", *doctor_args)
                    self.assertIn(f"{doctor_scope} {target}: integrity OK", doctor_output)
                    if target != "hermes":
                        self.assertIn("host skills (informational): none found", doctor_output)
                    self.assertIn("Native XYN competencies use bundled local resources.", doctor_output)
                    self.assert_capabilities(doctor_output, target, doctor_scope)

                    before = state(base, directory_mtime=False)
                    self.assertIn("Already installed", self.invoke(label, project, env, "install", *args))
                    self.assertEqual(state(base, directory_mtime=False), before)

                    self.invoke(label, project, env, "uninstall", *args)
                    self.assertEqual(set(state(base)), set(original))
                    print(f"[{label}] PASS install/doctor/idempotence/uninstall/dry-run", flush=True)

    def test_unmanaged_collisions_are_refused_before_any_copy(self):
        for target in TARGETS:
            label = f"{target}/collision"
            with self.subTest(target=target), sandbox(label) as (base, project, _, hermes, env):
                destination = hermes if target == "hermes" else project
                args = ("--target", target)
                if target == "hermes":
                    args += ("--dest", str(hermes))
                occupied = destination / installed_path(target, "project", Path("CAPABILITIES.md"))
                occupied.write_bytes(b"Existing untracked content\r\n")
                before = state(base, directory_mtime=False)
                output = self.invoke(label, project, env, "install", *args, expected=None)
                self.assertIn("CAPABILITIES.md", output)
                self.assertIn("--force", output)
                self.assertEqual(state(base, directory_mtime=False), before)

    def test_antigravity_upgrade_retires_only_unchanged_managed_wrappers(self):
        label = "antigravity-cli/upgrade"
        with sandbox(label) as (base, project, _, _, env):
            old_dist = base / "old-dist"
            legacy = old_dist / "antigravity-cli"
            legacy.mkdir(parents=True)
            shutil.copyfile(DIST / "antigravity-cli" / "CAPABILITIES.md", legacy / "CAPABILITIES.md")
            for slug in (
                "01_xyn_ritsuka-orchestrator",
                "05_xyn_kanade-backend",
                "11_xyn_tsumugi-integrator",
                "owner-extension",
            ):
                wrapper = legacy / "skills" / f"persona-{slug}"
                wrapper.mkdir(parents=True)
                (wrapper / "SKILL.md").write_bytes(f"---\nname: persona-{slug}\ndescription: Legacy XYN fixture\n---\n".encode())
                (wrapper / "RUNTIME.md").write_bytes(b"Legacy XYN runtime")
                (wrapper / "runtime.json").write_bytes(b"{}")

            args = ("--target", "antigravity-cli")
            self.invoke(label, project, env, "install", *args, "--dist", str(old_dist))
            skills = project / ".agents" / "skills"
            manifests = sorted(skills.rglob("SKILL.md"))
            self.assertEqual(len(manifests), 4)
            old_file = manifests[0]
            original = old_file.read_bytes()
            old_file.write_bytes(original + b"Owner edit")
            user_file = skills / "owner-skill" / "SKILL.md"
            user_file.parent.mkdir()
            user_file.write_bytes(b"Owner's independent skill")
            before = state(project)
            output = self.invoke(label, project, env, "install", *args, "--force", expected=None)
            self.assertIn("Refusing to remove an edited legacy XYN skill file", output)
            self.assertIn(str(old_file), output)
            self.assertEqual(state(project), before)

            old_file.write_bytes(original)
            extension = skills / "persona-owner-extension" / "SKILL.md"
            owner_extension = extension.read_bytes()
            before = state(project)
            output = self.invoke(label, project, env, "install", *args, "--dry-run")
            self.assertIn("remove legacy wrapper", output)
            self.assertEqual(state(project), before)
            self.invoke(label, project, env, "install", *args)
            self.assertEqual(
                {p.relative_to(skills).as_posix() for p in skills.rglob("SKILL.md")},
                {"xyn/SKILL.md", "owner-skill/SKILL.md", "persona-owner-extension/SKILL.md"},
            )
            self.assertEqual([p.name for p in skills.glob("persona-*")], ["persona-owner-extension"])
            self.assertEqual(extension.read_bytes(), owner_extension)
            self.assertIn("integrity OK", self.invoke(label, project, env, "doctor"))
            self.invoke(label, project, env, "uninstall", *args)
            self.assertEqual({p for p in project.rglob("*") if p.is_file()}, {user_file})
            self.assertEqual(user_file.read_bytes(), b"Owner's independent skill")

    def test_force_backs_up_bytes_and_preserves_backup_after_uninstall(self):
        label = "force"
        with sandbox(label) as (_, project, _, _, env):
            occupied = project / "XYN.md"
            original = b"Owner original\r\nwith bytes \xff without last newline"
            occupied.write_bytes(original)
            args = ("--target", "single-file")
            self.invoke(label, project, env, "install", *args, "--force")
            copies = list((project / ".xyn-backup").glob("*/XYN.md"))
            self.assertEqual(len(copies), 1)
            self.assertEqual(copies[0].read_bytes(), original)
            self.assertEqual(occupied.read_bytes(), (DIST / "single-file" / "XYN.md").read_bytes())
            self.invoke(label, project, env, "uninstall", *args)
            self.assertFalse(occupied.exists())
            self.assertEqual(copies[0].read_bytes(), original)

    def test_preexisting_pointer_round_trip(self):
        cases = (
            ("agents-md", "AGENTS.md", b"\xef\xbb\xbf# Existing\r\n\nSpaces  \r\nNo final newline"),
            ("claude-code", "CLAUDE.md", b"# Existing\r\nSecond line\r\n"),
            ("gemini-cli", "GEMINI.md", b"# Existing\nnon-UTF8: \xff\n\n"),
            ("agents-md", "AGENTS.md", (DIST / "agents-md" / "AGENTS.md").read_bytes()),
        )
        for target, filename, original in cases:
            identical = original == (DIST / target / filename).read_bytes()
            label = f"{target}/pointer-identical" if identical else f"{target}/pointer"
            with self.subTest(target=target, identical=identical), sandbox(label) as (base, project, _, _, env):
                path = project / filename
                path.write_bytes(original)
                start = set(state(base))
                args = ("--target", target)
                self.invoke(label, project, env, "install", *args)
                updated = path.read_bytes()
                self.assertTrue(updated.startswith(original))
                self.assertEqual(updated.count(MARKER_START), 1)
                self.assertEqual(updated.count(MARKER_END), 1)
                self.assertLess(updated.index(MARKER_START), updated.index(MARKER_END))
                self.invoke(label, project, env, "uninstall", *args)
                self.assertEqual(path.read_bytes(), original)
                self.assertEqual(set(state(base)), start)

    def test_doctor_finds_project_and_user_skills_and_retains_edits(self):
        label = "doctor-layer1-edits"
        with sandbox(label) as (_, project, home, _, env):
            for scope, root in (("project", project), ("user", home)):
                for vendor in (".agents", ".claude", ".codex"):
                    name = f"matrix-{scope}-{vendor[1:]}"
                    skill = root / vendor / "skills" / name / "SKILL.md"
                    skill.parent.mkdir(parents=True)
                    skill.write_text(f"---\nname: {name}\ndescription: Matrix fixture\n---\n", encoding="utf-8")
            args = ("--target", "single-file")
            self.invoke(label, project, env, "install", *args)
            output = self.invoke(label, project, env, "doctor")
            for scope in ("project", "user"):
                for vendor in ("agents", "claude", "codex"):
                    self.assertIn(f"{scope} host skills (informational): matrix-{scope}-{vendor}", output)
            self.assertIn("Native XYN competencies use bundled local resources.", output)
            artifact = project / "XYN.md"
            edited = b"User-edited after install\n"
            artifact.write_bytes(edited)
            problem = self.invoke(label, project, env, "doctor", expected=None)
            self.assertIn("integrity ERROR", problem)
            self.assertIn("XYN.md", problem)
            retained = self.invoke(label, project, env, "uninstall", *args)
            self.assertIn("Retained edited file:", retained)
            self.assertIn(str(artifact), retained)
            self.assertEqual(artifact.read_bytes(), edited)

    def test_entrypoints_custom_dist_and_explicit_hermes_destination(self):
        label = "entrypoints"
        with sandbox(label) as (base, project, _, _, env):
            listing = self.invoke(label, project, env, "list", script=True)
            for target in TARGETS:
                self.assertIn(target, listing)
            initial = state(base)
            for command in ("install", "uninstall"):
                output = self.invoke(label, project, env, command, "--target", "hermes", expected=None)
                self.assertIn("--dest", output)
                self.assertEqual(state(base), initial)

            custom = base / "custom dist"
            shutil.copytree(DIST / "single-file", custom / "single-file")
            addition = b"\n<!-- explicit dist fixture -->\n"
            source = custom / "single-file" / "XYN.md"
            source.write_bytes(source.read_bytes() + addition)
            self.invoke(label, project, env, "install", "--target", "single-file", "--dist", str(custom), script=True)
            self.assertEqual((project / "XYN.md").read_bytes(), source.read_bytes())
            self.invoke(label, project, env, "uninstall", "--target", "single-file", "--dist", str(custom))
            self.assertEqual(state(project), {})

    def test_protected_user_configs_never_overwritten_even_with_force(self):
        with sandbox("protected-codex") as (_, project, home, _, env):
            codex_dir = home / ".codex"
            codex_dir.mkdir(parents=True)
            cfg = codex_dir / "config.toml"
            auth = codex_dir / "auth.json"
            cfg_bytes = b'model = "user-custom"\n[windows]\nsandbox = "elevated"\n'
            auth_bytes = b'{"auth_mode":"user-test"}\n'
            cfg.write_bytes(cfg_bytes)
            auth.write_bytes(auth_bytes)

            out = self.invoke("codex-prot", project, env, "install", "--target", "codex", "--scope", "user", "--force")
            self.assertIn("Protected user file preserved", out)
            self.assertEqual(cfg.read_bytes(), cfg_bytes)
            self.assertEqual(auth.read_bytes(), auth_bytes)
            example_cfg = codex_dir / "config.xyn-example.toml"
            self.assertTrue(example_cfg.is_file())
            self.assertEqual(example_cfg.read_bytes(), (DIST / "codex" / "config.toml").read_bytes())
            self.assertFalse((home / ".xyn-backup").exists())
            doc_out = self.invoke("codex-prot-doc", project, env, "doctor", "--scope", "user")
            self.assertIn("user codex: integrity OK", doc_out)
            self.invoke("codex-prot-un", project, env, "uninstall", "--target", "codex", "--scope", "user")
            self.assertEqual(cfg.read_bytes(), cfg_bytes)
            self.assertEqual(auth.read_bytes(), auth_bytes)
            self.assertFalse(example_cfg.exists())

        with sandbox("protected-claude") as (_, project, home, _, env):
            claude_dir = home / ".claude"
            claude_dir.mkdir(parents=True)
            settings = claude_dir / "settings.json"
            settings_bytes = b'{"statusLine":{"type":"command"},"hasCompletedOnboarding":true}\n'
            settings.write_bytes(settings_bytes)

            out = self.invoke("claude-prot", project, env, "install", "--target", "claude-code", "--scope", "user", "--force")
            self.assertIn("Protected user file preserved", out)
            self.assertEqual(settings.read_bytes(), settings_bytes)
            example_settings = claude_dir / "settings.xyn-example.json"
            self.assertTrue(example_settings.is_file())
            self.assertEqual(example_settings.read_bytes(), (DIST / "claude-code" / ".claude" / "settings.json").read_bytes())
            doc_out = self.invoke("claude-prot-doc", project, env, "doctor", "--scope", "user")
            self.assertIn("user claude-code: integrity OK", doc_out)
            self.invoke("claude-prot-un", project, env, "uninstall", "--target", "claude-code", "--scope", "user")
            self.assertEqual(settings.read_bytes(), settings_bytes)
            self.assertFalse(example_settings.exists())


if __name__ == "__main__":
    unittest.main()
