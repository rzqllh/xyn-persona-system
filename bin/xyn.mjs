#!/usr/bin/env node
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { detectPlatforms } from "../cli/detect.mjs";
import { InstallError, copyToClipboard, doctorRoot, installTarget, partitionCompatibleTargets, uninstallTarget } from "../cli/install.mjs";
import { ALL_TARGETS, LAYER_1_TARGETS, LAYER_2_TARGETS, resolveTargetRoot } from "../cli/targets.mjs";
import { printDetectTable, printTargetList, runInteractiveWizard } from "../cli/ui.mjs";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, "..");

function printHelp() {
  console.log(`xyn-personas — Universal Zero-Dependency Installer for XYN (21 Personas Atomic)

Usage:
  npx github:rzqllh/xyn-persona-system [command] [options]

Commands:
  install     Install XYN 21-persona pack (default)
  detect      Auto-detect installed official AI platforms (read-only)
  list        List all 12 official supported targets (Layer 1 Native + Layer 2 Universal)
  doctor      Verify SHA-256 integrity, GLOSSARY.md parity, and zero PROVISIONAL status
  uninstall   Remove XYN-managed files and blocks safely (preserves user configs)
  help        Show this help text

Options:
  -t, --target <list>   Comma-separated targets (e.g. codex,cursor,hermes)
  -s, --scope <scope>   Install scope: user | project (default: user for --yes/--all; project for explicit -t; interactive prompts)
      --dest <dir>      Explicit install root (for Hermes or custom sandbox)
  -y, --yes             Non-interactive install of auto-detected platforms (fallback: agents-md)
  -a, --all             Install all conflict-free official targets for chosen scope (reports skipped shared-root overlays)
      --dry-run         Preview install plan without writing files
      --force           Overwrite unmanaged non-protected files (protected user configs stay untouched)
      --clipboard       Copy single-file XYN.md to OS clipboard when installing single-file
      --json            Emit JSON output for detect / list / doctor
  -v, --version         Print version
  -h, --help            Show help
`);
}

function parseTargetsArg(raw) {
  if (!raw) return null;
  const list = raw.split(",").map((s) => s.trim()).filter(Boolean);
  for (const t of list) {
    if (!ALL_TARGETS.includes(t)) {
      throw new InstallError(`Unknown target: ${t}. Run 'xyn list' for supported targets.`);
    }
  }
  return [...new Set(list)];
}

async function main() {
  const pkg = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, "package.json"), "utf8"));
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: {
      target: { type: "string", short: "t" },
      scope: { type: "string", short: "s" },
      dest: { type: "string" },
      yes: { type: "boolean", short: "y", default: false },
      all: { type: "boolean", short: "a", default: false },
      "dry-run": { type: "boolean", default: false },
      force: { type: "boolean", default: false },
      clipboard: { type: "boolean", default: false },
      json: { type: "boolean", default: false },
      version: { type: "boolean", short: "v", default: false },
      help: { type: "boolean", short: "h", default: false },
    },
  });

  if (values.version) {
    console.log(pkg.version);
    return 0;
  }

  const command = positionals[0] && !positionals[0].startsWith("-") ? positionals[0] : "install";
  if (values.help || command === "help") {
    printHelp();
    return 0;
  }

  const cwd = process.cwd();
  const home = process.env.HOME || process.env.USERPROFILE || os.homedir();
  const env = process.env;

  if (command === "list") {
    if (values.json) {
      console.log(JSON.stringify(ALL_TARGETS, null, 2));
    } else {
      printTargetList();
    }
    return 0;
  }

  if (command === "detect") {
    const rows = detectPlatforms({ cwd, home, env });
    if (values.json) {
      console.log(JSON.stringify(rows, null, 2));
    } else {
      printDetectTable(rows);
    }
    return 0;
  }

  const scope = values.scope || "project";
  if (scope !== "project" && scope !== "user") {
    throw new InstallError(`Invalid scope: ${scope}. Expected 'project' or 'user'.`);
  }

  if (command === "doctor") {
    const roots = [];
    if (values.dest) {
      roots.push(path.resolve(values.dest));
    } else {
      const seen = new Set();
      const addRoot = (r) => {
        const key = process.platform === "win32" ? r.toLowerCase() : r;
        if (!seen.has(key)) {
          seen.add(key);
          roots.push(r);
        }
      };
      if (!values.scope || values.scope === "project") addRoot(path.resolve(cwd));
      if (!values.scope || values.scope === "user") {
        for (const t of ALL_TARGETS) {
          if (t === "copilot") continue;
          try {
            addRoot(resolveTargetRoot(t, { scope: "user", cwd, home, env }));
          } catch {
            // skip
          }
        }
      }
    }

    const glossaryPath = path.join(REPO_ROOT, "docs", "GLOSSARY.md");
    const reports = roots.map((r) => doctorRoot(r, { canonicalGlossaryPath: glossaryPath }));
    const allValid = reports.every((r) => r.valid);

    if (values.json) {
      console.log(JSON.stringify({ valid: allValid, reports }, null, 2));
    } else {
      for (const rep of reports) {
        if (!rep.installed) continue;
        for (const [t, info] of Object.entries(rep.targets)) {
          const state = info.ok ? "integrity OK" : "integrity ERROR";
          console.log(`${rep.root} [${t}]: ${state} (${info.fileCount} files, glossaryMatch=${info.glossaryMatch}, reikaProvisional=${info.reikaProvisionalCount})`);
          for (const err of info.errors) {
            console.log(`  - ${err}`);
          }
        }
      }
      if (!reports.some((r) => r.installed)) {
        console.log("No XYN targets installed in inspected roots.");
      }
    }
    return allValid ? 0 : 1;
  }

  if (command === "uninstall") {
    const targets = parseTargetsArg(values.target);
    if (!targets || targets.length === 0) {
      throw new InstallError("uninstall requires --target <target[,target2]>");
    }
    for (const t of targets) {
      const effectiveScope = t === "copilot" ? "project" : scope;
      const res = uninstallTarget(t, { scope: effectiveScope, cwd, home, env, dest: values.dest || null });
      console.log(`${res.status} ${res.target} from ${res.root} (${res.removed} removed, ${res.retained.length} retained)`);
    }
    return 0;
  }

  if (command !== "install") {
    throw new InstallError(`Unknown command: ${command}`);
  }

  let targets = parseTargetsArg(values.target);
  let effectiveScope = values.scope || null;
  let explicitSelection = Boolean(targets);
  const preSkipped = [];

  if (!targets) {
    const detected = detectPlatforms({ cwd, home, env });
    if (values.all) {
      effectiveScope = effectiveScope || "user";
      if (effectiveScope === "user" && !values.dest) {
        targets = ALL_TARGETS.filter((t) => t !== "copilot" && t !== "single-file");
        preSkipped.push("Skipped copilot (project-scoped only; install with -t copilot --scope project)");
        preSkipped.push("Skipped single-file (manual/clipboard bundle; install explicitly with -t single-file)");
      } else {
        targets = [
          ...LAYER_2_TARGETS.filter((t) => t !== "single-file"),
          ...LAYER_1_TARGETS.filter((t) => values.dest || t !== "hermes"),
          "single-file",
        ];
        if (!values.dest && effectiveScope === "project") {
          preSkipped.push("Skipped hermes (user/dest-scoped only; install with -t hermes --scope user or --dest <dir>)");
        }
      }
    } else if (values.yes) {
      effectiveScope = effectiveScope || "user";
      targets = detected
        .filter((r) => r.detected && (effectiveScope !== "user" || values.dest || r.target !== "copilot"))
        .map((r) => r.target);
      if (targets.length === 0) targets = ["agents-md"];
    } else {
      const wizard = await runInteractiveWizard({ detectedRows: detected, cwd, home, env });
      if (!wizard) return 0;
      targets = wizard.targets;
      effectiveScope = effectiveScope || wizard.scope;
      explicitSelection = true;
    }
  }

  const finalScope = effectiveScope || "project";
  const { selected, skipped } = partitionCompatibleTargets(REPO_ROOT, targets, {
    scope: finalScope,
    cwd,
    home,
    env,
    dest: values.dest || null,
  });
  if (explicitSelection && skipped.length > 0) {
    const details = skipped
      .map((s) => (s.reason ? `${s.target}: ${s.reason}` : `${s.target} conflicts with ${s.conflictWith} on ${s.conflictPath}`))
      .join("; ");
    throw new InstallError(
      `Conflicting targets for scope '${finalScope}': ${details}. Install into separate roots (--dest) or separate scopes.`,
    );
  }
  for (const msg of preSkipped) {
    console.log(msg);
  }
  for (const s of skipped) {
    if (s.reason) {
      console.log(`Skipped ${s.target} (${s.reason})`);
    } else {
      console.log(`Skipped ${s.target} (conflicts with ${s.conflictWith} on ${s.conflictPath}; install explicitly with -t ${s.target} or --dest <dir>)`);
    }
  }
  targets = selected;

  for (const t of targets) {
    const tScope = t === "copilot" && !values.dest ? "project" : finalScope;
    const res = installTarget(REPO_ROOT, t, {
      scope: tScope,
      cwd,
      home,
      env,
      dest: values.dest || null,
      dryRun: Boolean(values["dry-run"]),
      force: Boolean(values.force),
    });
    for (const notice of res.notices) {
      console.log(`  ${notice}`);
    }
    console.log(`${res.status} ${res.target} -> ${res.root} (${res.fileCount} files, ${res.changeCount} changes)`);
    if (t === "single-file" && values.clipboard && !values["dry-run"]) {
      const xynText = fs.readFileSync(path.join(REPO_ROOT, "dist", "single-file", "XYN.md"), "utf8");
      const clipRes = copyToClipboard(xynText);
      if (clipRes.copied) {
        console.log(`Copied dist/single-file/XYN.md to clipboard (${clipRes.tool})`);
      } else {
        console.log("Clipboard utility unavailable; read dist/single-file/XYN.md directly.");
      }
    }
  }
  return 0;
}

main()
  .then((code) => process.exit(code))
  .catch((err) => {
    if (err instanceof InstallError) {
      console.error(`xyn: ${err.message}`);
      process.exit(1);
    }
    console.error(`xyn: ${err && err.message ? err.message : String(err)}`);
    process.exit(1);
  });
