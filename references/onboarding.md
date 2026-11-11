# Reference: Developer Onboarding Workflow

This guide establishes DevPilot's methodology for generating evidence-grounded, zero-friction developer onboarding guides for unfamiliar codebases.

---

## 1. Onboarding Discovery Checklist

When asked to onboard a developer to a new repository, gather the following from repository files:

1. **Project Purpose & Domain:** Extracted from `README.md`, package manifests, documentation, and core business models.
2. **Toolchain Prerequisites:** Discovered from manifests and runtime config:
   - Node / Python / Go / Rust / Java version pins: `.nvmrc`, `.node-version`, `pyproject.toml`, `.python-version`, `go.mod`, `rust-toolchain.toml`.
   - Package manager: `pnpm-lock.yaml`, `package-lock.json`, `yarn.lock`, `uv.lock`, `poetry.lock`, `Cargo.lock`.
   - Databases and background services: `docker-compose.yml`, `Dockerfile`, `.env.example`.
3. **Setup & Execution Runbook:**
   - Dependency installation commands.
   - Database migration and seeding commands.
   - Development server startup.
   - Test execution commands.
   - Linting, formatting, and type-checking commands.
4. **Architectural Orientation:** Key directories and their distinct roles.
5. **Configuration Variables:** Discovered via `.env.example` or settings schemas. List key names and descriptions without revealing sensitive values.
6. **First Contribution Pathway:** Guidance on where to start, testing expectations, and contribution protocols.

---

## 2. Onboarding Guide Format

Produce onboarding guides using the following structure:

```markdown
# Developer Onboarding Guide: [Project Name]

## 1. Overview
High-level description of what this application does, who uses it, and how it is deployed.

## 2. Prerequisites & Environment Setup
- **Required Runtimes:**
  - Python 3.12+ (pinned in `.python-version`)
  - Node.js 20+ (pinned in `.nvmrc`)
- **Required Services:**
  - PostgreSQL 16 (configured via `docker-compose.yml`)
  - Redis 7 (for background task queues)

## 3. Quickstart Runbook
```bash
# 1. Clone & Enter
git clone <repo>
cd <repo>

# 2. Environment Configuration
cp .env.example .env
# Edit .env with your local development credentials

# 3. Start Supporting Infrastructure
docker-compose up -d

# 4. Install Dependencies
pnpm install

# 5. Database Setup & Migrations
pnpm db:migrate
pnpm db:seed

# 6. Start Development Server
pnpm dev
```

## 4. Common Developer Workflows
- **Running Tests:** `pnpm test` (or `pytest tests/`)
- **Linting & Formatting:** `pnpm lint` / `pnpm format`
- **Building for Production:** `pnpm build`

## 5. Directory Map & Code Tour
- `src/controllers/`: HTTP route handlers and input validation schemas.
- `src/services/`: Core domain business logic and transaction management.
- `src/models/`: Database entity definitions and ORM mappings.
- `tests/`: Integration and unit test fixtures.

## 6. Key Configuration Variables (from `.env.example`)
- `DATABASE_URL`: Connection string for PostgreSQL database.
- `PORT`: Port the API server listens on (default: 3000).
- `JWT_SECRET`: Secret key for signing authentication tokens.
*(Note: Never commit real credentials to `.env.example`)*

## 7. Recommended First Contribution Pathway
- Inspect open issues tagged `good-first-issue` or review unit test gaps in `tests/`.
- Review `CONTRIBUTING.md` for branch naming, PR conventions, and test expectations.
- Suggested first exploration: Trace a request from `src/api/routes.ts` down to the service layer in `src/services/`.

## 8. Documentation Discrepancies & Gotchas
Identify missing files, broken steps in existing README, or unmentioned prerequisites observed during inspection.
```
