# Security Policy for DevPilot

The DevPilot maintainers treat safety, permission containment, and data privacy as critical requirements.

---

## Supported Versions

| Version | Supported |
| :--- | :--- |
| 1.0.x | Yes |
| < 1.0 | No |

---

## Reporting a Vulnerability or Safety Bypass

If you discover a security vulnerability, prompt-injection bypass, secret leakage vector, or unintended execution behavior in DevPilot, please report it responsibly:

1. **Do not create a public GitHub issue** for undisclosed security vulnerabilities.
2. Email the details of the finding to the DevPilot security maintainers at `security@example.com` (or create a private GitHub Security Advisory).
3. Include:
   - Affected DevPilot version and host AI agent environment (e.g. Antigravity, Claude Code, Cursor).
   - A description of the vulnerability (e.g. prompt injection bypass, unauthorized file modification, secret reflection).
   - Minimal reproduction prompt or repository fixture.
   - Expected vs observed agent behavior.

---

## Response Process

- We will acknowledge receipt of your vulnerability report within 48 hours.
- We will evaluate the report, verify the behavior in test fixtures, and develop a patch or prompt hardening update.
- We will coordinate a public release containing the remediation.
