# DevPilot Context Footprint & Token Budget Profile

> **Specification & Guidance on LLM Context Consumption, Progressive Disclosure, and Memory Budgeting.**

---

## 1. Executive Summary

DevPilot is engineered specifically to prevent **context window bloat** and avoid degrading LLM reasoning through instruction saturation.

By enforcing a strict **two-level progressive disclosure architecture**, DevPilot ensures that an AI coding agent loads only the instructions necessary for the current task:

- **Baseline Level 1 Footprint (`SKILL.md`):** **~4.1k tokens** (16.3k characters).
- **Targeted Level 2 Footprint (Single Specialized Runbook):** **~1.0k – 2.1k tokens**.
- **Active Operational Working Memory:** **~5.1k – 6.2k tokens total**.
- **Context Overhead:** Consumes **less than 5%** of a modern 128k window and **less than 0.6%** of a 1M token window, reserving maximum capacity for actual repository code, git diffs, and compiler outputs.

---

## 2. Empirical Token Breakdown

All token approximations are calculated empirically using standard 4-characters-per-token heuristics against current repository source files:

### Level 1: Core Skill Index

| File | Lines | Characters | Approx Tokens | Role |
| :--- | :--- | :--- | :--- | :--- |
| [`SKILL.md`](../SKILL.md) | 201 | 16,339 | **4,084** | Canonical runtime entry point: principles, 10-step lifecycle, safety matrix, schema standards, and progressive routing index. |

---

### Level 2: Modular Domain Runbooks

| Reference Runbook | Lines | Characters | Approx Tokens | Focus Domain |
| :--- | :--- | :--- | :--- | :--- |
| [`references/advanced-code-review.md`](../references/advanced-code-review.md) | 119 | 8,283 | 2,070 | 12 substantive defect categories, contract checking |
| [`references/architecture-intelligence.md`](../references/architecture-intelligence.md) | 107 | 6,725 | 1,681 | Structural topologies, circular dependencies, coupling |
| [`references/code-review.md`](../references/code-review.md) | 104 | 5,393 | 1,348 | PR review workflows, severity ranking, diff safety |
| [`references/context-aware-fixes.md`](../references/context-aware-fixes.md) | 103 | 4,962 | 1,240 | Minimal surgical patches, invariant preservation |
| [`references/cross-file-reasoning.md`](../references/cross-file-reasoning.md) | 166 | 6,839 | 1,709 | 6 multi-hop call graphs (API to DB, Event to Worker) |
| [`references/debugging.md`](../references/debugging.md) | 86 | 4,499 | 1,124 | Hypothesis-driven bug investigation |
| [`references/evidence-and-confidence.md`](../references/evidence-and-confidence.md) | 87 | 4,696 | 1,174 | Evidential grounding rules, citation grammar |
| [`references/large-repository-handling.md`](../references/large-repository-handling.md) | 84 | 4,719 | 1,179 | Monorepo workspaces, selective context loading |
| [`references/onboarding.md`](../references/onboarding.md) | 94 | 3,660 | 915 | Prerequisites, environment setups, quickstart tours |
| [`references/refactoring.md`](../references/refactoring.md) | 70 | 3,761 | 940 | Behavior-preserving refactoring patterns |
| [`references/repository-analysis.md`](../references/repository-analysis.md) | 119 | 5,555 | 1,388 | Whole-repo architectural discovery methodology |
| [`references/repository-intelligence.md`](../references/repository-intelligence.md) | 142 | 8,314 | 2,078 | 10-point discovery engine: stack, routes, models |
| [`references/root-cause-analysis.md`](../references/root-cause-analysis.md) | 110 | 6,267 | 1,566 | Scientific 9-step debugging, backward slicing |
| [`references/security-review.md`](../references/security-review.md) | 110 | 5,812 | 1,453 | Scoped security audit, secret redaction, source-to-sink |
| **Combined Reference Suite** | **1,501** | **79,485** | **19,871** | *(Never loaded monolithically)* |

---

## 3. Progressive Disclosure vs. Monolithic Anti-Pattern

### ❌ Monolithic Loading Anti-Pattern
Some AI tools inject every guideline, template, and rule file into the system prompt simultaneously.
- **Cost:** ~24,000 tokens of static instructions.
- **Consequence:** Dilutes model attention ("lost in the middle"), increases latency, inflates inference API costs, and crowds out large files and git diffs.

### ✅ DevPilot Progressive Disclosure Model
DevPilot agents load only `SKILL.md` at session start. The agent dynamically queries a single specialized runbook when transitioning into a specific task phase:

```text
User Request: "Investigate why checkout is throwing null pointer errors"
  │
  ├── 1. Agent reads SKILL.md (4.1k tokens)
  │      └── Identifies task: Debugging & Root Cause Analysis
  │
  ├── 2. Agent fetches references/root-cause-analysis.md (1.6k tokens)
  │      └── Working instruction set: ~5.7k tokens total
  │
  └── 3. Remaining 122.3k tokens (in 128k window) reserved for:
         - services/order-service/concurrency_bug.py
         - services/payment-service/client.py
         - Stack traces and test run outputs
```

---

## 4. Context Budgeting Across Model Classes

| Agent Context Window | Working Instruction Budget | Free Space for Code & Diffs | Usability Assessment |
| :--- | :--- | :--- | :--- |
| **32k (Compact / Local)** | ~5.7k tokens (17.8%) | ~26.3k tokens (82.2%) | **Fully Usable:** Easily accommodates 15-20 target source files and diffs. |
| **128k (Standard Cloud)** | ~5.7k tokens (4.5%) | ~122.3k tokens (95.5%) | **Optimal:** Accommodates full monorepo sub-packages, full logs, and ASTs. |
| **1M+ (Large / Gemini)** | ~5.7k tokens (0.6%) | ~994.3k tokens (99.4%) | **Near-Zero Impact:** DevPilot operates as an ultra-lightweight behavioral guardrail. |

---

## 5. Automated Context Health Verification

The repository test suite guarantees that `SKILL.md` and reference runbooks do not expand beyond target token budgets:
- `tests/validate.py` tracks all required references.
- `tests/evaluation/scoring.py` evaluates **Context Efficiency**, penalizing runs that load redundant modules.
