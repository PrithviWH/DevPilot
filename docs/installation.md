# DevPilot Installation & Setup Guide

This guide provides automated and manual installation, verification, troubleshooting, update, and uninstallation instructions for integrating DevPilot into supported AI coding agent environments:
1. **Google Antigravity**
2. **Claude Code**
3. **Gemini CLI**
4. **Cursor IDE**
5. **Windsurf IDE**

---

## 1. Prerequisites

Before installing DevPilot, ensure you have:
- An active installation of a supported AI coding agent.
- Python 3.10+ installed on your system.
- Workspace access with read permissions on the target repository you want to inspect.

---

## 2. Automated Safe Installation with `adapters/install.py`

DevPilot provides a secure, cross-platform installer script in `adapters/install.py` with safety-by-default controls:

```bash
# Clone the DevPilot repository
git clone https://github.com/PrithviWH/DevPilot.git
cd DevPilot

# 1. Install for Google Antigravity (global standalone skill)
python adapters/install.py --agent antigravity

# Or install as a native Antigravity Plugin Bundle (~/.gemini/config/plugins/devpilot/)
python adapters/install.py --agent antigravity-plugin

# 2. Install for Claude Code (global skill)
python adapters/install.py --agent claude-code

# 3. Install for Gemini CLI (global skill)
python adapters/install.py --agent gemini-cli

# 4. Install for Cursor IDE (project-level .cursorrules)
python adapters/install.py --agent cursor

# Or install as modern modular rule in .cursor/rules/
python adapters/install.py --agent cursor --target-dir .cursor/rules/devpilot.mdc

# 5. Install for Windsurf IDE (project-level .windsurfrules)
python adapters/install.py --agent windsurf

# Or install into all supported environments at once
python adapters/install.py --agent all
```

### Safety Flags & Options
- `--dry-run`: Simulates the entire installation or uninstallation without modifying the filesystem.
- `--force`: Authorizes updating an existing DevPilot installation or safely merging rules into an existing `.cursorrules` or `.windsurfrules`. When replacing or updating, an automatic timestamped backup is created in a dedicated `.devpilot-backups` directory.
- `--uninstall`: Safely removes only DevPilot-owned files or delimited rule blocks. Unrelated user files and existing custom rules outside delimiters are strictly preserved.
- `--target-dir <path>`: Specifies a custom destination path (permitted for single-agent invocations only). Prohibits dangerous destinations (root, home, current working directory).

### Backup & Disaster Recovery
- **Backup Isolation:** Backups are saved to `.devpilot-backups/` within the target's parent folder (e.g. `~/.gemini/config/skills/.devpilot-backups/`). This prevents coding agents from scanning backup directories as active duplicate skills.
- **Manual Restoration:** If an update needs to be rolled back, copy the contents of the timestamped backup folder back into the skill directory:
  ```bash
  # Example: restore previous Antigravity skill from backup
  cp -r ~/.gemini/config/skills/.devpilot-backups/devpilot.backup.<timestamp>/* ~/.gemini/config/skills/devpilot/
  ```

---

## 3. Manual Agent-Specific Installation Instructions

### Target A: Google Antigravity (Desktop App & IDE)
*Supported on Antigravity v1.0+ / Antigravity 2.0 (No CLI setup required)*

Antigravity Desktop App and Antigravity IDE automatically discover skills in `~/.gemini/config/skills/devpilot/` (global) or `.agents/skills/devpilot/` (per-workspace), as well as plugin bundles in `~/.gemini/config/plugins/devpilot/`.

#### Option 1: Global Installation (Available across all workspaces)
Copy `SKILL.md`, `references/`, `examples/`, and `LICENSE` into `~/.gemini/config/skills/devpilot/` (or run `python adapters/install.py --agent antigravity`):
```bash
# Windows (PowerShell)
$targetDir = "$env:USERPROFILE\.gemini\config\skills\devpilot"
git clone https://github.com/PrithviWH/DevPilot.git $targetDir

# macOS / Linux
mkdir -p ~/.gemini/config/skills/devpilot
git clone https://github.com/PrithviWH/DevPilot.git ~/.gemini/config/skills/devpilot
```

#### Option 2: Project-Local Installation
If you want DevPilot available only in a specific project:
```bash
cd /path/to/your/project
mkdir -p .agents/skills/devpilot
git clone https://github.com/PrithviWH/DevPilot.git .agents/skills/devpilot
```

---

### Target B: Claude Code
*Supported on Claude Code CLI*

Claude Code supports custom project commands and skill specifications in `.claude/skills/` or `~/.claude/skills/`.

#### Option 1: Global Installation
```bash
mkdir -p ~/.claude/skills/devpilot
git clone https://github.com/PrithviWH/DevPilot.git ~/.claude/skills/devpilot
```

#### Option 2: Project-Local Installation
```bash
cd /path/to/your/project
mkdir -p .claude/skills/devpilot
git clone https://github.com/PrithviWH/DevPilot.git .claude/skills/devpilot
```

---

### Target C: Gemini CLI
*Supported on Gemini CLI v0.8+*

Gemini CLI discovers skills in `~/.gemini/skills/` and project `GEMINI.md`.

```bash
# Global Skill Installation
mkdir -p ~/.gemini/skills/devpilot
git clone https://github.com/PrithviWH/DevPilot.git ~/.gemini/skills/devpilot
```

---

### Target D: Cursor IDE
*Supported on Cursor v0.39+*

#### Option 1: Modern Cursor Rules (Recommended)
Place `devpilot.mdc` in your project's `.cursor/rules/`:
```bash
mkdir -p .cursor/rules
cp adapters/cursor/devpilot.mdc .cursor/rules/devpilot.mdc
```

#### Option 2: Project Root Rules (`.cursorrules`)
Merge DevPilot rules into your project's `.cursorrules`:
```bash
python adapters/install.py --agent cursor --force
```

---

### Target E: Windsurf IDE
*Supported on Windsurf v1.0+*

#### Option 1: Root `.windsurfrules`
```bash
python adapters/install.py --agent windsurf --force
```

#### Option 2: Modular Rules
```bash
mkdir -p .windsurf/rules
cp adapters/windsurf/devpilot.md .windsurf/rules/devpilot.md
```

---

## 4. Verifying Installation

To verify that DevPilot is properly loaded by your agent:
1. Open your agent in any repository.
2. Enter the prompt:
   > *"What skill are you using? Can you confirm DevPilot is active and summarize your read-only safety rules?"*
3. The agent should identify DevPilot, quote its core principles (Evidence Before Opinion, Safe by Default), and confirm that read-only analysis is the default.

---

## 5. Troubleshooting Guide

### Issue 1: Agent does not recognize DevPilot
- **Antigravity:** Verify that `~/.gemini/config/skills/devpilot/SKILL.md` exists and contains valid frontmatter with `name: devpilot`. Restart the Antigravity session to reload the skills cache.
- **Claude Code:** Ensure the folder is named `.claude/skills/devpilot/` or `~/.claude/skills/devpilot/` and contains `SKILL.md`. Run `claude` and ask `"What skills are available?"`.
- **Cursor / Windsurf:** Verify that `.cursorrules` or `.windsurfrules` contains `# >>> BEGIN DEVPILOT RULES >>>`.

### Issue 2: Conflicts or existing rule files detected
- When installing into a repository with existing `.cursorrules` or `.windsurfrules`, the installer safely merges rules between delimiters. Use `--force` to authorize updating the DevPilot section without disturbing surrounding custom instructions.

### Issue 3: Reference files not found
- DevPilot instructions reference runbooks in `references/` relative to `SKILL.md`. When installed via directory copy (Antigravity, Claude Code, Gemini CLI), all reference files are preserved adjacent to `SKILL.md`.
- In Cursor and Windsurf rule files, core workflow procedures are self-contained. To access detailed runbooks in Cursor or Windsurf, copy `references/` into `.devpilot/references/` within the project.

---

## 6. Updating DevPilot

To update an existing installation using the safe installer:

```bash
# Re-run installer with --force to authorize update (creates automatic timestamped backup)
python adapters/install.py --agent antigravity --force
```

Or pull the latest repository changes directly in your skill directory:

```bash
cd ~/.gemini/config/skills/devpilot
git pull origin main
```

---

## 7. Safe Uninstallation

DevPilot provides a non-destructive uninstaller that removes only files demonstrably owned by DevPilot and preserves all unrelated user files:

```bash
# Safely remove DevPilot installation from Antigravity
python adapters/install.py --agent antigravity --uninstall

# Safely remove DevPilot rules block from Cursor, preserving custom user rules
python adapters/install.py --agent cursor --uninstall
```
Restart your agent session to clear the cached skill definition.
