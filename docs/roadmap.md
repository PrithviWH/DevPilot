# DevPilot Project Roadmap

This document outlines the development phases, upcoming milestones, and community contribution priorities for DevPilot.

---

## 1. Release Milestones

### Phase 0: Foundation (Completed - v1.0.0)

- [x] Standard YAML frontmatter specification adhering to portable skill standards.
- [x] 8 Core operating principles and "Safe by Default" permission matrix.
- [x] Basic repository scaffolding and MIT licensing.

### Phase 1: MVP Core Workflows (Completed - v1.0.0)

- [x] Canonical `SKILL.md` instruction specification.
- [x] Targeted repository discovery & tech stack detection without dependency dumping.
- [x] Whole-repository Q&A and architecture mapping.
- [x] Severity-calibrated code review workflow and deduplication rules.
- [x] Scientific hypothesis-driven debugging workflow.
- [x] Scope discipline and read-only defaults.

### Phase 2: Quality & Portability (Completed - v1.0.0)

- [x] Scoped source-to-sink security audit workflow with strict secret redaction.
- [x] Behavior-preserving refactoring guide and characterization testing.
- [x] Developer onboarding workflow and quickstart runbook generator.
- [x] 6 Reusable reference reports covering all engineering workflows in `examples/`.
- [x] Agent adapters for Antigravity, Claude Code, Cursor, and Windsurf in `adapters/`.
- [x] Cross-platform installer CLI (`adapters/install.py`).
- [x] Automated static validation suite (`tests/validate.py`).
- [x] Automated scenario evaluation suite (`tests/evaluate.py`) with 10 quality dimensions.
- [x] GitHub Actions multi-OS continuous integration pipeline (`.github/workflows/ci.yml`).

### Phase 3: Community Growth & Empirical Verification (Current Milestone)

- [x] Formalize 3-Tier Compatibility Model (`docs/compatibility.md`) and Single Source of Truth (SSOT) documentation hierarchy.
- [x] Formally profile token consumption and progressive disclosure budgets in [`docs/context-profile.md`](context-profile.md).
- [x] Add local scenario datasets across 5 core categories (repository Q&A, code review, debugging, architecture, security).
- [x] Add 10 dedicated evaluation rubrics and transparent scoring formulas in `tests/evaluation/rubrics/`.
- [x] Add multi-agent diagnostic probing (`probe-agents`) and authorized headless execution drivers in `tests/evaluation/agents.py`.
- [ ] Execute first live empirical pilot benchmark on Gemini CLI (`DBG-001` concurrency defect).
- [ ] Elevate agent adapters from **Tier 2 (Adapter-Verified)** to **Tier 1 (Runtime-Verified)** with published execution transcripts.
- [ ] Language-Specific Tracing Guides:
  - Deep-dive AST and call-path tracing patterns for Rust (`references/tracing/rust.md`).
  - Deep-dive goroutine and channel concurrency review for Go (`references/tracing/go.md`).
- [ ] Interactive terminal evaluation runner reporting live agent latency and token metrics.
- [ ] Antigravity Marketplace Plugin registration.

---

## 2. Good First Issues for New Contributors

We welcome community contributions! The following areas are great entry points for new contributors:

1. **New Scenario Test Fixtures:**
   - Add a Go (`go.mod` + `cmd/main.go`) microservice fixture to `tests/fixtures/`.
   - Add a Rust (`Cargo.toml` + `src/main.rs`) fixture to `tests/fixtures/`.
2. **Framework Setup Discovery Patterns:**
   - Expand `references/onboarding.md` with detection patterns for Elixir/Phoenix, Ruby on Rails, and Django.
3. **Security Vulnerability Catalog:**
   - Add detection heuristics for SSRF (Server-Side Request Forgery) in `references/security-review.md`.
4. **Documentation & Translations:**
   - Expand `docs/faq.md` with real-world developer troubleshooting tips.
