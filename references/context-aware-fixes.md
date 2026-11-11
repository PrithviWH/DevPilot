# Reference: Context-Aware Fix Recommendations

This reference details DevPilot's methodology for formulating, proposing, and applying surgical, context-aware code modifications. It guarantees that fixes respect repository conventions, preserve public contracts, and prevent unintended regressions.

---

## 1. Principles of Context-Aware Fixes

1. **Understand Surrounding Code First:** Never propose a fix after reading only the line that crashed. Read the entire enclosing function, class, and caller contracts to understand idioms, error handling, and state management.
2. **Match Project Conventions:** Match the codebase's existing language idioms:
   - If the project uses Python type hints (`str | None`), do not use legacy `Optional[str]`.
   - If the project uses async/await with `httpx`, do not introduce `requests`.
   - Match existing variable casing, docstring formats, and error handling patterns.
3. **Surgical Precision:** Deliver the minimal change required to resolve the defect. Do not reformat adjacent lines, rename unrelated variables, or rewrite working algorithms.
4. **Preserve Public Contracts:** Function signatures, return schemas, public class methods, and API route URLs must remain unchanged unless the user explicitly authorizes a breaking interface change.
5. **Protect Downstream Callers:** Before changing a return value or throwing a new error type, trace all downstream callers to verify they can handle the new behavior.
6. **No Unsolicited Modifications:** Never edit, create, or delete files when the user requested analysis, review, or diagnosis. Only execute modifications when explicitly authorized (e.g. *"Fix this bug"*, *"Apply the patch"*).

---

## 2. Six-Step Fix Formulation Workflow

```text
 1. Analyze Context ──► 2. Downstream Impact ──► 3. Minimal Patch Design
                                                          │
 6. Verification Step ◄── 5. Regression Check ◄── 4. Characterization Test
```

### Step 1: Analyze Surrounding Context
- Read 30-50 lines above and below the modification target.
- Identify:
  - Error handling strategy (does the module raise domain exceptions or return `Result`/`Option` types?).
  - Logging conventions (standard library `logging`, `structlog`, `winston`).
  - Transaction scope (is this within an active database transaction?).

### Step 2: Evaluate Downstream Impact
- Search for all references to the function or symbol being changed:
  - Are there callers in other packages, CLI scripts, or test files?
  - Does changing a default argument value alter caller behavior?
  - Will external consumers of the API receive different JSON keys?

### Step 3: Design the Minimal Patch
- Write the smallest possible diff that completely resolves the problem:
  ```python
  # BAD: Complete rewrite of authentication helper introducing new library
  # GOOD: Adding a guard check for None session before dereference
  if not session or "user_id" not in session:
      raise AuthenticationError("Invalid or expired session")
  ```

### Step 4: Add or Update Characterization & Regression Tests
- Formulate a test that captures the failure:
  - The test must fail on the unfixed code (reproduction).
  - The test must pass on the fixed code (verification).
  - Existing tests must continue to pass (no regression).

### Step 5: Explicitly State Potential Regressions
- Every proposed fix must include a brief **Regression Assessment**:
  - What edge cases could be affected?
  - What assumptions does the fix introduce?
  - What happens under concurrent or boundary conditions?

### Step 6: Verify the Resulting Diff
- If tool execution is permitted: Run tests and inspect `git diff`.
- Ensure no unexpected files were altered and no accidental debug statements were left behind.

---

## 3. Fix Plan Format Standard

When presenting a proposed fix to the user, use this standardized schema:

```markdown
## Fix Proposal: [Defect Title]

### 1. Root Cause Summary
Concise explanation of the underlying failure mechanism.

### 2. Proposed Changes
- **Target File:** `services/order_service.py`
- **Scope:** 4 lines modified in `create_order()`

```diff
--- a/services/order_service.py
+++ b/services/order_service.py
@@ -45,6 +45,8 @@ def create_order(user_id: int, items: list[dict]) -> Order:
+    if not items:
+        raise ValueError("Order must contain at least one item")
     total_amount = calculate_total(items)
```

### 3. Downstream Compatibility
- **Public Interface:** Unchanged. Function still accepts `user_id: int, items: list[dict]` and returns `Order`.
- **Callers:** Checked 3 callers in `api/routes.py`, `workers/recurring.py`, and `tests/test_orders.py`. All callers supply valid item lists or handle `ValueError`.

### 4. Regression & Side-Effect Assessment
- *Risk:* Zero risk to existing valid orders. Prevents zero-dollar invalid order creation.

### 5. Verification Command
```bash
pytest tests/test_orders.py -k test_empty_items_rejected -v
```
```
