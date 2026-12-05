#!/usr/bin/env python3
"""Offline, deterministic secret scanner (stdlib only).

Scan a directory tree or an explicit file list for planted credentials,
committed .env-style values, private-key files, world-writable secret files
(POSIX mode when available) and, optionally, high-entropy strings in config
files. Every finding is redacted; the full secret is never printed.

Usage:
    secret_scan.py PATH [PATH ...]
        [--exclude GLOB]...   [--json] [--entropy] [--max-bytes N]
        [--min-entropy X] [--strict] [-q|--quiet]

Exit codes: 0 = no findings, 1 = findings, 2 = usage / unreadable input.
Deterministic: findings sorted by (path, line, rule, fingerprint).
Not a substitute for history scanning; see README.md for limits.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import math
import os
import re
import stat
import sys
from collections import Counter

VERSION = "1.0.0"

# Rule ids that count as hard blocks for --strict (a world-writable key file is
# a permissions problem, not proof of a leaked value).
HARD_RULES = frozenset({
    "aws-access-key-id",
    "private-key-header",
    "jwt",
    "github-token",
    "slack-token",
    "stripe-secret-key",
    "npm-token",
    "shopify-token",
    "google-api-key",
    "generic-password",
    "generic-secret-assignment",
    "env-secret-value",
    "private-key-file",
    "high-entropy-string",
})

PRIVATE_KEY_FILE_RE = re.compile(
    r"(^|/)(id_rsa|id_dsa|id_ecdsa|id_ed25519)(\.(pub|bak|old|orig|save))?$"
    r"|\.(pem|key|p12|pfx|jks|keystore|ppk)$",
    re.IGNORECASE,
)

ENV_FILES = frozenset({
    ".env", ".env.local", ".env.production", ".env.development",
    ".env.prod", ".env.dev", ".env.staging", ".env.test", ".envrc",
    "env.local", "secrets.env", ".secrets", ".npmrc", ".netrc", ".pgpass",
    ".pypirc", "credentials.json", "credentials.yml", "credentials.yaml",
})

SECRET_FILE_STEMS = ("secret", "credential", "token", "apikey", "api_key",
                     "password", "passwd", "auth")

CONFIG_SUFFIXES = frozenset({
    ".env", ".ini", ".cfg", ".conf", ".toml", ".yaml", ".yml", ".json",
    ".properties", ".xml", ".config", ".json5",
})
LOCK_FILES = frozenset({
    "package-lock.json", "npm-shrinkwrap.json", "yarn.lock", "pnpm-lock.yaml",
    "poetry.lock", "pipfile.lock", "cargo.lock", "go.sum", "gemfile.lock",
    "composer.lock", "uv.lock", "bun.lockb", "mix.lock", "pubspec.lock",
})

# (rule id, compiled pattern, severity). The single capture group is the
# redactable secret region where possible.
PATTERNS = [
    ("aws-access-key-id", re.compile(r"\b(?:AKIA|ASIA|AGPA|AIDA|AROA|AIPA|ANPA|ANVA|ABIA)(?:[A-Z0-9]{16})\b"), "critical"),
    ("private-key-header", re.compile(r"-----BEGIN (?:RSA |DSA |EC |OPENSSH |ENCRYPTED |PGP )?PRIVATE KEY(?: BLOCK)?-----"), "critical"),
    ("jwt", re.compile(r"\beyJ(?:[A-Za-z0-9_-]{10,})\.eyJ(?:[A-Za-z0-9_-]{10,})\.(?:[A-Za-z0-9_-]{10,})\b"), "high"),
    ("github-token", re.compile(r"\b(?:ghp_(?:[A-Za-z0-9]{36})|gho_(?:[A-Za-z0-9]{36})|ghu_(?:[A-Za-z0-9]{36})|ghs_(?:[A-Za-z0-9]{36})|ghr_(?:[A-Za-z0-9]{36})|github_pat_(?:[A-Za-z0-9_]{22,255}))\b"), "critical"),
    ("slack-token", re.compile(r"\bxox[abprs]-(?:[A-Za-z0-9-]{10,})\b"), "critical"),
    ("stripe-secret-key", re.compile(r"\b(?:sk|rk)_live_(?:[A-Za-z0-9]{16,})\b"), "critical"),
    ("npm-token", re.compile(r"\bnpm_(?:[A-Za-z0-9]{36})\b"), "high"),
    ("shopify-token", re.compile(r"\bshp(?:at|ca|pa|ss)_(?:[a-fA-F0-9]{32})\b"), "high"),
    ("google-api-key", re.compile(r"\bAIza(?:[0-9A-Za-z_-]{35})\b"), "high"),
]

# username/identifier target=value with a quoted non-trivial value.
KEY_SECRET_TOKENS = (
    r"password|passwd|pwd|passphrase|secret|api[_-]?key|access[_-]?key"
    r"|private[_-]?key|auth[_-]?token|client[_-]?secret|secret[_-]?key"
    r"|db[_-]?pass|connection[_-]?string|token|pat|stripe|slack|github"
    r"|google|aws|api[_-]?secret|signing[_-]?key|webhook"
)

# username/key=value with a quoted non-trivial value.
PASSWORD_ASSIGN_RE = re.compile(
    r"""
    (?P<key>[A-Za-z_][A-Za-z0-9_.-]*
        (?:""" + KEY_SECRET_TOKENS + r"""))
    \s*[:=]\s*
    (?P<q>["'])
    (?P<val>(?=[^"'\s]*[A-Za-z0-9])[^"'\n]{6,})
    (?P=q)
    """,
    re.IGNORECASE | re.VERBOSE,
)

ENV_LINE_RE = re.compile(
    r"""^\s*(?:export\s+)?(?P<key>[A-Za-z_][A-Za-z0-9_.-]*)\s*=\s*(?P<val>.*?)\s*$"""
)

CONFIG_ASSIGN_RE = re.compile(
    r"""
    (?P<key>[A-Za-z_][A-Za-z0-9_]*)
    \s*[:=]\s*
    (?P<q>["']?)
    (?P<val>(?=[^"'\s]*[A-Za-z0-9])[^"'\s]{16,})
    (?P=q)?
    (?=\s*(?:[#;,"']|\}|$|,))
    """,
    re.IGNORECASE | re.VERBOSE,
)

# Tokens plausibly part of a secret assignment.
TOKEN_RE = re.compile(r"[A-Za-z0-9+/=_.:@\-]{6,}")

MASKED_MARKERS = ("xxxx", "xxxxx", "****", "your", "changeme", "change_me",
                  "example", "placeholder", "redacted", "todo", "placeholder",
                  "<", "${", "{{", "${env", "%(", "dummy", "sample", "fake")

BODY_YIELD_RULES = ("aws-access-key-id", "private-key-header", "jwt",
                    "github-token", "slack-token", "stripe-secret-key",
                    "npm-token", "shopify-token", "google-api-key")


class Skip(Exception):
    pass


def norm_rel(path: str) -> str:
    return path.replace(os.sep, "/")


def excluded(rel: str, name: str, globs: tuple[str, ...]) -> bool:
    for g in globs:
        if fnmatch.fnmatchcase(rel, g) or fnmatch.fnmatchcase(name, g):
            return True
        if g.startswith("**/") and (fnmatch.fnmatchcase(rel, g[3:]) or fnmatch.fnmatchcase(name, g[3:])):
            return True
    return False


def is_env_file(name: str, rel: str) -> bool:
    base = rel.rsplit("/", 1)[-1]
    if name in ENV_FILES or base in ENV_FILES:
        return True
    if name.startswith(".env.") or base.startswith(".env."):
        return True
    low = base.lower()
    if low.startswith("env.") or low in ("secrets", ".secrets"):
        return True
    return False


def is_config_file(name: str, rel: str) -> bool:
    if os.path.splitext(name)[1].lower() in CONFIG_SUFFIXES:
        return True
    if is_env_file(name, rel):
        return True
    return False


def is_secret_named(name: str) -> bool:
    return any(stem in name.lower() for stem in SECRET_FILE_STEMS)


def entropy(s: str) -> float:
    if not s:
        return 0.0
    counts = Counter(s)
    total = len(s)
    return -sum((c / total) * math.log2(c / total) for c in counts.values())


def strip_line_comment(line: str) -> str:
    """Drop a trailing # comment outside quotes so `KEY = 'v'  # note` is read."""
    quote = None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote:
                quote = None
        elif ch in ("'", '"'):
            quote = ch
        elif ch == "#":
            return line[:i]
    return line

def looks_placeholder(value: str) -> bool:
    lv = value.lower()
    return any(m in lv for m in MASKED_MARKERS)


def fingerprint(secret: str) -> str:
    """Redacted, deterministic output for any secret. Salted so a brute-force
    attacker cannot precompute a dictionary against the hash."""
    if not secret:
        return "<empty>"
    prefix = re.sub(r"[^A-Za-z0-9]", "", secret)[:4] or secret[:2]
    h = hashlib.sha256(("xyn-secret-scan-v1:" + secret).encode("utf-8")).hexdigest()[:12]
    return f"{prefix}..len={len(secret)}..sha256={h}"


def unquote_env_value(raw: str) -> str:
    raw = raw.strip()
    if not raw:
        return ""
    # strip trailing inline comment only for unquoted values
    if raw[0] in "\"'":
        q = raw[0]
        end = raw.find(q, 1)
        if end != -1:
            return raw[1:end]
        return raw[1:]
    m = re.search(r"\s+#", raw)
    if m:
        raw = raw[:m.start()].rstrip()
    return raw


class Scanner:
    def __init__(self, *, entropy: bool, min_entropy: float, max_bytes: int,
                 exclude: tuple[str, ...]):
        self.entropy = entropy
        self.min_entropy = min_entropy
        self.max_bytes = max_bytes
        self.exclude = exclude
        self.findings: list[dict] = []
        self.errors: list[str] = []
        self.files_scanned = 0
        self.bytes_read = 0
        self._seen = set()

    def add(self, path, line, rule, desc, severity, secret):
        key = (path, line, rule, secret)
        if key in self._seen:
            return
        self._seen.add(key)
        self.findings.append({
            "path": path,
            "line": line,
            "rule": rule,
            "description": desc,
            "severity": severity,
            "redacted": fingerprint(secret),
        })

    # ---- traversal -----------------------------------------------------
    def scan_paths(self, roots):
        for root in roots:
            if not os.path.exists(root):
                self.errors.append(f"path not found: {root}")
                continue
            if os.path.isfile(root):
                self.scan_file(root, root, enforce_exclude=False)
            else:
                self.scan_dir(root)

    def scan_dir(self, top):
        for dirpath, dirnames, filenames in os.walk(top):
            dirnames[:] = sorted(
                d for d in dirnames
                if not excluded(norm_rel(os.path.join(dirpath, d)), d, self.exclude)
            )
            for name in sorted(filenames):
                full = os.path.join(dirpath, name)
                rel = norm_rel(os.path.relpath(full, top))
                if excluded(rel, name, self.exclude):
                    continue
                self.scan_file(full, rel)

    # ---- per file ------------------------------------------------------
    def scan_file(self, full, rel, enforce_exclude=True):
        rel = norm_rel(rel)
        name = os.path.basename(full)
        if enforce_exclude and excluded(rel, name, self.exclude):
            return
        try:
            st = os.lstat(full)
        except OSError as exc:
            self.errors.append(f"cannot stat {rel}: {exc.strerror or exc}")
            return
        if stat.S_ISLNK(st.st_mode):
            return
        if not stat.S_ISREG(st.st_mode):
            self.errors.append(f"skipped non-regular file: {rel}")
            return

        env_file = is_env_file(name, rel)
        private_named = PRIVATE_KEY_FILE_RE.search(rel) is not None
        secret_named = is_secret_named(name)

        if private_named and not name.lower().endswith(".pub"):
            self.add(rel, None, "private-key-file",
                     "private-key file present in tree", "critical", rel)

        # POSIX permission check for secret-bearing files (mode available only
        # on filesystems that expose st_mode permission bits).
        if (stat.S_IMODE(st.st_mode) or 0) and os.name != "nt" and (env_file or private_named or secret_named):
            mode = stat.S_IMODE(st.st_mode)
            if mode & stat.S_IWOTH:
                self.add(rel, None, "world-writable-secret-file",
                         f"secret-bearing file is world-writable (mode {oct(mode)})",
                         "high", rel)

        try:
            with open(full, "rb") as fh:
                data = fh.read(self.max_bytes + 1)
        except OSError as exc:
            self.errors.append(f"cannot read {rel}: {exc.strerror or exc}")
            return
        if len(data) > self.max_bytes:
            self.errors.append(f"skipped large file (> {self.max_bytes} bytes): {rel}")
            return
        if b"\x00" in data[:4096]:
            self.errors.append(f"skipped binary file: {rel}")
            return
        self.files_scanned += 1
        self.bytes_read += len(data)
        text = data.decode("utf-8", errors="replace")

        self.scan_body(rel, name, text, env_file)

    def scan_body(self, rel, name, text, env_file):
        for lineno, line in enumerate(text.splitlines(), start=1):
            consumed: list[tuple[int, int]] = []

            for rule, pattern, severity in PATTERNS:
                for m in pattern.finditer(line):
                    self.add(rel, lineno, rule, self._desc(rule), severity, m.group(0))
                    consumed.append(m.span())

            placed = False
            code_view = strip_line_comment(line)
            for m in PASSWORD_ASSIGN_RE.finditer(code_view):
                val = m.group("val")
                if looks_placeholder(val):
                    continue
                self.add(rel, lineno, "generic-password" if "pass" in m.group("key").lower()
                         else "generic-secret-assignment",
                         f"hard-coded assignment to `{m.group('key')}`", "high", val)
                consumed.append(m.span())
                placed = True

            if env_file:
                self.scan_env_line(rel, lineno, line, consumed)
                continue

            if not placed:
                self._config_or_entropy(rel, name, line, lineno)

    def scan_env_line(self, rel, lineno, line, consumed):
        env = ENV_LINE_RE.match(line)
        if not env:
            return
        key = env.group("key")
        value = unquote_env_value(env.group("val"))
        if not value or looks_placeholder(value) or value.lower() in ("true", "false", "null", "none"):
            return
        kl = key.lower()
        secretish = any(t in kl for t in ("secret", "token", "pass", "key", "cred",
                                          "priv", "auth", "credential", "stripe",
                                          "aws", "github", "slack", "smtp", "salt",
                                          "signing", "jwt", "client"))
        if not secretish:
            return
        self.add(rel, lineno, "env-secret-value",
                 f"committed .env-style secret value for `{key}`", "high", value)

    def _config_or_entropy(self, rel, name, line, lineno):
        if not is_config_file(name, rel):
            return
        stripped = line.strip().lstrip("#;").strip()
        if not stripped:
            return
        if stripped.lower().startswith(("password", "passwd", "token", "secret", "apikey", "api_key")):
            # bare passwd formats: user:hash (common in /etc-style files)
            parts = stripped.split(":")
            if len(parts) >= 2 and len(parts[1]) >= 8 and not parts[1].startswith(("x", "!")):
                self.add(rel, lineno, "generic-password", "password hash line", "high", parts[1])

        for m in CONFIG_ASSIGN_RE.finditer(line):
            val = m.group("val")
            if looks_placeholder(val) or re.fullmatch(r"[\d.\-]+", val):
                continue
            if self.entropy:
                if entropy(val) >= self.min_entropy and not self._path_like(val):
                    self.add(rel, lineno, "high-entropy-string",
                             f"high-entropy value for `{m.group('key')}`", "medium", val)

    @staticmethod
    def _path_like(value: str) -> bool:
        return bool(re.search(r"(/|\\)", value)) or value.startswith(("http:", "https:", "ssh:", "git:"))

    @staticmethod
    def _desc(rule: str) -> str:
        return {
            "aws-access-key-id": "AWS access key id",
            "private-key-header": "private key block header",
            "jwt": "JSON Web Token literal",
            "github-token": "GitHub token",
            "slack-token": "Slack token",
            "stripe-secret-key": "Stripe live secret key",
            "npm-token": "npm token",
            "shopify-token": "Shopify access token",
            "google-api-key": "Google API key",
            "generic-password": "hard-coded password value",
            "generic-secret-assignment": "hard-coded secret value",
            "env-secret-value": "committed env secret value",
            "private-key-file": "private key file",
            "world-writable-secret-file": "world-writable secret file",
            "high-entropy-string": "high-entropy string in config",
        }.get(rule, rule)

    # ---- report --------------------------------------------------------
    def ordered(self):
        return sorted(self.findings, key=lambda f: (f["path"], f["line"] or 0, f["rule"], f["redacted"]))

    def has_findings(self, strict):
        if not strict:
            return bool(self.findings)
        return any(f["rule"] in HARD_RULES for f in self.findings)


def render_text(scanner: Scanner, strict: bool, werrors) -> str:
    out = ["secret_scan: offline deterministic scan", ""]
    out.append(f"Scanned: {scanner.files_scanned} file(s), {scanner.bytes_read} byte(s) read")
    if scanner.exclude:
        out.append("Exclude globs: " + ", ".join(scanner.exclude))
    if scanner.errors:
        out.append(f"Notes ({len(scanner.errors)}; excluded from findings, do not count as clean):")
        for e in scanner.errors:
            out.append("  ! " + e)
    out.append("")
    findings = scanner.ordered()
    if not findings:
        out.append("RESULT: CLEAN (no findings by these rules on these files; not a history scan)")
    else:
        by_sev = Counter(f["severity"] for f in findings)
        out.append(f"RESULT: {len(findings)} finding(s) "
                   f"[critical={by_sev.get('critical', 0)} high={by_sev.get('high', 0)} "
                   f"medium={by_sev.get('medium', 0)}]")
        out.append("All secrets redacted; location shown, value never printed.")
        out.append("")
        for f in findings:
            loc = f["path"] + (f":{f['line']}" if f["line"] else "")
            out.append(f"  [{f['severity'].upper():8}] {f['rule']:26} {loc}")
            out.append(f"             {f['description']}  -> {f['redacted']}")
    out.append("")
    out.append(f"Exit: {1 if scanner.has_findings(strict) else 0}")
    return "\n".join(out)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="secret_scan.py",
        description="Offline deterministic secret scanner. Redacts all findings.",
    )
    parser.add_argument("paths", nargs="+", help="directory or file to scan")
    parser.add_argument("--exclude", action="append", default=[],
                        metavar="GLOB", help="skip paths matching this glob (repeatable)")
    parser.add_argument("--json", action="store_true", help="machine-readable report on stdout")
    parser.add_argument("--entropy", action="store_true",
                        help="also flag high-entropy strings in config files")
    parser.add_argument("--min-entropy", type=float, default=4.0,
                        help="entropy threshold (bits/char) for --entropy (default 4.0)")
    parser.add_argument("--max-bytes", type=int, default=2_000_000,
                        help="skip files larger than this (default 2000000)")
    parser.add_argument("--strict", action="store_true",
                        help="exit 1 only for hard findings (ignore world-writable-only)")
    parser.add_argument("-q", "--quiet", action="store_true", help="suppress text output")
    parser.add_argument("--version", action="version", version="secret_scan " + VERSION)
    args = parser.parse_args(argv)

    if args.min_entropy <= 0:
        parser.error("--min-entropy must be > 0")
    if args.max_bytes <= 0:
        parser.error("--max-bytes must be > 0")

    scanner = Scanner(entropy=args.entropy, min_entropy=args.min_entropy,
                      max_bytes=args.max_bytes, exclude=tuple(args.exclude))
    scanner.scan_paths(args.paths)

    rc = 1 if scanner.has_findings(args.strict) else 0
    if any("path not found" in e for e in scanner.errors):
        rc = 2

    if args.json:
        report = {
            "tool": "secret_scan",
            "version": VERSION,
            "files_scanned": scanner.files_scanned,
            "bytes_read": scanner.bytes_read,
            "exclude": list(args.exclude),
            "entropy": args.entropy,
            "findings": scanner.ordered(),
            "finding_count": len(scanner.findings),
            "counts_by_severity": dict(sorted(Counter(f["severity"] for f in scanner.findings).items())),
            "errors": scanner.errors,
            "exit_code": rc,
        }
        sys.stdout.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
    elif not args.quiet:
        sys.stdout.write(render_text(scanner, args.strict, args.entropy) + "\n")
    return rc


if __name__ == "__main__":
    sys.exit(main())