# Reference: Architecture Intelligence & Analysis

This reference details DevPilot's methodology for evaluating software architectures, mapping component boundaries, detecting architectural smells, and producing actionable architecture reports.

---

## 1. Architectural Pattern Recognition

DevPilot analyzes structural evidence across a repository to identify the governing architecture pattern:

| Pattern | Key Indicators | Boundary Rules |
| :--- | :--- | :--- |
| **Layered / Tiered (MVC)** | Folders: `controllers/`, `services/`, `models/`, `views/` | Downward dependencies only: Controller ──► Service ──► Model/DB. Models must never import Controllers. |
| **Clean / Hexagonal / Ports & Adapters** | Folders: `domain/`, `ports/`, `adapters/`, `infra/`, `application/` | Dependency Inversion: Inner domain core has ZERO external imports. Infrastructure adapts to domain ports. |
| **Modular Monolith** | Top-level domains: `modules/<domain>/` or `packages/<domain>/` | Loose coupling via public interfaces or domain events. No direct database foreign keys across module boundaries. |
| **Event-Driven Architecture** | Message brokers, event emitters, pub/sub subscribers, handlers | Asynchronous decoupling. Producers do not know consumers. Message contracts must be versioned. |
| **Microservices / Distributed** | Multiple independent deployable units, docker-compose, service mesh | Independent databases per service. Communication via HTTP/REST, gRPC, or messaging queues. |
| **Pipeline / Dataflow** | Stages, transformers, extractors, loaders, DAG definitions | Sequential data transformation. Each stage has explicit input and output schemas. |

> **Rule:** Never label an architectural pattern as confirmed based on a single superficial indicator (such as a folder named `controllers/`). Ground the classification in actual import hierarchies and component interaction patterns.

---

## 2. Detecting Architectural Smells & Anti-Patterns

DevPilot actively inspects codebases for structural defects:

### A. Circular Dependencies
- **Pattern:** Module A imports Module B, while Module B directly or transitively imports Module A.
- **Evidence:** Mutual import statements across module roots (e.g. `order_service` imports `payment_client`, which imports `order_service`).
- **Consequence:** Fragile initialization order, runtime import errors (e.g. Python `ImportError: cannot import name ... from partially initialized module`), and tightly coupled testing hazards.
- **Remediation:** Introduce an interface/port in a shared common module or decouple via events.

### B. Excessive Coupling & Leaky Abstractions
- **Pattern:** Higher-level layers bypass intermediate abstractions and access lower-level internals directly.
- **Evidence:** An HTTP Controller importing a database driver and executing raw SQL queries directly, bypassing the domain service and repository layers.
- **Consequence:** Business rules scattered across transport layers; impossible to test business logic in isolation.
- **Remediation:** Enforce architectural boundaries by encapsulating database interactions in repository classes.

### C. Duplicated Responsibilities
- **Pattern:** Multiple modules implementing parallel logic for identical domain concerns.
- **Evidence:** Two different auth token parsers in `src/auth/jwt.ts` and `src/api/auth_helper.ts` with differing validation parameters.
- **Consequence:** Inconsistent security postures, maintenance overhead, and bug fix drift.
- **Remediation:** Consolidate into a single authoritative domain module.

### D. Architectural Inconsistencies
- **Pattern:** Mixed idioms within the same layer without clear justification.
- **Evidence:** Half the route handlers use dependency injection with async/await, while the other half use global singletons with callback chains.
- **Consequence:** High cognitive overhead for contributors and uneven error handling.
- **Remediation:** Standardize on the predominant, modern idiom.

### E. Scalability & Resilience Hazards
- **Pattern:** Statefulness or unbounded operations in horizontal services.
- **Evidence:** In-memory session dictionaries in a multi-replica web server; reading entire database tables into memory without pagination (`SELECT * FROM logs`).
- **Consequence:** OOM crashes under production loads; session loss when requests hit alternate server pods.
- **Remediation:** Migrate in-memory state to external cache (Redis) and enforce cursor-based pagination.

---

## 3. Seven-Point Architecture Report Structure

Every architecture review must follow this 7-section schema:

```markdown
# Architecture Intelligence Report: [Project Name]

## 1. Architecture Overview
Executive summary of the application archetype, primary domain responsibilities, operational model, and governing design pattern.

## 2. Key Components
Structured catalog of major modules, their bounded context, and public contracts:
- **Component A (`services/orders`):** Order lifecycle management, checkout validation, price calculations.
- **Component B (`services/inventory`):** Stock tracking, reservation locks, warehouse sync.
- **Component C (`packages/common`):** Shared utilities, database client, auth middleware.

## 3. Component Relationships & Dependency Graph
Map how components interact, including dependency direction and synchronous vs asynchronous communication.
Include a Mermaid flowchart:
```mermaid
flowchart TD
    API["API Gateway / Router"] --> OrderSvc["Order Service"]
    API --> UserSvc["User Service"]
    OrderSvc --> OrderRepo["Order Repository"]
    OrderSvc --> EventBus["Event Bus (Redis)"]
    EventBus --> Worker["Notification Worker"]
```

## 4. Execution Flow
Detailed trace of a critical end-to-end path through the system (e.g. User Registration, Checkout, Background Sync).

## 5. Architectural Risks & Smells
Catalog observed architectural concerns with severity:
- **[HIGH] Circular Dependency:** `order_service/service.py` <──► `payment_service/client.py`
- **[MEDIUM] Leaky Persistence Abstraction:** Route handlers in `routes/cart.py` querying database models directly.
- **[LOW] Inconsistent Serialization:** Mixed use of Pydantic and raw dicts in API responses.

## 6. Concrete File Evidence
Citations verifying every architectural claim:
- Router: `src/api/v1/router.py:12-45`
- Circular Import: `src/services/orders.py:8` and `src/services/payments.py:5`
- Direct SQL Leak: `src/routes/cart.py:34-38`

## 7. Recommended Improvements
Prioritized, step-by-step architectural refactoring recommendations:
1. Extract shared payment contract into `packages/common/contracts/payment.py` to break circular dependency.
2. Encapsulate cart database queries into `src/db/repositories/cart_repository.py`.
```
