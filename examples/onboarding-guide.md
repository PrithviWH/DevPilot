# Developer Onboarding Guide: NexusCommerce API

*Generated with DevPilot*  
**Repository:** `example-org/nexus-commerce`  
**Generated Date:** 2026-11-11  

---

## 1. Project Overview

NexusCommerce is a modular TypeScript/Node.js e-commerce backend built with Fastify, PostgreSQL (Prisma ORM), Redis, and Apache Kafka. It powers the product catalog, shopping cart, payment orchestration, and asynchronous order fulfillment for both web storefronts and mobile applications.

---

## 2. Prerequisites & Environment Setup

Discovered from project manifests (`.nvmrc`, `package.json`, `docker-compose.yml`):

- **Node.js:** v20.12.0+ (pinned in `.nvmrc`)
- **Package Manager:** `npm` v10+ (or `pnpm` v9+)
- **Docker & Docker Compose:** For running local PostgreSQL 16 and Redis 7
- **Database Client (Optional):** `psql` or Prisma Studio for database inspection

---

## 3. Quickstart Runbook

```bash
# 1. Clone the repository
git clone https://github.com/example-org/nexus-commerce.git
cd nexus-commerce

# 2. Use the pinned Node.js version
nvm use

# 3. Install dependencies
npm ci

# 4. Configure local environment variables
cp .env.example .env

# 5. Start local PostgreSQL and Redis containers
docker-compose up -d postgres redis

# 6. Apply database migrations and seed sample data
npx prisma migrate dev
npm run db:seed

# 7. Start the local development server (with hot reload)
npm run dev
# The API server will be available at http://localhost:3000
# Swagger documentation available at http://localhost:3000/docs
```

---

## 4. Common Developer Workflows

| Task | Command | Description |
| :--- | :--- | :--- |
| **Run Unit Tests** | `npm test` | Runs Vitest unit test suites. |
| **Run Integration Tests** | `npm run test:integration` | Runs API test suites against test database. |
| **Run Linter** | `npm run lint` | Executes ESLint across `src/` and `tests/`. |
| **Format Code** | `npm run format` | Runs Prettier across codebase. |
| **Database GUI** | `npx prisma studio` | Opens browser UI at `http://localhost:5555` to view DB tables. |
| **Production Build** | `npm run build` | Compiles TypeScript into `dist/`. |

---

## 5. Directory Map & Code Tour

```text
nexus-commerce/
├── prisma/
│   ├── schema.prisma              # Data models (User, Order, Cart, Product, Payment)
│   └── migrations/                # Chronological SQL migration files
├── src/
│   ├── config/                    # Environment variable schema and validation
│   ├── domain/                    # Pure business logic isolated from HTTP/DB concerns
│   │   ├── cart/                  # Shopping cart operations & pricing logic
│   │   └── order/                 # Order lifecycle state machine
│   ├── infra/                     # Adapters and external integrations
│   │   ├── cache/                 # Redis wrapper and caching decorators
│   │   ├── db/                    # Prisma client singleton and database repositories
│   │   └── events/                # Kafka publisher & topic definitions
│   ├── routes/                    # Fastify route controllers with Zod validation
│   └── index.ts                   # Application process bootstrap & shutdown hooks
└── tests/                         # Test fixtures, mocks, and suites
```

---

## 6. Key Configuration Variables (from `.env.example`)

| Variable Name | Default / Example | Purpose |
| :--- | :--- | :--- |
| `NODE_ENV` | `development` | Runtime environment mode. |
| `PORT` | `3000` | Port for the HTTP API server. |
| `DATABASE_URL` | `postgresql://dev:dev@localhost:5432/nexus_db` | Connection string for PostgreSQL. |
| `REDIS_URL` | `redis://localhost:6379` | Connection string for Redis session store. |
| `KAFKA_BROKERS` | `localhost:9092` | Comma-separated Kafka broker addresses. |
| `JWT_SECRET` | `change_this_in_production` | Secret used for signing JWT auth tokens. |

*(Important: Never commit sensitive credentials or live production keys to source control).*

---

## 7. Recommended First Contribution Pathway

1. **Review Contributing Guidelines:** Check [`CONTRIBUTING.md`](../CONTRIBUTING.md) for branch naming conventions.
2. **Explore a Clean Area:** Trace a read-only request flow: start at `src/routes/cart.routes.ts`, trace into `src/domain/cart/cart-service.ts`, and see how items are retrieved from `src/infra/cache/redis.ts`.
3. **Pick a Good First Task:** Look for issues tagged `good-first-issue` or add unit tests in `tests/unit/cart/` to increase coverage for cart expiration edge cases.
4. **Verify Locally:** Ensure `npm test` and `npm run lint` pass cleanly before submitting your pull request.

---

## 8. Documentation Gotchas & Notes

- **Kafka Dependency:** For local development, Kafka event publishing defaults to an in-memory mock if `KAFKA_BROKERS` is omitted in `.env`, allowing you to develop without running a full Kafka broker cluster locally.
- **Node Version:** Ensure Node.js is at least v20.12.0; earlier versions will fail during cryptographic token generation due to missing WebCrypto APIs.

---

## 9. Scope & Limitations Statement

- **Inspected Files:** `package.json`, `.nvmrc`, `docker-compose.yml`, `.env.example`, `prisma/schema.prisma`, and top-level `src/` modules.
- **Verification Limitations:** Setup commands and developer workflows were extracted statically from repository manifests and have not been executed end-to-end in a fresh container during this inspection.
