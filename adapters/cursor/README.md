# DevPilot Cursor Adapter

This directory provides integration files for Cursor IDE.

## Integration Mechanisms

Cursor supports two rule systems:

### 1. Legacy / Single-File Rules (`.cursorrules`)
Placed in your project root:
- The installer safely appends or updates a delimited rules block (`# >>> BEGIN DEVPILOT RULES >>> ... # <<< END DEVPILOT RULES <<<`).
- Preserves all surrounding custom user instructions.

### 2. Modern Modular Rules (`.cursor/rules/devpilot.mdc`)
Introduced in modern Cursor releases:
- Placed in `.cursor/rules/devpilot.mdc`.
- Contains rule metadata frontmatter (`description`, `globs`, `alwaysApply`).
- Automatically applied to conversations in Cursor.

## Installation Commands

```bash
# Install to project .cursorrules (default)
python adapters/install.py --agent cursor

# Or install as modern modular rule in .cursor/rules/
python adapters/install.py --agent cursor --target-dir .cursor/rules/devpilot.mdc
```
