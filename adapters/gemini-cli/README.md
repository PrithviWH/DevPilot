# DevPilot Gemini CLI Adapter

This directory provides integration resources for Gemini CLI.

## Integration Mechanisms

Gemini CLI supports two primary customization mechanisms:

### 1. Standalone Skill Directory (Recommended)
Gemini CLI discovers skills in:
- **Global skills:** `~/.gemini/skills/devpilot/`
- **Project skills:** `.gemini/skills/devpilot/`

When installed via directory copy:
- `SKILL.md` defines the YAML frontmatter and the 10-step lifecycle.
- Reference runbooks are located in `references/` relative to `SKILL.md`.

### 2. Project Instructions (`GEMINI.md`)
Placed in your repository root:
- The installer can safely append or update a delimited block in `GEMINI.md`.
- Preserves all surrounding custom user instructions.

## Installation Command

```bash
# Automated safe installation via DevPilot installer
python adapters/install.py --agent gemini-cli
```
