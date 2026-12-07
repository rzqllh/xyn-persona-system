import { spawnSync } from "node:child_process";
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { ALL_TARGETS, buildTargetPayload, resolveTargetRoot } from "./targets.mjs";

export const MARKER = "xyn-managed";
export const STATE_DIR = ".xyn";
export const LEDGER_REL = ".xyn/installed.json";
export const BACKUP_DIR = ".xyn-backup";
export const BLOCK_START = "<!-- xyn-managed:start -->";
export const BLOCK_END = "<!-- xyn-managed:end -->";
export const TEXT_MARKERS = ["<!-- xyn-managed -->", "# xyn-managed"];
export const RESERVED_SEGMENTS = new Set([".git", ".xyn", ".xyn-backup", "config.yaml"]);

export const PROTECTED_USER_FILES = new Set([
  "auth.json",
  "config.toml",
  "settings.json",
  ".env",
  ".env.local",
  "config.yaml",
  "oauth_creds.json",
  "google_accounts.json",
  "jetski-standalone-oauth-token",
  "credentials.json",
  ".credentials.json",
]);

export class InstallError extends Error {
  constructor(message) {
    super(message);
    this.name = "InstallError";
  }
}

export function sha256(buf) {
  return crypto.createHash("sha256").update(buf).digest("hex");
}

export function isProtectedUserFile(relPath) {
  return PROTECTED_USER_FILES.has(path.posix.basename(relPath).toLowerCase());
}

export function exampleSibling(relPath) {
  const dir = path.posix.dirname(relPath);
  const base = path.posix.basename(relPath);
  const ext = path.posix.extname(base);
  const stem = ext ? base.slice(0, -ext.length) : base;
  const exampleBase = ext ? `${stem}.xyn-example${ext}` : `${base}.xyn-example`;
  return dir === "." ? exampleBase : `${dir}/${exampleBase}`;
}

export function validateRelativePath(name, { internal = false } = {}) {
  if (typeof name !== "string" || !name) {
    throw new InstallError(`Invalid relative path: ${String(name)}`);
  }
  const parts = name.split("/");
  for (const part of parts) {
    if (!part || part === "." || part === ".." || part.endsWith(" ") || part.endsWith(".") || /[\\:\0]/.test(part)) {
      throw new InstallError(`Invalid relative path: ${name}`);
    }
    const low = part.toLowerCase();
    if (!internal && (RESERVED_SEGMENTS.has(low) || low.startsWith(".env") || low.startsWith("credential"))) {
      throw new InstallError(`Reserved path: ${name}`);
    }
  }
  return parts;
}

export function safeResolve(root, relPath, { internal = false } = {}) {
  const parts = validateRelativePath(relPath, { internal });
  const target = path.join(root, ...parts);
  let cur = root;
  for (const part of parts) {
    cur = path.join(cur, part);
    try {
      const st = fs.lstatSync(cur);
      if (st.isSymbolicLink()) {
        throw new InstallError(`Symbolic links and redirected paths are unsupported: ${cur}`);
      }
    } catch (err) {
      if (err instanceof InstallError) throw err;
      if (err && err.code !== "ENOENT") throw err;
    }
  }
  return target;
}

function readBytesIfExists(filePath) {
  try {
    const st = fs.lstatSync(filePath);
    if (st.isSymbolicLink()) {
      throw new InstallError(`Symbolic links and redirected paths are unsupported: ${filePath}`);
    }
    if (!st.isFile()) {
      throw new InstallError(`Expected a regular file: ${filePath}`);
    }
    return fs.readFileSync(filePath);
  } catch (err) {
    if (err instanceof InstallError) throw err;
    if (err && err.code === "ENOENT") return null;
    throw err;
  }
}

function blankLedger() {
  return { version: 1, targets: {}, directories: [], owns_state_directory: false };
}

export function readLedger(root) {
  const ledgerPath = safeResolve(root, LEDGER_REL, { internal: true });
  const raw = readBytesIfExists(ledgerPath);
  if (raw === null) return blankLedger();
  try {
    const parsed = JSON.parse(raw.toString("utf8"));
    if (!parsed || typeof parsed !== "object" || parsed.version !== 1 || typeof parsed.targets !== "object") {
      throw new Error("unknown ledger schema");
    }
    return {
      version: 1,
      targets: parsed.targets || {},
      directories: Array.isArray(parsed.directories) ? parsed.directories : [],
      owns_state_directory: Boolean(parsed.owns_state_directory),
    };
  } catch (err) {
    throw new InstallError(`Invalid ledger ${ledgerPath}: ${err.message}`);
  }
}

function writeLedger(root, ledger) {
  const ledgerPath = safeResolve(root, LEDGER_REL, { internal: true });
  fs.mkdirSync(path.dirname(ledgerPath), { recursive: true });
  fs.writeFileSync(ledgerPath, `${JSON.stringify(ledger, null, 2)}\n`, "utf8");
}

function appendManagedBlock(originalBuf, incomingBuf) {
  const originalText = originalBuf.toString("utf8");
  if (originalText.includes(BLOCK_START) || originalText.includes(BLOCK_END)) {
    throw new InstallError("Pointer file already contains an untracked xyn-managed block");
  }
  const eol = originalText.includes("\r\n") ? "\r\n" : "\n";
  const body = incomingBuf.toString("utf8").replace(/\r\n/g, "\n").replace(/\n+$/, "").replace(/\n/g, eol);
  const sep = originalBuf.length > 0 ? `${eol}${eol}` : "";
  const block = [BLOCK_START, body, BLOCK_END, ""].join(eol);
  return Buffer.concat([originalBuf, Buffer.from(`${sep}${block}`, "utf8")]);
}

function normKey(relPath) {
  return process.platform === "win32" ? relPath.toLowerCase() : relPath;
}

function stampUtc() {
  return new Date().toISOString().replace(/[-:.]/g, "");
}

function pruneEmptyParents(root, filePath) {
  let cur = path.dirname(filePath);
  const absRoot = path.resolve(root);
  while (path.resolve(cur) !== absRoot && path.resolve(cur).startsWith(absRoot)) {
    try {
      fs.rmdirSync(cur);
      cur = path.dirname(cur);
    } catch {
      break;
    }
  }
}

export function planInstall(root, ledger, payload, { force = false } = {}) {
  const existing = (ledger.targets[payload.target] && ledger.targets[payload.target].files) || {};
  const otherOwners = new Map();
  for (const [otherTarget, entry] of Object.entries(ledger.targets)) {
    if (otherTarget === payload.target || !entry || !entry.files) continue;
    for (const [fname, rec] of Object.entries(entry.files)) {
      otherOwners.set(normKey(fname), { target: otherTarget, record: rec });
    }
  }

  const records = {};
  const changes = [];
  const notices = [];
  const timestamp = stampUtc();
  const nextKeys = new Set();

  for (const [name, rawContent] of payload.files.entries()) {
    nextKeys.add(normKey(name));
    let content = rawContent;
    const isInternal = name.startsWith(".env") || name.startsWith("credential");
    const targetPath = safeResolve(root, name, { internal: isInternal });
    const current = readBytesIfExists(targetPath);
    const record = existing[name];
    let pointerPrefix = null;
    let backup = null;

    if (isProtectedUserFile(name) && current !== null) {
      if (!record || sha256(current) !== record.sha256) {
        const exampleName = exampleSibling(name);
        nextKeys.add(normKey(exampleName));
        const exPath = safeResolve(root, exampleName);
        const exOther = otherOwners.get(normKey(exampleName));
        if (exOther && exOther.record.sha256 !== sha256(content)) {
          throw new InstallError(`File is owned by another installed target (${exOther.target}) with different content: ${exPath}`);
        }
        const exCurrent = readBytesIfExists(exPath);
        records[exampleName] = { sha256: sha256(content), marker: MARKER };
        if (exCurrent === null || !exCurrent.equals(content)) {
          changes.push({ name: exampleName, before: exCurrent, after: content, backup: null });
        }
        notices.push(`Protected user file preserved: ${name} -> wrote ${exampleName}`);
        continue;
      }
    }

    const other = otherOwners.get(normKey(name));
    if (!record && other && current !== null) {
      if (other.record.pointer_prefix !== undefined && other.record.pointer_prefix !== null) {
        const merged = appendManagedBlock(current.subarray(0, other.record.pointer_prefix), content);
        if (current.equals(merged) && sha256(merged) === other.record.sha256) {
          records[name] = { ...other.record };
          continue;
        }
      } else if (other.record.sha256 === sha256(content) && current.equals(content)) {
        records[name] = { sha256: sha256(content), marker: MARKER };
        continue;
      }
    }

    if (record) {
      if (record.pointer_prefix !== undefined && record.pointer_prefix !== null) {
        pointerPrefix = record.pointer_prefix;
      }
      if (current !== null && sha256(current) !== record.sha256) {
        if (!force || pointerPrefix !== null) {
          throw new InstallError(`Refusing to overwrite an edited managed file: ${targetPath}`);
        }
        backup = `${BACKUP_DIR}/${timestamp}/${name}`;
      }
      if (pointerPrefix !== null) {
        if (current === null || pointerPrefix > current.length) {
          throw new InstallError(`Managed pointer is missing or invalid: ${targetPath}`);
        }
        content = appendManagedBlock(current.subarray(0, pointerPrefix), content);
      }
    } else if (current !== null && payload.pointerPaths.has(name)) {
      pointerPrefix = current.length;
      content = appendManagedBlock(current, content);
    } else if (current !== null) {
      const contentText = content.toString("utf8");
      const selfManaged = current.equals(content) && TEXT_MARKERS.some((m) => contentText.startsWith(m));
      if (!selfManaged) {
        if (!force) {
          throw new InstallError(`Refusing to overwrite an unmanaged file: ${targetPath} (use --force)`);
        }
        backup = `${BACKUP_DIR}/${timestamp}/${name}`;
      }
    }

    if (other && other.record.sha256 !== sha256(content)) {
      throw new InstallError(`File is owned by another installed target (${other.target}) with different content: ${targetPath}`);
    }

    const newRecord = { sha256: sha256(content), marker: MARKER };
    if (pointerPrefix !== null) {
      newRecord.pointer_prefix = pointerPrefix;
    }
    records[name] = newRecord;
    if (current === null || !current.equals(content) || backup) {
      changes.push({ name, before: current, after: content, backup });
    }
  }

  return {
    changes,
    notices,
    entry: { files: records, capabilities: payload.capabilitiesPath },
  };
}

export function partitionCompatibleTargets(repoRoot, targets, { scope = "project", cwd = process.cwd(), home, env = process.env, dest = null } = {}) {
  const claimed = new Map();
  const selected = [];
  const skipped = [];

  for (const target of targets) {
    if (!ALL_TARGETS.includes(target)) {
      throw new InstallError(`Unknown target: ${target}`);
    }
    if (scope === "user" && !dest && target === "copilot") {
      skipped.push({
        target,
        conflictWith: null,
        conflictPath: null,
        reason: "project-scoped only; install with -t copilot --scope project",
      });
      continue;
    }
    const tScope = target === "copilot" && !dest ? "project" : scope;
    const payload = buildTargetPayload(repoRoot, target, { scope: tScope, cwd, home, env, dest });
    let conflict = null;
    for (const [rel, buf] of payload.files.entries()) {
      const fullKey = normKey(path.join(payload.installRoot, rel));
      const hash = sha256(buf);
      const prev = claimed.get(fullKey);
      if (prev && prev.sha256 !== hash) {
        conflict = { target, conflictWith: prev.target, conflictPath: rel };
        break;
      }
    }
    if (conflict) {
      skipped.push(conflict);
      continue;
    }
    for (const [rel, buf] of payload.files.entries()) {
      const fullKey = normKey(path.join(payload.installRoot, rel));
      if (!claimed.has(fullKey)) {
        claimed.set(fullKey, { target, sha256: sha256(buf) });
      }
    }
    selected.push(target);
  }

  return { selected, skipped };
}

export function installTarget(repoRoot, target, { scope = "project", cwd = process.cwd(), home, env = process.env, dest = null, dryRun = false, force = false } = {}) {
  const payload = buildTargetPayload(repoRoot, target, { scope, cwd, home, env, dest });
  const root = payload.installRoot;
  const ledger = fs.existsSync(root) ? readLedger(root) : blankLedger();
  const plan = planInstall(root, ledger, payload, { force });

  if (dryRun) {
    return {
      status: "DRY_RUN",
      target,
      root,
      fileCount: Object.keys(plan.entry.files).length,
      changeCount: plan.changes.length,
      changes: plan.changes.map((c) => c.name),
      notices: plan.notices,
    };
  }

  const unchanged =
    plan.changes.length === 0 &&
    JSON.stringify(ledger.targets[target] || null) === JSON.stringify(plan.entry);
  if (unchanged) {
    return {
      status: "ALREADY_INSTALLED",
      target,
      root,
      fileCount: Object.keys(plan.entry.files).length,
      changeCount: 0,
      changes: [],
      notices: plan.notices,
    };
  }

  fs.mkdirSync(root, { recursive: true });
  const hadState = fs.existsSync(path.join(root, STATE_DIR));
  if (!hadState) ledger.owns_state_directory = true;

  for (const ch of plan.changes) {
    if (ch.backup && ch.before !== null) {
      const bPath = safeResolve(root, ch.backup, { internal: true });
      fs.mkdirSync(path.dirname(bPath), { recursive: true });
      fs.writeFileSync(bPath, ch.before);
    }
    const dst = safeResolve(root, ch.name);
    fs.mkdirSync(path.dirname(dst), { recursive: true });
    fs.writeFileSync(dst, ch.after);
  }

  ledger.targets[target] = plan.entry;
  writeLedger(root, ledger);

  return {
    status: "INSTALLED",
    target,
    root,
    fileCount: Object.keys(plan.entry.files).length,
    changeCount: plan.changes.length,
    changes: plan.changes.map((c) => c.name),
    notices: plan.notices,
  };
}

export function uninstallTarget(target, { scope = "project", cwd = process.cwd(), home, env = process.env, dest = null } = {}) {
  if (!ALL_TARGETS.includes(target)) {
    throw new InstallError(`Unknown target: ${target}`);
  }
  const root = resolveTargetRoot(target, { scope, cwd, home, env, dest });
  if (!fs.existsSync(root)) {
    return { status: "NOT_INSTALLED", target, root, removed: 0, retained: [] };
  }
  const ledger = readLedger(root);
  const entry = ledger.targets[target];
  if (!entry) {
    return { status: "NOT_INSTALLED", target, root, removed: 0, retained: [] };
  }

  const stillOwned = new Set();
  for (const [otherTarget, otherEntry] of Object.entries(ledger.targets)) {
    if (otherTarget === target || !otherEntry || !otherEntry.files) continue;
    for (const fname of Object.keys(otherEntry.files)) {
      stillOwned.add(normKey(fname));
    }
  }

  let removed = 0;
  const retained = [];
  const retainedRecords = {};

  for (const [name, record] of Object.entries(entry.files)) {
    if (stillOwned.has(normKey(name))) {
      continue;
    }
    let filePath;
    try {
      filePath = safeResolve(root, name);
    } catch {
      retained.push(name);
      retainedRecords[name] = record;
      continue;
    }
    const current = readBytesIfExists(filePath);
    if (current === null) continue;
    if (sha256(current) !== record.sha256) {
      retained.push(name);
      retainedRecords[name] = record;
      continue;
    }
    if (record.pointer_prefix !== undefined && record.pointer_prefix !== null) {
      fs.writeFileSync(filePath, current.subarray(0, record.pointer_prefix));
      removed += 1;
    } else if (isProtectedUserFile(name)) {
      // Only remove if XYN itself created the exact matching file from scratch;
      // if modified or pre-existing it is already skipped above.
      fs.unlinkSync(filePath);
      pruneEmptyParents(root, filePath);
      removed += 1;
    } else {
      fs.unlinkSync(filePath);
      pruneEmptyParents(root, filePath);
      removed += 1;
    }
  }

  if (retained.length > 0) {
    entry.files = retainedRecords;
  } else {
    delete ledger.targets[target];
  }

  if (Object.keys(ledger.targets).length === 0 && ledger.owns_state_directory) {
    try {
      fs.unlinkSync(safeResolve(root, LEDGER_REL, { internal: true }));
      fs.rmdirSync(path.join(root, STATE_DIR));
    } catch {
      // keep non-empty state dir
    }
  } else {
    writeLedger(root, ledger);
  }

  return { status: "UNINSTALLED", target, root, removed, retained };
}

export function doctorRoot(root, { canonicalGlossaryPath } = {}) {
  if (!fs.existsSync(root)) {
    return { root, installed: false, valid: true, targets: {} };
  }
  const ledger = readLedger(root);
  const targetsOut = {};
  let valid = true;

  let canonicalGlossary = null;
  if (canonicalGlossaryPath && fs.existsSync(canonicalGlossaryPath)) {
    canonicalGlossary = fs.readFileSync(canonicalGlossaryPath, "utf8");
  }

  for (const [target, entry] of Object.entries(ledger.targets)) {
    const errors = [];
    let glossaryMatch = true;
    let reikaProvisionalCount = 0;

    for (const [name, record] of Object.entries(entry.files || {})) {
      try {
        const fp = safeResolve(root, name);
        const data = readBytesIfExists(fp);
        if (data === null) {
          errors.push(`${name}: missing file`);
          continue;
        }
        if (sha256(data) !== record.sha256) {
          errors.push(`${name}: hash mismatch`);
        }
        if (canonicalGlossary !== null && path.posix.basename(name) === "GLOSSARY.md") {
          const text = data.toString("utf8").replace(/^<!-- xyn-managed -->\r?\n/, "").replace(/\r\n/g, "\n");
          if (text !== canonicalGlossary.replace(/\r\n/g, "\n")) {
            glossaryMatch = false;
            errors.push(`${name}: GLOSSARY.md mismatch against canonical docs/GLOSSARY.md`);
          }
        }
        if (name.includes("14_xyn_reika")) {
          if (data.toString("utf8").includes("PROVISIONAL")) {
            reikaProvisionalCount += 1;
            errors.push(`${name}: contains stale PROVISIONAL status`);
          }
        }
      } catch (err) {
        errors.push(`${name}: ${err.message}`);
      }
    }

    const ok = errors.length === 0;
    if (!ok) valid = false;
    targetsOut[target] = {
      ok,
      fileCount: Object.keys(entry.files || {}).length,
      glossaryMatch,
      reikaProvisionalCount,
      errors,
    };
  }

  return {
    root,
    installed: Object.keys(ledger.targets).length > 0,
    valid,
    targets: targetsOut,
  };
}

export function copyToClipboard(text, { platform = process.platform } = {}) {
  const attempts = platform === "win32"
    ? [["clip", []]]
    : platform === "darwin"
      ? [["pbcopy", []]]
      : [["wl-copy", []], ["xclip", ["-selection", "clipboard"]], ["xsel", ["--clipboard", "--input"]]];

  for (const [cmd, args] of attempts) {
    try {
      const res = spawnSync(cmd, args, { input: text, encoding: "utf8" });
      if (res.status === 0 && !res.error) {
        return { copied: true, tool: cmd };
      }
    } catch {
      // try next
    }
  }
  return { copied: false, tool: null };
}
