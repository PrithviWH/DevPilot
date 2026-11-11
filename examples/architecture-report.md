# Repository Architecture Report: NexusCommerce API

*Generated with DevPilot*  
**Date:** 2026-11-11  
**Repository Inspected:** `example-org/nexus-commerce`  
**Inspected Commit:** `8f2c19a`  

---

## 1. Executive Summary

NexusCommerce API is a high-throughput e-commerce backend service responsible for product catalog management, shopping cart operations, payment processing, and order lifecycle fulfillment. It exposes REST and GraphQL endpoints for web and mobile frontends and emits asynchronous domain events to Kafka for downstream logistics processing.

---

## 2. Technology Stack

- **Runtime & Language:** Node.js v20.12.0, TypeScript 5.4.5 (discovered via `.nvmrc` and `package.json`).
- **Web Framework:** Fastify v4.26.0 (configured with `@fastify/sensible` and `@fastify/cors`).
- **Data Persistence:**
  - Primary Relational DB: PostgreSQL 16 via Prisma ORM (`prisma/schema.prisma`).
  - Cache & Session Store: Redis v7.2 via `ioredis` (`src/infra/cache/redis.ts`).
- **Event Streaming:** Apache Kafka via `kafkajs` (`src/infra/events/kafka-producer.ts`).
- **Testing & Tooling:** Vitest v1.5.0 (`vitest.config.ts`), Supertest, ESLint, Docker Compose.

---

## 3. Directory Map & Responsibilities

```text
nexus-commerce/
├── prisma/
│   ├── schema.prisma              # Database entity models and relations
│   └── migrations/                # Chronological SQL migration files
├── src/
│   ├── config/                    # Environment schema and configuration parsing
│   ├── domain/                    # Pure business logic and domain entities
│   │   ├── cart/                  # Shopping cart calculation and discount rules
│   │   └── order/                 # Order state machine and validation
│   ├── infra/                     # External adapters and infrastructure clients
│   │   ├── cache/                 # Redis client and cache key management
│   │   ├── db/                    # Prisma client wrapper and query extensions
│   │   └── events/                # Kafka publisher and event schemas
│   ├── routes/                    # Fastify route controllers and Zod schemas
│   │   ├── auth.routes.ts         # User session and JWT authentication
│   │   ├── cart.routes.ts         # Cart manipulation endpoints
│   │   └── order.routes.ts        # Order checkout and history endpoints
│   ├── server.ts                  # Server initialization and plugin registration
│   └── index.ts                   # Application process bootstrap and shutdown hooks
├── tests/
│   ├── integration/               # End-to-end API test suites with test containers
│   └── unit/                      # Pure domain logic tests
├── docker-compose.yml             # Local PostgreSQL and Redis dependencies
└── package.json                   # Manifest and build scripts
```

---

## 4. Key Entry Points

1. **Process Bootstrap:** `src/index.ts:18`
   - Binds process signal listeners (`SIGTERM`, `SIGINT`).
   - Connects to Prisma database pool and verifies Redis connection.
   - Starts Fastify HTTP listener on port specified in `src/config/env.ts`.
2. **Server Configuration:** `src/server.ts:32`
   - Registers error handling hooks and Zod type providers.
   - Mounts routes under `/api/v1`.
3. **Event Subscriber Worker:** `src/workers/fulfillment-worker.ts:14`
   - Background worker consuming order fulfillment events.

---

## 5. Major Components & Interaction Diagram

```mermaid
flowchart TD
    Client["Web / Mobile Client"] -->|HTTPS / REST| Fastify["Fastify Router (src/routes/)"]
    Fastify -->|Validate Input| Zod["Zod Validation Schemas"]
    Fastify -->|Invoke| Domain["Domain Services (src/domain/)"]
    Domain -->|Read / Write| Prisma["Prisma ORM (src/infra/db/)"]
    Domain -->|Cache Session| Redis["Redis Cache (src/infra/cache/)"]
    Prisma -->|Query / Mutate| Postgres[("PostgreSQL 16")]
    Domain -->|Publish Event| Kafka["Kafka Producer (src/infra/events/)"]
    Kafka --> Broker["Kafka Event Broker"]
```

---

## 6. Request & Data Flows

### Checkout Flow (`POST /api/v1/orders/checkout`)
1. **Input Validation (`src/routes/order.routes.ts:84`):** Fastify route parses request body using `CheckoutRequestSchema`.
2. **Cart Verification (`src/domain/cart/cart-service.ts:42`):** Retrieves user cart from Redis cache (`src/infra/cache/redis.ts:60`), falling back to PostgreSQL if expired.
3. **Inventory & Price Calculation (`src/domain/order/order-service.ts:112`):** Validates real-time inventory and applies active discounts within a database transaction.
4. **Order Creation (`src/infra/db/order-repository.ts:35`):** Writes order record and line items inside Prisma `$transaction`.
5. **Event Publication (`src/infra/events/kafka-producer.ts:28`):** Emits `OrderPlacedEvent` with correlation ID.
6. **Response Dispatch (`src/routes/order.routes.ts:115`):** Returns 201 Created with order receipt DTO.

---

## 7. Build, Test, and Execution Runbook

Discovered directly from `package.json` and `docker-compose.yml`:
- **Start Local Backends:** `docker-compose up -d postgres redis`
- **Install Dependencies:** `npm ci`
- **Run Migrations:** `npx prisma migrate dev`
- **Run Development Server:** `npm run dev`
- **Run Test Suite:** `npm test`
- **Run Production Build:** `npm run build`

---

## 8. Architectural Risks, Tradeoffs & Unknowns

1. **Dual-Write Consistency:** `OrderPlacedEvent` is published to Kafka after the Prisma transaction commits without a transactional outbox table (`src/domain/order/order-service.ts:140`). If Kafka fails immediately after DB commit, events may be lost.
2. **Missing Rate Limiting:** While `@fastify/cors` is registered, no `@fastify/rate-limit` plugin is present on public auth routes (`src/routes/auth.routes.ts`).
3. **Database Migration State:** `prisma/migrations` contains 14 sequential migrations; local database requires execution of all 14 files.

---

## 9. Scope & Limitations

- **Not Inspected:** `src/legacy/` was skipped as it is flagged as deprecated in the project README.
- **Verification Level:** Static code analysis only. The database and Kafka instances were not run during this inspection.
