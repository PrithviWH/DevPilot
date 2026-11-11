# Reference: Repository Intelligence Engine

This reference details DevPilot's methodology for systematically discovering, classifying, and understanding an unfamiliar codebase before attempting any complex code review, debugging, or architectural recommendation.

---

## 1. Core Intelligence Principle

> **Understand before advising.** Never recommend architectural changes, review a pull request, or attempt a bug diagnosis without first understanding the repository's technology stack, entry points, module boundaries, and conventions.

Every repository inspection must produce a structured mental model separating:
1. **Confirmed Facts:** Directly verified through manifests, configuration files, and source code declarations.
2. **Inferred Patterns:** Probable design conventions supported by multiple structural clues.
3. **Unverified Assumptions:** Hypotheses requiring runtime execution, database telemetry, or developer clarification.

---

## 2. 10-Point Repository Discovery Workflow

```text
  1. Manifests & Tech Stack ──► 2. Architecture & App Type ──► 3. Entry Points & Routing
                                                                         │
  6. Persistence & Schemas  ◄── 5. Build, Lint & Tests     ◄── 4. Module Taxonomy
            │
  7. Auth & Security Model  ──► 8. Jobs, Queues & Events   ──► 9. External Integrations
                                                                         │
 10. Synthesize Structured Baseline ◄────────────────────────────────────┘
```

### Point 1: Programming Languages & Frameworks
Inspect package manifests to determine exact language versions, runtimes, and primary frameworks:
- **Node.js / TypeScript:** `package.json` (`dependencies`, `devDependencies`, `engines`). Look for Express, NestJS, Next.js, Fastify, Remix.
- **Python:** `pyproject.toml`, `requirements.txt`, `Pipfile`, `setup.cfg`. Look for FastAPI, Django, Flask, SQLAlchemy, Pydantic, Celery.
- **Rust:** `Cargo.toml` (`[dependencies]`, `[workspace]`). Look for Actix-web, Axum, Tokio, Diesel, SeaORM.
- **Go:** `go.mod`. Look for Gin, Echo, Chi, Fiber, Gorm.
- **Java / Kotlin:** `build.gradle`, `build.gradle.kts`, `pom.xml`. Look for Spring Boot, Micronaut, Quarkus, Ktor.
- **C# / .NET:** `*.csproj`, `*.sln`. Look for ASP.NET Core, Entity Framework Core.
- **Ruby:** `Gemfile`. Look for Rails, Sinatra, Sidekiq.
- **PHP:** `composer.json`. Look for Laravel, Symfony.

### Point 2: Project Type & Architecture
Classify the project into one of the following architectural archetypes:
- **Modular Monolith:** Single codebase structured into distinct domain modules with internal boundaries.
- **Monorepo / Multi-Package:** Multiple interdependent applications/packages managed with workspaces (`pnpm-workspace.yaml`, `lerna.json`, `turbo.json`, `Cargo.toml [workspace]`).
- **REST / GraphQL Microservice:** Focused standalone service exposing network APIs.
- **Fullstack Web Application:** Combined server-side rendering, API routes, and client-side UI components.
- **CLI / Developer Tool:** Command-line executable with subcommands, flags, and terminal formatting.
- **Shared Library / SDK:** Reusable package with explicit public API exports, typings, and zero standalone daemon process.

### Point 3: Entry Points & Execution Paths
Locate where execution begins for every operational mode:
- **HTTP / Web Server:** `server.ts`, `main.py`, `app.py`, `main.go`, `src/main.rs`. Identify listen ports, host binding, and root router initialization.
- **CLI Commands:** `bin` entry in `package.json`, `cli.py`, `__main__.py`, `cmd/<tool>/main.go`.
- **Background Workers:** Worker processes consuming queues (e.g. `worker.py`, `src/jobs/worker.ts`).
- **Scheduled Tasks / Cron:** Schedulers registered via code or cron configurations.
- **Serverless / Lambda Handlers:** Exported handler functions (e.g. `exports.handler = async (event) => ...`).

### Point 4: Module Taxonomy & Important Directories
Catalog top-level and secondary directory responsibilities:
- `api/` or `routes/` or `controllers/`: Network interface layer, request parsing, HTTP response formatting.
- `services/` or `core/` or `domain/`: Business logic, domain rules, state mutations.
- `models/` or `entities/` or `schemas/`: Data definitions, type declarations, serialization schemas.
- `repositories/` or `db/` or `dao/`: Persistence layer, database queries, transactions.
- `middleware/`: Cross-cutting request concerns (auth, logging, rate-limiting, CORS, tracing).
- `config/`: Environment configuration loading, secret resolution, global constants.
- `utils/` or `common/` or `shared/`: Pure utility functions and shared helpers.

### Point 5: Build, Test, and CI/CD Systems
Identify how the project is compiled, validated, and shipped:
- **Build System:** `npm run build`, `cargo build`, `go build`, `tsc`, `webpack`, `vite`, `esbuild`.
- **Test Runners:** `pytest`, `vitest`, `jest`, `cargo test`, `go test`.
- **Linters / Formatters:** `eslint`, `biome`, `ruff`, `flake8`, `clippy`, `prettier`.
- **Continuous Integration:** `.github/workflows/`, `.gitlab-ci.yml`, `Jenkinsfile`.

### Point 6: API Endpoints & Application Routes
Map the exposed network surface:
- Trace route definitions from main router to sub-routers.
- Identify HTTP methods (`GET`, `POST`, `PUT`, `DELETE`, `PATCH`).
- Locate input validation schemas (Zod, Pydantic, Joi, class-validator).
- Map route URL path patterns to controller handler methods.

### Point 7: Database Models, Schemas & Migrations
Discover persistence mechanisms and data lifecycle:
- **ORM / ODM:** Prisma (`schema.prisma`), SQLAlchemy (`models.py`), TypeORM, Mongoose, Drizzle.
- **Migrations Directory:** `migrations/`, `prisma/migrations/`, `alembic/versions/`.
- **Connection Management:** Connection pooling, read replicas, transaction management.
- **Seed Data:** `seeds/`, `fixtures/`.

### Point 8: Authentication & Authorization Mechanisms
Trace how callers are identified and permissions enforced:
- **Authentication:** JWT verification, session cookies, OAuth2 / OIDC providers, API key validators.
- **Authorization:** Role-Based Access Control (RBAC), Attribute-Based Access Control (ABAC), policy guards, route middleware.
- **Session Lifecycle:** Token expiration, refresh token rotation, revocation stores (Redis).

### Point 9: Background Jobs, Queues & Events
Locate asynchronous processing pipelines:
- **Queues:** Redis (BullMQ, Celery, RQ), RabbitMQ (AMQP), AWS SQS, Kafka.
- **Event Bus:** In-process event emitters, pub/sub brokers.
- **Job Definitions:** Task functions, retry policies, dead-letter queue (DLQ) handlers.

### Point 10: External Service Integrations
Identify external dependencies and failure points:
- Payment processors (Stripe, PayPal, Adyen).
- Communication APIs (Twilio, SendGrid, Mailgun).
- Cloud storage (AWS S3, Google Cloud Storage, Azure Blob).
- Third-party SaaS webhooks and integrations.

---

## 3. Structured Discovery Summary Template

When completing repository discovery, present findings according to this structured schema:

```markdown
## Repository Discovery Summary: [Project Name]

### 1. Stack & Architecture
- **Language & Runtime:** Python 3.12 / FastAPI
- **Architecture Type:** Modular Monolith with Celery Background Workers
- **Primary Data Store:** PostgreSQL 16 (via SQLAlchemy ORM) + Redis 7

### 2. Confirmed Key Paths
- **HTTP Entry Point:** `src/main.py:24` (FastAPI app factory)
- **Worker Entry Point:** `src/workers/tasks.py:12` (Celery worker)
- **Database Schema:** `src/db/models.py:1-140`
- **Migrations:** `alembic/versions/` (8 migration files)
- **Primary Router:** `src/api/v1/router.py:15`

### 3. Cross-Cutting Concerns
- **Authentication:** Bearer JWT parsed in `src/middleware/auth.py:35`
- **Authorization:** Role checks implemented via FastAPI dependencies (`src/auth/roles.py:18`)
- **Configuration:** Pydantic `BaseSettings` reading environment variables in `src/config.py:10`

### 4. Build & Test Commands
- **Run Locally:** `uvicorn src.main:app --reload`
- **Run Tests:** `pytest tests/ -v`
- **Lint:** `ruff check src/`

### 5. Assumptions & Open Questions
- Redis host assumed running on `localhost:6379` based on default in `config.py:22`.
- Production deployment model unconfirmed (no Kubernetes manifests or Helm charts in repository).
```
