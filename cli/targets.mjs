import fs from "node:fs";
import path from "node:path";
import { buildHermesPayload } from "./hermes.mjs";

export const LAYER_1_TARGETS = [
  "codex",
  "claude-code",
  "gemini-cli",
  "antigravity-cli",
  "antigravity-ide",
  "hermes",
];

export const LAYER_2_TARGETS = [
  "agents-md",
  "cursor",
  "copilot",
  "windsurf",
  "opencode",
  "single-file",
];

export const ALL_TARGETS = [...LAYER_1_TARGETS, ...LAYER_2_TARGETS];

export const TARGET_META = {
  codex: {
    layer: "native",
    name: "OpenAI Codex CLI",
    description: "Official OpenAI Codex CLI (AGENTS.md, .codex/agents, skills, GLOSSARY.md)",
  },
  "claude-code": {
    layer: "native",
    name: "Claude Code",
    description: "Official Anthropic Claude Code (CLAUDE.md, .claude/agents, skills, GLOSSARY.md)",
  },
  "gemini-cli": {
    layer: "native",
    name: "Gemini CLI",
    description: "Official Google Gemini CLI (GEMINI.md, XYN.md, skills, GLOSSARY.md)",
  },
  "antigravity-cli": {
    layer: "native",
    name: "Antigravity CLI",
    description: "Official Antigravity CLI (.agents/agents, skills, GLOSSARY.md)",
  },
  "antigravity-ide": {
    layer: "native",
    name: "Antigravity IDE",
    description: "Official Antigravity IDE (.agents/rules, skills, GLOSSARY.md)",
  },
  hermes: {
    layer: "native",
    name: "Hermes Agent",
    description: "Official Hermes Agent (profiles/, GLOSSARY.md, plugins/xyn-orchestrator/)",
  },
  "agents-md": {
    layer: "universal",
    name: "AGENTS.md (Universal)",
    description: "Universal AGENTS.md + .agents/ + GLOSSARY.md standard",
  },
  cursor: {
    layer: "universal",
    name: "Cursor",
    description: "Cursor thin rule adapter (.cursor/rules/xyn.mdc) + universal .agents/ & GLOSSARY.md",
  },
  copilot: {
    layer: "universal",
    name: "GitHub Copilot",
    description: "Copilot managed block (.github/copilot-instructions.md) + universal .agents/ & GLOSSARY.md",
  },
  windsurf: {
    layer: "universal",
    name: "Windsurf",
    description: "Windsurf thin rule adapter (.windsurf/rules/xyn.md) + universal .agents/ & GLOSSARY.md",
  },
  opencode: {
    layer: "universal",
    name: "OpenCode",
    description: "OpenCode AGENTS.md + universal .agents/ + GLOSSARY.md",
  },
  "single-file": {
    layer: "universal",
    name: "Single-File Bundle",
    description: "Self-contained XYN.md + GLOSSARY.md for web chat or clipboard paste",
  },
};

function walkFiles(dirPath, baseRel = "") {
  const entries = fs.readdirSync(dirPath, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name));
  const out = [];
  for (const entry of entries) {
    if (entry.name === "__pycache__" || entry.name.endsWith(".pyc")) continue;
    const full = path.join(dirPath, entry.name);
    const rel = baseRel ? `${baseRel}/${entry.name}` : entry.name;
    if (entry.isSymbolicLink()) {
      throw new Error(`Symbolic link unsupported in dist: ${full}`);
    }
    if (entry.isDirectory()) {
      out.push(...walkFiles(full, rel));
    } else if (entry.isFile()) {
      out.push({ rel, full });
    }
  }
  return out;
}

function mapDistDestination(target, scope, relPath, env = process.env) {
  const slash = relPath.indexOf("/");
  const first = slash === -1 ? relPath : relPath.slice(0, slash);
  if (first === ".xyn-resources") return relPath;

  if (target === "codex") {
    if (scope === "user" && env.CODEX_HOME && env.CODEX_HOME.trim()) {
      return relPath;
    }
    if (scope === "project" && first === "skills") return `.agents/${relPath}`;
    if (scope === "user" || first === "agents" || first === "config.toml") {
      return `.codex/${relPath}`;
    }
    return relPath;
  }
  if (target === "claude-code") {
    if (scope === "user" && env.CLAUDE_CONFIG_DIR && env.CLAUDE_CONFIG_DIR.trim()) {
      return relPath.startsWith(".claude/") ? relPath.slice(".claude/".length) : relPath;
    }
    if (scope === "user" && first !== ".claude") return `.claude/${relPath}`;
    return relPath;
  }
  if (target === "gemini-cli") {
    if (scope === "user" || first === "skills") return `.gemini/${relPath}`;
    return relPath;
  }
  if (target === "antigravity-cli") {
    if (first === "agents" || first === "skills") return `.agents/${relPath}`;
    return relPath;
  }
  if (target === "antigravity-ide") {
    if (first === "rules" || first === "skills" || first === "README.md") return `.agents/${relPath}`;
    return relPath;
  }
  return relPath;
}

export function resolveTargetRoot(target, { scope = "project", cwd, home, env = process.env, dest = null }) {
  if (!ALL_TARGETS.includes(target)) {
    throw new Error(`Unknown target: ${target}`);
  }
  if (dest) {
    return path.resolve(dest);
  }
  if (target === "hermes") {
    if (env.HERMES_HOME && env.HERMES_HOME.trim()) {
      return path.resolve(env.HERMES_HOME);
    }
    return path.join(home, ".hermes");
  }
  if (scope === "project") {
    return path.resolve(cwd);
  }
  if (target === "codex" && env.CODEX_HOME && env.CODEX_HOME.trim()) {
    return path.resolve(env.CODEX_HOME);
  }
  if (target === "claude-code" && env.CLAUDE_CONFIG_DIR && env.CLAUDE_CONFIG_DIR.trim()) {
    return path.resolve(env.CLAUDE_CONFIG_DIR);
  }
  if (target === "gemini-cli" && env.GEMINI_CLI_HOME && env.GEMINI_CLI_HOME.trim()) {
    return path.resolve(env.GEMINI_CLI_HOME);
  }
  if (target === "cursor") {
    return path.join(home, ".cursor");
  }
  if (target === "windsurf") {
    return path.join(home, ".codeium", "windsurf");
  }
  if (target === "opencode") {
    return path.join(home, ".config", "opencode");
  }
  if (target === "copilot") {
    throw new Error("copilot is project-scoped only (.github/copilot-instructions.md); use --scope project or --dest");
  }
  return path.resolve(home);
}

function buildThinAdapterDoc(platformLabel, scope, rootPrefix = "") {
  return [
    "<!-- xyn-managed -->",
    `# XYN Persona Agent Governance (${platformLabel})`,
    "",
    "Route every task through **Ritsuka (`XYN-01`)** using the canonical 21-persona pack.",
    "",
    `- **Controller & Skill Entry:** \`${rootPrefix}.agents/skills/xyn/SKILL.md\``,
    `- **Governance Rules:** \`${rootPrefix}.agents/rules/xyn-governance.md\``,
    `- **Persona Roster & Specialists:** \`${rootPrefix}.agents/agents/<slug>.md\` (all 21 personas atomic)`,
    `- **Colloquial Dev Intent:** Follow \`${rootPrefix}GLOSSARY.md\` (\`nyalain\`/\`idupin\`/\`nyalahin\`/\`gas\` + launcher = RUN/START; \`alamat\`/\`url\`/\`port\` = network URL \`http://localhost:<port>\`; anti-unsolicited lecture).`,
    "",
  ].join("\n");
}

function buildCursorRuleDoc(scope) {
  const body = buildThinAdapterDoc("Cursor", scope);
  return [
    "---",
    "description: XYN 21-Persona Governance System (Ritsuka controller, specialist dispatch, Rinne QA, GLOSSARY.md)",
    "alwaysApply: true",
    "---",
    "",
    body,
  ].join("\n");
}

export function buildTargetPayload(repoRoot, target, { scope = "project", cwd, home, env = process.env, dest = null }) {
  const root = path.resolve(repoRoot);
  const installRoot = resolveTargetRoot(target, { scope, cwd, home, env, dest });

  if (target === "hermes") {
    const hermesPayload = buildHermesPayload(root);
    return {
      target,
      scope: dest ? "dest" : scope,
      installRoot,
      ...hermesPayload,
    };
  }

  const pointerPaths = new Set();
  const files = new Map();

  if (LAYER_1_TARGETS.includes(target) || target === "agents-md" || target === "single-file") {
    const distDir = path.join(root, "dist", target);
    if (!fs.existsSync(distDir) || !fs.statSync(distDir).isDirectory()) {
      throw new Error(`Distribution target not found: ${distDir}`);
    }
    for (const { rel, full } of walkFiles(distDir)) {
      const mapped = mapDistDestination(target, scope, rel, env);
      if (files.has(mapped)) {
        throw new Error(`Two distribution files map to the same destination: ${mapped}`);
      }
      files.set(mapped, fs.readFileSync(full));
    }
    const capsPath = mapDistDestination(target, scope, "CAPABILITIES.md", env);
    for (const p of files.keys()) {
      const base = path.posix.basename(p);
      if (base === "AGENTS.md" || base === "CLAUDE.md" || base === "GEMINI.md") {
        pointerPaths.add(p);
      }
    }
    return {
      target,
      scope: dest ? "dest" : scope,
      installRoot,
      files,
      capabilitiesPath: capsPath,
      pointerPaths,
    };
  }

  // Layer 2 Universal Thin Adapters backed directly by dist/agents-md/
  const universalDir = path.join(root, "dist", "agents-md");
  if (!fs.existsSync(universalDir) || !fs.statSync(universalDir).isDirectory()) {
    throw new Error(`Universal distribution target not found: ${universalDir}`);
  }
  for (const { rel, full } of walkFiles(universalDir)) {
    if (rel === "AGENTS.md" && target !== "opencode") {
      // Non-AGENTS.md tools (cursor/copilot/windsurf) keep AGENTS.md optional? Include AGENTS.md for full parity or keep?
      // Keeping AGENTS.md in project/user root adds universal interoperability; only skip if user-scoped tool subdir conflicts.
      if (scope === "user" && !dest) continue;
    }
    files.set(rel, fs.readFileSync(full));
  }
  if (files.has("AGENTS.md")) {
    pointerPaths.add("AGENTS.md");
  }

  if (target === "cursor") {
    const rulePath = scope === "user" && !dest ? "rules/xyn.mdc" : ".cursor/rules/xyn.mdc";
    files.set(rulePath, Buffer.from(buildCursorRuleDoc(scope), "utf8"));
  } else if (target === "copilot") {
    const instrPath = ".github/copilot-instructions.md";
    files.set(instrPath, Buffer.from(buildThinAdapterDoc("GitHub Copilot", scope), "utf8"));
    pointerPaths.add(instrPath);
  } else if (target === "windsurf") {
    const rulePath = scope === "user" && !dest ? "rules/xyn.md" : ".windsurf/rules/xyn.md";
    files.set(rulePath, Buffer.from(buildThinAdapterDoc("Windsurf", scope), "utf8"));
  } else if (target === "opencode") {
    pointerPaths.add("AGENTS.md");
  }

  return {
    target,
    scope: dest ? "dest" : scope,
    installRoot,
    files,
    capabilitiesPath: "CAPABILITIES.md",
    pointerPaths,
  };
}
