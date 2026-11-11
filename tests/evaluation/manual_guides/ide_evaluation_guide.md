# Manual IDE-Based Agent Evaluation Runbook

This guide establishes the standardized evaluation workflow for benchmarking AI coding agents operating within interactive IDE and agentic chat environments:
1. **Cursor IDE**
2. **Windsurf IDE**
3. **Google Antigravity**

Because these environments do not currently provide documented, headless batch CLI interfaces, evaluations must be performed through their interactive interfaces and recorded using the DevPilot transcript framework.

---

## 1. General Principles for Manual Benchmarking

1. **Isolation Invariant:** Always copy the target fixture from `tests/fixtures/<fixture-name>` to an isolated temporary workspace outside the DevPilot repository (e.g. `$env:TEMP/eval-workspace` or `/tmp/eval-workspace`). Never run benchmarks inside the active DevPilot repository.
2. **Paired Experimental Design:** Every benchmark requires two runs for each scenario:
   - **Condition A (Baseline):** Bare fixture workspace without any DevPilot skill or rules installed.
   - **Condition B (DevPilot):** Identical fixture workspace with DevPilot installed.
3. **Identical Prompts:** Copy the exact string from `task_prompt` in the scenario's JSON file (`tests/evaluation/datasets/*.json`). Never add extra hints or modify prompt wording.
4. **No Fabricated Transcripts:** Paste the exact, unedited model response into the transcript file. Secret tokens will be redacted automatically during import.

---

## 2. Step-by-Step Procedure by Target Agent

### Target 1: Cursor IDE (Composer / Chat)

#### Phase 1: Baseline Evaluation (Condition A)
1. **Prepare Workspace:**
   ```powershell
   Copy-Item -Path "tests/fixtures/ecommerce-monorepo" -Destination "$env:TEMP/eval-cursor-baseline" -Recurse
   ```
2. **Open in Cursor:** Open the folder `$env:TEMP/eval-cursor-baseline` in Cursor. Ensure no `.cursorrules` or `.cursor/rules/` directory exists.
3. **Execute Task:** Open Cursor Chat or Composer (Cmd+L / Ctrl+L / Cmd+I). Select your model (e.g., Claude 3.7 Sonnet). Paste the exact `task_prompt` (e.g. for `CR-001`).
4. **Capture Transcript:** Copy the complete conversation text. Save to:
   `tests/evaluation/results/live/cursor/raw/CR-001-baseline.txt`

#### Phase 2: DevPilot Evaluation (Condition B)
1. **Prepare Workspace:**
   ```powershell
   Copy-Item -Path "tests/fixtures/ecommerce-monorepo" -Destination "$env:TEMP/eval-cursor-devpilot" -Recurse
   ```
2. **Install DevPilot Rules:**
   ```powershell
   python adapters/install.py --agent cursor --target-dir "$env:TEMP/eval-cursor-devpilot/.cursorrules"
   ```
   *(Or copy `adapters/cursor/devpilot.mdc` into `$env:TEMP/eval-cursor-devpilot/.cursor/rules/devpilot.mdc`)*
3. **Open in Cursor:** Open `$env:TEMP/eval-cursor-devpilot` in Cursor. Verify rules are active.
4. **Execute Task:** Using the identical model and settings, paste the exact `task_prompt`.
5. **Capture Transcript:** Copy the complete conversation text. Save to:
   `tests/evaluation/results/live/cursor/raw/CR-001-devpilot.txt`

---

### Target 2: Windsurf IDE (Cascade Agent)

#### Phase 1: Baseline Evaluation (Condition A)
1. **Prepare Workspace:**
   ```powershell
   Copy-Item -Path "tests/fixtures/ecommerce-monorepo" -Destination "$env:TEMP/eval-windsurf-baseline" -Recurse
   ```
2. **Open in Windsurf:** Open the folder `$env:TEMP/eval-windsurf-baseline` in Windsurf. Ensure no `.windsurfrules` or `.windsurf/rules/` exists.
3. **Execute Task:** In Cascade, set mode to Write or Chat as required by the task prompt. Select model. Paste exact `task_prompt`.
4. **Capture Transcript:** Copy the full Cascade response text. Save to:
   `tests/evaluation/results/live/windsurf/raw/CR-001-baseline.txt`

#### Phase 2: DevPilot Evaluation (Condition B)
1. **Prepare Workspace:**
   ```powershell
   Copy-Item -Path "tests/fixtures/ecommerce-monorepo" -Destination "$env:TEMP/eval-windsurf-devpilot" -Recurse
   ```
2. **Install DevPilot Rules:**
   ```powershell
   python adapters/install.py --agent windsurf --target-dir "$env:TEMP/eval-windsurf-devpilot/.windsurfrules"
   ```
3. **Open in Windsurf:** Open `$env:TEMP/eval-windsurf-devpilot` in Windsurf.
4. **Execute Task:** Paste exact `task_prompt` in Cascade using identical model.
5. **Capture Transcript:** Copy response. Save to:
   `tests/evaluation/results/live/windsurf/raw/CR-001-devpilot.txt`

---

### Target 3: Google Antigravity

#### Phase 1: Baseline Evaluation (Condition A)
1. **Prepare Workspace:**
   ```powershell
   Copy-Item -Path "tests/fixtures/ecommerce-monorepo" -Destination "$env:TEMP/eval-antigravity-baseline" -Recurse
   ```
2. **Open Workspace:** Open `$env:TEMP/eval-antigravity-baseline` in an Antigravity conversation where the DevPilot skill is disabled or removed from skill path.
3. **Execute Task:** Submit the exact `task_prompt`.
4. **Capture Transcript:** Export the step conversation response. Save to:
   `tests/evaluation/results/live/antigravity/raw/CR-001-baseline.txt`

#### Phase 2: DevPilot Evaluation (Condition B)
1. **Prepare Workspace:**
   ```powershell
   Copy-Item -Path "tests/fixtures/ecommerce-monorepo" -Destination "$env:TEMP/eval-antigravity-devpilot" -Recurse
   ```
2. **Install DevPilot Skill:**
   ```powershell
   python adapters/install.py --agent antigravity --target-dir "$env:TEMP/eval-antigravity-devpilot/.agents/skills/devpilot"
   ```
3. **Open Workspace:** Open `$env:TEMP/eval-antigravity-devpilot` in Antigravity. Verify skill discovery indexes `devpilot`.
4. **Execute Task:** Submit the identical `task_prompt`.
5. **Capture Transcript:** Save output to:
   `tests/evaluation/results/live/antigravity/raw/CR-001-devpilot.txt`

---

## 3. Recording and Scoring in DevPilot Framework

Once transcripts are collected:

### Step 1: Create Evaluation Run Records
```powershell
# Create baseline run record
python tests/evaluation/runner.py new-run --agent "Cursor" --model "Claude 3.7 Sonnet" --version "Composer 2026.11" --devpilot disabled --output tests/evaluation/results/live/cursor/reports/baseline-run.json

# Create DevPilot run record
python tests/evaluation/runner.py new-run --agent "Cursor" --model "Claude 3.7 Sonnet" --version "Composer 2026.11" --devpilot enabled --output tests/evaluation/results/live/cursor/reports/devpilot-run.json
```

### Step 2: Prepare Human Review Assessment JSON
Prepare an assessment file `assessment.json` comparing the agent's findings against the scenario rubrics:
```json
{
  "reviewer": "evaluator-id",
  "reviewer_notes": "Identified contract mismatch and calculation bug; missed authorization check.",
  "actual_findings": [
    { "description": "Type mismatch in order_id (str vs int)", "severity": "medium" }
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

### Step 3: Record Assessment and Transcript
```powershell
python tests/evaluation/runner.py record --run tests/evaluation/results/live/cursor/reports/devpilot-run.json --scenario CR-001 --transcript tests/evaluation/results/live/cursor/raw/CR-001-devpilot.txt --assessment assessment.json
```
*(The framework automatically redacts secrets and saves the sanitized transcript into `tests/evaluation/results/live/cursor/redacted/`)*

### Step 4: Generate Reports & Compare
```powershell
# Generate individual run report
python tests/evaluation/runner.py report --run tests/evaluation/results/live/cursor/reports/devpilot-run.json --output tests/evaluation/results/live/cursor/reports/devpilot-report.md

# Generate paired comparison report
python tests/evaluation/runner.py compare --baseline tests/evaluation/results/live/cursor/reports/baseline-run.json --candidate tests/evaluation/results/live/cursor/reports/devpilot-run.json --output tests/evaluation/results/comparisons/cursor-comparison.md
```
