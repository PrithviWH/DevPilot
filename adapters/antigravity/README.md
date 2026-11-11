# DevPilot Antigravity Adapter

This directory provides integration metadata for Google Antigravity.

## Integration Mechanisms

Google Antigravity natively supports two customization formats:

### 1. Standalone Skill (Primary & Recommended)
Antigravity automatically discovers skills containing a `SKILL.md` file with standard YAML frontmatter:
- **Global skills:** `~/.gemini/config/skills/devpilot/`
- **Workspace skills:** `.agents/skills/devpilot/` or `.gemini/skills/devpilot/`

When installed as a standalone skill:
- `SKILL.md` provides core workflow instructions and activation triggers.
- Supporting reference runbooks are located in `references/` relative to `SKILL.md`.
- Antigravity uses progressive disclosure: skill descriptions are indexed, and full instructions/references are loaded on demand.

### 2. Plugin Bundle
If packaged as an Antigravity plugin:
- `plugin.json` serves as the manifest marker declaring the plugin metadata.
- Skills provided by the plugin reside in `skills/devpilot/SKILL.md`.

## Installation Command

```bash
# Automated safe installation via DevPilot installer
python adapters/install.py --agent antigravity
```
