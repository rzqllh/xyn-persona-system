import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

import { detectPlatforms } from "../../cli/detect.mjs";
import {
  doctorRoot,
  installTarget,
  InstallError,
  isProtectedUserFile,
  uninstallTarget,
} from "../../cli/install.mjs";
import {
  ALL_TARGETS,
  LAYER_1_TARGETS,
  LAYER_2_TARGETS,
  resolveTargetRoot,
} from "../../cli/targets.mjs";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, "..", "..");
const BIN_PATH = path.join(REPO_ROOT, "bin", "xyn.mjs");
const CANONICAL_GLOSSARY = path.join(REPO_ROOT, "docs", "GLOSSARY.md");

function makeSandbox(prefix = "xyn-cli-test-") {
  const base = fs.mkdtempSync(path.join(os.tmpdir(), prefix));
  const home = path.join(base, "home");
  const cwd = path.join(base, "project");
  const binDir = path.join(base, "bin");
  fs.mkdirSync(home, { recursive: true });
  fs.mkdirSync(cwd, { recursive: true });
  fs.mkdirSync(binDir, { recursive: true });
  return {
    base,
    home,
    cwd,
    binDir,
    cleanup() {
      fs.rmSync(base, { recursive: true, force: true });
    },
  };
}

function makeFakeExecutable(binDir, name, platform = process.platform) {
  const fileName = platform === "win32" ? `${name}.cmd` : name;
  const fullPath = path.join(binDir, fileName);
  const content = platform === "win32" ? "@echo off\r\nexit /b 0\r\n" : "#!/bin/sh\nexit 0\n";
  fs.writeFileSync(fullPath, content, "utf8");
  if (platform !== "win32") {
    fs.chmodSync(fullPath, 0o755);
  }
  return fullPath;
}

function cleanEnv(sb, extra = {}) {
  return {
    ...process.env,
    HOME: sb.home,
    USERPROFILE: sb.home,
    APPDATA: path.join(sb.home, "AppData", "Roaming"),
    XDG_CONFIG_HOME: path.join(sb.home, ".config"),
    PATH: sb.binDir,
    CODEX_HOME: "",
    CLAUDE_CONFIG_DIR: "",
    GEMINI_CLI_HOME: "",
    HERMES_HOME: "",
    ...extra,
  };
}

function runCli(args, { cwd, env }) {
  return spawnSync(process.execPath, [BIN_PATH, ...args], {
    cwd,
    env,
    encoding: "utf8",
  });
}

test("targets catalog keeps exact 12 official platforms without polluting dist/", () => {
  assert.equal(ALL_TARGETS.length, 12);
  assert.deepEqual(LAYER_1_TARGETS, [
    "codex",
    "claude-code",
    "gemini-cli",
    "antigravity-cli",
    "antigravity-ide",
    "hermes",
  ]);
  assert.deepEqual(LAYER_2_TARGETS, [
    "agents-md",
    "cursor",
    "copilot",
    "windsurf",
    "opencode",
    "single-file",
  ]);
  const distDirs = fs
    .readdirSync(path.join(REPO_ROOT, "dist"), { withFileTypes: true })
    .filter((d) => d.isDirectory())
    .map((d) => d.name)
    .sort();
  assert.deepEqual(distDirs, [
    "agents-md",
    "antigravity-cli",
    "antigravity-ide",
    "claude-code",
    "codex",
    "gemini-cli",
    "hermes",
    "single-file",
  ]);
});

test("strict auto-detection ignores empty dirs and XYN-only settings stub", () => {
  const sb = makeSandbox();
  try {
    // Create empty .claude, .codex, .gemini, .hermes, .cursor directories
    for (const rel of [".claude", ".codex", ".gemini", ".hermes", ".cursor", ".config/opencode"]) {
      fs.mkdirSync(path.join(sb.home, rel), { recursive: true });
    }
    // Write XYN-only settings.json stub inside .claude
    fs.writeFileSync(
      path.join(sb.home, ".claude", "settings.json"),
      JSON.stringify({ env: { CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH: "2" } }),
      "utf8",
    );

    const env = cleanEnv(sb);
    const rows = detectPlatforms({
      cwd: sb.cwd,
      home: sb.home,
      env,
      pathEnv: sb.binDir,
    });
    const byTarget = Object.fromEntries(rows.map((r) => [r.target, r]));

    assert.equal(byTarget["claude-code"].detected, false);
    assert.equal(byTarget["claude-code"].statusLabel, "not-detected");

    // Empty env object in ~/.claude/settings.json must also stay undetected
    fs.writeFileSync(
      path.join(sb.home, ".claude", "settings.json"),
      JSON.stringify({ env: {} }),
      "utf8",
    );
    const rowsEmptyEnv = detectPlatforms({ cwd: sb.cwd, home: sb.home, env, pathEnv: sb.binDir });
    assert.equal(rowsEmptyEnv.find((r) => r.target === "claude-code").detected, false);

    assert.equal(byTarget.codex.detected, false);
    assert.equal(byTarget["gemini-cli"].detected, false);
    assert.equal(byTarget.hermes.detected, false);
    assert.equal(byTarget.cursor.detected, false);
    assert.equal(byTarget.opencode.detected, false);
    assert.equal(byTarget.copilot.detected, false);
    assert.equal(byTarget["agents-md"].universal, true);
    assert.equal(byTarget["single-file"].universal, true);
  } finally {
    sb.cleanup();
  }
});

test("strict auto-detection reports PATH binaries, non-XYN config markers, and env overrides", () => {
  const sb = makeSandbox();
  try {
    makeFakeExecutable(sb.binDir, "codex");
    const customHermes = path.join(sb.base, "custom-hermes");
    fs.mkdirSync(customHermes, { recursive: true });
    fs.writeFileSync(path.join(customHermes, "config.yaml"), "model: test\n", "utf8");

    fs.mkdirSync(path.join(sb.home, ".claude"), { recursive: true });
    fs.writeFileSync(
      path.join(sb.home, ".claude", "settings.json"),
      JSON.stringify({ statusLine: { type: "command" }, hasCompletedOnboarding: true }),
      "utf8",
    );

    fs.mkdirSync(path.join(sb.cwd, ".git"), { recursive: true });
    fs.mkdirSync(path.join(sb.cwd, ".github"), { recursive: true });

    const env = cleanEnv(sb, { HERMES_HOME: customHermes });
    const rows = detectPlatforms({
      cwd: sb.cwd,
      home: sb.home,
      env,
      pathEnv: sb.binDir,
    });
    const byTarget = Object.fromEntries(rows.map((r) => [r.target, r]));

    assert.equal(byTarget.codex.detected, true);
    assert.equal(byTarget.codex.cliFound, true);
    assert.equal(byTarget.codex.statusLabel, "detected (cli in PATH)");

    assert.equal(byTarget["claude-code"].detected, true);
    assert.equal(byTarget["claude-code"].cliFound, false);
    assert.equal(byTarget["claude-code"].statusLabel, "detected (config-only; CLI not in PATH)");
    assert.deepEqual(byTarget["claude-code"].configMarkers, ["settings.json"]);

    assert.equal(byTarget.hermes.detected, true);
    assert.equal(byTarget.hermes.resolvedRoot, path.resolve(customHermes));
    assert.equal(byTarget.copilot.detected, true);
  } finally {
    sb.cleanup();
  }
});

test("Layer 1 native targets install, doctor, stay idempotent, and uninstall cleanly", () => {
  for (const target of LAYER_1_TARGETS) {
    const sb = makeSandbox(`xyn-l1-${target}-`);
    try {
      const env = cleanEnv(sb);
      const scope = target === "hermes" ? "user" : "project";
      const res1 = installTarget(REPO_ROOT, target, {
        scope,
        cwd: sb.cwd,
        home: sb.home,
        env,
      });
      assert.equal(res1.status, "INSTALLED");
      assert.ok(res1.fileCount > 0);

      const doc = doctorRoot(res1.root, { canonicalGlossaryPath: CANONICAL_GLOSSARY });
      assert.equal(doc.installed, true);
      assert.equal(doc.valid, true, `Doctor errors for ${target}: ${JSON.stringify(doc.targets)}`);
      assert.equal(doc.targets[target].glossaryMatch, true);
      assert.equal(doc.targets[target].reikaProvisionalCount, 0);

      if (target === "hermes") {
        assert.ok(fs.existsSync(path.join(res1.root, "GLOSSARY.md")));
        assert.ok(fs.existsSync(path.join(res1.root, "plugins", "xyn-orchestrator", "plugin.yaml")));
        assert.ok(fs.existsSync(path.join(res1.root, "plugins", "xyn-orchestrator", "GLOSSARY.md")));
        assert.ok(fs.existsSync(path.join(res1.root, "plugins", "xyn-orchestrator", ".xyn-resources", "hermes", "XYN-01", "SKILL.md")));
        assert.ok(fs.existsSync(path.join(res1.root, "plugins", "xyn-orchestrator", ".xyn-resources", "hermes", "XYN-21", "SKILL.md")));
      }

      const res2 = installTarget(REPO_ROOT, target, {
        scope,
        cwd: sb.cwd,
        home: sb.home,
        env,
      });
      assert.equal(res2.status, "ALREADY_INSTALLED");

      const un = uninstallTarget(target, { scope, cwd: sb.cwd, home: sb.home, env });
      assert.equal(un.status, "UNINSTALLED");
      assert.deepEqual(un.retained, []);
    } finally {
      sb.cleanup();
    }
  }
});

test("Layer 2 universal adapters install thin wrappers, doctor passes, and uninstall cleans up", () => {
  for (const target of LAYER_2_TARGETS) {
    const sb = makeSandbox(`xyn-l2-${target}-`);
    try {
      const env = cleanEnv(sb);
      const res1 = installTarget(REPO_ROOT, target, {
        scope: "project",
        cwd: sb.cwd,
        home: sb.home,
        env,
      });
      assert.equal(res1.status, "INSTALLED");

      const doc = doctorRoot(res1.root, { canonicalGlossaryPath: CANONICAL_GLOSSARY });
      assert.equal(doc.valid, true, `Doctor errors for ${target}: ${JSON.stringify(doc.targets)}`);
      assert.equal(doc.targets[target].glossaryMatch, true);
      assert.equal(doc.targets[target].reikaProvisionalCount, 0);

      if (target === "cursor") {
        assert.ok(fs.existsSync(path.join(sb.cwd, ".cursor", "rules", "xyn.mdc")));
      } else if (target === "copilot") {
        assert.ok(fs.existsSync(path.join(sb.cwd, ".github", "copilot-instructions.md")));
      } else if (target === "windsurf") {
        assert.ok(fs.existsSync(path.join(sb.cwd, ".windsurf", "rules", "xyn.md")));
      } else if (target === "opencode") {
        assert.ok(fs.existsSync(path.join(sb.cwd, "AGENTS.md")));
      }

      const un = uninstallTarget(target, { scope: "project", cwd: sb.cwd, home: sb.home, env });
      assert.equal(un.status, "UNINSTALLED");
      assert.deepEqual(un.retained, []);
    } finally {
      sb.cleanup();
    }
  }

  const sb = makeSandbox("xyn-copilot-scope-");
  try {
    assert.throws(
      () => resolveTargetRoot("copilot", { scope: "user", cwd: sb.cwd, home: sb.home, env: cleanEnv(sb) }),
      /project-scoped only/,
    );
  } finally {
    sb.cleanup();
  }
});

test("hard-protected user configs are NEVER overwritten even with --force", () => {
  const sb = makeSandbox("xyn-protect-");
  try {
    const env = cleanEnv(sb);

    // 1) Codex user config + credentials
    const codexDir = path.join(sb.home, ".codex");
    fs.mkdirSync(codexDir, { recursive: true });
    const cfgPath = path.join(codexDir, "config.toml");
    const authPath = path.join(codexDir, "auth.json");
    const cfgBytes = Buffer.from('model = "user-custom"\n', "utf8");
    const authBytes = Buffer.from('{"auth_mode":"test-user"}\n', "utf8");
    fs.writeFileSync(cfgPath, cfgBytes);
    fs.writeFileSync(authPath, authBytes);

    const codexRes = installTarget(REPO_ROOT, "codex", {
      scope: "user",
      cwd: sb.cwd,
      home: sb.home,
      env,
      force: true,
    });
    assert.equal(codexRes.status, "INSTALLED");
    assert.ok(codexRes.notices.some((n) => n.includes("Protected user file preserved")));
    assert.deepEqual(fs.readFileSync(cfgPath), cfgBytes);
    assert.deepEqual(fs.readFileSync(authPath), authBytes);
    assert.ok(fs.existsSync(path.join(codexDir, "config.xyn-example.toml")));

    // 2) Claude settings.json
    const claudeDir = path.join(sb.home, ".claude");
    fs.mkdirSync(claudeDir, { recursive: true });
    const settingsPath = path.join(claudeDir, "settings.json");
    const settingsBytes = Buffer.from('{"statusLine":{"type":"command"},"hasCompletedOnboarding":true}\n', "utf8");
    fs.writeFileSync(settingsPath, settingsBytes);

    const claudeRes = installTarget(REPO_ROOT, "claude-code", {
      scope: "user",
      cwd: sb.cwd,
      home: sb.home,
      env,
      force: true,
    });
    assert.equal(claudeRes.status, "INSTALLED");
    assert.deepEqual(fs.readFileSync(settingsPath), settingsBytes);
    assert.ok(fs.existsSync(path.join(claudeDir, "settings.xyn-example.json")));

    // 3) Hermes .env and config.yaml
    const hermesDir = path.join(sb.home, ".hermes");
    fs.mkdirSync(hermesDir, { recursive: true });
    const envPath = path.join(hermesDir, ".env");
    const yamlPath = path.join(hermesDir, "config.yaml");
    const envBytes = Buffer.from("BOT_MODE=user-local\n", "utf8");
    const yamlBytes = Buffer.from("provider: custom-local\n", "utf8");
    fs.writeFileSync(envPath, envBytes);
    fs.writeFileSync(yamlPath, yamlBytes);

    const hermesRes = installTarget(REPO_ROOT, "hermes", {
      scope: "user",
      cwd: sb.cwd,
      home: sb.home,
      env,
      force: true,
    });
    assert.equal(hermesRes.status, "INSTALLED");
    assert.deepEqual(fs.readFileSync(envPath), envBytes);
    assert.deepEqual(fs.readFileSync(yamlPath), yamlBytes);
    assert.ok(!fs.existsSync(path.join(sb.home, ".xyn-backup")));

    // Also preserve .env.local in Hermes and verify doctorRoot validity for all three
    const envLocalPath = path.join(hermesDir, ".env.local");
    const envLocalBytes = Buffer.from("LOCAL_OVERRIDE=keep\n", "utf8");
    fs.writeFileSync(envLocalPath, envLocalBytes);
    const hermesRe = installTarget(REPO_ROOT, "hermes", {
      scope: "user",
      cwd: sb.cwd,
      home: sb.home,
      env,
      force: true,
    });
    assert.equal(hermesRe.status, "ALREADY_INSTALLED");
    assert.deepEqual(fs.readFileSync(envLocalPath), envLocalBytes);

    const docHome = doctorRoot(sb.home, { canonicalGlossaryPath: CANONICAL_GLOSSARY });
    assert.equal(docHome.valid, true, JSON.stringify(docHome.targets));
    assert.equal(docHome.targets.codex.ok, true);
    assert.equal(docHome.targets["claude-code"].ok, true);
    const docHermes = doctorRoot(hermesDir, { canonicalGlossaryPath: CANONICAL_GLOSSARY });
    assert.equal(docHermes.valid, true, JSON.stringify(docHermes.targets));
    assert.equal(docHermes.targets.hermes.ok, true);

    for (const guarded of [
      "auth.json",
      "config.toml",
      ".claude/settings.json",
      ".env",
      ".env.local",
      "config.yaml",
      ".gemini/oauth_creds.json",
      "google_accounts.json",
      "jetski-standalone-oauth-token",
      "credentials.json",
      ".credentials.json",
    ]) {
      assert.equal(isProtectedUserFile(guarded), true, `Expected protected file: ${guarded}`);
    }

    // Uninstall leaves protected user files untouched and removes .xyn-example siblings
    uninstallTarget("codex", { scope: "user", cwd: sb.cwd, home: sb.home, env });
    assert.deepEqual(fs.readFileSync(cfgPath), cfgBytes);
    assert.deepEqual(fs.readFileSync(authPath), authBytes);
    assert.ok(!fs.existsSync(path.join(codexDir, "config.xyn-example.toml")));
  } finally {
    sb.cleanup();
  }
});

test("managed pointer append and refusal without --force behave safely", () => {
  const sb = makeSandbox("xyn-pointer-");
  try {
    const env = cleanEnv(sb);
    const agentsPath = path.join(sb.cwd, "AGENTS.md");
    const customAgents = Buffer.from("# Existing Project Rules\nKeep my instructions.\n", "utf8");
    fs.writeFileSync(agentsPath, customAgents);

    const res = installTarget(REPO_ROOT, "agents-md", {
      scope: "project",
      cwd: sb.cwd,
      home: sb.home,
      env,
    });
    assert.equal(res.status, "INSTALLED");
    const merged = fs.readFileSync(agentsPath, "utf8");
    assert.ok(merged.startsWith("# Existing Project Rules\nKeep my instructions.\n"));
    assert.ok(merged.includes("<!-- xyn-managed:start -->"));

    // Modify managed glossary -> refusal without --force
    const glossaryPath = path.join(sb.cwd, "GLOSSARY.md");
    fs.writeFileSync(glossaryPath, "# Edited\n", "utf8");
    assert.throws(
      () => installTarget(REPO_ROOT, "agents-md", { scope: "project", cwd: sb.cwd, home: sb.home, env }),
      InstallError,
    );

    // Uninstall preserves edited glossary while restoring pointer
    const un = uninstallTarget("agents-md", { scope: "project", cwd: sb.cwd, home: sb.home, env });
    assert.ok(un.retained.includes("GLOSSARY.md"));
    assert.deepEqual(fs.readFileSync(agentsPath), customAgents);
  } finally {
    sb.cleanup();
  }
});

test("CLI bin/xyn.mjs supports list, detect, --dry-run, --yes fallback, cursor lifecycle, and doctor", () => {
  const sb = makeSandbox("xyn-bin-");
  try {
    const env = cleanEnv(sb);

    const listRes = runCli(["list", "--json"], { cwd: sb.cwd, env });
    assert.equal(listRes.status, 0, listRes.stderr);
    const listed = JSON.parse(listRes.stdout);
    assert.deepEqual(listed, ALL_TARGETS);

    const detectRes = runCli(["detect", "--json"], { cwd: sb.cwd, env });
    assert.equal(detectRes.status, 0, detectRes.stderr);
    const detected = JSON.parse(detectRes.stdout);
    assert.equal(detected.length, 12);
    assert.ok(detected.every((r) => !r.detected));

    const dryRes = runCli(["install", "-t", "single-file", "--dry-run"], { cwd: sb.cwd, env });
    assert.equal(dryRes.status, 0, dryRes.stderr);
    assert.match(dryRes.stdout, /DRY_RUN single-file/);
    assert.ok(!fs.existsSync(path.join(sb.cwd, "XYN.md")));

    const yesRes = runCli(["install", "--yes", "--scope", "project"], { cwd: sb.cwd, env });
    assert.equal(yesRes.status, 0, yesRes.stderr);
    assert.match(yesRes.stdout, /INSTALLED agents-md/);

    const docRes = runCli(["doctor", "--scope", "project", "--json"], { cwd: sb.cwd, env });
    assert.equal(docRes.status, 0, docRes.stderr);
    const docJson = JSON.parse(docRes.stdout);
    assert.equal(docJson.valid, true);
    assert.equal(docJson.reports[0].targets["agents-md"].glossaryMatch, true);

    const unRes = runCli(["uninstall", "-t", "agents-md", "--scope", "project"], { cwd: sb.cwd, env });
    assert.equal(unRes.status, 0, unRes.stderr);
    assert.match(unRes.stdout, /UNINSTALLED agents-md/);
  } finally {
    sb.cleanup();
  }
});

test("co-installing Layer 2 adapters shares ownership cleanly and restores user AGENTS.md on final uninstall", () => {
  const sb = makeSandbox("xyn-coinstall-");
  try {
    const env = cleanEnv(sb);
    const agentsPath = path.join(sb.cwd, "AGENTS.md");
    const customAgents = Buffer.from("# Existing User Rules\nKeep intact.\n", "utf8");
    fs.writeFileSync(agentsPath, customAgents);

    const curRes = installTarget(REPO_ROOT, "cursor", { scope: "project", cwd: sb.cwd, home: sb.home, env });
    assert.equal(curRes.status, "INSTALLED");

    const copRes = installTarget(REPO_ROOT, "copilot", { scope: "project", cwd: sb.cwd, home: sb.home, env });
    assert.equal(copRes.status, "INSTALLED");

    const docBoth = doctorRoot(sb.cwd, { canonicalGlossaryPath: CANONICAL_GLOSSARY });
    assert.equal(docBoth.valid, true, JSON.stringify(docBoth.targets));
    assert.equal(docBoth.targets.cursor.ok, true);
    assert.equal(docBoth.targets.copilot.ok, true);
    assert.ok(fs.existsSync(path.join(sb.cwd, ".cursor", "rules", "xyn.mdc")));
    assert.ok(fs.existsSync(path.join(sb.cwd, ".github", "copilot-instructions.md")));

    const unCur = uninstallTarget("cursor", { scope: "project", cwd: sb.cwd, home: sb.home, env });
    assert.equal(unCur.status, "UNINSTALLED");
    assert.deepEqual(unCur.retained, []);
    assert.ok(!fs.existsSync(path.join(sb.cwd, ".cursor", "rules", "xyn.mdc")));
    assert.ok(fs.existsSync(path.join(sb.cwd, "GLOSSARY.md")));
    assert.ok(fs.existsSync(path.join(sb.cwd, ".agents", "skills", "xyn", "SKILL.md")));

    const docCop = doctorRoot(sb.cwd, { canonicalGlossaryPath: CANONICAL_GLOSSARY });
    assert.equal(docCop.valid, true, JSON.stringify(docCop.targets));
    assert.equal(docCop.targets.copilot.ok, true);

    const unCop = uninstallTarget("copilot", { scope: "project", cwd: sb.cwd, home: sb.home, env });
    assert.equal(unCop.status, "UNINSTALLED");
    assert.deepEqual(unCop.retained, []);
    assert.ok(!fs.existsSync(path.join(sb.cwd, ".github", "copilot-instructions.md")));
    assert.ok(!fs.existsSync(path.join(sb.cwd, "GLOSSARY.md")));
    assert.deepEqual(fs.readFileSync(agentsPath), customAgents);
  } finally {
    sb.cleanup();
  }
});

test("env overrides (CODEX_HOME, CLAUDE_CONFIG_DIR, GEMINI_CLI_HOME, HERMES_HOME) detect, install, doctor, and uninstall cleanly", () => {
  const sb = makeSandbox("xyn-env-overrides-");
  try {
    const codexHome = path.join(sb.base, "custom-codex");
    const claudeDir = path.join(sb.base, "custom-claude");
    const geminiHome = path.join(sb.base, "custom-gemini-home");
    const hermesHome = path.join(sb.base, "custom-hermes");

    fs.mkdirSync(codexHome, { recursive: true });
    fs.writeFileSync(path.join(codexHome, "config.toml"), 'model = "custom"\n', "utf8");

    fs.mkdirSync(claudeDir, { recursive: true });
    fs.writeFileSync(path.join(claudeDir, "settings.json"), '{"hasCompletedOnboarding":true}\n', "utf8");

    // Root-level GEMINI_CLI_HOME/settings.json without .gemini/ must NOT count as Gemini config
    fs.mkdirSync(geminiHome, { recursive: true });
    fs.writeFileSync(path.join(geminiHome, "settings.json"), '{"theme":"root-ignored"}\n', "utf8");

    const envBefore = cleanEnv(sb, {
      CODEX_HOME: codexHome,
      CLAUDE_CONFIG_DIR: claudeDir,
      GEMINI_CLI_HOME: geminiHome,
      HERMES_HOME: hermesHome,
    });
    const beforeRows = Object.fromEntries(
      detectPlatforms({ cwd: sb.cwd, home: sb.home, env: envBefore, pathEnv: sb.binDir }).map((r) => [r.target, r]),
    );
    assert.equal(beforeRows["gemini-cli"].detected, false);

    // Real official Gemini config lives at $GEMINI_CLI_HOME/.gemini/settings.json
    const geminiDotDir = path.join(geminiHome, ".gemini");
    fs.mkdirSync(geminiDotDir, { recursive: true });
    fs.writeFileSync(path.join(geminiDotDir, "settings.json"), '{"selectedAuthType":"oauth"}\n', "utf8");
    fs.mkdirSync(hermesHome, { recursive: true });
    fs.writeFileSync(path.join(hermesHome, "config.yaml"), "model: test\n", "utf8");

    const rows = Object.fromEntries(
      detectPlatforms({ cwd: sb.cwd, home: sb.home, env: envBefore, pathEnv: sb.binDir }).map((r) => [r.target, r]),
    );
    assert.equal(rows.codex.detected, true);
    assert.equal(rows.codex.resolvedRoot, path.resolve(codexHome));
    assert.equal(rows["claude-code"].detected, true);
    assert.equal(rows["claude-code"].resolvedRoot, path.resolve(claudeDir));
    assert.equal(rows["gemini-cli"].detected, true);
    assert.deepEqual(rows["gemini-cli"].configMarkers, ["settings.json"]);
    assert.equal(rows["gemini-cli"].resolvedRoot, path.resolve(geminiHome));
    assert.equal(rows.hermes.detected, true);
    assert.equal(rows.hermes.resolvedRoot, path.resolve(hermesHome));

    for (const [target, expectedRoot, markerRel] of [
      ["codex", codexHome, "AGENTS.md"],
      ["claude-code", claudeDir, "CLAUDE.md"],
      ["gemini-cli", geminiHome, ".gemini/GEMINI.md"],
      ["hermes", hermesHome, "GLOSSARY.md"],
    ]) {
      const ins = installTarget(REPO_ROOT, target, { scope: "user", cwd: sb.cwd, home: sb.home, env: envBefore });
      assert.equal(ins.status, "INSTALLED");
      assert.equal(ins.root, path.resolve(expectedRoot));
      assert.ok(fs.existsSync(path.join(ins.root, ...markerRel.split("/"))));
      const doc = doctorRoot(ins.root, { canonicalGlossaryPath: CANONICAL_GLOSSARY });
      assert.equal(doc.valid, true, `Doctor failed for ${target}: ${JSON.stringify(doc.targets)}`);
      const un = uninstallTarget(target, { scope: "user", cwd: sb.cwd, home: sb.home, env: envBefore });
      assert.equal(un.status, "UNINSTALLED");
      assert.deepEqual(un.retained, []);
    }
  } finally {
    sb.cleanup();
  }
});

test("CLI --all (user & project), --yes with overlapping binaries, and explicit conflict preflight behave cleanly", () => {
  // 1) --all --scope user installs 8 disjoint targets cleanly (codex + antigravity-cli no longer collide) and passes doctor
  {
    const sb = makeSandbox("xyn-all-user-");
    try {
      const env = cleanEnv(sb);
      const res = runCli(["install", "--all", "--scope", "user"], { cwd: sb.cwd, env });
      assert.equal(res.status, 0, `${res.stdout}\n${res.stderr}`);
      assert.match(res.stdout, /Skipped antigravity-ide/);
      assert.match(res.stdout, /Skipped copilot/);
      assert.match(res.stdout, /INSTALLED codex/);
      assert.match(res.stdout, /INSTALLED antigravity-cli/);
      assert.match(res.stdout, /INSTALLED opencode/);

      const doc = runCli(["doctor", "--scope", "user", "--json"], { cwd: sb.cwd, env });
      assert.equal(doc.status, 0, doc.stderr);
      const docJson = JSON.parse(doc.stdout);
      assert.equal(docJson.valid, true);
      const installedNames = docJson.reports.flatMap((r) => Object.keys(r.targets)).sort();
      assert.deepEqual(installedNames, [
        "antigravity-cli",
        "claude-code",
        "codex",
        "cursor",
        "gemini-cli",
        "hermes",
        "opencode",
        "windsurf",
      ]);
    } finally {
      sb.cleanup();
    }
  }

  // 2) --all --scope project installs 5 conflict-free universal adapters cleanly and passes doctor
  {
    const sb = makeSandbox("xyn-all-proj-");
    try {
      const env = cleanEnv(sb);
      const res = runCli(["install", "--all", "--scope", "project"], { cwd: sb.cwd, env });
      assert.equal(res.status, 0, `${res.stdout}\n${res.stderr}`);
      assert.match(res.stdout, /Skipped hermes/);
      assert.match(res.stdout, /Skipped codex/);

      const doc = runCli(["doctor", "--scope", "project", "--json"], { cwd: sb.cwd, env });
      assert.equal(doc.status, 0, doc.stderr);
      const docJson = JSON.parse(doc.stdout);
      assert.equal(docJson.valid, true);
      assert.deepEqual(
        Object.keys(docJson.reports[0].targets).sort(),
        ["agents-md", "copilot", "cursor", "opencode", "windsurf"],
      );
    } finally {
      sb.cleanup();
    }
  }

  // 3) --yes when codex + agy + antigravity-ide exist installs codex + antigravity-cli cleanly and skips conflicting antigravity-ide
  {
    const sb = makeSandbox("xyn-yes-overlap-");
    try {
      makeFakeExecutable(sb.binDir, "codex");
      makeFakeExecutable(sb.binDir, "agy");
      fs.mkdirSync(path.join(sb.home, ".gemini", "antigravity-ide"), { recursive: true });
      fs.writeFileSync(path.join(sb.home, ".gemini", "antigravity-ide", "browserOnboardingStatus.txt"), "done\n", "utf8");
      const env = cleanEnv(sb);
      const res = runCli(["install", "--yes"], { cwd: sb.cwd, env });
      assert.equal(res.status, 0, `${res.stdout}\n${res.stderr}`);
      assert.match(res.stdout, /INSTALLED codex/);
      assert.match(res.stdout, /INSTALLED antigravity-cli/);
      assert.match(res.stdout, /Skipped antigravity-ide/);
    } finally {
      sb.cleanup();
    }
  }

  // 4) Explicit conflicting -t antigravity-cli,antigravity-ide --scope user fails closed before writing ANY file
  {
    const sb = makeSandbox("xyn-explicit-conflict-");
    try {
      const env = cleanEnv(sb);
      const res = runCli(["install", "-t", "antigravity-cli,antigravity-ide", "--scope", "user"], { cwd: sb.cwd, env });
      assert.equal(res.status, 1);
      assert.match(res.stderr, /Conflicting targets/);
      assert.deepEqual(fs.readdirSync(sb.home), []);
    } finally {
      sb.cleanup();
    }
  }
});

test("re-installing migrates legacy protected-file ledger entries and isolates codex vs antigravity-cli user skills", () => {
  const sb = makeSandbox("xyn-legacy-migrate-");
  try {
    const env = cleanEnv(sb);
    // Simulate pre-8ce18ca user home with user-edited config.toml / settings.json tracked in legacy ledger
    // AND legacy codex .agents/skills/xyn/SKILL.md overwritten on disk
    fs.mkdirSync(path.join(sb.home, ".codex"), { recursive: true });
    fs.mkdirSync(path.join(sb.home, ".claude"), { recursive: true });
    fs.mkdirSync(path.join(sb.home, ".agents", "skills", "xyn"), { recursive: true });
    fs.mkdirSync(path.join(sb.home, ".xyn"), { recursive: true });

    const cfgBytes = Buffer.from('model = "user-kept"\n', "utf8");
    const settingsBytes = Buffer.from('{"hasCompletedOnboarding":true}\n', "utf8");
    fs.writeFileSync(path.join(sb.home, ".codex", "config.toml"), cfgBytes);
    fs.writeFileSync(path.join(sb.home, ".claude", "settings.json"), settingsBytes);
    fs.writeFileSync(path.join(sb.home, ".agents", "skills", "xyn", "SKILL.md"), "legacy-content\n", "utf8");

    const legacyLedger = {
      version: 1,
      owns_state_directory: true,
      targets: {
        codex: {
          capabilities: ".codex/CAPABILITIES.md",
          files: {
            ".codex/config.toml": { sha256: "0".repeat(64), marker: "xyn-managed" },
            ".agents/skills/xyn/SKILL.md": { sha256: "1".repeat(64), marker: "xyn-managed" },
          },
        },
        "claude-code": {
          capabilities: ".claude/CAPABILITIES.md",
          files: {
            ".claude/settings.json": { sha256: "2".repeat(64), marker: "xyn-managed" },
          },
        },
      },
    };
    fs.writeFileSync(path.join(sb.home, ".xyn", "installed.json"), JSON.stringify(legacyLedger, null, 2), "utf8");

    // Co-install codex, antigravity-cli, gemini-cli, claude-code in user scope
    const res = runCli(
      ["install", "-t", "codex,antigravity-cli,gemini-cli,claude-code", "--scope", "user", "--force"],
      { cwd: sb.cwd, env },
    );
    assert.equal(res.status, 0, `${res.stdout}\n${res.stderr}`);
    assert.deepEqual(fs.readFileSync(path.join(sb.home, ".codex", "config.toml")), cfgBytes);
    assert.deepEqual(fs.readFileSync(path.join(sb.home, ".claude", "settings.json")), settingsBytes);
    assert.ok(fs.existsSync(path.join(sb.home, ".codex", "config.xyn-example.toml")));
    assert.ok(fs.existsSync(path.join(sb.home, ".claude", "settings.xyn-example.json")));
    assert.ok(fs.existsSync(path.join(sb.home, ".codex", "skills", "xyn", "SKILL.md")));
    assert.ok(fs.existsSync(path.join(sb.home, ".agents", "skills", "xyn", "SKILL.md")));

    // doctor --scope user must pass cleanly with zero hash mismatches
    const doc = runCli(["doctor", "--scope", "user", "--json"], { cwd: sb.cwd, env });
    assert.equal(doc.status, 0, `${doc.stdout}\n${doc.stderr}`);
    const docJson = JSON.parse(doc.stdout);
    assert.equal(docJson.valid, true, JSON.stringify(docJson.reports));
    const ledgerAfter = JSON.parse(fs.readFileSync(path.join(sb.home, ".xyn", "installed.json"), "utf8"));
    assert.equal(ledgerAfter.targets.codex.files[".codex/config.toml"], undefined);
    assert.equal(ledgerAfter.targets.codex.files[".agents/skills/xyn/SKILL.md"], undefined);
    assert.equal(ledgerAfter.targets["claude-code"].files[".claude/settings.json"], undefined);
  } finally {
    sb.cleanup();
  }
});
