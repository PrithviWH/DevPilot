# DevPilot Windsurf Adapter

This directory provides integration files for Codeium's Windsurf IDE.

## Integration Mechanisms

Windsurf supports project-level rules:

### 1. Root Rules File (`.windsurfrules`)
Placed in your project root:
- The installer safely appends or updates a delimited rules block (`# >>> BEGIN DEVPILOT RULES >>> ... # <<< END DEVPILOT RULES <<<`).
- Preserves all surrounding custom user instructions.

### 2. Modular Cascade Rules (`.windsurf/rules/devpilot.md`)
Placed in `.windsurf/rules/`:
- Provides scoped rules for Cascade.
- Kept modular alongside any team-specific rules.

## Installation Commands

```bash
# Install to project .windsurfrules (default)
python adapters/install.py --agent windsurf

# Or install to modular rules directory
python adapters/install.py --agent windsurf --target-dir .windsurf/rules/devpilot.md
```
