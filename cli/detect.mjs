import fs from "node:fs";
import path from "node:path";
import { ALL_TARGETS, TARGET_META, resolveTargetRoot } from "./targets.mjs";

function existsFile(p) {
  try {
    return fs.statSync(p).isFile();
  } catch {
    return false;
  }
}

function existsDir(p) {
  try {
    return fs.statSync(p).isDirectory();
  } catch {
    return false;
  }
}

function readJsonObject(p) {
  try {
    const raw = fs.readFileSync(p, "utf8");
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? parsed : null;
  } catch {
    return null;
  }
}

function isNonXynSettingsJson(p) {
  const obj = readJsonObject(p);
  if (!obj) return false;
  const keys = Object.keys(obj);
  if (keys.length === 0) return false;
  if (keys.some((k) => k !== "env")) return true;
  if (!obj.env || typeof obj.env !== "object" || Array.isArray(obj.env)) return false;
  const envKeys = Object.keys(obj.env);
  if (envKeys.length === 0) return false;
  return envKeys.some((k) => k !== "CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH");
}

export function findInPath(binName, { pathEnv = process.env.PATH || "", platform = process.platform, pathext = process.env.PATHEXT || ".COM;.EXE;.BAT;.CMD;.PS1" } = {}) {
  if (!pathEnv) return null;
  const dirs = pathEnv.split(path.delimiter).filter(Boolean);
  const exts = platform === "win32"
    ? ["", ...pathext.split(";").filter(Boolean)]
    : [""];

  for (const dir of dirs) {
    for (const ext of exts) {
      const candidate = path.join(dir, `${binName}${ext}`);
      try {
        const st = fs.statSync(candidate);
        if (!st.isFile()) continue;
        if (platform !== "win32") {
          fs.accessSync(candidate, fs.constants.X_OK);
        }
        return candidate;
      } catch {
        // continue
      }
    }
  }
  return null;
}

function osAppConfigDir(appName, { home, env = process.env, platform = process.platform }) {
  if (platform === "win32") {
    const appData = env.APPDATA || path.join(home, "AppData", "Roaming");
    return path.join(appData, appName);
  }
  if (platform === "darwin") {
    return path.join(home, "Library", "Application Support", appName);
  }
  const xdg = env.XDG_CONFIG_HOME || path.join(home, ".config");
  return path.join(xdg, appName);
}

export function detectPlatforms({
  cwd = process.cwd(),
  home = process.env.HOME || process.env.USERPROFILE || "",
  env = process.env,
  pathEnv = env.PATH || "",
  platform = process.platform,
} = {}) {
  const results = [];
  const pathOpts = { pathEnv, platform, pathext: env.PATHEXT || ".COM;.EXE;.BAT;.CMD;.PS1" };

  for (const target of ALL_TARGETS) {
    const meta = TARGET_META[target];
    let cliPath = null;
    const markers = [];
    let detected = false;
    let universal = false;

    if (target === "codex") {
      cliPath = findInPath("codex", pathOpts);
      const codexDir = env.CODEX_HOME && env.CODEX_HOME.trim()
        ? path.resolve(env.CODEX_HOME)
        : path.join(home, ".codex");
      if (existsFile(path.join(codexDir, "config.toml"))) markers.push("config.toml");
      if (existsFile(path.join(codexDir, "auth.json"))) markers.push("auth.json");
      detected = Boolean(cliPath || markers.length > 0);
    } else if (target === "claude-code") {
      cliPath = findInPath("claude", pathOpts);
      const claudeDir = env.CLAUDE_CONFIG_DIR && env.CLAUDE_CONFIG_DIR.trim()
        ? path.resolve(env.CLAUDE_CONFIG_DIR)
        : path.join(home, ".claude");
      if (existsFile(path.join(claudeDir, ".credentials.json"))) markers.push(".credentials.json");
      if (isNonXynSettingsJson(path.join(claudeDir, "settings.json"))) markers.push("settings.json");
      detected = Boolean(cliPath || markers.length > 0);
    } else if (target === "gemini-cli") {
      cliPath = findInPath("gemini", pathOpts);
      const geminiBase = env.GEMINI_CLI_HOME && env.GEMINI_CLI_HOME.trim()
        ? path.resolve(env.GEMINI_CLI_HOME)
        : home;
      const geminiDir = path.join(geminiBase, ".gemini");
      if (existsFile(path.join(geminiDir, "oauth_creds.json"))) markers.push("oauth_creds.json");
      const gs = readJsonObject(path.join(geminiDir, "settings.json"));
      if (gs && Object.keys(gs).length > 0) markers.push("settings.json");
      detected = Boolean(cliPath || markers.length > 0);
    } else if (target === "antigravity-cli") {
      cliPath = findInPath("agy", pathOpts);
      const agyCliDir = path.join(home, ".gemini", "antigravity-cli");
      if (existsFile(path.join(agyCliDir, "cli.log"))) markers.push("cli.log");
      if (existsDir(path.join(agyCliDir, "bin"))) markers.push("bin/");
      detected = Boolean(cliPath || markers.length > 0);
    } else if (target === "antigravity-ide") {
      cliPath = findInPath("antigravity", pathOpts);
      const agyIdeDir = path.join(home, ".gemini", "antigravity-ide");
      if (existsFile(path.join(agyIdeDir, "browserOnboardingStatus.txt"))) markers.push("browserOnboardingStatus.txt");
      if (existsDir(path.join(agyIdeDir, "code_tracker"))) markers.push("code_tracker/");
      const osIdeCfg = osAppConfigDir("Antigravity", { home, env, platform });
      if (existsFile(path.join(osIdeCfg, "User", "settings.json"))) markers.push("Antigravity/User/settings.json");
      detected = Boolean(cliPath || markers.length > 0);
    } else if (target === "hermes") {
      cliPath = findInPath("hermes", pathOpts);
      const hermesDir = env.HERMES_HOME && env.HERMES_HOME.trim()
        ? path.resolve(env.HERMES_HOME)
        : path.join(home, ".hermes");
      if (existsFile(path.join(hermesDir, "config.yaml"))) markers.push("config.yaml");
      detected = Boolean(cliPath || markers.length > 0);
    } else if (target === "cursor") {
      cliPath = findInPath("cursor", pathOpts);
      const cursorUser = path.join(home, ".cursor");
      if (existsDir(path.join(cursorUser, "rules"))) markers.push(".cursor/rules/");
      const osCursor = osAppConfigDir("Cursor", { home, env, platform });
      if (existsFile(path.join(osCursor, "User", "settings.json"))) markers.push("Cursor/User/settings.json");
      detected = Boolean(cliPath || markers.length > 0);
    } else if (target === "windsurf") {
      cliPath = findInPath("windsurf", pathOpts);
      const wsDir = path.join(home, ".codeium", "windsurf");
      if (existsDir(path.join(wsDir, "rules"))) markers.push("windsurf/rules/");
      if (existsDir(path.join(wsDir, "memories"))) markers.push("windsurf/memories/");
      const osWs = osAppConfigDir("Windsurf", { home, env, platform });
      if (existsFile(path.join(osWs, "User", "settings.json"))) markers.push("Windsurf/User/settings.json");
      detected = Boolean(cliPath || markers.length > 0);
    } else if (target === "opencode") {
      cliPath = findInPath("opencode", pathOpts);
      const ocDir = path.join(home, ".config", "opencode");
      if (existsFile(path.join(ocDir, "opencode.json"))) markers.push("opencode.json");
      detected = Boolean(cliPath || markers.length > 0);
    } else if (target === "copilot") {
      if (existsDir(path.join(cwd, ".git")) && existsDir(path.join(cwd, ".github"))) {
        markers.push(".git + .github/");
        detected = true;
      }
    } else if (target === "agents-md" || target === "single-file") {
      universal = true;
    }

    const defaultScope = target === "copilot" ? "project" : "user";
    let resolvedRoot = cwd;
    try {
      resolvedRoot = resolveTargetRoot(target, { scope: defaultScope, cwd, home, env });
    } catch {
      resolvedRoot = cwd;
    }

    let statusLabel = "not-detected";
    if (universal) {
      statusLabel = "available (universal)";
    } else if (cliPath && markers.length > 0) {
      statusLabel = "detected (cli + config)";
    } else if (cliPath) {
      statusLabel = "detected (cli in PATH)";
    } else if (markers.length > 0) {
      statusLabel = "detected (config-only; CLI not in PATH)";
    }

    results.push({
      target,
      layer: meta.layer,
      name: meta.name,
      detected,
      universal,
      cliFound: Boolean(cliPath),
      cliPath,
      configMarkers: markers,
      statusLabel,
      defaultScope,
      resolvedRoot,
    });
  }

  return results;
}
