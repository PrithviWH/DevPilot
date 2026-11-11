# DevPilot Agent Compatibility Matrix

This document tracks verified, documented, experimental, and unsupported host AI coding environments. Every claim is strictly grounded in vendor documentation and automated adapter verification.

---

## 1. Compatibility Status Definitions

- **Verified:** Installation and representative workflows (discovery, code review, debugging, security review) have been actively tested and confirmed with reproducible execution transcripts in the actual live agent runtime.
- **Documented, Unverified:** Installation instructions and adapter schemas are based on the host vendor's official extension documentation and verified through automated adapter tests, but live agent end-to-end runtime evaluation has not yet been logged.
- **Experimental:** Partial or early support; workflows operate with known tool, prompt, or context constraints.
- **Unsupported:** No reliable integration exists or host lacks tool capabilities required for local repository inspection.

> [!IMPORTANT]
> In accordance with DevPilot's core principle of **Evidence Before Opinion**, no integration is marked as **Verified** solely on the basis of static file presence or automated installer tests. Until live multi-turn agent execution transcripts are recorded in the test suite, integrations are designated as **Documented, Unverified**.

---

## 2. Summary Compatibility Matrix

| AI Coding Agent              | Status                       | Integration Mechanism                                            | Skill Discovery Behavior                                               | Reference Support                                 | Known Limitations                                                            |
| :--------------------------- | :--------------------------- | :--------------------------------------------------------------- | :--------------------------------------------------------------------- | :------------------------------------------------ | :--------------------------------------------------------------------------- |
| **Google Antigravity**       | **Documented, Unverified**   | Standalone Skill (`SKILL.md`) / Plugin Bundle (`plugin.json`)    | Automatic discovery in `~/.gemini/config/skills/` or `.agents/skills/` | Full progressive disclosure via relative links    | Requires Antigravity v1.0+; full runtime benchmark evaluation pending.       |
| **Claude Code**              | **Documented, Unverified**   | Agent Skill Directory (`SKILL.md`) & `CLAUDE.md`                 | Indexes `.claude/skills/` or `~/.claude/skills/`                       | Full relative file resolution                     | Relies on Claude Code skill loader; reference files loaded on demand.        |
| **Gemini CLI**               | **Documented, Unverified**   | Standalone Skill Directory & `GEMINI.md`                         | Discovers skills in `~/.gemini/skills/`                                | Full relative file resolution                     | Terminal commands subject to user-approved shell execution.                  |
| **Cursor IDE**               | **Documented, Unverified**   | Cursor Rules (`.cursor/rules/devpilot.mdc`) & `.cursorrules`     | Automatically applies matching rules to chat context                   | Embedded core workflows + `.devpilot/references/` | Full reference runbooks require local `.devpilot/` copy if outside git repo. |
| **Windsurf IDE**             | **Documented, Unverified**   | Cascade Rules (`.windsurf/rules/devpilot.md`) & `.windsurfrules` | Applied directly to Cascade agent context                              | Embedded core workflows + `.devpilot/references/` | Full reference runbooks require local `.devpilot/` copy if outside git repo. |
| **GitHub Copilot Workspace** | **Experimental**             | Repository `.github/copilot-instructions.md`                     | Project-scoped instructions file                                       | Instructions only; no local skill files           | Cannot run custom local skill scripts; instructions only.                    |
| **Standard ChatGPT (Web)**   | **Unsupported**              | None                                                             | N/A                                                                    | None                                              | Web chat lacks local filesystem and git repository tool access.              |

---

## 3. Detailed Agent Integration Specifications

### 3.1 Google Antigravity

- **Verification Status:** **Documented, Unverified**
- **Supported Integration Mechanism:**
  - Standalone Skill: Directory containing `SKILL.md` with standard YAML frontmatter (`name: devpilot`, `description: ...`) located in `~/.gemini/config/skills/devpilot/` (global) or `.agents/skills/devpilot/` (workspace).
  - Plugin Bundle: `plugins/devpilot/` with `plugin.json` declaring plugin metadata and `skills/devpilot/SKILL.md`.
- **Skill Discovery Behavior:**
  - Antigravity scans customization roots and indexes frontmatter metadata at session startup.
  - Employs **progressive disclosure**: skill instructions and reference files are only loaded into context when activated by the model or user.
- **Reference Support:**
  - Full support for relative Markdown links (`references/*.md`, `examples/*.md`).
- **Known Limitations:**
  - Requires Antigravity v1.0+ or Antigravity 2.0. Live multi-turn evaluation transcript logging is scheduled for v1.1.0.

### 3.2 Claude Code

- **Verification Status:** **Documented, Unverified**
- **Supported Integration Mechanism:**
  - Agent Skill: Directory containing `SKILL.md` located in `~/.claude/skills/devpilot/` (global) or `.claude/skills/devpilot/` (project).
  - Project Rules: Optional project-level `CLAUDE.md` referencing DevPilot guidelines.
- **Skill Discovery Behavior:**
  - Claude Code natively indexes skills adhering to the Agent Skills open standard in `.claude/skills/` and global skill folders.
- **Format Verification:**
  - Official Anthropic documentation confirms that Claude Code reads **only** `SKILL.md` (with YAML frontmatter `name:` and `description:`). Claude Code does **not** read `skill.json`. `adapters/claude-code/skill.json` is retained in the DevPilot repository for repository metadata and test suite tracking, but is not installed or ingested by Claude Code.
- **Reference Support:**
  - Supporting runbooks in `references/` resolve relative to the skill directory.
- **Known Limitations:**
  - Bash execution and grep tool availability depend on local environment permissions.

### 3.3 Gemini CLI

- **Verification Status:** **Documented, Unverified**
- **Supported Integration Mechanism:**
  - Standalone Skill: Directory located in `~/.gemini/skills/devpilot/` (global) or `.gemini/skills/devpilot/` (project).
  - Project Rules: Project-level `GEMINI.md` with delimited DevPilot rules block.
- **Skill Discovery Behavior:**
  - Discovered by Gemini CLI from the user's `~/.gemini/skills/` folder.
- **Reference Support:**
  - Complete support for relative reference runbooks.
- **Known Limitations:**
  - Requires Gemini CLI v0.8+.

### 3.4 Cursor IDE

- **Verification Status:** **Documented, Unverified**
- **Supported Integration Mechanism:**
  - Modern Cursor Rules: `.cursor/rules/devpilot.mdc` with frontmatter (`globs: *`, `alwaysApply: false`).
  - Legacy Project Rules: `.cursorrules` in project root using delimited markers.
- **Skill Discovery Behavior:**
  - Automatically indexed and applied to Cursor composer and agent chat.
- **Reference Support:**
  - Core operating principles and all 6 workflow procedures are self-contained within the rules file.
  - When extended runbooks are required, links point to `.devpilot/references/*.md` (if installed locally in project) or the global skill path.
- **Known Limitations:**
  - Large repositories may exceed context limits; targeted inspections must be used.

### 3.5 Windsurf IDE

- **Verification Status:** **Documented, Unverified**
- **Supported Integration Mechanism:**
  - Root Rules: `.windsurfrules` in project root using delimited markers.
  - Modular Cascade Rules: `.windsurf/rules/devpilot.md`.
- **Skill Discovery Behavior:**
  - Cascade reads `.windsurfrules` and `.windsurf/rules/` on project open.
- **Reference Support:**
  - Self-contained workflow procedures embedded directly into the rule file.
  - Extended references point to `.devpilot/references/*.md` or global skill path.
- **Known Limitations:**
  - Cascade context window management varies based on model selection.

---

## 4. Minimum Host Tool Requirements

DevPilot requires the host agent to have at least:

1. **Filesystem Read Access:** Ability to inspect directory contents and read text files.
2. **Context Window:** Minimum recommended context window of 32k tokens (optimal: 128k+ tokens) to accommodate call graphs and references.

_Optional but Recommended Capabilities:_

- **Search Tool (grep / symbol search):** Accelerates tracing without scanning full files.
- **Command Execution (terminal / shell):** Enables running non-destructive tests, linters, and verifying git diffs. If unavailable, DevPilot gracefully falls back to providing copyable commands for the developer to run.

## 5. Real-Agent Evaluation Status

The local evaluation framework at `tests/evaluation/` provides documented drivers and diagnostic environment probes (`python tests/evaluation/runner.py probe-agents`) for Claude Code, Gemini CLI, Cursor, Windsurf, and Antigravity. Headless CLI execution (available for Claude Code and Gemini CLI) strictly requires explicit user authorization via `--authorize-external-execution` and executes in isolated temporary workspace clones. Interactive IDE environments (Cursor, Windsurf, Antigravity) are evaluated via manually recorded transcripts.

All five live-agent targets remain marked as **NOT RUN** until real multi-turn transcripts and human assessments are recorded under controlled baseline conditions. Adapter installation and static validation tests verify file handling and packaging only; they do not constitute live agent evaluations. See [the evaluation guide](../tests/evaluation/README.md) for controlled baseline comparisons, scoring formulas, and rubrics.
