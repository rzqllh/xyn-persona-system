import fs from "node:fs";
import path from "node:path";

const PLUGIN_SRC = "integrations/hermes/plugin/xyn-orchestrator";
const BUNDLE_REL = ".xyn-resources/hermes";
const RUNTIME_FILES = [
  "core/__init__.py",
  "core/hermes_transport.py",
  "core/governance/governance.json",
  "personas/registry.json",
  "xyn/__init__.py",
  "xyn/competencies.py",
  "xyn/state.py",
];
const RUNTIME_PY_MODULES = ["evidence", "governance", "qa", "routing"];
const PLUGIN_FILES = [
  "plugin.yaml",
  "__init__.py",
  "xyn_bridge.py",
  "owner-allowlist.example.json",
];
const FORBIDDEN_HERMES_SECRETS = new Set([".env", ".env.local", "config.yaml"]);

function walkFiles(dirPath, baseRel = "") {
  const entries = fs.readdirSync(dirPath, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name));
  const out = [];
  for (const entry of entries) {
    if (entry.name === "__pycache__" || entry.name.endsWith(".pyc")) continue;
    const full = path.join(dirPath, entry.name);
    const rel = baseRel ? `${baseRel}/${entry.name}` : entry.name;
    if (entry.isSymbolicLink()) {
      throw new Error(`Symbolic link unsupported in package source: ${full}`);
    }
    if (entry.isDirectory()) {
      out.push(...walkFiles(full, rel));
    } else if (entry.isFile()) {
      out.push({ rel, full });
    }
  }
  return out;
}

/**
 * Stage the detached Hermes xyn-orchestrator plugin payload strictly in memory.
 * Returns Map<relativePathInsidePlugin, Buffer>.
 */
export function stageHermesPluginEntries(repoRoot) {
  const root = path.resolve(repoRoot);
  const sources = new Map();

  for (const name of PLUGIN_FILES) {
    sources.set(name, path.join(root, PLUGIN_SRC, name));
  }
  for (const rel of RUNTIME_FILES) {
    sources.set(`_runtime/${rel}`, path.join(root, rel));
  }
  for (const mod of RUNTIME_PY_MODULES) {
    const modDir = path.join(root, "core", mod);
    const pyFiles = fs.readdirSync(modDir).filter((n) => n.endsWith(".py")).sort();
    for (const py of pyFiles) {
      sources.set(`_runtime/core/${mod}/${py}`, path.join(modDir, py));
    }
  }

  const distHermes = path.join(root, "dist", "hermes");
  const bundleDir = path.join(distHermes, ".xyn-resources", "hermes");
  if (!fs.existsSync(bundleDir) || !fs.statSync(bundleDir).isDirectory()) {
    throw new Error(`Missing Hermes competency bundle at ${bundleDir}; build adapters first.`);
  }
  for (const { rel, full } of walkFiles(bundleDir, BUNDLE_REL)) {
    sources.set(rel, full);
  }

  for (let i = 1; i <= 21; i += 1) {
    const id = `XYN-${String(i).padStart(2, "0")}`;
    const entryKey = `${BUNDLE_REL}/${id}/SKILL.md`;
    if (!sources.has(entryKey)) {
      throw new Error(`Missing generated Hermes competency entry: ${entryKey}; build adapters first.`);
    }
  }

  const glossaryPath = path.join(distHermes, "GLOSSARY.md");
  if (!fs.existsSync(glossaryPath) || !fs.statSync(glossaryPath).isFile()) {
    throw new Error(`Missing generated Hermes glossary: ${glossaryPath}; build adapters first.`);
  }
  sources.set("GLOSSARY.md", glossaryPath);

  const payload = new Map();
  for (const [rel, src] of sources.entries()) {
    if (!fs.existsSync(src) || !fs.statSync(src).isFile()) {
      throw new Error(`Missing gateway package file: ${src}`);
    }
    payload.set(rel, fs.readFileSync(src));
  }
  return payload;
}

/**
 * Build the complete safe-install payload for Hermes (~/.hermes or --dest sandbox).
 * Never writes .env or config.yaml.
 */
export function buildHermesPayload(repoRoot) {
  const root = path.resolve(repoRoot);
  const distHermes = path.join(root, "dist", "hermes");
  if (!fs.existsSync(distHermes) || !fs.statSync(distHermes).isDirectory()) {
    throw new Error(`Distribution target not found: ${distHermes}`);
  }

  const files = new Map();
  for (const { rel, full } of walkFiles(distHermes)) {
    const base = path.posix.basename(rel).toLowerCase();
    if (FORBIDDEN_HERMES_SECRETS.has(base)) continue;
    files.set(rel, fs.readFileSync(full));
  }

  const pluginEntries = stageHermesPluginEntries(root);
  for (const [rel, data] of pluginEntries.entries()) {
    const base = path.posix.basename(rel).toLowerCase();
    if (FORBIDDEN_HERMES_SECRETS.has(base)) continue;
    files.set(`plugins/xyn-orchestrator/${rel}`, data);
  }

  return {
    files,
    capabilitiesPath: "CAPABILITIES.md",
    pointerPaths: new Set(),
  };
}
