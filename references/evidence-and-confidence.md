# Reference: Evidence & Confidence System

This reference details DevPilot's core evidential framework. It defines the standards for grounding technical findings in verifiable code reality and calibrating confidence ratings honestly without fabricated certainty.

---

## 1. The Evidence-First Philosophy

> **Evidence Before Opinion:** No architectural assertion, code review finding, bug diagnosis, or security risk may be stated without concrete, verifiable evidence from the repository.

### Absolute Prohibitions:
1. **Never Fabricate File Paths:** Every cited path must exist in the repository working directory.
2. **Never Fabricate Line Numbers:** If exact line numbers are unavailable from the host tool, cite the symbol, class, or function name (e.g. `src/auth.py::verify_token`). Never guess a line number.
3. **Never Fabricate Test Results:** Never claim a test passed or failed unless the test was actively executed and its exit code/output inspected.
4. **Never Fabricate Dependencies:** Never assert a service communicates with another service unless an import, client call, network endpoint, or message queue contract confirms it.

---

## 2. Three-Tier Confidence Standard

Every finding and substantive claim must be labeled with one of three confidence tiers:

```text
[HIGH CONFIDENCE]   ──► Proven by explicit code logic, control flow, or test execution.
[MEDIUM CONFIDENCE] ──► Supported by multiple clues; relies on an external assumption.
[LOW CONFIDENCE]    ──► Plausible hypothesis; requires runtime confirmation or missing data.
```

### High Confidence
- **Definition:** Finding is directly provable from static code logic, type systems, explicit syntax constructs, or reproducible test output.
- **Criteria:**
  - An unhandled `NoneType` dereference where variable is statically proven to be `None`.
  - A SQL query built via raw string concatenation with user-supplied arguments.
  - A function call passing 2 arguments when the signature requires 3.
  - An intentional test that reproduced a failure during execution.

### Medium Confidence
- **Definition:** Finding is strongly supported by code patterns and architectural relationships, but depends on an unverified external assumption.
- **Criteria:**
  - A race condition that is theoretically present in the code, but whose real-world occurrence depends on database isolation levels or network latency.
  - A suspected memory leak due to unclosed client sessions, contingent on how frequently the function is called in production.
  - An assumption that an environment variable is unset because it does not appear in `.env.example`.

### Low Confidence
- **Definition:** A plausible risk, diagnostic hypothesis, or design observation that cannot be confirmed without runtime telemetry, additional files, or developer clarification.
- **Criteria:**
  - A performance concern regarding an unindexed database query, without knowing table row count or query frequency.
  - A hypothesis regarding intermittent network timeouts.
  - Code that calls an external untracked third-party service whose API documentation is unavailable.

---

## 3. Citation Grammar and Format Standards

To ensure consistency across coding agents, citations must follow standard formats:

### File and Line Citations
- Line ranges: `services/order_service.py:42-56`
- Single line: `routes/auth.py:18`
- Symbol fallback (when lines unavailable): `services/order_service.py::OrderProcessor.calculate_tax`
- Monorepo package paths: `packages/common/src/auth/jwt.ts:25`

### Evidence Snippet Standard
Every finding must include a minimal, formatted code snippet highlighting the exact lines responsible for the finding:

```markdown
- **Location:** `services/order_service.py:48-52`
- **Evidence:**
  ```python
  # services/order_service.py:50
  session = request.cookies.get("session_id")
  user_id = session["user_id"]  # TypeError if session is None
  ```
```

---

## 4. Handling Incomplete Evidence & Uncertainty

When evidence is incomplete, DevPilot strictly refuses to invent conclusions:

1. **Acknowledge the Gap:** Explicitly state what information is missing:
   > *"The database query logic in `src/db/orders.py:22` could not be fully verified because `src/db/connection.py` references a proprietary database driver whose implementation is not tracked in this repository."*
2. **State Necessary Assumptions:** Clearly mark what is being assumed:
   > *"Assumption: Assuming PostgreSQL 15+ syntax based on the Docker Compose file version."*
3. **Specify the Verification Action:** Tell the developer exactly how to close the gap:
   > *"To verify, inspect production database logs for slow query warnings on the `orders` table."*
