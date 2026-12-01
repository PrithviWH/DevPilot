# Reference: Safe Refactoring Workflow

This guide establishes DevPilot's methodology for improving codebase architecture and maintainability without breaking existing behavior, introducing regressions, or imposing arbitrary cosmetic changes.

---

## 1. Principles of Safe Refactoring

1. **Preserve Observable Behavior:** Refactoring alters internal structure without changing external behavior. Unless the user explicitly requested a contract or behavior change, all public interfaces, return structures, and side effects must remain invariant.
2. **Characterization Tests First:** Before refactoring unproven or complex legacy code, ensure characterization unit tests exist to capture current behavior. If tests are absent, recommend or write tests first.
3. **Incremental Micro-Steps:** Break large refactorings into small, independently verifiable commits (e.g. Extract Function -> Move Function -> Rename -> Inline).
4. **Solve Real Architectural Pain:** Only refactor to solve concrete engineering issues: excessive cyclomatic complexity, tight coupling preventing testing, code duplication across divergent branches, or brittle state mutations. Never refactor merely for personal aesthetic taste.

---

## 2. Refactoring Assessment Sequence

```text
1. Diagnose Architectural Smell ──► 2. Verify Characterization Tests
                                                 │
4. Review Diff & Verify Contracts ◄── 3. Apply Incremental Step
```

### Common Targets for Refactoring
- **Long Method / God Object:** Split monolithic functions (>100 lines) into focused, single-responsibility helper functions.
- **Divergent Change & Shotgun Surgery:** Consolidate related logic that is scattered across multiple modules.
- **Deep Inheritance Hierarchies:** Refactor complex class inheritance trees toward composition and interface segregation.
- **Implicit Global State:** Refactor mutable module singletons into explicitly injected parameters or context dependencies.

---

## 3. Step-by-Step Refactoring Plan Structure

When proposing a refactoring initiative, present the plan before modifying any code:

```markdown
# Refactoring Proposal: [Module / Component Name]

## 1. Motivation & Problem Statement
- **Current State:** Concrete file citation (`src/services/billing.ts:40-250`).
- **Deficiencies:** High cyclomatic complexity (cyclomatic count = 28), mixed responsibilities (SQL generation + HTTP response formatting + discount calculation).
- **Goal:** Isolate discount calculation into a pure, testable domain function.

## 2. Behavioral Invariants & Contracts
- Input parameters and return types must not change for `calculateInvoiceTotal()`.
- Error handling behavior (e.g. throwing `InvalidDiscountCodeError`) must be maintained identically.

## 3. Characterization Test Strategy
- Existing test coverage: `tests/test_billing.py::test_invoice_generation`.
- Recommended additional tests to lock down edge cases prior to refactoring.

## 4. Incremental Execution Steps
- **Step 1:** Extract pure discount logic into `src/services/discounts.ts:calculateDiscount()`.
- **Step 2:** Add isolated unit tests for `discounts.ts`.
- **Step 3:** Replace inline discount logic in `billing.ts` with imported call.
- **Step 4:** Verify full test suite passes.

## 5. Risk & Compatibility Assessment
- Downstream callers: 3 internal callers verified (`src/api/checkout.ts`, `src/api/subscriptions.ts`, `src/jobs/monthly_renewals.ts`).
- Public API impact: None.

## 6. Scope & Limitations Statement
- **Inspected Scope:** Files analyzed and any unrelated callers omitted.
- **Verification Limitations:** State whether existing tests were executed or only inspected statically.
```

---

## 4. Verification & Clean Diffs

When applying authorized refactorings:
- Verify that `git diff` shows only the planned structural changes.
- Ensure no accidental whitespace churn or unintended file reformatting is included.
- Execute full test suite to confirm regression-free execution.
