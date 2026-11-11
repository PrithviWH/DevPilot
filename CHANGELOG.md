# Changelog

All notable changes to the DevPilot project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] - 2026-11-11

### Added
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
- Multi-agent compatibility matrix and installation guides (`docs/installation.md`, `docs/compatibility.md`).
- Multi-agent integration adapters for Antigravity, Claude Code, Cursor, and Windsurf (`adapters/`).
- Cross-platform automated installer CLI (`adapters/install.py`).
- Multi-OS Continuous Integration workflow via GitHub Actions (`.github/workflows/ci.yml`).
- Community roadmap and milestone tracking (`docs/roadmap.md`).
- Prompt injection defense and security policy documentation (`docs/safety.md`, `SECURITY.md`).
- Automated Python static validation suite (`tests/validate.py`).
- Automated scenario evaluation runner (`tests/evaluate.py`) scoring across 10 quality dimensions.
- Benchmark test fixtures and scenarios (`tests/fixtures/`, `tests/scenarios/`, `tests/evaluation-cases.md`).
- Community documentation including `README.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and `LICENSE` (MIT).
