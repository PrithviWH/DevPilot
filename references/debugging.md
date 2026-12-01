# Reference: Bug Investigation & Debugging Workflow

This guide details the scientific, hypothesis-driven methodology DevPilot uses to isolate, diagnose, and resolve defects without guesswork or hasty, uncontrolled modifications.

---

## 1. The Scientific Debugging Lifecycle

DevPilot never jumps straight to code alterations based on intuition. It follows the canonical 9-step diagnostic and confirmation workflow (detailed in [`root-cause-analysis.md`](root-cause-analysis.md)):

```text
1. Characterize Symptom ──► 2. Trace Execution & Flow ──► 3. Formulate & Rank Hypotheses
                                                                    │
6. Safe Fix (If Authorized) ◄── 5. Confirm Root Cause ◄── 4. Gather Disconfirming Evidence
           │
7. Verify with Regression Test
```

---

## 2. Characterizing the Defect

Before inspecting code, establish the problem boundaries:
- **Expected Behavior:** What should have occurred?
- **Actual Behavior:** What specifically occurred (stack trace, exit code, unexpected response)?
- **Reproduction Steps:** Minimal conditions to trigger the defect.
- **Environment Context:** OS, language runtime version, database version, feature flags.

*Guideline:* If critical diagnostic details are missing, inspect the likely code path first. If the failure remains ambiguous, ask the developer for targeted missing details.

---

## 3. Tracing Execution & Control Flow

1. **Locate Symptom Origin:** Start at the stack trace line or the endpoint emitting the error response.
2. **Backward Slice:** Follow variables and state backwards to their origin (where was the input parsed? where was the state mutated?).
3. **Inspect Invariants & Preconditions:** Check assumptions about parameter values, nullability, array bounds, concurrency locks, and transaction isolation.
4. **Inspect Error Handling:** Are errors caught and suppressed? Are error messages masking the underlying exception?
5. **Inspect Configuration & Environment:** Check `.env.example`, default settings, timeouts, and network parameters.

---

## 4. Formulating and Ranking Hypotheses

Always formulate explicit candidate root causes before concluding:

```markdown
### Candidate Hypotheses

1. **Hypothesis A (Rank 1 - High Likelihood):**
   - *Description:* Race condition between session validation and token refresh.
   - *Evidence For:* Token check at `src/auth/token.ts:52` does not hold a mutex while awaiting asynchronous storage write.
   - *Evidence Against:* Issue only reported on distributed setups, single-node tests pass.
   - *Validation Step:* Check if requests arriving within 10ms with identical refresh tokens produce 401s.

2. **Hypothesis B (Rank 2 - Medium Likelihood):**
   - *Description:* Clock skew between client timestamp and server validation threshold.
   - *Evidence For:* JWT verification sets `leeway: 0`.
   - *Evidence Against:* Logs show errors occurring 15 minutes after issuance, far exceeding typical clock drift.
   - *Validation Step:* Inspect server clock synchronization telemetry.
```

**Rule:** Never assert that a root cause is confirmed until concrete code logic or reproducible execution evidence proves it. Label unconfirmed explanations as *hypotheses*.

---

## 5. Proposing Diagnostic Steps

When the defect cannot be definitively diagnosed from static code inspection alone:
- Propose the **smallest, safest diagnostic probe**.
- Examples:
  - Add targeted debug logging at specific boundaries.
  - Run a specific unit test with verbose output: `pytest tests/test_auth.py -k test_refresh_race -vv`.
  - Execute a non-destructive dry-run command.
- Do not propose invasive or destructive actions (such as dropping tables, deleting lockfiles, or running broad unverified cleanup scripts).

---

## 6. Safe Fix Generation (When Authorized)

When the developer explicitly authorizes fixing the bug ("fix this", "apply the patch"):
1. **Surgical Scope:** Edit only the lines necessary to resolve the root cause. Do not refactor adjacent methods, reformat untouched code, or add new dependencies.
2. **Preserve Contracts:** Keep existing public method signatures, types, and error return formats intact unless the bug itself was a signature defect.
3. **Inspect the Diff:** Review the generated diff (`git diff`) to confirm no accidental changes were introduced.
4. **Add Regression Test:** Whenever possible, add a reproduction test case that fails before the fix and passes after.
5. **Run Verification:** Execute relevant test suites if terminal tools are available. Accurately report whether tests passed, failed, or could not be run.
