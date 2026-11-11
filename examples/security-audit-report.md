# Scoped Security Audit: NexusCommerce Payment & Auth Gateway

*Generated with DevPilot*  
**Date:** 2026-11-11  
**Audit Target:** `example-org/nexus-commerce` (Commit `8f2c19a`)  
**Audit Scope:** `src/routes/auth.routes.ts`, `src/routes/payment.routes.ts`, `src/infra/payments/`, `src/infra/db/`  

---

## 1. Audit Scope & Methodology

This audit evaluated authentication, payment input sanitization, database interaction safety, and secret handling across the core commerce services. Analysis was conducted via source-to-sink data flow tracing.

**Assessment Boundaries:**
- Verified statically against application source code.
- Live penetration testing, credential brute-forcing, and network scanning were intentionally out of scope.

---

## 2. Key Findings Summary

| ID | Title | Severity | Confidence | Location |
| :--- | :--- | :--- | :--- | :--- |
| **SEC-01** | Unparameterized Raw SQL in Payment Receipt Search | **Critical** | High | `src/infra/db/receipt-repository.ts:42-56` |
| **SEC-02** | Hardcoded Third-Party API Key in Test Configuration | **High** | High | `config/payment-test.json:8` |
| **SEC-03** | Missing Rate Limiting on Password Reset Endpoint | **Medium** | High | `src/routes/auth.routes.ts:180-195` |

---

## 3. Detailed Security Findings

### [SEC-01] [CRITICAL] SQL Injection in Payment Receipt Search

- **Severity:** Critical
- **Confidence:** High
- **Location:** `src/infra/db/receipt-repository.ts:42-56`
- **Vulnerability Type:** CWE-89 (SQL Injection)
- **Attack Prerequisites:** Any authenticated user with access to the receipt search query parameter.
- **Evidence:**
  ```typescript
  // src/infra/db/receipt-repository.ts:47-51
  export async function searchReceiptsByReference(userQuery: string): Promise<Receipt[]> {
    const rawSql = `SELECT * FROM payment_receipts WHERE reference_code = '${userQuery}' AND deleted_at IS NULL`;
    return prisma.$queryRawUnsafe(rawSql); // Untrusted input passed directly into raw query
  }
  ```
- **Exploit Scenario / Impact:** An attacker can provide a payload such as `' OR '1'='1` or `' UNION SELECT id, email, password_hash, NULL FROM users --` to bypass tenant boundaries, inspect arbitrary receipts, or extract sensitive customer payment records.
- **Remediation:** Replace `$queryRawUnsafe` with Prisma's parameterized `$queryRaw` template tag or standard ORM query filters:
  ```typescript
  export async function searchReceiptsByReference(userQuery: string): Promise<Receipt[]> {
    return prisma.paymentReceipt.findMany({
      where: {
        referenceCode: userQuery,
        deletedAt: null
      }
    });
  }
  ```
- **Verification:** Execute unit test passing malicious payload `test' OR '1'='1` and assert query matches zero records or raises parameter type validation error.

---

### [SEC-02] [HIGH] Committed API Credential in Test Configuration

- **Severity:** High
- **Confidence:** High
- **Location:** `config/payment-test.json:8`
- **Vulnerability Type:** CWE-798 (Use of Hard-coded Credentials)
- **Attack Prerequisites:** Access to repository source code or deployed build artifact containing test config.
- **Evidence:**
  ```json
  // config/payment-test.json:7-9
  {
    "stripe_webhook_secret": "[REDACTED_STRIPE_WEBHOOK_SECRET]"
  }
  ```
  *(Note: Real token redacted by DevPilot in compliance with Secret Handling Guidelines)*
- **Exploit Scenario / Impact:** If this test file is committed to a public or shared repository, unauthorized parties can forge webhook events to simulate completed payment transactions without making actual financial deposits.
- **Remediation:** 
  1. Revoke and rotate the exposed webhook secret in the Stripe dashboard immediately.
  2. Remove `config/payment-test.json` from git tracking and add to `.gitignore`.
  3. Load test secrets exclusively via environment variables (`process.env.STRIPE_WEBHOOK_SECRET`).
- **Verification:** Run `python tests/validate.py` or `git-secrets` to confirm no live credentials reside in tracked files.

---

### [SEC-03] [MEDIUM] Missing Rate Limiting on Password Reset Endpoint

- **Severity:** Medium
- **Confidence:** High
- **Location:** `src/routes/auth.routes.ts:180-195`
- **Vulnerability Type:** CWE-307 (Improper Restriction of Excessive Authentication Attempts)
- **Attack Prerequisites:** Network access to the public `/api/v1/auth/reset-password` endpoint.
- **Evidence:**
  `src/routes/auth.routes.ts:182` defines the POST route handler without attaching rate-limiting middleware or CAPTCHA verification.
- **Exploit Scenario / Impact:** An attacker can flood the endpoint with automated email requests, exhausting outbound email quota, triggering email provider suspension, or performing email enumeration attacks.
- **Remediation:** Attach Fastify rate limiter restricting requests to at most 5 per IP address per 15-minute window:
  ```typescript
  fastify.post('/reset-password', {
    config: {
      rateLimit: {
        max: 5,
        timeWindow: '15 minutes'
      }
    }
  }, handlePasswordReset);
  ```
- **Verification:** Send 6 rapid consecutive requests to the endpoint and verify the 6th returns HTTP 429 (Too Many Requests).

---

## 4. Scope & Limitations Statement

- **Inspected Files:** `src/routes/auth.routes.ts`, `src/routes/payment.routes.ts`, `src/infra/payments/`, `src/infra/db/receipt-repository.ts`.
- **Excluded Areas:** Network infrastructure, AWS VPC settings, TLS certificates, and Kubernetes pod security policies were not evaluated.
- **Disclaimer:** Static source inspection cannot guarantee protection against zero-day flaws or runtime environment configuration errors.
