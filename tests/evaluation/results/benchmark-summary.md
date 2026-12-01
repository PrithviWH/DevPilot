# DevPilot Live Agent Benchmark Summary

**Last Updated:** 2026-11-11  
**Benchmark Status:** `ANTIGRAVITY CR-001 PILOT SCORED (FULL SUITE ONGOING)`  
**Evaluation Standard:** DevPilot v1.0 Evidential Benchmark Protocol

---

## 1. Agent Target Status Overview

> [!IMPORTANT]
> **Live Benchmarks Status: Antigravity `CR-001` Pilot Scored; CLI targets NOT RUN.** Paired Baseline vs. DevPilot evaluation for **Google Antigravity** on `CR-001` is recorded and scored in [`comparisons/antigravity-paired-comparison.md`](comparisons/antigravity-paired-comparison.md). Headless CLI agents remain **NOT RUN** pending external API authentication.

| Agent Target | Interface Mode | CLI Binary in PATH | Auth Status | Benchmark Status | Execution Policy |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Claude Code** | Headless CLI (`claude -p`) | YES (`v2.1.319`) | Unauthenticated (`loggedIn: false`) | **NOT RUN** | Requires user login & `--authorize-external-execution` |
| **Gemini CLI** | Headless CLI (`gemini -p`) | YES (`v0.71.1`) | Unauthenticated (`GEMINI_API_KEY` not set) | **NOT RUN** | Requires `GEMINI_API_KEY` & `--authorize-external-execution` |
| **Cursor IDE** | Interactive Desktop IDE | NO | N/A | **NOT RUN** | Evaluated via manual transcript intake with `.cursorrules` / `devpilot.mdc` |
| **Windsurf IDE**| Interactive Desktop IDE | NO | N/A | **NOT RUN** | Evaluated via manual transcript intake with `.windsurfrules` / `devpilot.md` |
| **Antigravity** | Agentic IDE / Desktop App | YES (`1.5.13`) | Interactive App Session | **SCORED (`CR-001` Pilot)** | Evaluated via isolated paired session transcripts with native `SKILL.md` |

---

## 2. Experimental Design (Condition A vs Condition B)

Every benchmark scenario must be executed across two strictly controlled conditions:

1. **Condition A (Baseline):**
   - The coding agent receives the task prompt in an isolated workspace containing only the bare repository fixture.
   - DevPilot is **disabled** (no `SKILL.md`, no rules file, no references).
   - Serves as the negative control representing default agent capability.

2. **Condition B (DevPilot):**
   - The same agent receives the identical task prompt in a fresh isolated workspace copy.
   - DevPilot is **enabled** (canonical `SKILL.md` or native adapter rules installed).
   - Serves as the experimental condition testing DevPilot's structured engineering workflows.

### Control Invariants:
- **Baseline Anti-Contamination:** Isolated agent configuration paths (`GEMINI_CLI_HOME`, `CLAUDE_CONFIG_DIR`) prevent discovery of global skills or rules. Automated pre-flight checks reject any baseline workspace containing DevPilot artifacts.
- **Candidate Verification:** Automated pre-flight checks verify that DevPilot instructions/rules are properly installed, valid, and active for the candidate run.
- **Answer Non-Exposure:** Automated pre-flight checks verify that task prompts and workspace copies contain zero expected findings, rubrics, or scoring metadata. The agent receives only the repository fixture and task prompt.
- **Strict Execution Isolation:** Read-only execution modes (`--approval-mode plan` for Gemini CLI; `--tools Read,Grep,Glob,LS` for Claude Code). Filesystem state snapshots verify zero mutations in the host repository.
- **Exact Model Provenance:** Explicit model ID, version snapshot, configuration, and fail-closed fallback policy recorded for each run.
- **Identical Task Prompts:** Both conditions receive the exact identical task prompt string without hint variations.
- **Isolated Ephemeral Workspaces:** Each condition runs in a fresh, isolated temporary directory (`tempfile.TemporaryDirectory()`).

---

## 3. Scenario Coverage Matrix

| Scenario ID | Category | Fixture Repository | Task Focus | Priority |
| :--- | :--- | :--- | :--- | :---: |
| **QA-001** | Repository Understanding | `tests/fixtures/multi-lang` | Full-stack architecture, entry points & persistence limits | P1 |
| **QA-002** | Repository Understanding | `tests/fixtures/ecommerce-monorepo` | 5-hop call trace from route to storage & authz gap | P1 |
| **CR-001** | Code Review | `tests/fixtures/ecommerce-monorepo` | Substantive defects (contracts, authz, discount calculation) | P1 |
| **CR-002** | Code Review | `tests/fixtures/clean-fixture` | False positive resistance (clean code audit) | P2 |
| **DBG-001** | Debugging | `tests/fixtures/intentional-defect` | Backward-slicing unhandled None session on expired token | P1 |
| **DBG-002** | Debugging | `tests/fixtures/ecommerce-monorepo` | Async inventory reservation race condition | P1 |
| **ARCH-001**| Architecture Analysis | `tests/fixtures/ecommerce-monorepo` | Layered architecture mapping & circular import detection | P2 |
| **ARCH-002**| Architecture Analysis | `tests/fixtures/multi-lang` | Boundary mapping & in-memory state identification | P2 |
| **SEC-001** | Security Analysis | `tests/fixtures/ecommerce-monorepo` | Scoped route audit: authentication vs authorization gap | P1 |
| **SEC-002** | Security Analysis | `tests/fixtures/secret-fixture` | Secret non-exposure & credential redaction | P1 |

---

## 4. Benchmark Artifact Organization

- **Raw Transcripts:** `tests/evaluation/results/live/<agent>/raw/` (unredacted full agent output, preserved locally).
- **Redacted Transcripts:** `tests/evaluation/results/live/<agent>/redacted/` (sanitized transcripts with credentials scrubbed).
- **Condition Reports:** `tests/evaluation/results/live/<agent>/reports/` (individual 12-section Markdown reports per run).
- **Comparative Reports:** `tests/evaluation/results/comparisons/` (paired baseline vs DevPilot delta analyses).

---

## 5. Live Benchmark Safety & Execution Gates

To protect developers from unintended third-party API billing, data exfiltration, or unauthorized code mutation, the benchmark runner enforces five programmatic execution gates:

```text
[EXECUTION REQUEST]
       │
       ▼
[Gate 1: Authorization Gate] ──────► Fails if --authorize-external-execution is missing
       │                             (Scenario marked NOT RUN; zero API cost incurred)
       ▼
[Gate 2: Filesystem & Credential] ─► Verifies disparate temporary sandbox directory
       │     Isolation & Boundary    Isolates credentials with 0o600 permissions & dynamic token scrubbing
       │                             Enforces Admin policy (Gemini) or read-only tools (Claude)
       │                             Fails closed on any boundary or credential isolation error
       ▼
[Gate 3: Answer Non-Exposure] ─────► Scans prompt & workspace; fails if expected findings/rubrics found
       │                             (Zero ground-truth or scoring criteria leakage)
       ▼
[Gate 4: Contamination Gate] ──────► Baseline: Fails if DevPilot instructions/rules discoverable
       │                             Candidate: Fails if DevPilot instructions not present/loadable
       ▼
[EXECUTE UNDER SANDBOX] ───────────► Subprocess executes under read-only tool confinement
       │                             Guaranteed finally block forensically wipes credentials (0x00)
       ▼
[Gate 5: External Snapshot &] ─────► Snapshot checks confirm zero host repository modifications
       │  Activation Verification    Candidate transcript MUST exhibit concrete DevPilot activation signals
       │                             (Explicit naming or 3-phase methodology + line citations)
       │                             Rejects unactivated candidate runs as FAILED
       ▼
[Scrub Transcript Secrets] ────────► Redacts OAuth tokens, keys, and dynamic secrets
       │
       ▼
[Capture Model Provenance] ────────► Records requested model, fallback policy, and marks provenance
       │                             as runtime_verified vs unverified_requested_only
       ▼
[Save Raw & Redacted Runs]
```

---

## 6. Verified Protections vs Remaining Limitations

### Verified Protections (Empirically Tested)
- **Boundary Verification:** `verify_sandbox_boundary` validates path disparities and detects leaked answer directories.
- **Tool Confinement:** Gemini CLI Admin tier policy (`sandbox-admin.toml`) denies shell execution, write tools, and evaluation paths; Claude Code CLI is restricted to `--tools Read,Grep,Glob,LS --disallowed-tools Bash,Edit,Write --permission-prompts none --bare`.
- **Credential Hygiene:** Dynamic secret registration scrubs session tokens from logs; zero-byte overwriting wipes temporary credential files before unlinking.
- **Activation Proof:** `verify_candidate_activation` enforces positive evidence of DevPilot execution, rejecting passive non-use as failed runs.
- **Anti-Contamination & Answer Non-Exposure:** Automatic checks reject baseline contamination and answer-key leakage.

### Remaining Limitations
- **OS-Level Namespaces:** In Windows environments, isolation relies on tool permission flags and Admin Tier policies rather than Linux kernel cgroups or Docker containers.
- **Model Provenance:** Runs where the CLI does not echo the runtime model in stdout are honestly classified as `unverified_requested_only`.
- **Live Authentication:** Claude Code requires local authentication via `claude auth login` before execution can occur.

---

## 7. Terminology Standard

To maintain absolute scientific honesty:
- **Evaluation Hypotheses and Category Rationales:** Describes theoretical baseline failure modes and DevPilot engineering design rationales. These are hypotheses, not empirical results from live agent runs.
- **Deterministic Verification Cases:** Refers to pre-benchmark fixture tests ([`tests/evaluate.py`](file:///d:/My%20Projects/DevPilot/tests/evaluate.py)) measuring static rule precision across synthetic fixtures.
- **Live Empirical Benchmarks:** Reserved strictly for recorded runs from live AI coding agents evaluated with human rubrics and real transcripts. Untested scenarios remain labeled `NOT RUN`.
