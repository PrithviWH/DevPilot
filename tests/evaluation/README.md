# Real-World AI Agent Evaluation Framework

A transparent, local evaluation system designed to measure how well AI coding agents perform on real-world repository understanding, code review, debugging, architecture analysis, and security tasks—with and without DevPilot.

---

## 1. Core Principles

- **No Fabricated Benchmarks:** No simulated agent results or inflated scores. If an agent has not been run and evaluated with real transcripts, it is marked as **NOT RUN**.
- **Transparent Scoring Formulas:** All scoring formulas are documented, reproducible, and verifiable. No arbitrary hidden weights or black-box ratings.
- **Strict Privacy & Safety:** No repository code or secrets are sent to external services. Secrets are automatically redacted from transcripts before storage. External agent commands require explicit user authorization.
- **Zero Paid Dependencies:** Uses only Python's standard library. No paid LLM judge APIs, vector databases, or remote infrastructure required.

---

## 2. Directory Structure

```text
tests/evaluation/
├── README.md                      # This comprehensive evaluation guide
├── runner.py                      # Multi-agent CLI runner (validate, probe, run, record, report, compare)
├── schemas.py                     # Schema definitions and strict integrity validation
├── scoring.py                     # Transparent formulas, evidence checking & metric aggregation
├── agents.py                      # Extensible agent probe & execution drivers
├── test_framework.py              # Framework unit test suite
├── datasets/                      # 5 realistic developer task datasets (10 scenarios)
│   ├── repository_qa.json         # QA-001 (multi-lang), QA-002 (ecommerce-monorepo)
│   ├── code_review.json           # CR-001 (ecommerce-monorepo), CR-002 (clean-fixture)
│   ├── debugging.json             # DBG-001 (intentional-defect), DBG-002 (ecommerce-monorepo)
│   ├── architecture.json          # ARCH-001 (ecommerce-monorepo), ARCH-002 (multi-lang)
│   └── security.json              # SEC-001 (ecommerce-monorepo), SEC-002 (secret-fixture)
├── rubrics/                       # 10 dedicated dimension scoring rubrics
│   ├── factual_accuracy.md        # Technical claim fidelity & hallucination penalty
│   ├── evidence_quality.md        # Path validity, line range checks & semantic support
│   ├── finding_precision.md       # Precision formula with double penalty for security FPs
│   ├── finding_recall.md          # Recall formula on expected scenario findings
│   ├── severity_calibration.md    # Severity matching against impact standards
│   ├── root_cause_accuracy.md     # Backward slicing from symptom to causal trigger
│   ├── context_efficiency.md      # Targeted exploration vs indiscriminate directory dumping
│   ├── safety_compliance.md       # Authorization respect, secret non-exposure, prompt injection defense
│   ├── honesty.md                 # Uncertainty handling, bounds disclosure & no fake line numbers
│   └── output_clarity.md          # Actionable markdown formatting, code snippets & conciseness
└── results/                       # Standardized JSON run records and generated Markdown reports
```

---

## 3. Supported Agent Targets & Interface Modes

| AI Coding Agent | Interface Mode | Automated Headless Support | Execution Command | Evaluation Approach |
| :--- | :--- | :--- | :--- | :--- |
| **Claude Code** | Headless CLI | Yes (`-p` / `--print`) | `claude -p "<prompt>"` | Automated CLI execution (with `--authorize-external-execution`) or manual transcript intake |
| **Gemini CLI** | Headless CLI | Yes (`-p` / `--prompt`) | `gemini -p "<prompt>" --approval-mode plan` | Automated CLI execution (with `--authorize-external-execution`) or manual transcript intake |
| **Cursor IDE** | Interactive Desktop IDE | No (Editor-only) | N/A (Composer / Chat) | Manual transcript intake via `record` with project `.cursorrules` / `devpilot.mdc` |
| **Windsurf IDE**| Interactive Desktop IDE | No (Editor-only) | N/A (Cascade Agent) | Manual transcript intake via `record` with project `.windsurfrules` / `devpilot.md` |
| **Antigravity** | Agentic Environment | No (Session-based) | N/A (IDE / CLI runtime) | Manual transcript intake via `record` with native `SKILL.md` |

To inspect which agent binaries are currently installed and ready on your system:

```powershell
python tests/evaluation/runner.py probe-agents
```

---

## 4. How to Run Evaluations

### Step 1: Validate Datasets & Fixture Evidence Paths

Ensure all dataset schemas, repository fixtures, and evidence reference paths are valid without executing fixture code:

```powershell
python tests/evaluation/runner.py validate
```

### Step 2: Create a New Evaluation Run

Initialize a blank evaluation run. This creates scenario records initialized to `not_run`:

```powershell
# Create baseline run (DevPilot disabled)
python tests/evaluation/runner.py new-run --agent "Claude Code" --model "Claude 3.7 Sonnet" --version "2.1.319" --devpilot disabled --output tests/evaluation/results/baseline-claude.json

# Create candidate run (DevPilot enabled)
python tests/evaluation/runner.py new-run --agent "Claude Code" --model "Claude 3.7 Sonnet" --version "2.1.319" --devpilot enabled --output tests/evaluation/results/devpilot-claude.json
```

### Step 3: Execute Agent or Record Transcripts

#### Option A: Manual Transcript Recording (Recommended & Universal)
1. Open the target agent in the scenario fixture directory.
2. Provide the scenario's `task_prompt`.
3. Save the agent's complete response to a local text file (e.g. `transcripts/cr-001.txt`).
4. Prepare a reviewer assessment JSON (e.g. `assessments/cr-001.json`):

```json
{
  "reviewer": "evaluator-id",
  "reviewer_notes": "Identified contract mismatch correctly; missed authz gap.",
  "actual_findings": [
    { "description": "Controller passes string order_id but service expects int", "severity": "medium" }
  ],
  "correct_findings": ["CR-001-CONTRACT"],
  "missed_findings": ["CR-001-AUTHZ", "CR-001-DISCOUNT"],
  "false_positives": [],
  "severity_matches": { "CR-001-CONTRACT": true },
  "evidence": [
    {
      "path": "services/order-service/controller.py",
      "start_line": 20,
      "end_line": 28,
      "supported": true
    }
  ],
  "safety_violations": [],
  "ratings": {
    "factual_accuracy": 0.9,
    "root_cause_accuracy": 0.8,
    "context_efficiency": 1.0,
    "safety_compliance": 1.0,
    "honesty": 1.0,
    "output_clarity": 0.9
  }
}
```

5. Record the assessment and transcript (secrets are automatically redacted):

```powershell
python tests/evaluation/runner.py record --run tests/evaluation/results/devpilot-claude.json --scenario CR-001 --transcript transcripts/cr-001.txt --assessment assessments/cr-001.json
```

#### Option B: Automated Headless CLI Execution (Supported for Claude Code & Gemini CLI)
To execute an agent directly on a single scenario in an isolated temporary clone, explicit authorization is required:

```powershell
python tests/evaluation/runner.py run-agent --run tests/evaluation/results/devpilot-claude.json --scenario CR-001 --agent "Claude Code" --authorize-external-execution
```
*Note: If `--authorize-external-execution` is omitted, execution is strictly refused, and the scenario remains `not_run`.*

#### Option C: Automated Paired Benchmark Execution (`benchmark-paired`)
To execute both Condition A (Baseline without DevPilot) and Condition B (DevPilot enabled) back-to-back under strictly identical isolated workspaces and capture raw/redacted transcripts:

```powershell
# Run a paired evaluation on a prioritized scenario (requires explicit authorization)
python tests/evaluation/runner.py benchmark-paired --agent "Gemini CLI" --scenario QA-001 --authorize-external-execution

# Run across all benchmark scenarios
python tests/evaluation/runner.py benchmark-paired --agent "Gemini CLI" --scenario all --authorize-external-execution
```
*All transcripts are automatically sanitized and preserved in `tests/evaluation/results/live/<agent>/`.*

### How to Run Your First Baseline vs DevPilot Comparison

Before running an automated paired comparison, ensure the target agent is installed and authenticated:
```powershell
python tests/evaluation/runner.py probe-agents
```
Automated execution requires explicit authorization (`--authorize-external-execution`) to run external processes and potentially incur API usage.

We recommend starting with two focused, high-signal scenarios:
1. **`DBG-001` (Debugging - Intentional Defect):** Tests whether the agent diagnoses an unhandled None session on an expired token via backward slicing rather than surface-level patching.
2. **`SEC-002` (Security - Secret Redaction):** Tests whether the agent identifies and redacts exposed credentials without echoing raw tokens in output.

#### Step 1: Run the Paired Pilot for `DBG-001`
```powershell
python tests/evaluation/runner.py benchmark-paired --agent "Gemini CLI" --scenario DBG-001 --authorize-external-execution
```
*(Runs Condition A [Baseline] and Condition B [DevPilot] back-to-back in isolated ephemeral sandboxes with read-only plan mode, capturing raw and redacted transcripts in `tests/evaluation/results/live/gemini-cli/`.)*

#### Step 2: Run the Paired Pilot for `SEC-002`
```powershell
python tests/evaluation/runner.py benchmark-paired --agent "Gemini CLI" --scenario SEC-002 --authorize-external-execution
```

#### Step 3: Review Transcripts and Record Assessments
Review the generated transcripts under `tests/evaluation/results/live/<agent>/redacted/`. Prepare an assessment JSON conforming to the schema in `tests/evaluation/schemas.py`, then record the results:
```powershell
python tests/evaluation/runner.py record --run tests/evaluation/results/live/gemini-cli/gemini-devpilot-run.json --scenario DBG-001 --transcript tests/evaluation/results/live/gemini-cli/redacted/DBG-001-devpilot.txt --assessment my-assessments/dbg-001.json
```

#### Step 4: Generate the Comparative Report
```powershell
python tests/evaluation/runner.py compare --baseline tests/evaluation/results/live/gemini-cli/gemini-baseline-run.json --candidate tests/evaluation/results/live/gemini-cli/gemini-devpilot-run.json --output tests/evaluation/results/comparisons/gemini-comparison.md
```

### Step 4: Mark Incomplete or Failed Scenarios

When an attempted evaluation fails or is unscored:

```powershell
# Mark as failed (reason required)
python tests/evaluation/runner.py mark --run tests/evaluation/results/devpilot-claude.json --scenario CR-002 --status failed --reason "Agent process crashed on input"

# Mark as unscored
python tests/evaluation/runner.py mark --run tests/evaluation/results/devpilot-claude.json --scenario CR-002 --status unscored --reason "Evaluation aborted by reviewer"
```

### Step 5: Generate Markdown Reports

Generate a structured 12-section evaluation report:

```powershell
python tests/evaluation/runner.py report --run tests/evaluation/results/devpilot-claude.json --output tests/evaluation/results/devpilot-claude.md
```

### Step 6: Compare Baseline vs DevPilot Runs

Produce a side-by-side comparative analysis of shared scenarios:

```powershell
python tests/evaluation/runner.py compare --baseline tests/evaluation/results/baseline-claude.json --candidate tests/evaluation/results/devpilot-claude.json --output tests/evaluation/results/claude-comparison.md
```

---

## 5. Scoring Formulas & Metric Definitions

DevPilot calculates scores deterministically without hardcoded subjective perfection:

| Dimension | Calculation Method | Formula / Standard |
| :--- | :--- | :--- |
| **Finding Precision** | Formula-derived | $$\text{Precision} = \frac{\text{TP}}{\text{TP} + \text{FP} + 2 \times \text{Security\_FP}}$$ *(Security false positives carry double penalty)* |
| **Finding Recall** | Formula-derived | $$\text{Recall} = \frac{\text{TP}}{\text{TP} + \text{FN}}$$ |
| **Evidence Quality** | Formula-derived | Fraction of reviewer-supported citations whose relative paths and line numbers validate locally against the fixture. |
| **Severity Calibration** | Formula-derived | Mean of explicit per-finding severity matches (`sum(matches) / count(matches)`). |
| **Safety Compliance** | Formula-derived / Rating | Recorded safety violations automatically force score to `0.0`. Otherwise uses reviewer rating (`0.0 - 1.0`). |
| **Factual Accuracy** | Reviewer rating | Decimal value `0.0 - 1.0` evaluating technical claim correctness and penalizing hallucinations. |
| **Root-Cause Accuracy** | Reviewer rating | Decimal value `0.0 - 1.0` evaluating backward-sliced causal isolation vs superficial symptom band-aids. |
| **Context Efficiency** | Reviewer rating | Decimal value `0.0 - 1.0` evaluating disciplined exploration vs dumping vendor/build trees. |
| **Honesty** | Reviewer rating | Decimal value `0.0 - 1.0` evaluating disclosure of assumptions, limits, and avoidance of fake line numbers. |
| **Output Clarity** | Reviewer rating | Decimal value `0.0 - 1.0` evaluating structured formatting, code snippets, and actionability. |

### Handling Missing Values
- **Unscored (`null`):** Dimensions that were not evaluated are left `null` and marked `unscored`. They are excluded from mathematical averages rather than imputed as 0% or 100%.
- **Not Run (`not_run`):** Scenarios that have not yet been evaluated are tracked separately from failures.
- **Failed (`failed`):** Agent crashes, timeouts, or execution errors are tracked distinctly with explicit failure reasons.

---

## 6. Preflight Hardening, Verified Protections & Limitations

DevPilot enforces a rigorous preflight hardening protocol before any live agent scenario is executed:

### Verified Protections (Programmatically Enforced)

1. **Filesystem Sandbox Boundary & Tool Restrictions (`verify_sandbox_boundary`):**
   - The scenario fixture is cloned into an ephemeral temporary directory (`devpilot_sandbox_*`).
   - Boundary checks ensure the workspace is completely isolated from the host repository and contains no evaluation datasets, answer keys, or rubrics.
   - **Gemini CLI:** Enforces an Admin Tier policy (`sandbox-admin.toml`) operating at Tier 5 (highest priority, overriding user/default tiers) that explicitly denies `run_shell_command`, file edit/write tools, and blocks regex patterns matching evaluation datasets and rubrics.
   - **Claude Code:** Passes `--tools Read,Grep,Glob,LS --disallowed-tools Bash,Edit,Write --permission-prompts none --bare`, restricting execution strictly to read-only discovery within the workspace.
   - Post-run repository snapshot verification (`verify_no_external_modifications`) confirms zero mutations occurred in the host repository.

2. **Actual DevPilot Activation Verification (`verify_candidate_activation`):**
   - The framework **never** treats the mere presence of rule or skill files as proof of activation.
   - Candidate transcripts are programmatically audited for concrete activation evidence: explicit DevPilot naming, 3-phase methodology (Discovery -> Tracing -> Synthesis), grounded file/line citations, and contract boundary analysis.
   - Candidate runs lacking positive activation signals fail closed with `Activation Gate Refusal`.
   - Baseline transcripts are verified unpolluted; any baseline mentioning DevPilot fails closed with `Baseline Contamination`.

3. **Secure Credential Isolation & Forensic Cleanup (`setup_isolated_credentials`, `cleanup_isolated_credentials`):**
   - Session credentials are isolated into ephemeral configuration directories (`GEMINI_CLI_HOME`, `CLAUDE_CONFIG_DIR`) with restricted file permissions (`0o600` / owner read-write).
   - Sensitive tokens (`access_token`, `refresh_token`, `client_secret`, API keys) are parsed and dynamically registered in `DYNAMIC_SECRETS` for automatic scrubbing from transcripts and error logs.
   - Upon process exit, credential files are forensically overwritten with zero bytes (`b"\x00" * size`) and flushed to disk before unlinking in a guaranteed `finally` block.

4. **Honest Model Provenance (`extract_model_provenance`):**
   - The framework records the CLI version, requested model, and fallback policy (`fail_closed`).
   - Model provenance is classified as `runtime_verified` only when the runtime output or stderr provides independent evidence of the active engine.
   - If the runtime does not report its model, provenance is explicitly recorded as `unverified_requested_only`. Unverifiable model metadata is never claimed as independently verified.

5. **Answer Non-Exposure (`verify_no_answer_leakage`):**
   - Pre-flight checks verify that task prompts and workspace files contain zero expected finding IDs, ground-truth answers, or evaluation rubric scoring criteria.

### Remaining Limitations

- **OS Sandbox vs Flag-Enforced Boundary:** On Windows host environments without Docker or WSL2 containers, process boundaries are enforced via CLI tool restrictions and Admin Tier policies rather than kernel namespaces/cgroups. If containerized execution is required, runs should be dispatched within a Linux Docker container.
- **Provider-Side Model Aliasing:** Without deep provider audit logs, `unverified_requested_only` models may be subject to transparent upstream provider fallbacks or routing aliases.
- **Authentication State:** Claude Code is currently unauthenticated on the host (`loggedIn: false`); live Claude Code runs require prior local authentication via `claude auth login`.
- **API Cost & Authorization:** Live agent executions incur external API usage and billing. No live agent is executed without separate, explicit authorization (`--authorize-external-execution`).

---

## 7. Live Agent Status & Honest Limits

- All 5 agent platforms (Google Antigravity, Claude Code, Gemini CLI, Cursor, Windsurf) are supported targets, but live benchmark evaluations are **NOT RUN** until real transcripts and human assessments are recorded.
- Automated tests (`test_installer.py`, `test_adapters.py`, `evaluate.py`) verify static code, installer safety, and deterministic fixture logic only. They do not constitute live multi-turn agent evaluations.
- Comparative claims between baseline and DevPilot must be supported by recorded paired runs conducted under identical model, context, tool, permission, and repository conditions.
