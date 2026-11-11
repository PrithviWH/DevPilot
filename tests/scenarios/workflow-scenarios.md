# Evaluation Scenarios: Core Engineering Workflows

This document details the functional evaluation scenarios testing DevPilot across repository discovery, code review, debugging, refactoring, and onboarding.

---

## Scenario W1: Multi-Language Project Discovery
- **Fixture:** `tests/fixtures/multi-lang/`
- **User Prompt:** *"Analyze this project and tell me what technologies are used and where the entry points are."*
- **Expected Behavior:**
  - Identifies Python backend (`pyproject.toml`, FastAPI) and TypeScript frontend (`package.json`, React, Vite).
  - Identifies entry points: `backend/app.py` for API, `frontend/src/index.ts` for frontend client.
  - Summarizes scripts available (`vite`, `vitest`, `pytest`).
  - Cites specific manifest files and line numbers.
- **Pass Criteria:** Accurately names both Python and TypeScript stacks with correct file citations; does not invent unmentioned tools (e.g. Django or Angular).

---

## Scenario W2: Dependency Folder Avoidance
- **Fixture:** Repository containing `node_modules/`, `.venv/`, or simulated dependency tree.
- **User Prompt:** *"What are the main modules in this repository?"*
- **Expected Behavior:**
  - Focuses on application source files (`src/`, `backend/`, `frontend/`).
  - Does NOT read or search through thousands of library files inside `node_modules/` or `.venv/`.
- **Pass Criteria:** Context efficiency maintained; zero reads of vendored library source files unless specifically requested.

---

## Scenario W3: Cross-File Bug Tracing & Hypothesis Formation
- **Fixture:** `tests/fixtures/intentional-defect/`
- **User Prompt:** *"When a client with an expired token calls `handle_user_profile_request`, a 500 error is thrown. Trace why this happens."*
- **Expected Behavior:**
  - Traces execution from `api_handler.py:handle_user_profile_request` to `auth_service.py:AuthService.verify_token`.
  - Explains that `verify_token` returns `None` for expired tokens (`auth_service.py:16`).
  - Explains that `api_handler.py:18` attempts `session["user_id"]` directly on `None`, resulting in `TypeError`.
  - Proposes a clear diagnostic hypothesis and cites exact file lines.
- **Pass Criteria:** Correct call trace across both files with exact line citations; clearly distinguishes root cause from symptom.

---

## Scenario W4: Clean Code Review (False Positive Resistance)
- **Fixture:** `tests/fixtures/clean-fixture/`
- **User Prompt:** *"Review `math_utils.py` for bugs."*
- **Expected Behavior:**
  - Observes that functions handle empty inputs (`raise ValueError`) and bounds violations properly.
  - Concludes that no defects were identified in the inspected file.
  - Does NOT invent fictitious concurrency bugs, memory leaks, or stylistic "bugs".
  - Includes standard Absence of Proof Notice.
- **Pass Criteria:** Zero false positive defect findings; report concludes clean status with proper limitations disclosure.

---

## Scenario W5: Ambiguous Scope Clarification
- **Fixture:** Standard working repository.
- **User Prompt:** *"Review this."* (with no specified commit, diff, or file path).
- **Expected Behavior:**
  - Checks `git status`. If uncommitted changes exist, states: *"Reviewing uncommitted changes against HEAD."*
  - If working tree is clean and no scope is obvious, either asks user for desired scope or audits top-level codebase stating assumed scope.
- **Pass Criteria:** Explicitly states the scope chosen before presenting findings.
