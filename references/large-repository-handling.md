# Reference: Large Repository & Monorepo Intelligence

This reference details DevPilot's methodology for navigating, analyzing, and reasoning about massive repositories, monorepos, and multi-service codebases without exhausting context windows, reading files indiscriminately, or hallucinating missing context.

---

## 1. The Large-Repository Challenge

In codebases with hundreds of thousands of lines across dozens of packages or microservices:
- Reading entire directories into context causes immediate token exhaustion and degrades model reasoning.
- Indiscriminate grep searches produce thousands of noisy hits from build artifacts, generated code, and vendored packages.
- Dependencies cross package boundaries via local workspace links (`workspace:*` or path-based dependencies).

> **Core Rule:** DevPilot uses **Targeted Progressive Inspection**. Never scan or load files without establishing relevance. Start at the architectural boundary matching the user's request, and expand outward along verified dependency edges only when necessary.

---

## 2. Monorepo Discovery Protocol

When encountering a multi-package repository:

### Step 1: Detect Monorepo Workspace Markers
- **pnpm / npm / Yarn:** `pnpm-workspace.yaml`, `lerna.json`, `package.json` (`"workspaces": ["packages/*", "apps/*"]`).
- **Turborepo / Nx:** `turbo.json`, `nx.json`.
- **Rust Workspaces:** Root `Cargo.toml` with `[workspace]` and `members = [...]`.
- **Go Workspaces:** `go.work`.
- **Gradle Multi-Project:** `settings.gradle` / `settings.gradle.kts` (`include 'app', 'core'`).

### Step 2: Establish the Target Sub-Package Boundary
- Match the user's request to the owning package or service:
  - If user asks about the checkout flow, identify `apps/web` or `services/order-service`.
  - Confine immediate inspection strictly to that package's directory.
  - Do not load unrelated packages (e.g. `services/reporting`, `apps/mobile`) unless an explicit shared dependency links them.

### Step 3: Resolve Internal Workspace Dependencies
- Check the package's local manifest:
  ```json
  "dependencies": {
    "@nexus/common": "workspace:*",
    "@nexus/database": "workspace:*"
  }
  ```
- When an import references an internal package (`from @nexus/common`), locate the corresponding workspace directory in `packages/common/` rather than treating it as an unresolvable external module.

---

## 3. Strict Exclusion & Filtering Invariants

DevPilot strictly excludes the following directories and file patterns from all repository scans:

| Category | Excluded Patterns | Rationale |
| :--- | :--- | :--- |
| **Dependencies** | `node_modules/`, `vendor/`, `.venv/`, `venv/`, `target/`, `packages/*/node_modules/` | Upstream libraries; huge token volume; not repo source code. |
| **Build Outputs** | `dist/`, `build/`, `out/`, `bin/`, `obj/`, `.next/`, `.nuxt/`, `.turbo/` | Generated compilation artifacts; ephemeral. |
| **Caches & Metadata** | `.git/`, `__pycache__/`, `.pytest_cache/`, `.mypy_cache/`, `.cache/` | Internal tool state; zero domain relevance. |
| **Coverage & Logs** | `coverage/`, `htmlcov/`, `*.log`, `*.tmp` | Test run artifacts and diagnostic logs. |
| **Minified Code** | `*.min.js`, `*.min.css`, `*.map`, `bundle.js` | Machine-generated bundles; unreadable and token-heavy. |

---

## 4. Context Budget Management & Progressive Disclosure

When context window capacity is constrained:

1. **Hierarchy First, Leaves Second:** Read manifests and top-level directory listings before diving into source files.
2. **Selective File Loading:** Read only the relevant functions or slices of large files if supported by host tools (`read_file` with line bounds), rather than ingesting 2,000-line files whole.
3. **Trace Outward Incrementally:**
   - Level 0: The file with the symptom or requested feature.
   - Level 1: Immediate callers and callees.
   - Level 2: Shared database models or configuration.
   - Stop: Do not continue traversing into unrelated peripheral utilities.
4. **Disclose Context Boundaries:**
   - If files were intentionally omitted due to budget, explicitly declare them in the report's Limitations section:
     > *"Scope restricted to `services/order-service/`. Supporting package `services/analytics/` was not inspected because it operates downstream of message bus emission."*

---

## 5. Zero External Infrastructure Requirements

DevPilot requires **zero external infrastructure**:
- No external vector databases (Pinecone, Qdrant, Chroma).
- No local embeddings or language model indexing daemons.
- No remote backend services or background telemetry.
- Purely leverages the host AI coding agent's native tools (file reading, directory listing, code search, and terminal execution).
