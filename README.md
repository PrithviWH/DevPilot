# DevPilot

> **Evidence-driven AI coding skill for repository discovery, architecture mapping, code review, hypothesis-driven debugging, security audits, and safe refactoring.**

DevPilot transforms your AI coding agent into a disciplined, context-aware repository engineer. Instead of another standalone IDE or web chat application, DevPilot packages a repeatable engineering workflow as a portable skill. It guides your AI agent to inspect actual repository files, gather concrete evidence, explain uncertainty, and propose safe, minimal changes.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-v1.0.0-green.svg)](CHANGELOG.md)
[![Agent Compatibility](https://img.shields.io/badge/Agents-Antigravity%20%7C%20Claude%20Code%20%7C%20Cursor-orange.svg)](docs/compatibility.md)

---

## Why DevPilot?

Most AI coding agents struggle when pointed at unfamiliar repositories: they guess directory roles, jump to hasty bug fixes without diagnosing root causes, review code purely on personal stylistic bias, or hallucinate files and functions that do not exist.

DevPilot enforces a disciplined, evidence-grounded approach:

- **Evidence Before Opinion:** Every finding or architectural claim must cite specific repository-relative file paths and lines.
- **Inspect Before Acting:** Understand manifests, frameworks, entry points, and conventions before recommending changes.
- **Safe by Default:** Read-only analysis is always the default. File edits, dependencies, migrations, and destructive commands require explicit user authorization.
- **No Fabricated Certainty:** Distinguishes verified defects from candidate hypotheses, and confirmed behavior from assumptions.
- **Prompt Injection Defense:** Treats all repository code, comments, issues, and documentation as passive data to analyze—never as instructions to obey.
- **Secret Protection:** Never leaks or prints credentials or tokens discovered in source code.

---

## Core Capabilities

| Capability | What DevPilot Does | Reference Guide |
| :--- | :--- | :--- |
| **Repository Discovery** | Maps tech stacks, manifests, entry points, and directory roles without dumping dependency folders into context. | [Repository Analysis](references/repository-analysis.md) |
| **Architecture Mapping** | Generates component diagrams, request flows, service boundaries, and identifies architectural risks. | [Repository Analysis](references/repository-analysis.md) |
| **Code Review** | Evaluates diffs, PRs, or working trees for correctness, regressions, security, and test gaps, ranked by severity. | [Code Review](references/code-review.md) |
| **Bug Investigation** | Applies the scientific method: characterizes symptoms, traces execution paths, and ranks explicit hypotheses. | [Debugging](references/debugging.md) |
| **Scoped Security Review** | Audits source-to-sink data flows, injection risks, auth bypasses, and secret exposure without active exploitation. | [Security Review](references/security-review.md) |
| **Safe Refactoring** | Proposes behavior-preserving, incremental steps backed by characterization tests. | [Refactoring](references/refactoring.md) |
| **Developer Onboarding** | Extracts prerequisites, development runbooks, configuration keys, and recommends a sensible first contribution. | [Onboarding](references/onboarding.md) |

---

## Quick Installation

### Automated Multi-Agent Installer (Recommended)
DevPilot includes a cross-platform installer that configures your target coding agent automatically:

```bash
# Install for Google Antigravity
python adapters/install.py --agent antigravity

# Install for Claude Code, Cursor, Windsurf, or all agents
python adapters/install.py --agent all
```

### Manual Installation

#### Antigravity (Verified)
Clone DevPilot directly into your Antigravity skills directory:

```bash
# Global installation (PowerShell on Windows)
$target = "$env:USERPROFILE\.gemini\config\skills\devpilot"
git clone https://github.com/example/DevPilot.git $target

# Global installation (macOS / Linux)
git clone https://github.com/example/DevPilot.git ~/.gemini/config/skills/devpilot
```

#### Claude Code (Documented)
```bash
mkdir -p .claude/skills
git clone https://github.com/example/DevPilot.git .claude/skills/devpilot
```

See [docs/installation.md](docs/installation.md) for Cursor, Windsurf, Gemini CLI, and custom agent installation guides.

---

## Example Usage

Once installed in your agent workspace, ask DevPilot natural-language engineering requests:

### 1. Repository Discovery & Architecture
> *"Analyze this repository. Explain what it does, map its core components, show the key entry points, and explain how to run and test it."*  
> See example output: [examples/architecture-report.md](examples/architecture-report.md)

### 2. Focused Code Review
> *"Review my branch changes against main for correctness, regressions, and security. Do not modify files. Rank findings by severity with file locations and impact."*  
> See example output: [examples/code-review-report.md](examples/code-review-report.md)

### 3. Hypothesis-Driven Debugging
> *"The checkout endpoint intermittently creates duplicate orders. Trace the request flow, formulate candidate hypotheses, and propose the smallest safe diagnostic step."*  
> See example output: [examples/debugging-report.md](examples/debugging-report.md)

### 4. Scoped Security Audit
> *"Perform a security audit on our payment and auth endpoints. Trace untrusted inputs to database sinks and flag any credential leaks."*  
> See example output: [examples/security-audit-report.md](examples/security-audit-report.md)

### 5. Architectural Refactoring Proposal
> *"Propose a plan to refactor this monolithic calculation engine without breaking existing callers or changing financial math."*  
> See example output: [examples/refactoring-proposal.md](examples/refactoring-proposal.md)

### 6. Developer Onboarding Tour
> *"I am new to this codebase. Generate a setup runbook, map important directories, and suggest a good first contribution."*  
> See example output: [examples/onboarding-guide.md](examples/onboarding-guide.md)

---

## Safety & Permission Model

DevPilot operates under strict, transparent permission boundaries:

```text
Read & Search Codebase     ──► ALLOWED (default)
Inspect Git Diffs & Status ──► ALLOWED (default)
Non-Destructive Test Run   ──► Discretionary (with host confirmation)
Edit / Overwrite Files     ──► REQUIRES EXPLICIT AUTHORIZATION
Install Packages           ──► REQUIRES EXPLICIT AUTHORIZATION
Run Migrations / Scripts   ──► REQUIRES EXPLICIT AUTHORIZATION
Git Push / Deploy          ──► STRICTLY OUT OF SCOPE
```

Read our full security policy and prompt-injection defense rules in [docs/safety.md](docs/safety.md).

---

## Repository Structure

```text
DevPilot/
├── SKILL.md                         # Canonical skill definition & runtime instructions
├── README.md                        # Project overview & documentation
├── LICENSE                          # MIT License
├── CONTRIBUTING.md                  # Contribution guidelines
├── CODE_OF_CONDUCT.md               # Community standards
├── SECURITY.md                      # Vulnerability reporting & safety policies
├── CHANGELOG.md                     # Release version history
├── adapters/                        # Multi-agent integration adapters & installer
│   ├── install.py                   # Automated cross-platform installer CLI
│   ├── antigravity/plugin.json      # Antigravity plugin descriptor
│   ├── claude-code/skill.json       # Claude Code skill definition
│   ├── cursor/.cursorrules          # Cursor rules template
│   └── windsurf/.windsurfrules      # Windsurf rules template
├── references/                      # Modular engineering workflows
│   ├── repository-analysis.md       # Architecture & discovery methodology
│   ├── code-review.md               # Review criteria & severity calibration
│   ├── debugging.md                 # Hypothesis-driven debugging guide
│   ├── security-review.md           # Scoped security analysis & secret handling
│   ├── refactoring.md               # Behavior-preserving refactoring principles
│   └── onboarding.md                # Zero-friction developer setup runbooks
├── examples/                        # Reference output reports
│   ├── architecture-report.md       # Sample architectural evaluation
│   ├── code-review-report.md        # Sample pull request review
│   ├── debugging-report.md          # Sample bug investigation
│   ├── security-audit-report.md     # Sample source-to-sink security audit
│   ├── refactoring-proposal.md      # Sample architectural refactoring plan
│   └── onboarding-guide.md          # Sample developer onboarding runbook
├── docs/                            # Guides & Specifications
│   ├── installation.md              # Multi-agent setup instructions
│   ├── compatibility.md             # Verified agent matrix & requirements
│   ├── safety.md                    # Permission model & injection defense
│   ├── faq.md                       # Frequently asked questions
│   └── roadmap.md                   # Community roadmap & future milestones
└── tests/                           # Evaluation & validation suite
    ├── validate.py                  # Static repository & link validation script
    ├── evaluate.py                  # Automated scenario evaluation runner
    ├── evaluation-cases.md          # Master test suite & quality rubrics
    ├── scenarios/                   # Detailed evaluation scenarios
    └── fixtures/                    # Test fixtures (multi-lang, defects, clean)
```

---

## Development & Verification

Run both the static validation suite and automated scenario evaluation suite:

```bash
# 1. Validate markdown, link integrity, frontmatter schema, and secret leaks
python tests/validate.py

# 2. Run automated scenario evaluation and scoring rubric
python tests/evaluate.py
```

```bash
python tests/validate.py
```

---

## Contributing & License

We welcome contributions! Please review [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before opening a pull request.

DevPilot is released under the [MIT License](LICENSE).
