# Reference: Cross-File & Cross-Module Reasoning

This reference details DevPilot's methodology for tracing data flow, call paths, and contract boundaries across multiple files, packages, and services in a software repository.

---

## 1. Why Cross-File Reasoning Matters

In real software systems, critical defects and architectural flaws rarely live inside a single isolated function. They emerge at the boundaries between files:
- An API controller passes a string user ID, but the domain service expects an integer.
- An authentication middleware verifies identity, but the route handler neglects to check authorization roles.
- An event publisher formats a JSON payload with `snake_case`, while the background worker expects `camelCase`.
- A configuration file defaults a port to 5432, while the Docker orchestration maps port 5433.

> **Core Rule:** Never base an analysis, review finding, or bug diagnosis on a single matching file. Always trace dependencies across the call chain until the data origin (source) and data persistence/execution (sink) are verified with concrete evidence.

---

## 2. Six Essential Cross-File Trace Chains

DevPilot systematically traces six primary architectural flows:

### Chain 1: API Endpoint ──► Controller ──► Service ──► Repository ──► Database
```text
[HTTP Request]
     │
     ▼
Route Definition (`routes/order.py:14`)
     │  - Parses URL pattern & HTTP method
     ▼
Controller (`controllers/order_controller.py:28`)
     │  - Validates request body (DTO / Schema)
     │  - Extracts session or caller identity
     ▼
Domain Service (`services/order_service.py:52`)
     │  - Enforces domain rules (inventory check, price calc)
     │  - Begins database transaction
     ▼
Repository / DAO (`repositories/order_repo.py:75`)
     │  - Constructs parameterized SQL / ORM query
     ▼
Database Model (`models/order.py:12`)
     │  - Column types, foreign keys, table constraints
     ▼
[PostgreSQL Database]
```
*Verification Check:* At each step, verify that field names, types, optionality/nullability, and exception handling are preserved across the boundary.

---

### Chain 2: UI Component ──► Hook ──► API Client ──► Backend Route
```text
UI Component (`src/components/CheckoutButton.tsx:22`)
     │  - Dispatches user click event
     ▼
Custom Hook (`src/hooks/useCheckout.ts:35`)
     │  - Manages loading state, error banners
     ▼
API Client (`src/api/checkoutClient.ts:18`)
     │  - Serializes payload, attaches Bearer token header
     ▼
Network Transport (Fetch / Axios)
     │
     ▼
Backend Endpoint (`api/routes/checkout.ts:40`)
     │  - Route handler receives and deserializes request
```
*Verification Check:* Confirm that payload schema matches on both sides of the network boundary (no missing headers, URL param typos, or serialization mismatches).

---

### Chain 3: Auth Middleware ──► Auth Policy / Guard ──► Protected Route
```text
Incoming HTTP Request
     │
     ▼
Auth Middleware (`middleware/authenticate.ts:18`)
     │  - Extracts Bearer token or session cookie
     │  - Verifies cryptographic signature & expiration
     │  - Attaches `req.user` object to request context
     ▼
Authorization Guard (`guards/role_guard.ts:25`)
     │  - Reads required permission from route metadata (`orders:write`)
     │  - Compares required permission against `req.user.roles`
     ▼
Route Handler (`routes/orders.ts:60`)
     │  - Executes privileged business operation
```
*Verification Check:* Ensure the route actually invokes the authorization guard, not merely the authentication middleware. A common defect is authenticating who the user is without verifying whether they are authorized for the specific action.

---

### Chain 4: Configuration ──► Environment Variables ──► Runtime Behavior
```text
Environment File (`.env.example:8`)
     │  - Documents intended variable names and sample values
     ▼
Config Loader (`src/config/index.ts:15`)
     │  - Reads `process.env.DATABASE_PORT`
     │  - Applies default fallback if missing: `Number(process.env.DB_PORT) || 5432`
     ▼
Dependency Injection / Factory (`src/infra/db.ts:22`)
     │  - Instantiates connection pool with resolved port
     ▼
Runtime Execution
     │  - Connects to database host
```
*Verification Check:* Look for naming discrepancies between `.env.example`, Docker Compose files, Kubernetes manifests, and code config loaders.

---

### Chain 5: Event Publisher ──► Message Queue ──► Background Worker
```text
Business Action (`services/order_service.ts:85`)
     │  - Order created successfully
     ▼
Event Publisher (`events/order_publisher.ts:30`)
     │  - Serializes `OrderCreatedEvent` payload
     │  - Publishes to message broker (`orders.created` exchange)
     ▼
Message Queue (RabbitMQ / Redis / SQS)
     │
     ▼
Background Worker (`workers/email_worker.ts:42`)
     │  - Consumes message from queue
     │  - Deserializes payload
     │  - Executes asynchronous task (sends receipt email)
```
*Verification Check:* Verify message schema compatibility, acknowledgment / dead-letter queue policies, and idempotent message processing.

---

### Chain 6: Database Model ──► Migration Script ──► Repository Mapping
```text
ORM Model Definition (`src/db/models/user.py:25`)
     │  - Adds new column: `email_verified: bool = False`
     ▼
Migration Script (`alembic/versions/1a2b3c_add_email_verified.py:15`)
     │  - `op.add_column('users', sa.Column('email_verified', sa.Boolean(), server_default='false'))`
     ▼
Repository Query (`src/db/repositories/user_repo.py:40`)
     │  - Reads and writes `user.email_verified`
```
*Verification Check:* Verify that migration script matches model definition, nullability constraints match defaults, and existing records are safely migrated without table lockouts.

---

## 3. Cross-Boundary Inspection Protocol

When performing cross-file reasoning, follow this 4-step protocol:

1. **Identify the Linkage Mechanism:**
   - Explicit import / export (`from services.auth import AuthService`)
   - Dependency injection / service locator container
   - Dynamic route registration (framework router tables)
   - Event pub/sub topic subscription
   - HTTP / RPC endpoint invocation
2. **Inspect Both Sides of the Contract:**
   - Sender/Caller: What arguments, types, and headers are passed?
   - Receiver/Callee: What parameters, types, and return values are declared?
3. **Verify Boundary Invariants:**
   - Nullability: If receiver assumes non-null, does caller guarantee non-null?
   - Concurrency: If caller executes concurrently, is callee thread-safe / transaction-safe?
   - Error Propagation: If callee raises an exception, does caller catch, retry, or propagate?
4. **Document Evidence Chain:**
   - Cite exact file and line for every hop in the chain: `api/routes.py:15 -> controllers/order.py:24 -> services/order.py:45`.
