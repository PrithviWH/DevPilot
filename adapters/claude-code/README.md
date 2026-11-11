# DevPilot Claude Code Adapter

This directory provides integration resources for Anthropic's Claude Code CLI.

## Integration Mechanisms

Claude Code supports two primary methods for custom skills and guidelines:

### 1. Agent Skill Directory (Recommended)
Claude Code automatically indexes skills adhering to the Agent Skills open standard:
- **Global skills:** `~/.claude/skills/devpilot/`
- **Project skills:** `.claude/skills/devpilot/`

When installed via directory copy:
- `SKILL.md` defines the skill frontmatter (`name: devpilot`, `description: ...`) and the 10-step lifecycle.
- Reference guides reside in `references/` relative to `SKILL.md`.

> [!NOTE]
> Claude Code reads `SKILL.md` with YAML frontmatter. `skill.json` is a repository metadata descriptor and is neither required nor ingested by Claude Code.

### 2. Project Guidelines (`CLAUDE.md`)
To enforce DevPilot guidelines in a repository for Claude Code, copy or merge the rules from `CLAUDE.md` into your repository's root `CLAUDE.md`.

## Installation Command

```bash
# Automated safe installation via DevPilot installer
python adapters/install.py --agent claude-code
```
