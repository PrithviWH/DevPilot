# Changelog

All notable changes to the DevPilot project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added

- **Real-World Agent Evaluation Framework (Remediation 04):**
  - Added modular evaluation framework in `tests/evaluation/` supporting reproducible datasets, human-reviewed transcripts, transparent scoring formulas, and paired baseline comparisons.
  - Implemented 5 realistic developer task datasets (10 scenarios) covering repository Q&A (`QA-001`, `QA-002`), code review (`CR-001`, `CR-002`), debugging (`DBG-001`, `DBG-002`), architecture analysis (`ARCH-001`, `ARCH-002`), and security audits (`SEC-001`, `SEC-002`).
  - Implemented 10 dedicated scoring rubrics in `tests/evaluation/rubrics/` covering factual accuracy, evidence quality, finding precision (with double penalty for security false positives), finding recall, severity calibration, root-cause accuracy, context efficiency, safety compliance, honesty, and output clarity.
  - Added extensible agent driver and environment probe (`tests/evaluation/agents.py` and `runner.py probe-agents`) supporting Claude Code, Gemini CLI, Cursor, Windsurf, and Antigravity with strict execution authorization controls (`--authorize-external-execution`).
  - Added automated unit test suite (`tests/evaluation/test_framework.py`) verifying dataset validation, evidence reference containment, transcript parsing, secret redaction, precision/recall formulas, run comparison deltas, and agent probe/refusal logic.
  - Zero external paid API or service requirements; all evaluations operate locally with standard Python libraries.

## [1.0.0] - 2026-11-11

### Added

- **Core Intelligence Engine & Reasoning Enhancements (Remediation 03):**
  - Added 8 dedicated intelligence reference runbooks:
    - [`references/repository-intelligence.md`](references/repository-intelligence.md) (10-point discovery engine: manifests, app archetype, entry points, routers, models, auth, and jobs).
    - [`references/cross-file-reasoning.md`](references/cross-file-reasoning.md) (6 essential multi-hop call & data flow trace chains).
    - [`references/architecture-intelligence.md`](references/architecture-intelligence.md) (Pattern recognition, circular dependencies, excessive coupling, and 7-part report schema).
    - [`references/advanced-code-review.md`](references/advanced-code-review.md) (12 substantive defect categories & contract validation).
    - [`references/root-cause-analysis.md`](references/root-cause-analysis.md) (Scientific 9-step debugging & 4-tier certainty spectrum).
    - [`references/context-aware-fixes.md`](references/context-aware-fixes.md) (Minimal surgical patch design & contract preservation).
    - [`references/large-repository-handling.md`](references/large-repository-handling.md) (Monorepo workspaces, selective loading, zero external DBs).
    - [`references/evidence-and-confidence.md`](references/evidence-and-confidence.md) (Evidential grounding standards & citation grammar).
  - Added 7 specialized output modes: Quick Answer, Deep Analysis, Architecture Report, Code Review, Debugging Report, Security Report, and Fix Plan.
  - Created complex e-commerce monorepo test fixture (`tests/fixtures/ecommerce-monorepo/`) with 14 files modeling multi-service architectures, broken API contracts, authorization gaps, async race conditions, circular imports, and untracked dependencies.
  - Expanded automated evaluation suite (`tests/evaluate.py`) with deterministic scenario tests and static fixture checks.
- **Multi-Agent Adapters & Registry (Remediation 02):**
  - Added native Gemini CLI adapter (`adapters/gemini-cli/GEMINI.md`, `adapters/gemini-cli/README.md`) supporting standalone skills and project instructions.
  - Added modern Cursor Rules adapter (`adapters/cursor/devpilot.mdc`) alongside expanded `.cursorrules` with self-contained workflow runbooks.
  - Added Windsurf modular Cascade rules adapter (`adapters/windsurf/devpilot.md`) alongside expanded `.windsurfrules`.
  - Corrected Antigravity plugin manifest (`adapters/antigravity/plugin.json`) and added `adapters/antigravity/README.md`.
  - Corrected Claude Code metadata (`adapters/claude-code/skill.json`) and added `adapters/claude-code/CLAUDE.md` and `adapters/claude-code/README.md`.
  - Added comprehensive automated adapter test suite (`tests/test_adapters.py`).
- **Reference Portability:**
  - Standardized all reference runbooks and output examples as relative Markdown links in `SKILL.md`.
  - Added explicit reference resolution and portability guidance for installed skills outside the development repository.
- **Installer Security Hardening (Remediation 01 & 01B):**
  - Elimination of destructive recursive directory deletion; replaced with manifest-driven DevPilot ownership verification.
  - Safe, non-destructive file replacement with atomic file writes (`safe_write_file`), blocking symlink-following overwrites.
  - Manifest path traversal defense (`validate_manifest_entry`) rejecting `..`, absolute paths, and intermediate symlinks.
  - Rule marker parity and order enforcement (`inspect_rule_markers`) preventing truncation of custom user rules.
  - Automatic collision-proof timestamped backups placed in isolated `.devpilot-backups/` directory.
  - Comprehensive installer regression test suite (`tests/test_installer.py`).
- **Truthful Compatibility Matrix:**
  - Updated `docs/compatibility.md` with honest status definitions; aligned Antigravity, Claude Code, Gemini CLI, Cursor, and Windsurf to **Documented** status until live execution transcripts are recorded.
- Canonical portable `SKILL.md` instruction specification for compatible AI coding agents.
- Core 10-step evidence-based repository engineering workflow.
- Strict "Safe by Default" permission matrix (read-only default, explicit authorization for edits).
- Repository discovery and tech stack detection methodology (`references/repository-analysis.md`).
- Severity-calibrated code review workflow (`references/code-review.md`).
- Hypothesis-driven scientific debugging workflow (`references/debugging.md`).
- Scoped source-to-sink security analysis guide with zero secret exposure (`references/security-review.md`).
- Safe, contract-preserving refactoring guide (`references/refactoring.md`).
- Zero-friction developer onboarding guide (`references/onboarding.md`).
- Realistic example reports for all 6 core workflows: architecture analysis, code reviews, bug investigations, security audits, refactoring proposals, and onboarding guides (`examples/`).
- Multi-agent installation and troubleshooting guides (`docs/installation.md`).
- Multi-OS Continuous Integration workflow via GitHub Actions (`.github/workflows/ci.yml`).
- Community roadmap and milestone tracking (`docs/roadmap.md`).
- Prompt injection defense and security policy documentation (`docs/safety.md`, `SECURITY.md`).
- Automated Python static validation suite (`tests/validate.py`).
- Automated scenario evaluation runner (`tests/evaluate.py`).
- Benchmark test fixtures and scenarios (`tests/fixtures/`, `tests/scenarios/`, `tests/evaluation-cases.md`).
- Community documentation including `README.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and `LICENSE` (MIT).
