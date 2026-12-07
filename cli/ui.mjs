import readline from "node:readline/promises";
import { stdin as input, stdout as output } from "node:process";
import { ALL_TARGETS, TARGET_META, resolveTargetRoot } from "./targets.mjs";

const useColor = Boolean(output.isTTY && !process.env.NO_COLOR);
const c = {
  bold: (s) => (useColor ? `\x1b[1m${s}\x1b[0m` : s),
  dim: (s) => (useColor ? `\x1b[2m${s}\x1b[0m` : s),
  green: (s) => (useColor ? `\x1b[32m${s}\x1b[0m` : s),
  cyan: (s) => (useColor ? `\x1b[36m${s}\x1b[0m` : s),
  yellow: (s) => (useColor ? `\x1b[33m${s}\x1b[0m` : s),
};

export function printDetectTable(rows) {
  console.log(c.bold("XYN Official Platform Detection (Read-Only)\n"));
  for (const row of rows) {
    const tag = row.detected ? c.green("DETECTED") : row.universal ? c.cyan("UNIVERSAL") : c.dim("ABSENT  ");
    const cliStr = row.cliFound ? `cli=${row.cliPath}` : "cli=not-in-PATH";
    const cfgStr = row.configMarkers.length ? `cfg=${row.configMarkers.join(",")}` : "cfg=none";
    console.log(
      `  [${tag}] ${row.target.padEnd(16)} (${row.layer.padEnd(9)}) | ${row.statusLabel} | ${cliStr} | ${cfgStr} | root=${row.resolvedRoot}`
    );
  }
}

export function printTargetList() {
  console.log(c.bold("XYN Supported Official Targets (Atomic 21-Persona Pack)\n"));
  console.log(c.cyan("Layer 1 — Native Specialized Targets:"));
  for (const t of ALL_TARGETS.filter((k) => TARGET_META[k].layer === "native")) {
    console.log(`  - ${t.padEnd(16)} ${TARGET_META[t].description}`);
  }
  console.log(c.cyan("\nLayer 2 — Universal / Thin-Adapter Targets:"));
  for (const t of ALL_TARGETS.filter((k) => TARGET_META[k].layer === "universal")) {
    console.log(`  - ${t.padEnd(16)} ${TARGET_META[t].description}`);
  }
}

export async function runInteractiveWizard({ detectedRows, cwd, home, env }) {
  if (!input.isTTY || !output.isTTY) {
    throw new Error("Interactive prompt requires a TTY. Pass --target <list> or --yes for non-interactive install.");
  }

  const rl = readline.createInterface({ input, output });
  try {
    console.log(c.bold("\nXYN Persona Agent System — Universal Installer (21 Personas Atomic)\n"));
    const selected = new Set(detectedRows.filter((r) => r.detected).map((r) => r.target));
    if (selected.size === 0) {
      selected.add("agents-md");
    }

    const renderList = () => {
      console.log(c.cyan("Available official platforms:"));
      detectedRows.forEach((row, idx) => {
        const mark = selected.has(row.target) ? c.green("[x]") : "[ ]";
        const hint = row.detected ? c.green(` (${row.statusLabel})`) : row.universal ? c.dim(" (universal)") : "";
        console.log(`  ${String(idx + 1).padStart(2)}. ${mark} ${row.target.padEnd(16)} ${row.name}${hint}`);
      });
    };

    renderList();
    const toggleAns = await rl.question("\nEnter numbers or target names to toggle (comma-separated), or press Enter to accept: ");
    if (toggleAns.trim()) {
      for (const tok of toggleAns.split(",").map((s) => s.trim()).filter(Boolean)) {
        const num = Number(tok);
        const match = Number.isInteger(num) && num >= 1 && num <= detectedRows.length
          ? detectedRows[num - 1].target
          : ALL_TARGETS.includes(tok) ? tok : null;
        if (match) {
          if (selected.has(match)) selected.delete(match);
          else selected.add(match);
        }
      }
    }

    if (selected.size === 0) {
      console.log(c.yellow("No targets selected. Aborting."));
      return null;
    }

    const scopeAns = await rl.question("Install scope — [u]ser (global) or [p]roject (cwd) [u/p, default=u]: ");
    const scope = scopeAns.trim().toLowerCase().startsWith("p") ? "project" : "user";

    console.log(c.cyan("\nInstall plan (protected user configs/auth files are never overwritten):"));
    const finalTargets = [...selected];
    for (const t of finalTargets) {
      const effectiveScope = t === "copilot" ? "project" : scope;
      const root = resolveTargetRoot(t, { scope: effectiveScope, cwd, home, env });
      console.log(`  -> ${t.padEnd(16)} scope=${effectiveScope.padEnd(7)} dest=${root}`);
    }

    const confirmAns = await rl.question("\nProceed with installation? [Y/n]: ");
    if (confirmAns.trim().toLowerCase() === "n") {
      console.log("Cancelled.");
      return null;
    }

    return { targets: finalTargets, scope };
  } finally {
    rl.close();
  }
}
