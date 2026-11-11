# DevPilot

> **Evidence-driven AI coding skill for repository discovery, architecture mapping, code review, hypothesis-driven debugging, security audits, and safe refactoring.**

DevPilot transforms your AI coding agent into a disciplined, context-aware repository engineer. Instead of another standalone IDE or web chat application, DevPilot packages a repeatable engineering workflow as a portable skill. It guides your AI agent to inspect actual repository files, gather concrete evidence, explain uncertainty, and propose safe, minimal changes.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-v1.0.0-green.svg)](CHANGELOG.md)
[![Agent Adapters](https://img.shields.io/badge/Adapters-5%20Built%20(Tier%202)-blue.svg)](docs/compatibility.md)
[![Runtime Verification](https://img.shields.io/badge/Runtime%20Verification-Pilot%20Phase-orange.svg)](docs/compatibility.md)
[![Live Benchmarks](https://img.shields.io/badge/Live%20Benchmarks-NOT%20RUN-lightgrey.svg)](tests/evaluation/README.md)

---

> [!IMPORTANT]
> **Single Source of Truth (SSOT) Architecture & Compatibility Status:**
> - **Instruction SSOT:** [`SKILL.md`](SKILL.md) is the canonical Level 1 runtime specification for AI agents. Extended domain methodologies reside in [`references/`](references/). This README is an onboarding and architectural portal; it links to rather than duplicates runtime rule specifications.
> - **3-Tier Compatibility:** All 5 supported agents (Antigravity, Claude Code, Gemini CLI, Cursor, Windsurf) are currently **Tier 2 (Adapter-Verified)**—their file generation, syntax, and directory layout are verified by automated tests. None are marked **Tier 1 (Runtime-Verified)** until empirical multi-turn benchmarks are recorded in `tests/evaluation/results/`.
> - **Benchmark Status:** Static fixture evaluations (`tests/evaluate.py`) pass 100%, but live agent benchmarks remain **NOT RUN** pending authorized external execution.

## Documentation Architecture & Single Source of Truth (SSOT)

To prevent instruction drift and ensure reproducible AI behavior, DevPilot strictly organizes its documentation into a 4-tier hierarchy:

| Level | Document | Audience | Role & Authority |
| :--- | :--- | :--- | :--- |
| **Level 1** | [`SKILL.md`](SKILL.md) | AI Agents | **Canonical Runtime Specification.** Contains the complete progressive disclosure index, discovery heuristics, review guidelines, debugging protocols, and safety gates. |
| **Level 2** | [`references/*.md`](references/) | AI Agents (on-demand) | **Canonical Domain Runbooks.** Specialized deep-dive guides (e.g. `root-cause-analysis.md`, `cross-file-reasoning.md`) loaded dynamically only when the active task requires them. |
| **Level 3** | [`README.md`](README.md) & [`docs/*.md`](docs/) | Developers & Evaluators | **Product & Operational Portal.** Onboarding, [compatibility matrix](docs/compatibility.md), [context & token budget](docs/context-profile.md), safety constraints, roadmap, and [test harness documentation](tests/evaluation/README.md). Links to Level 1 & 2 without duplicating rule text. |
| **Level 4** | [`PRD.md`](PRD.md) | System Architects | **Historical Design Baseline.** Foundational product requirements and initial engineering design specification. |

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

## Core Capabilities & Intelligence Modules

DevPilot organizes advanced repository intelligence across modular, progressive reference runbooks:

| Capability                    | What DevPilot Does                                                                                 | Reference Guide                                                      |
| :---------------------------- | :------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------- |
| **Repository Intelligence**   | 10-point discovery: manifests, app archetype, entry points, routers, models, auth, and jobs.       | [Repository Intelligence](references/repository-intelligence.md)     |
| **Cross-File Reasoning**      | Traces multi-hop call graphs: API ──► Controller ──► Service ──► Repository ──► Database.          | [Cross-File Reasoning](references/cross-file-reasoning.md)           |
| **Architecture Intelligence** | Pattern recognition, circular dependencies, excessive coupling, and 7-part report schema.          | [Architecture Intelligence](references/architecture-intelligence.md) |
| **Advanced Code Review**      | 12 substantive defect categories: logic, nulls, race conditions, async, resource leaks, contracts. | [Advanced Code Review](references/advanced-code-review.md)           |
| **Root-Cause Analysis**       | Scientific 9-step debugging methodology, 4-tier certainty spectrum, and backward slicing.          | [Root-Cause Analysis](references/root-cause-analysis.md)             |
| **Context-Aware Fixes**       | Minimal surgical patch formulation, convention preservation, and downstream contract safety.       | [Context-Aware Fixes](references/context-aware-fixes.md)             |
| **Large Repository Handling** | Monorepo workspaces, selective file loading, directory exclusion rules, and zero external infra.   | [Large Repository Handling](references/large-repository-handling.md) |
| **Evidence & Confidence**     | Evidential grounding standards, citation grammar, and prohibition of fabricated claims.            | [Evidence & Confidence](references/evidence-and-confidence.md)       |
| **Scoped Security Review**    | Audits source-to-sink data flows, injection risks, auth bypasses, and secret exposure.             | [Security Review](references/security-review.md)                     |
| **Developer Onboarding**      | Extracts prerequisites, development runbooks, configuration keys, and first contribution guide.    | [Onboarding](references/onboarding.md)                               |

---

## Supported Output Modes

DevPilot tailors its output to the task complexity:

1. **Quick Answer:** Short, direct answers citing exact file paths without unnecessary chatter.
2. **Deep Analysis:** Thorough evaluations of complex multi-service flows with dependency graphs.
3. **Architecture Report:** Structured 7-part overview covering components, flows, risks, and recommendations.
4. **Code Review:** Substantive findings prioritized by severity (Critical down to Informational).
5. **Debugging Report:** Symptom, execution paths, backward-sliced evidence, hypotheses, and minimal fixes.
6. **Security Report:** Scoped source-to-sink vulnerability reviews with complete credential redaction.
7. **Fix Plan:** Minimal implementation plan with affected files, downstream impact, and verification tests.

---

## Quick Installation

### Automated Multi-Agent Installer (Recommended)

DevPilot includes a cross-platform installer that configures your target coding agent automatically:

```bash
# Install for Google Antigravity (global skill)
python adapters/install.py --agent antigravity

# Install for Claude Code (global skill)
python adapters/install.py --agent claude-code

# Install for Gemini CLI (global skill)
python adapters/install.py --agent gemini-cli

# Install for Cursor IDE (project .cursorrules)
python adapters/install.py --agent cursor

# Or install for modern Cursor rules in .cursor/rules/
python adapters/install.py --agent cursor --target-dir .cursor/rules/devpilot.mdc

# Install for Windsurf IDE (project .windsurfrules)
python adapters/install.py --agent windsurf

# Install across all supported agents
python adapters/install.py --agent all
```

### Manual Installation

#### Antigravity (Documented)

Clone DevPilot directly into your Antigravity skills directory:

```bash
# Global installation (PowerShell on Windows)
$target = "$env:USERPROFILE\.gemini\config\skills\devpilot"
git clone https://github.com/PrithviWH/DevPilot.git $target

# Global installation (macOS / Linux)
git clone https://github.com/PrithviWH/DevPilot.git ~/.gemini/config/skills/devpilot
```

#### Claude Code (Documented)

```bash
mkdir -p ~/.claude/skills/devpilot
git clone https://github.com/PrithviWH/DevPilot.git ~/.claude/skills/devpilot
```

#### Gemini CLI (Documented)

```bash
mkdir -p ~/.gemini/skills/devpilot
git clone https://github.com/PrithviWH/DevPilot.git ~/.gemini/skills/devpilot
```

See [docs/installation.md](docs/installation.md) for Cursor, Windsurf, and custom agent installation guides.

---

## Example Usage

Once installed in your agent workspace, ask DevPilot natural-language engineering requests:

### 1. Repository Discovery & Architecture

> _"Analyze this repository. Explain what it does, map its core components, show the key entry points, and explain how to run and test it."_  
> See example output: [examples/architecture-report.md](examples/architecture-report.md)

### 2. Focused Code Review

> _"Review my branch changes against main for correctness, regressions, and security. Do not modify files. Rank findings by severity with file locations and impact."_  
> See example output: [examples/code-review-report.md](examples/code-review-report.md)

### 3. Hypothesis-Driven Debugging

> _"The checkout endpoint intermittently creates duplicate orders. Trace the request flow, formulate candidate hypotheses, and propose the smallest safe diagnostic step."_  
> See example output: [examples/debugging-report.md](examples/debugging-report.md)

### 4. Scoped Security Audit

> _"Perform a security audit on our payment and auth endpoints. Trace untrusted inputs to database sinks and flag any credential leaks."_  
> See example output: [examples/security-audit-report.md](examples/security-audit-report.md)

### 5. Architectural Refactoring Proposal

> _"Propose a plan to refactor this monolithic calculation engine without breaking existing callers or changing financial math."_  
> See example output: [examples/refactoring-proposal.md](examples/refactoring-proposal.md)

### 6. Developer Onboarding Tour

> _"I am new to this codebase. Generate a setup runbook, map important directories, and suggest a good first contribution."_  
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
│   ├── antigravity/                 # Antigravity plugin manifest & skill docs
│   ├── claude-code/                 # Claude Code skill descriptor & CLAUDE.md
│   ├── gemini-cli/                  # Gemini CLI skill descriptor & GEMINI.md
│   ├── cursor/                      # Cursor .cursorrules & devpilot.mdc
│   └── windsurf/                    # Windsurf .windsurfrules & devpilot.md
├── references/                      # Modular engineering workflows & intelligence
│   ├── repository-intelligence.md   # 10-point discovery engine: stack, routes, models, auth
│   ├── cross-file-reasoning.md      # 6 essential multi-hop call & data flow trace chains
│   ├── architecture-intelligence.md # Pattern recognition, circular dependencies, coupling
│   ├── advanced-code-review.md      # 12 substantive defect categories & contract validation
│   ├── root-cause-analysis.md       # Scientific 9-step debugging & 4-tier certainty spectrum
│   ├── context-aware-fixes.md       # Minimal surgical patch design & contract preservation
│   ├── large-repository-handling.md # Monorepo workspaces, selective loading, zero external DBs
│   ├── evidence-and-confidence.md   # Evidential grounding standards & citation grammar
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
│   ├── compatibility.md             # 3-Tier agent compatibility matrix
│   ├── context-profile.md           # Token budget & progressive disclosure guide
│   ├── safety.md                    # Permission model & injection defense
│   ├── faq.md                       # Frequently asked questions
│   └── roadmap.md                   # Community roadmap & future milestones
└── tests/                           # Evaluation & validation suite
    ├── validate.py                  # Static repository & link validation script
    ├── evaluate.py                  # Deterministic scenario evaluation suite (static fixture checks)
    ├── test_installer.py            # Installer safety & security regression suite
    ├── test_adapters.py             # Multi-agent adapter integration suite
    ├── evaluation-cases.md          # Master test suite & quality rubrics
    ├── scenarios/                   # Detailed evaluation scenarios
    └── fixtures/                    # Test fixtures (ecommerce-monorepo, multi-lang, defects, clean)
```

---

## Development & Verification

> [!NOTE]
> **Benchmark Status: Live benchmarks are NOT RUN.** The static scenario evaluations in `tests/evaluate.py` verify deterministic fixture code and intelligence heuristics only; they do not measure live agent performance. Real-world agent behavior and paired baseline comparisons are measured exclusively through the evaluation framework in `tests/evaluation/`. All live agent benchmarks remain marked **NOT RUN** until live multi-turn transcripts are authorized and recorded.

Run the full testing and static validation suites:

```bash
# 1. Validate markdown, link integrity, frontmatter schema, and secret leaks
python tests/validate.py

# 2. Run deterministic fixture checks (static checks, not agent benchmarks)
python tests/evaluate.py

# 3. Run installer safety & security regression tests
python tests/test_installer.py

# 4. Run multi-agent adapter integration tests
python tests/test_adapters.py

# 5. Validate real-world evaluation datasets without executing fixture code
python tests/evaluation/runner.py validate

# 6. Probe installed AI coding agent CLI tools and execution modes
python tests/evaluation/runner.py probe-agents

# 7. Run evaluation framework unit tests
python tests/evaluation/test_framework.py
```

For human-reviewed agent evaluations, transcript intake, scoring formulas, agent probing, and baseline comparisons, see [tests/evaluation/README.md](tests/evaluation/README.md). Automated evaluations run on local synthetic fixtures; live agent executions require explicit authorization and all live agent benchmarks remain marked **NOT RUN** until empirical multi-turn transcripts are recorded.

---

## Contributing & License

We welcome contributions! Please review [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before opening a pull request.

DevPilot is released under the [MIT License](LICENSE).
