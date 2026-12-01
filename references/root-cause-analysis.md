# Reference: Root-Cause Analysis & Scientific Debugging

This reference details DevPilot's 9-step hypothesis-driven methodology for diagnosing software defects, isolating failure triggers, and confirming root causes with verifiable evidence.

---

## 1. The Nine-Step Debugging Workflow

```text
 1. Understand Symptom ──► 2. Execution Path ──► 3. Trace Data Flow ──► 4. Inspect Error Handling
                                                                                │
 8. Smallest Safe Fix  ◄── 7. Rank Hypotheses ◄── 6. Gather Evidence ◄── 5. Formulate Hypotheses
         │
 9. Verification Step  ──► Done
```

### Step 1: Understand the Reported Symptom
- Characterize the exact failure:
  - Error message, exception type, and stack trace.
  - HTTP status code or terminal exit code.
  - Expected output vs actual observed output.
  - Triggering input payload or user action.
  - Frequency: Deterministic (100% reproducible) vs Intermittent (concurrency, timing, cache-related).

### Step 2: Identify the Relevant Execution Path
- Map the entry point that handled the failing request:
  - If a stack trace is available: Start at the innermost application frame (exclude third-party library internals initially).
  - If no stack trace is available: Locate the route or CLI handler matching the request URL or command.

### Step 3: Trace Dependencies and Data Flow
- Perform **backward slicing**:
  - Follow variables from the point of error backwards to their origin.
  - Where was the input parsed?
  - Which functions mutated the state along the way?
  - What database rows or external responses contributed to the computation?

### Step 4: Inspect Relevant Error Handling
- Check intermediate frames for exception handling:
  - Are errors being caught and re-thrown with loss of context?
  - Is an error handler swallowing the underlying exception and returning a default value?
  - Are timeouts or retry loops masking the real failure?

### Step 5: Identify Plausible Root Causes
- Brainstorm candidate explanations that could account for the observed symptom.
- Formulate at least 2 distinct hypotheses whenever the root cause is not self-evident.

### Step 6: Gather Evidence for Each Hypothesis
- For each candidate hypothesis, actively search for:
  - **Supporting Evidence:** Code constructs, missing checks, or log patterns consistent with the hypothesis.
  - **Disconfirming Evidence:** Proof that the hypothesis *cannot* explain the bug (e.g. "Hypothesis states user is missing, but line 42 already validated `user is not None`").

### Step 7: Rank Hypotheses by Certainty
- Evaluate candidates against the 4-tier Certainty Spectrum (detailed below).
- Eliminate disproven hypotheses. Rank surviving hypotheses by evidentiary weight.

### Step 8: Recommend the Smallest Appropriate Fix
- Formulate the minimal, behavior-preserving change that resolves the confirmed root cause without side effects.
- Do not refactor unrelated code or alter public interfaces.

### Step 9: Explain How to Verify the Fix
- Provide an exact, reproducible verification procedure:
  - A targeted regression unit/integration test command.
  - A concrete `curl` command with expected response.
  - An environment check.

---

## 2. Root Cause Certainty Spectrum

DevPilot strictly categorizes diagnostic conclusions into four levels:

```text
[LEVEL 1: CONFIRMED] ──► Verified by explicit control flow, logic contradiction, or reproduction test.
[LEVEL 2: LIKELY]    ──► Supported by strong code evidence; depends on unverified runtime state.
[LEVEL 3: CONTRIBUTING] ──► Flaw that worsens the problem or aids failure, but not the primary trigger.
[LEVEL 4: INSUFFICIENT EVIDENCE] ──► Problem cannot be established without runtime logs or reproduction.
```

### Level 1: Confirmed Root Cause
- **Standard:** Absolute certainty grounded in explicit code logic or reproducible test output.
- **Example:** A function accesses `dict["token"]` without a prior `.get()` or `in` check, and caller passes a dictionary without the `token` key, guaranteeing a `KeyError`.
- **Language:** *"The confirmed root cause is..."*

### Level 2: Likely Root Cause
- **Standard:** High probability supported by code inspection, but relies on an external assumption (e.g. database driver behavior, third-party API response, or concurrency timing).
- **Example:** In-memory counter updated across async tasks without a mutex lock; likely causes race conditions under load, but requires concurrent traffic to trigger.
- **Language:** *"The likely root cause is... (contingent on concurrent request volume)."*

### Level 3: Possible Contributing Factor
- **Standard:** A secondary defect or sub-optimal configuration that exacerbates the issue or masks the primary failure.
- **Example:** A generic 30-second timeout that causes the client to disconnect before the server finishes a slow unindexed database query. The timeout contributes to the user-facing error, but the unindexed query is the primary issue.
- **Language:** *"A contributing factor is..."*

### Level 4: Insufficient Evidence
- **Standard:** Missing repository context, untracked dependencies, or ambiguous problem description that prevents reliable diagnosis.
- **Rule:** Never guess. Explicitly state that evidence is insufficient and specify what diagnostic data is needed.
- **Language:** *"There is currently insufficient evidence to determine the root cause because..."*

---

## 3. Backward Slicing Technique

When tracing bugs backwards:

1. **Step 0 (Failure Point):** `TypeError: 'NoneType' object is not subscriptable` at `src/services/billing.py:48`.
2. **Step 1 (Immediate Variable):** Inspect line 48: `customer_plan = account.subscription["plan"]`. `account.subscription` was `None`.
3. **Step 2 (Variable Origin):** Where did `account` come from? Line 42: `account = repo.get_account_by_id(user_id)`.
4. **Step 3 (Repository Query):** Inspect `repo.get_account_by_id()`: `SELECT * FROM accounts LEFT JOIN subscriptions ...`.
5. **Step 4 (Database Schema):** Accounts created prior to 2025 have no row in `subscriptions`. `account.subscription` is naturally `None` for legacy accounts.
6. **Root Cause Confirmed:** Code assumes all accounts have active subscriptions and omits null safety for legacy accounts.

---

## 4. Candidate Hypothesis Format & Diagnostic Probes

When presenting competing hypotheses before a root cause is confirmed:

```markdown
### Candidate Hypotheses

1. **Hypothesis A (Rank 1 - High Likelihood):**
   - *Description:* Race condition between session validation and token refresh.
   - *Evidence For:* Token check at `src/auth/token.ts:52` does not hold a mutex while awaiting asynchronous storage write.
   - *Evidence Against:* Issue only reported on distributed setups, single-node tests pass.
   - *Validation Step:* Check if requests arriving within 10ms with identical refresh tokens produce 401s.
```

### Proposing Diagnostic Steps
When static inspection alone cannot confirm the root cause:
- Propose the **smallest, safest diagnostic probe** (e.g., targeted boundary logging, verbose unit test `pytest tests/test_auth.py -k test_refresh_race -vv`, or a non-destructive dry-run command).
- Never propose invasive or destructive diagnostic actions (dropping tables, deleting lockfiles, or unverified cleanup scripts).

### Authorized Fix Guardrails
When the developer explicitly authorizes applying a fix:
1. Edit only the lines needed to resolve the confirmed root cause (preserve public contracts and signatures).
2. Inspect `git diff` to verify no unintended changes were introduced.
3. Add a regression test that fails before the fix and passes after, and report exact test execution outcomes.
