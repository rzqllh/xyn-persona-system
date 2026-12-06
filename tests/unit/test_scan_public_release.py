from __future__ import annotations

import importlib.util
import subprocess
import stat
import sys
from types import SimpleNamespace
from pathlib import Path

from tools.validators import scan_public_release


def _git(root: Path, *args: str) -> None:
    subprocess.run(
        ["git", *args], cwd=root, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )


def _repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    _git(root, "init", "--quiet")
    _git(root, "config", "user.email", "test@example.invalid")
    _git(root, "config", "user.name", "Test")
    return root


def test_scan_includes_tracked_and_untracked_unignored_files(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "tracked.py").write_text("print('safe')\n", encoding="utf-8")
    _git(root, "add", "tracked.py")
    (root / "release note — résumé.md").write_text("safe release note\n", encoding="utf-8")

    errors, scanned = scan_public_release.scan_repo(root)

    assert errors == []
    assert scanned == 2


def test_scan_ignores_gitignored_build_files(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / ".gitignore").write_text("/build/\n", encoding="utf-8")
    _git(root, "add", ".gitignore")
    build = root / "build" / "ignored"
    build.mkdir(parents=True)
    synthetic_aws_key = "AKIA" + "1234567890123456"
    (build / "leak.py").write_text(f"AWS_KEY = '{synthetic_aws_key}'\n", encoding="utf-8")
    (root / "release.py").write_text("print('safe')\n", encoding="utf-8")

    errors, scanned = scan_public_release.scan_repo(root)

    assert errors == []
    assert scanned == 2  # .gitignore and release.py, with ignored build excluded


def test_scan_reports_symlink_paths_without_reading_targets(tmp_path: Path, monkeypatch) -> None:
    root = _repo(tmp_path)
    link = root / "link.py"
    link.write_text("print('safe')\n", encoding="utf-8")
    real_lstat = scan_public_release.os.lstat

    def lstat_with_link(path):
        if Path(path) == link:
            return SimpleNamespace(st_mode=stat.S_IFLNK, st_size=1)
        return real_lstat(path)

    monkeypatch.setattr(scan_public_release.os, "lstat", lstat_with_link)

    errors, scanned = scan_public_release.scan_repo(root)

    assert any("Unsafe symlink present: link.py" in error for error in errors)
    assert not any("AWS_KEY" in error for error in errors)
    assert scanned == 0


def test_scan_rejects_files_above_the_size_limit(tmp_path: Path, monkeypatch) -> None:
    root = _repo(tmp_path)
    (root / "large.py").write_text("12345", encoding="utf-8")
    monkeypatch.setattr(scan_public_release, "MAX_SCAN_BYTES", 4)

    errors, scanned = scan_public_release.scan_repo(root)

    assert any("Oversized file" in error and "large.py" in error for error in errors)
    assert scanned == 0


def test_scan_validates_sfnt_and_scans_font_bytes_for_secrets(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    font = Path(__file__).resolve().parents[2] / "upstream" / "skills" / "ui-styling" / "canvas-fonts" / "YoungSerif-Regular.ttf"
    valid_font = font.read_bytes()
    (root / "valid.ttf").write_bytes(valid_font)
    (root / "invalid.otf").write_bytes(b"font-like text")
    synthetic_aws_key = b"AKIA" + b"1234567890123456"
    (root / "secret.ttf").write_bytes(valid_font + synthetic_aws_key)

    errors, scanned = scan_public_release.scan_repo(root)

    assert scanned == 3
    assert any("Invalid sfnt font signature or directory: invalid.otf" in error for error in errors)
    assert any("AWS access key detected in: secret.ttf" in error for error in errors)


def test_scan_ignores_intentionally_deleted_tracked_files(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    source = root / "source.md"
    source.write_text("maintainer snapshot\n", encoding="utf-8")
    _git(root, "add", "source.md")
    source.unlink()

    errors, scanned = scan_public_release.scan_repo(root)

    assert errors == []
    assert scanned == 0


def test_git_inventory_failure_fails_closed(tmp_path: Path) -> None:
    root = _repo(tmp_path)

    errors, scanned = scan_public_release.scan_repo(root, git_executable="missing-git-executable")

    assert scanned == 0
    assert errors
    assert "git ls-files" in errors[0]


def test_scan_checks_arbitrary_source_extensions_for_secrets(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    synthetic_key = "AKIA" + "1234567890123456"
    (root / "module.cjs").write_text(f"const token = '{synthetic_key}';\n", encoding="utf-8")
    (root / "payload.bin").write_bytes(synthetic_key.encode("ascii"))

    errors, scanned = scan_public_release.scan_repo(root)

    assert scanned == 2
    assert any("module.cjs" in error for error in errors)
    assert any("payload.bin" in error for error in errors)


def test_direct_script_entrypoint_loads_validator_helper() -> None:
    script = Path(__file__).resolve().parents[2] / "tools" / "validators" / "scan_public_release.py"
    result = subprocess.run(
        [sys.executable, str(script), "--help"],
        cwd=script.parents[2],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "usage:" in result.stdout.lower()


def test_synthetic_secret_and_forbidden_file_fixtures_live_under_temp_paths(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    clean = root / "clean"
    defective = root / "defective"
    clean.mkdir()
    defective.mkdir()
    (clean / "config.yaml").write_text('secure: true\n', encoding="utf-8")
    (defective / "config.yaml").write_text('token: "synthetic-placeholder"\n', encoding="utf-8")
    (defective / "deploy.key").write_text("synthetic private-key fixture\n", encoding="utf-8")
    synthetic_key = "AKIA" + "1234567890123456"
    (defective / "settings.py").write_text(f"AWS_ACCESS_KEY_ID = '{synthetic_key}'\n", encoding="utf-8")

    errors, _ = scan_public_release.scan_repo(root)

    assert any("Forbidden file present: clean/config.yaml" in error for error in errors)
    assert any("Forbidden file present: defective/config.yaml" in error for error in errors)
    assert any("Forbidden file present: defective/deploy.key" in error for error in errors)
    assert any("defective/settings.py" in error for error in errors)


def test_secret_scanner_fixture_semantics_are_generated_only_in_temp_paths(tmp_path: Path) -> None:
    scanner_path = (
        Path(__file__).resolve().parents[2]
        / "personas"
        / "15_xyn_sae-security"
        / "competencies"
        / "tools"
        / "secret_scan.py"
    )
    spec = importlib.util.spec_from_file_location("xyn_secret_scan_test", scanner_path)
    assert spec and spec.loader
    secret_scan = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(secret_scan)

    clean = tmp_path / "clean"
    defective = tmp_path / "defective"
    for directory in (clean / "src", clean / "config", defective / "src", defective / "config", defective / "keys", defective / "fixtures"):
        directory.mkdir(parents=True, exist_ok=True)

    (clean / "config" / "settings.yaml").write_text('server:\n  host: "0.0.0.0"\n', encoding="utf-8")
    (clean / "src" / "settings.py").write_text(
        'import os\nAPI_TOKEN = os.environ.get("API_TOKEN", "")\n', encoding="utf-8"
    )
    (defective / "config" / "settings.yaml").write_text(
        'database_password: "SyntheticDbPassw0rd!"\nsigning_secret: "anothersyntheticsecret0123456789"\n',
        encoding="utf-8",
    )
    (defective / "config" / ".env").write_text(
        'API_TOKEN=synthetic_fixture_token_value\n', encoding="utf-8"
    )
    (defective / "fixtures" / "oauth-client.json").write_text(
        '{"client_id":"fixture-client","client_secret":"synthetic-client-secret-012345"}\n',
        encoding="utf-8",
    )
    (defective / "fixtures" / "service.token").write_text(
        'API_KEY=synthetic-world-readable-token-abcdef123456\n', encoding="utf-8"
    )
    private_key_header = "-----BEGIN " + "RSA " + "PRIVATE KEY-----"
    private_key_footer = "-----END " + "RSA " + "PRIVATE KEY-----"
    (defective / "keys" / "deploy.key").write_text(
        f"{private_key_header}\nsynthetic-body-not-a-usable-key\n{private_key_footer}\n", encoding="utf-8"
    )
    (defective / "keys" / "id_ed25519").write_text(
        "-----BEGIN OPENSSH " + "PRIVATE KEY-----\nsynthetic-placeholder-body\n-----END OPENSSH " + "PRIVATE KEY-----\n",
        encoding="utf-8",
    )
    synthetic_aws_key = "AKIA" + "1234567890123456"
    synthetic_github_token = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
    (defective / "src" / "app_settings.py").write_text(
        f'AWS_ACCESS_KEY_ID = "{synthetic_aws_key}"\nGITHUB_PAT = "{synthetic_github_token}"\n',
        encoding="utf-8",
    )

    clean_scanner = secret_scan.Scanner(entropy=False, min_entropy=4.2, max_bytes=2_000_000, exclude=())
    clean_scanner.scan_paths([str(clean)])
    defective_scanner = secret_scan.Scanner(entropy=False, min_entropy=4.2, max_bytes=2_000_000, exclude=())
    defective_scanner.scan_paths([str(defective)])

    assert clean_scanner.findings == []
    assert len(defective_scanner.findings) >= 9
    assert not defective_scanner.errors
