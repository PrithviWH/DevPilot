# Reference: Repository Analysis & Architecture Mapping

This guide provides the step-by-step methodology for inspecting, mapping, and understanding a codebase without overwhelming context or dumping irrelevant files.

---

## 1. Discovery Methodology

### Phase 1: Establish Root and Working Directory
1. Determine whether the current working directory is the project root or a subproject module.
2. Locate root indicators:
   - Version control: `.git/`
   - Monorepo roots: `pnpm-workspace.yaml`, `lerna.json`, `turbo.json`, `nx.json`, root `Cargo.toml` (`[workspace]`).
   - Project manifests: `package.json`, `pyproject.toml`, `setup.py`, `Cargo.toml`, `go.mod`, `pom.xml`, `build.gradle`, `Gemfile`, `composer.json`, `*.sln`.

### Phase 2: Manifest & Dependency Inspection
Inspect manifests to discover the language, framework, dependencies, and configured scripts:
- **Node/TypeScript:** `package.json` (`dependencies`, `devDependencies`, `scripts`, `type`, `main`, `exports`).
- **Python:** `pyproject.toml`, `requirements.txt`, `Pipfile`, `setup.cfg`. Look for web frameworks (`fastapi`, `flask`, `django`), data libraries, or test tools (`pytest`).
- **Rust:** `Cargo.toml` (`[dependencies]`, `[bin]`, `[lib]`).
- **Go:** `go.mod` (module path, Go version, required packages).
- **JVM:** `build.gradle`, `build.gradle.kts`, `pom.xml`.
- **Infrastructure / Containers:** `Dockerfile`, `docker-compose.yml`, `kubernetes/`, `.github/workflows/`.

### Phase 3: Directory Tree Survey
Perform a shallow listing of top-level directories:
- Standard source directories: `src/`, `lib/`, `pkg/`, `app/`, `cmd/`, `internal/`.
- Test directories: `tests/`, `test/`, `spec/`, `__tests__/`.
- Documentation: `docs/`, `README.md`, `ARCHITECTURE.md`.
- Configuration: `config/`, `.env.example`, `settings/`.
- **Directories to Ignore by Default:**
  - Dependencies: `node_modules/`, `venv/`, `.venv/`, `vendor/`, `target/`, `packages/`.
  - Build/Artifacts: `dist/`, `build/`, `out/`, `bin/`, `obj/`, `.next/`, `.nuxt/`.
  - Caches & Metadata: `.git/`, `.cache/`, `__pycache__/`, `.pytest_cache/`, `.turbo/`.
  - Logs & Coverage: `coverage/`, `*.log`.

---

## 2. Tracing Entry Points and Request Flows

### Locating Entry Points
1. **CLI / Binaries:**
   - Go: `main.go` under `cmd/` or root.
   - Rust: `src/main.rs`, definitions in `Cargo.toml [[bin]]`.
   - Node: `bin` in `package.json`, `src/index.ts`, `src/cli.ts`, `server.ts`.
   - Python: `__main__.py`, `cli.py`, `app.py`, `main.py`, console_scripts in `pyproject.toml`.
2. **Web / API Services:**
   - Express/Fastify/Nest: `src/main.ts`, `src/app.ts`, `src/server.ts`, `routes/`, `controllers/`.
   - Next.js / Nuxt / Remix: `app/`, `pages/`, `routes/`.
   - FastAPI / Flask / Django: `main.py`, `asgi.py`, `wsgi.py`, `urls.py`.
3. **Libraries / SDKs:**
   - `src/index.ts`, `src/lib.rs`, `__init__.py`, `exports` in manifest.

### Tracing Flows Across Service Boundaries
When answering a question such as *"How does an order get created?"*:
1. Find the incoming route or handler definition (`POST /api/orders`).
2. Identify input validation (Zod, Pydantic, Joi, Serde).
3. Trace into business logic service / domain controller.
4. Locate data persistence interaction (ORM, repository layer, SQL queries).
5. Identify external integrations (payment gateways, notification queues, events).
6. Document the sequence with file citations at every step.

---

## 3. Architecture Report Structure

When producing an architecture overview for a repository, use the following structure:

```markdown
# Repository Architecture Report: [Project Name]

## 1. Executive Summary
Brief high-level description of what the project does, its primary consumers, and deployment model.

## 2. Technology Stack
- **Primary Languages:** (e.g. TypeScript 5.4, Python 3.12)
- **Frameworks & Runtimes:** (e.g. Next.js 14, FastAPI, Tokio)
- **Data & Persistence:** (e.g. PostgreSQL via Prisma, Redis for caching)
- **Testing & Tooling:** (e.g. Vitest, Pytest, Docker, GitHub Actions)

## 3. Directory Map & Responsibilities
- `src/api/`: REST endpoints and route handlers.
- `src/core/`: Domain models and business logic.
- `src/db/`: Database migrations and ORM schemas.
- `src/integrations/`: Third-party API clients.
- `tests/`: Integration and unit test suites.

## 4. Key Entry Points
- Server startup: `src/server.ts:15`
- Background worker: `src/worker.ts:10`
- CLI command: `src/cli.ts:45`

## 5. Major Components & System Interactions
Describe component boundaries and responsibilities. Use Mermaid sequence or flow diagrams where helpful.

## 6. Request & Data Flows
Trace representative critical paths (e.g. User Authentication, Core Transaction).

## 7. Build, Test, and Execution
- Setup: `npm install`
- Development: `npm run dev`
- Tests: `npm test`
- Build: `npm run build`

## 8. Architectural Risks, Tradeoffs & Unknowns
Explicitly document areas of technical debt, tight coupling, missing tests, or uninspected subsystems.

## 9. Scope & Limitations
List files or directories intentionally skipped or areas where static analysis was inconclusive.
```

---

## 4. Context Efficiency Rules

- **Do Not Inhale the Repo:** Never read dozens of source files in a single pass.
- **Top-Down Investigation:** Inspect manifests -> top-level structure -> specific entry point -> call graph.
- **Search First:** Use targeted symbol or filename search when investigating specific domain concepts.
- **Record Evidence as You Go:** Note the file and line range as you inspect it so citations are immediate and accurate.
