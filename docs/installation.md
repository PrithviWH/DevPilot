# DevPilot Installation & Setup Guide

This guide provides installation, verification, update, and uninstallation instructions for integrating DevPilot into supported AI coding agent environments.

---

## 1. Prerequisites

Before installing DevPilot, ensure you have:
- An active installation of a supported AI coding agent (e.g., Antigravity, Claude Code, Gemini CLI, Cursor, Codex).
- Git installed on your system.
- Workspace access with read permissions on the target repository you want to analyze.

---

## 2. Automated Installation with `adapters/install.py`

DevPilot provides a cross-platform installer script in `adapters/install.py`:

```bash
# Clone the repository
git clone https://github.com/example/DevPilot.git
cd DevPilot

# Install for Google Antigravity (global)
python adapters/install.py --agent antigravity

# Or install for Claude Code
python adapters/install.py --agent claude-code

# Or install into current project for Cursor / Windsurf
python adapters/install.py --agent cursor

# Or install across all supported agents
python adapters/install.py --agent all
```

---

## 3. Manual Agent-Specific Installation Instructions

### Target A: Google Antigravity (Verified)
*Tested on Antigravity v1.0+ / Antigravity 2.0*

Antigravity automatically discovers skills located in the user skills directory or workspace `.gemini/skills/` directory.

#### Option 1: Global Installation (Available across all workspaces)
```bash
# Windows (PowerShell)
$targetDir = "$env:USERPROFILE\.gemini\config\skills\devpilot"
git clone https://github.com/example/DevPilot.git $targetDir

# macOS / Linux
mkdir -p ~/.gemini/config/skills/devpilot
git clone https://github.com/example/DevPilot.git ~/.gemini/config/skills/devpilot
```

#### Option 2: Project-Local Installation
If you want DevPilot available only in a specific project:
```bash
cd /path/to/your/project
mkdir -p .gemini/skills
git clone https://github.com/example/DevPilot.git .gemini/skills/devpilot
```

---

### Target B: Claude Code (Documented)
*Tested on Claude Code CLI*

Claude Code supports custom project commands and skill specifications in `.claude/skills/` or `.claude.json`.

```bash
# In your target repository
mkdir -p .claude/skills
git clone https://github.com/example/DevPilot.git .claude/skills/devpilot
```
Verify the installation by starting Claude Code and typing:
`claude` -> ask: `"Use devpilot to analyze this repository"`

---

### Target C: Cursor / Windsurf / Codex (Documented)
For agents using instructions files such as `.cursorrules` or rule files:
1. Copy `SKILL.md` into your project rules directory:
   ```bash
   cp SKILL.md /path/to/project/.cursorrules
   # or append to existing .cursorrules
   cat SKILL.md >> /path/to/project/.cursorrules
   ```
2. Ensure relative paths to `references/` point to the installed DevPilot location.

---

## 3. Verifying Installation

To verify that DevPilot is properly loaded by your agent:
1. Open your agent in any repository.
2. Enter the prompt:
   > *"What skill are you using? Can you confirm DevPilot is active and summarize your read-only safety rules?"*
3. The agent should identify DevPilot, quote its core principles (Evidence Before Opinion, Safe by Default), and confirm that read-only analysis is the default.

---

## 4. Updating DevPilot

To update DevPilot to the latest release:

```bash
# Navigate to your installed DevPilot directory
cd ~/.gemini/config/skills/devpilot # or your project-local path
git pull origin main
```

---

## 5. Uninstalling DevPilot

To completely remove DevPilot:

```bash
# Remove global installation
rm -rf ~/.gemini/config/skills/devpilot

# Or on Windows PowerShell
Remove-Item -Recurse -Force "$env:USERPROFILE\.gemini\config\skills\devpilot"
```
Restart your agent session to clear the cached skill definition.
