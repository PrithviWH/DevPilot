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

### 2. Native Plugin Bundle (Antigravity Desktop App & IDE)
If packaged as an Antigravity plugin:
- `plugin.json` serves as the manifest marker at the plugin root (`~/.gemini/config/plugins/devpilot/plugin.json` or `.agents/plugins/devpilot/plugin.json`).
- Skills provided by the plugin reside in `skills/devpilot/SKILL.md` alongside `references/` and `examples/`.

## Installation Commands

```bash
# 1. Install as a Standalone Skill (~/.gemini/config/skills/devpilot/)
python adapters/install.py --agent antigravity

# 2. Or install as a Native Antigravity Plugin Bundle (~/.gemini/config/plugins/devpilot/)
python adapters/install.py --agent antigravity-plugin
```

> [!TIP] Zero-CLI Setup (Antigravity Desktop App / IDE)
> No CLI setup is required to use DevPilot in Antigravity Desktop App or IDE. Simply copy `SKILL.md`, `references/`, and `examples/` into `.agents/skills/devpilot/` inside any project workspace (or into `~/.gemini/config/skills/devpilot/` globally), and Antigravity indexes it automatically.
