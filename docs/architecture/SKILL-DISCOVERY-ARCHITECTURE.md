# Antigravity CLI & IDE Skill Discovery Architecture

**Date:** 2026-11-01  
**Runtime:** Antigravity CLI 1.4.12 & Antigravity IDE  
**Scope:** Workspace Customization System & Progressive Disclosure  

---

## 1. Discovery Mechanisms & Precedence

Antigravity CLI and Antigravity IDE discover skills dynamically through a unified customization engine (`cortex.customizations.CustomizationSet`).

```text
Discovery Walk:
  [Current Working Directory]
        ↓ (walks up to repo root containing .git)
  [Repository Root]
        ├── .agents/skills/*/SKILL.md  (Default Workspace Skills)
        ├── .agents/skills.json        (Declared Workspace Manifest)
        └── .agents/agents/*.md        (Custom Agents / Subagents)
```

### Precedence Matrix (Top to Bottom)

| Priority | Level | Discovery Path | Behavior |
|---|---|---|---|
| **1 (Highest)** | Workspace Direct | `<workspace>/.agents/skills/<name>/SKILL.md` | Overrides identical global skills for project-specific needs. |
| **2** | Workspace Declared | `<workspace>/.agents/skills.json` | Explicitly declares non-standard paths (e.g., compiled adapters). |
| **3** | Global Plugins | `~/.gemini/config/plugins/<plugin>/skills/` | Packaged extensions (e.g., superpowers, antislop). |
| **4** | Global User Config | `~/.gemini/config/skills/<name>/SKILL.md` | User's shared machine-wide skill library. |
| **5** | Platform Built-in | `~/.gemini/antigravity-cli/builtin/skills/` | Shipped with CLI binary (e.g., agy-customizations). |
| **6 (Lowest)** | CLI Mirror | `~/.gemini/antigravity-cli/skills/` | Standalone CLI mirror cache. |

---

## 2. Progressive Disclosure Mechanics

To prevent overwhelming the model's context window with dozens of lengthy instruction files, Antigravity implements **Progressive Disclosure**:

1. **Phase 1: Registration & Indexing**
   - At session startup or after `/skills reload`, the engine scans all eligible locations.
   - Only YAML frontmatter `name` and `description` are loaded into the system prompt's `<skills>` block.
   - Token impact is minimal (~25-40 tokens per skill index).
2. **Phase 2: Activation & On-Demand Ingestion**
   - When the user, controller, or specialist invokes a skill (e.g., via slash command, skill tool, or semantic match):
     - The engine resolves the highest-precedence `SKILL.md` file path.
     - The full body markdown (procedures, checklists, code examples) is injected into the active turn context.
3. **Phase 3: Deduplication by Resolved Path**
   - If a skill is referenced multiple times in the same turn, it is injected only once.

---

## 3. Explicit Configuration via `.agents/skills.json`

Per official Antigravity specification (`json_configs.md`), non-standard directories (such as compiled adapter output) are registered without duplicating files on disk:

```json
{
  "entries": [
    {
      "path": ".agents/skills"
    },
    {
      "path": "adapters/antigravity-cli/skills"
    }
  ]
}
```

### Resolution Semantics:
- Paths are resolved relative to the workspace root.
- Each entry directory is scanned **one level deep** for directories containing `SKILL.md`.
- No absolute machine paths are committed, ensuring full portability across Windows, Linux, and macOS.

---

## 4. Antigravity IDE Compatibility

Antigravity IDE shares the exact same cortex customization loader as Antigravity CLI:
- **Shared Folder Convention:** The IDE automatically reads `<workspace_root>/.agents/` upon opening a project folder.
- **Subagents Auxiliary Pane:** `.agents/agents/*.md` appear in the IDE Subagent Manager.
- **Skills Palette:** Both `.agents/skills/` and entries declared in `.agents/skills.json` appear in the IDE Slash Command / Skills palette (`/`).
- **No Symlink Dependency:** Because Windows developer machines frequently disallow unprivileged symlinks, the architecture relies on directory placement and `.agents/skills.json` path declaration rather than symbolic links.
