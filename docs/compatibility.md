# DevPilot Agent Compatibility Matrix

This document tracks verified, documented, experimental, and unsupported host AI coding environments. Every claim is grounded in actual testing or documented interfaces.

---

## 1. Compatibility Status Definitions

- **Verified:** Installation and representative workflows (discovery, code review, debugging, security review) have been actively tested and confirmed against the stated agent version.
- **Documented:** Installation instructions exist based on the host vendor's documented extension format, but comprehensive automated end-to-end evaluation has not yet been executed.
- **Experimental:** Partial or early support; workflows operate with known tool or prompt constraints.
- **Not Supported:** No usable integration exists or host lacks tool capabilities required for repository inspection.

---

## 2. Compatibility Matrix

| AI Coding Agent | Status | Verified / Tested Version | Installation Path | Tool Requirements | Known Limitations |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Google Antigravity** | **Verified** | v1.0+ / 2.0 (Nov 2026) | `~/.gemini/config/skills/devpilot/` or `.gemini/skills/devpilot/` | File read, dir list, search, run command | Full support for references, progressive disclosure, and artifacts. |
| **Claude Code** | **Documented** | CLI (v0.2+) | `.claude/skills/devpilot/` or project root | File read, grep, bash execution | Relies on Claude Code skill loader; reference files loaded on demand. |
| **Cursor IDE** | **Documented** | v0.39+ | `.cursorrules` or `.cursor/rules/` | File read, codebase indexing | Progressive loading depends on context window; best with explicit references. |
| **Windsurf** | **Documented** | v1.0+ | `.windsurfrules` | File read, search | Requires copying core rules into rules file. |
| **Gemini CLI** | **Documented** | v0.8+ | `~/.gemini/skills/` | File read, terminal | Standard YAML skill format supported. |
| **GitHub Copilot Workspace**| **Experimental** | Web Preview | Repository `.github/copilot-instructions.md` | Context files | Cannot run custom local skill scripts; instructions only. |
| **Standard ChatGPT (Web)** | **Not Supported** | N/A | N/A | No local repo access | Web chat cannot access local filesystem or git repositories. |

---

## 3. Minimum Host Tool Requirements

DevPilot requires the host agent to have at least:
1. **Filesystem Read Access:** Ability to inspect directory contents and read text files.
2. **Context Window:** Minimum recommended context window of 32k tokens (optimal: 128k+ tokens) to accommodate call graphs and references.

*Optional but Recommended Capabilities:*
- **Search Tool (grep / symbol search):** Accelerates tracing without scanning full files.
- **Command Execution (terminal / shell):** Enables running non-destructive tests, linters, and verifying git diffs. If unavailable, DevPilot gracefully falls back to providing copyable commands for the developer to run.
