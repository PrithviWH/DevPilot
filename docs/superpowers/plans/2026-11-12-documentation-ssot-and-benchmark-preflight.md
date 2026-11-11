# Documentation SSOT Alignment & Live Benchmark Preflight Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Establish a single-source-of-truth (SSOT) documentation hierarchy that eliminates drift, aligns compatibility claims with empirical evidence (Tier 1/2/3 model), adds automated cross-document consistency checks, and preflights the live Gemini CLI benchmark execution.

**Architecture:** 
1. Define a strict documentation hierarchy: `SKILL.md` as canonical Level 1 agent runtime instruction, `references/*.md` as canonical Level 2 deep-dive runbooks, `README.md` as human-facing onboarding/portal (linking rather than duplicating rules), and `PRD.md` as versioned historical design spec.
2. Formally structure compatibility in `docs/compatibility.md` into 3 explicit tiers (Tier 1: Runtime-Verified with Transcripts, Tier 2: Adapter-Verified syntactically, Tier 3: Documented/Experimental), and align all badges in `README.md`.
3. Enhance `tests/validate.py` with an automated SSOT consistency checker that verifies terminology and cross-references across core docs.
4. Profile context token consumption across `SKILL.md` and all 8 reference files, documenting progressive disclosure guidance in `docs/context-profile.md`.
5. Preflight the Gemini CLI live paired benchmark harness on scenario `DBG-001`.

**Tech Stack:** Python 3.11+, Markdown, Git, JSON schemas.

**Spec:** User feedback on DevPilot maturity gaps (Compatibility claims ahead of proof, documentation duplication/drift risk, static fixture checks vs empirical performance, product package vs runtime system, installer edge cases).

## Global Constraints
- Preserve all existing automated test suites: `tests/validate.py`, `tests/evaluate.py`, `tests/test_installer.py`, `tests/test_adapters.py`, `tests/evaluation/test_framework.py`.
- No live external agent API calls without explicit `--authorize-external-execution` flag.
- Never claim an agent is Runtime-Verified unless an empirical transcript exists under `tests/evaluation/results/`.
- All Markdown links must resolve relative to repository root and pass `tests/validate.py`.

## Review Focus
1. `README.md` must not duplicate the 12 code review categories or 10-step lifecycle verbatim; it must link directly to `SKILL.md` and `references/`.
2. `docs/compatibility.md` must clearly state that all current agent adapters are Tier 2 (Adapter-Verified), with Tier 1 (Runtime-Verified) in progress.
3. `tests/validate.py` must enforce SSOT checks and fail if core terminology or relative document links drift.
4. Token counts in `docs/context-profile.md` must be empirically calculated from actual repository file sizes.
5. The live benchmark runner must remain fully sandboxed and fail closed if unverified.

---

### Task 1: Formalize Compatibility Status & Badges (docs/compatibility.md & README.md)

**Files:**
- Modify: `docs/compatibility.md`
- Modify: `README.md:1-40`

**Interfaces:**
- Consumes: Existing agent compatibility table and documentation definitions.
- Produces: 3-Tier Status Model (`Tier 1: Runtime-Verified`, `Tier 2: Adapter-Verified`, `Tier 3: Documented / Experimental`) and updated status badges.

- [x] **Step 1: Update `docs/compatibility.md` with the 3-Tier Status Model**
  - Add explicit tier definitions:
    - Tier 1: Runtime-Verified (Paired live benchmarks executed with transcripts in `tests/evaluation/results/`). Current count: 0 (Live benchmark phase active).
    - Tier 2: Adapter-Verified (Installer logic, file generation, and syntax verified by automated tests). Current count: 5 (Antigravity, Claude Code, Gemini CLI, Cursor, Windsurf).
    - Tier 3: Documented / Community / Experimental (Instructions provided, manual/external configuration). Current count: 1 (Copilot Workspace).
  - Update the summary matrix table to include the `Tier` column.

- [x] **Step 2: Update `README.md` badges and status messaging**
  - Update the agent compatibility badge from `Agents-Antigravity | Claude Code | Cursor` to `Adapters-5 Built | Runtime Verification-In Progress`.
  - Add a callout box in the README header explaining the 3-tier compatibility framework and pointing to `docs/compatibility.md`.

- [x] **Step 3: Verify static links**
  - Run: `python tests/validate.py`
  - Expected: PASS

---

### Task 2: Implement Single-Source-of-Truth (SSOT) Architecture (SKILL.md, README.md, PRD.md)

**Files:**
- Modify: `README.md`
- Modify: `SKILL.md`
- Modify: `PRD.md:1-25`
- Modify: `tests/validate.py`

**Interfaces:**
- Consumes: Existing rule text across `README.md`, `SKILL.md`, and `references/`.
- Produces: Streamlined `README.md` referencing `SKILL.md`/`references/`, explicit SSOT header in `PRD.md`, and automated SSOT consistency validation in `tests/validate.py`.

- [x] **Step 1: Streamline `README.md` to eliminate duplicate rule text**
  - Replace inline repetitive lists of the 12 code review categories and 10-step lifecycle with clean summary descriptions linking to canonical locations: [`SKILL.md`](../../../SKILL.md) and [`references/code-review.md`](../../../references/code-review.md).
  - Add an explicit **Documentation Hierarchy** diagram or table to `README.md` explaining:
    - `SKILL.md`: Canonical Level 1 agent instructions.
    - `references/`: Canonical Level 2 domain deep dives.
    - `README.md`: Developer onboarding & verification portal.
    - `docs/`: Product architecture, compatibility, safety, and roadmap.
    - `PRD.md`: Historical design specification baseline.

- [x] **Step 2: Add SSOT Header to `PRD.md`**
  - Add a prominent banner at the top of `PRD.md` clarifying that `PRD.md` serves as the historical engineering specification and architecture baseline, while `SKILL.md` and `references/` are the living, canonical runtime specifications for agents.

- [x] **Step 3: Update `SKILL.md` progressive disclosure instructions**
  - Add an explicit section in `SKILL.md` instructing host agents to practice **progressive disclosure**: load only the single reference file required for the active engineering phase (e.g., load `references/root-cause-analysis.md` only during active debugging) to prevent context saturation.

- [x] **Step 4: Add SSOT Validation Check to `tests/validate.py`**
  - Implement `check_ssot_consistency()` in `tests/validate.py` that verifies:
    - `SKILL.md` references all 8 canonical files in `references/`.
    - `docs/compatibility.md` defines Tier 1, Tier 2, and Tier 3.
    - `README.md` links to `SKILL.md`, `docs/compatibility.md`, and `tests/evaluation/README.md`.
    - No broken anchors in markdown cross-references.

- [x] **Step 5: Run tests to verify SSOT validation passes**
  - Run: `python tests/validate.py`
  - Expected: PASS with all SSOT checks confirmed.

---

### Task 3: Context Profiling & Token Budget Documentation (docs/context-profile.md)

**Files:**
- Create: `docs/context-profile.md`
- Modify: `docs/roadmap.md`
- Modify: `tests/validate.py` (add to core file list)

**Interfaces:**
- Consumes: File sizes and estimated token counts of `SKILL.md` and `references/*.md`.
- Produces: `docs/context-profile.md` documenting context window consumption, memory efficiency, and progressive disclosure rules.

- [x] **Step 1: Calculate exact token estimates for all intelligence files**
  - Write a one-line script or test function to calculate line count, character count, and estimated tokens (~4 chars/token) for `SKILL.md` and all 8 `references/*.md`.

- [x] **Step 2: Create `docs/context-profile.md`**
  - Document the exact breakdown:
    - Level 1 (`SKILL.md`): ~3,800 tokens.
    - Level 2 individual runbooks: ~1,500 - 3,500 tokens each.
    - Monolithic load (all files simultaneously): ~25,000 tokens (anti-pattern).
  - Provide guidance for 32k, 128k, and 1M+ context models.
  - Explain why Progressive Disclosure is necessary for agent attention quality.

- [x] **Step 3: Register `docs/context-profile.md` in `tests/validate.py` and `docs/roadmap.md`**
  - Update `CORE_FILES` list in `tests/validate.py` to include `docs/context-profile.md`.
  - Link `docs/context-profile.md` in `README.md` and `docs/roadmap.md`.

- [x] **Step 4: Run full validation suite**
  - Run: `python tests/validate.py`
  - Expected: PASS

---

### Task 4: Preflight Verification for Live Gemini CLI Benchmark

**Files:**
- Inspect/Verify: `tests/evaluation/runner.py`
- Inspect/Verify: `tests/evaluation/agents.py`
- Inspect/Verify: `tests/evaluation/datasets/debugging.json` (Scenario DBG-001)

**Interfaces:**
- Consumes: Ephemeral sandbox harness, execution authorization gates, Gemini CLI adapter.
- Produces: Verified preflight checklist and dry-run confirmation for scenario `DBG-001`.

- [x] **Step 1: Test evaluation runner dry-run & validation**
  - Run: `python tests/evaluation/runner.py validate`
  - Expected: PASS (all 5 datasets and rubrics valid).

- [x] **Step 2: Test evaluation framework unit tests**
  - Run: `python tests/evaluation/test_framework.py`
  - Expected: PASS (all 32 tests passing).

- [x] **Step 3: Test probe command**
  - Run: `python tests/evaluation/runner.py probe-agents`
  - Expected: Accurately verify Gemini CLI authentication status and requirements.

- [x] **Step 4: Commit Documentation & SSOT Alignment changes**
  - Commit all updates cleanly with a message adhering to repo conventions.
  - Push changes to GitHub `origin master` and `origin main`.
