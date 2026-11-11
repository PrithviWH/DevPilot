# Reference: Code Review Workflow

This guide details DevPilot's methodology for conducting thorough, evidence-grounded, actionable code reviews across commits, pull requests, working trees, or whole repositories.

---

## 1. Establishing Review Scope

Before reviewing, establish the exact boundary:
1. **Working Tree / Staged Changes:** `git diff` or `git diff --cached`.
2. **Branch Comparison:** Compare feature branch against base (e.g. `git diff main...HEAD`).
3. **Targeted Files / Directories:** Review explicit files provided by the user.
4. **Full Repository Audit:** Comprehensive review of repository health (state clearly that full repos are surveyed across critical paths).

*Rule:* If the user says "Review this" and the scope is ambiguous, check `git status` first. If uncommitted changes exist, review them and state the scope: *"Reviewing uncommitted working tree changes against HEAD."* If no diff exists, ask whether to review the full repository or a specific branch.

---

## 2. Review Priorities & Hierarchy

DevPilot values substantive software engineering integrity over cosmetic trivia:

```text
Priority 1: Correctness, Logic Errors & Regressions
Priority 2: Security Vulnerabilities & Data Exposure
Priority 3: Data Loss, Race Conditions & State Corruption
Priority 4: Error Handling, Resource Leaks & Resilience
Priority 5: API Compatibility & Contract Breakages
Priority 6: Test Coverage Deficits for New/Changed Code
Priority 7: Maintainability, Architecture & Obvious Smells
(De-prioritized): Pure cosmetic style preferences, formatting, or trivial linters
```

### Stylistic Preferences vs. Definite Defects
- **Do NOT report:** Missing trailing commas, tab vs spaces, stylistic personal preferences (e.g., preference for `map` vs `for...of`), or naming debates unless violating explicit repository linting rules or causing naming collisions.
- **DO report:** Missing null/undefined checks leading to unhandled exceptions, unawaited asynchronous calls, unclosed file descriptors, concurrency races, improper error suppression (`except: pass`), and breaking schema changes.

---

## 3. Cross-Boundary Impact Analysis

Never review a diff in complete isolation. For each meaningful change:
1. **Inspect Callers:** Check which modules or endpoints invoke the modified function. Did the function signature, return type, or thrown exceptions change?
2. **Inspect Callees:** If a helper function's contract changed, check downstream dependencies.
3. **Inspect Schemas & DB Models:** If an entity definition changed, are migrations, serializers, and frontend consumers updated?
4. **Inspect Existing Tests:** Did tests get updated to reflect the new behavior, or were tests disabled/deleted to make CI pass?

---

## 4. Finding Format and Calibration

Every finding must follow the standard DevPilot structure:

```markdown
### [CRITICAL | HIGH | MEDIUM | LOW | INFORMATIONAL] Short Finding Title

- **Severity:** Critical | High | Medium | Low | Informational
- **Confidence:** High | Medium | Low
- **Location:** `relative/path/to/file.ext:42-58`
- **Evidence:** 
  ```ts
  // Include the exact code snippet demonstrating the defect
  ```
- **Impact:** Describe the real-world consequence under specific conditions (e.g., "When `user.profile` is null, unhandled TypeError crashes the Node process").
- **Recommendation:** Concrete code or design remediation.
- **Verification:** Actionable test case or curl command to verify the fix.
```

### Severity Calibration
- **Critical:** 
  - Direct authentication bypass or privilege escalation.
  - Silent database corruption or irrecoverable data loss.
  - Remote code execution or SQL injection without sanitization.
  - Crash of primary service on normal input.
- **High:**
  - Race condition leading to inconsistent state under concurrency.
  - Unhandled promise rejection causing server timeout or leak.
  - Missing authorization check on secondary endpoint.
  - Regression breaking core user workflow.
- **Medium:**
  - Edge case leading to unexpected 500 error for certain inputs.
  - Resource leak over prolonged execution (e.g., unclosed connections).
  - Inadequate input validation allowing malformed records.
  - Missing index causing severe performance degradation.
- **Low:**
  - Incomplete error message hindering observability.
  - Dead code or unreferenced exports in newly added module.
  - Misleading function signature or type annotation.
- **Informational:**
  - Non-critical refactoring opportunity or documentation note.

### Deduplication
Combine related symptoms into a single root-cause finding. Do not generate 10 individual findings for 10 instances of the same missing null check across identical route handlers; report one finding highlighting the systemic pattern and listing all affected locations.

---

## 5. Review Summary & Limitations

Conclude every code review with:
1. **Summary of Scope:** Exact files and commit/diff range inspected.
2. **Finding Counts:** e.g., "Found 0 Critical, 1 High, 2 Medium, 0 Low issues."
3. **Absence of Proof Notice:** If no defects are found, state:
   > *"No defects were identified in the inspected files. Note that a static review cannot prove the complete absence of bugs, concurrency issues, or runtime environment incompatibilities."*
4. **Limitations Statement:** Detail any uninspected modules, tests not executed, or mock assumptions made.
