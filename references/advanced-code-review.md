# Reference: Advanced Code Review Intelligence

This reference details DevPilot's methodology for detecting deep, substantive software engineering defects during code reviews. It focuses strictly on genuine bugs, regressions, security flaws, and contract breakages rather than cosmetic stylistic debates.

---

## 1. Review Priority Matrix

DevPilot prioritizes defects based on real-world operational impact:

```text
Tier 1: Correctness & Logic Errors (Crashes, state corruption, wrong calculations)
Tier 2: Security & Privacy (Auth bypass, injection, credential leakage)
Tier 3: Concurrency & Async (Race conditions, deadlocks, unhandled rejections)
Tier 4: Resilience & Error Handling (Resource leaks, swallowed exceptions)
Tier 5: API & Contract Breakages (Caller/callee mismatches, schema regressions)
Tier 6: Performance & Scalability (N+1 queries, memory leaks, unindexed lookups)
Tier 7: Maintainability (High coupling, hidden mutations)
─────────────────────────────────────────────────────────────────────────────
DE-PRIORITIZED: Cosmetic formatting, lint stylistic choices, naming pedantry
```

---

## 2. The Twelve Substantive Defect Categories

### 1. Logical Errors
- **Description:** Code executes cleanly without runtime exception, but produces mathematically or algorithmically incorrect results.
- **Examples:** Off-by-one indexing (`i <= len(arr)` vs `i < len(arr)`), inverted boolean logic (`if not is_valid or is_expired`), operator precedence confusion (`a and b or c`).
- **Detection Method:** Trace variable state step-by-step through conditional branches with boundary values (0, 1, -1, empty string).

### 2. Incorrect Assumptions
- **Description:** Logic implicitly assumes invariants that are not guaranteed by the environment, input, or upstream systems.
- **Examples:** Assuming an external payment gateway always returns within 2 seconds; assuming HTTP request headers are always lowercase; assuming an array contains at least one item (`arr[0].id`).
- **Detection Method:** Inspect input entry points and external boundaries for unvalidated preconditions.

### 3. Null and Undefined Handling
- **Description:** Accessing properties, keys, or methods on a value that can be `None`, `null`, or `undefined`.
- **Examples:** Python `user["profile"]["address"]` when `profile` is None; TypeScript `user.settings.theme` when `settings` is optional.
- **Detection Method:** Check all optional and nullable types from schemas and API responses. Verify that every dereference is guarded by optional chaining (`?.`), null coalescing (`??`), or explicit assertions.

### 4. Race Conditions & Concurrency Hazards
- **Description:** State correctness depends on the non-deterministic interleaving of concurrent execution threads or asynchronous event loops.
- **Examples:** Time-of-Check to Time-of-Use (TOCTOU): reading account balance, verifying sufficient funds, and deducting in separate non-atomic transactions; in-memory counter incremented without atomic locks.
- **Detection Method:** Search for shared mutable state accessed across asynchronous functions (`async/await`) or background workers.

### 5. Async & Concurrency Issues
- **Description:** Improper handling of asynchronous execution models.
- **Examples:** Missing `await` on an asynchronous database save or token verification (causes function to return before operation finishes); unhandled promise rejections crashing the Node process; blocking the event loop with heavy synchronous CPU work (`fs.readFileSync` in HTTP handler).
- **Detection Method:** Verify that every Promise/Future is explicitly awaited, returned, or attached to a `.catch()` handler.

### 6. Error Handling Deficits
- **Description:** Errors caught and discarded, masking severe runtime failures, or generic errors masking root causes.
- **Examples:** `try: ... except Exception: pass` (swallows syntax errors, keyboard interrupts, and DB failures alike); returning HTTP 200 OK with `{"error": "Failed"}` instead of proper status codes; re-throwing new exceptions without chaining the original cause.
- **Detection Method:** Inspect all `try/catch` and `except` blocks. Reject empty catch blocks and unlogged error suppressions.

### 7. Resource Leaks
- **Description:** System resources allocated but never freed, causing gradual exhaustion over time.
- **Examples:** Opening database connections or files without context managers (`with open(...) as f:` or `using`); unclosed HTTP client sessions; registering event listeners in components without cleanup on unmount.
- **Detection Method:** Check all I/O, file, network socket, and database connection instantiations for deterministic cleanup guarantees.

### 8. Data Consistency & Transaction Problems
- **Description:** Multi-step database mutations executed outside database transactions, leaving partial state on failure.
- **Examples:** Deducting funds from User A, raising an error during payment processing, and leaving the deduction in place without rollback.
- **Detection Method:** Verify that related writes are enclosed within explicit atomic database transactions (`async with db.transaction():`).

### 9. Performance Bottlenecks & N+1 Queries
- **Description:** Algorithmic complexity or persistence patterns that degrade exponentially with data size.
- **Examples:** N+1 Query: Iterating over 100 orders and executing a separate SQL query for each customer; compiling identical regular expressions inside a hot loop; loading 50MB log files into memory at once.
- **Detection Method:** Inspect ORM queries inside loops; recommend eager loading (`select_related`, `include`) or bulk operations.

### 10. Security Vulnerabilities
- **Description:** Flaws that permit unauthorized access, data exfiltration, or injection.
- **Examples:** SQL Injection via raw string formatting in queries; Cross-Site Scripting (XSS); Insecure Direct Object References (IDOR); hardcoded secret tokens in source files.
- **Detection Method:** Trace untrusted input from request parameter (source) to execution point (sink) without sanitization.

### 11. Maintainability & Tight Coupling
- **Description:** Structural patterns that make code brittle, unpredictable, or difficult to test.
- **Examples:** Hidden side-effects (a `calculate_total()` function that secretly updates the database); global mutable state; 500-line monolithic functions with cyclomatic complexity > 25.
- **Detection Method:** Measure function length, nesting depth, and side-effect visibility.

### 12. Broken Contracts Between Modules
- **Description:** Caller and callee have mismatched expectations regarding arguments, types, or return shapes.
- **Examples:** Renaming a dictionary key in a service without updating the controller that consumes it; changing a function signature from `def fetch(user_id)` to `def fetch(user_id, organization_id)` without updating all call sites.
- **Detection Method:** Cross-file call graph inspection comparing caller arguments against callee parameters.

---

## 3. Finding Format Standard

Every code review finding must be presented using this concrete schema:

```markdown
### [HIGH] Unhandled NoneType in Order Status Serialization

- **Severity:** High
- **Confidence:** High
- **Location:** `services/order_service.py:84-91`
- **Defect Category:** Null and Undefined Handling
- **Explanation:** The function `serialize_order()` accesses `order.payment.transaction_id` directly. For newly created orders where payment has not yet been processed, `order.payment` is `None`, triggering an unhandled `AttributeError`.
- **Why It Matters:** Any API request querying order status prior to payment completion will crash with an HTTP 500 Internal Server Error, preventing users from viewing their pending orders.
- **Evidence:**
  ```python
  # services/order_service.py:88
  return {
      "id": order.id,
      "transaction_id": order.payment.transaction_id  # Unsafe dereference: payment can be None
  }
  ```
- **Suggested Remediation:**
  ```python
  # Use safe navigation / conditional check
  return {
      "id": order.id,
      "transaction_id": order.payment.transaction_id if order.payment else None
  }
  ```
- **Verification:** Execute `pytest tests/test_orders.py -k test_pending_order_serialization` with a mock order having `payment=None`.
```
