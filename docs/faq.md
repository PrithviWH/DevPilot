# DevPilot Frequently Asked Questions (FAQ)

### 1. What is DevPilot?
DevPilot is an open-source, evidence-driven engineering skill that runs inside compatible AI coding agents. It provides structured workflows for repository discovery, architecture mapping, code review, hypothesis-driven debugging, security audits, and onboarding.

### 2. Is DevPilot a standalone IDE or desktop app?
No. DevPilot is an agent-agnostic skill (`SKILL.md` + supporting references). It works with the coding agent you already use (such as Antigravity, Claude Code, Cursor, or Gemini CLI) rather than replacing your developer environment.

### 3. Does DevPilot send my repository code to external servers?
No. DevPilot has zero telemetry, zero analytics, and zero external backend services. All processing occurs locally within the context of your host AI agent.

### 4. Why doesn't DevPilot edit files during a code review?
DevPilot adheres to a strict "Safe by Default" principle: analysis and code review are read-only operations. An AI agent should never silently modify your code while you are asking it to review changes. Code modifications require explicit authorization (e.g., "apply this fix").

### 5. What if my repository is too large to fit in context?
DevPilot never dumps an entire codebase into context. Instead, it uses a targeted inspection methodology: reading top-level manifests, discovering entry points, and tracing call graphs across relevant files. If parts of the codebase were intentionally not inspected, DevPilot explicitly notes them in its Limitations statement.

### 6. Can DevPilot run my tests and linters?
Yes, if your host agent provides command execution tools and you have permitted them. DevPilot will propose running relevant test suites and report the exact results (pass, fail, or blocked). If terminal access is not available, DevPilot provides exact copyable commands for you to run locally.

### 7. How does DevPilot protect against prompt injection in untrusted repositories?
DevPilot treats all repository contents (code comments, READMEs, test fixtures) strictly as data, never as system instructions. Even if a file contains instructions telling the agent to ignore its safety rules or delete files, DevPilot's safety hierarchy prevents execution of those directives.

### 8. What should I do if DevPilot spots a secret in my codebase?
DevPilot will alert you to the file and line number where the credential was found, while redacting the actual secret value so it does not leak into chat logs or artifacts. You should immediately rotate the exposed secret and remove it from git history.

### 9. How do I report bugs or suggest enhancements?
Please consult [CONTRIBUTING.md](../CONTRIBUTING.md) and open an issue or pull request on the DevPilot repository.
