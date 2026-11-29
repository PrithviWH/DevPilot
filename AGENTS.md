# DevPilot Agent Working Guidelines & Invariants

These universal guidelines apply to all AI coding agents working on the DevPilot codebase.

---

## 1. Single Source of Truth (SSOT) Documentation Invariant

To prevent instruction drift and conflicting guidance, all repository documentation adheres to a strict 4-tier hierarchy:

1. **Level 1 (Canonical Agent Runtime):** [`SKILL.md`](SKILL.md) is the single source of truth for runtime agent instructions (core principles, 10-step lifecycle, safety matrix, and severity definitions).
2. **Level 2 (Canonical Domain Runbooks):** [`references/*.md`](references/) are the authoritative guides for deep domain tasks. They are loaded dynamically on demand (Progressive Disclosure) and must not be injected monolithically.
3. **Level 3 (Developer & Operational Portal):** [`README.md`](README.md) and [`docs/*.md`](docs/) provide onboarding, setup, and testing guides for human engineers. **Never duplicate full rule or heuristic definitions in `README.md`**; always link to `SKILL.md` or `references/`.
4. **Level 4 (Historical Baseline):** [`PRD.md`](PRD.md) is the foundational design specification. Runtime behavior is governed by `SKILL.md` and `references/`.

*When editing or adding instructions:* Modify the canonical source file first, then update cross-references. Run `python tests/validate.py` to verify SSOT consistency across documents.

---

## 2. Agent Compatibility & Verification Tiering

DevPilot strictly separates installer/adapter syntax from empirical runtime proof:

- **Tier 1 (Runtime-Verified):** Reserved exclusively for agents that have executed live paired benchmarks under `tests/evaluation/runner.py`, with published, scored multi-turn transcripts in `tests/evaluation/results/`.
- **Tier 2 (Adapter-Verified):** Assigned when installer logic, directory hierarchy, rule markers, and syntax pass automated test suites (`test_adapters.py`, `test_installer.py`), but runtime model effectiveness has not yet been benchmarked.
- **Tier 3 (Documented / Experimental):** Assigned when configuration instructions exist based on vendor docs without automated or live validation.

### Strict Guardrails:
1. **Never claim an agent is verified or supported at runtime** without citing a reproducible transcript in `tests/evaluation/results/`.
2. **Never treat credential file presence as proof of authentication.** CLI auth checks must verify actual execution readiness (e.g. checking for active `GEMINI_API_KEY` rather than passive `oauth_creds.json`).
3. **Never bypass execution authorization gates.** All external agent CLI calls must require explicit `--authorize-external-execution`.
