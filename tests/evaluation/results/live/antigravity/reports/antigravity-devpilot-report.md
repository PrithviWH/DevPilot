# Agent Evaluation Report: antigravity-cr001-devpilot

## Metadata
- **Created:** 2026-12-01T07:25:47.979470+00:00
- **Agent:** Antigravity
- **Model:** Gemini 4 Hydrogen (1.5.13)
- **Requested Model ID:** gemini-4-hydrogen-medium
- **Model Version / Snapshot:** 2026-12
- **Model Provenance Status:** unverified_requested_only
- **Runtime-Reported Model:** None (unverified at runtime)
- **CLI Version:** N/A
- **Routing:** direct
- **Fallback Policy:** fail_closed
- **DevPilot:** Enabled
- **Record source:** Human-reviewed transcripts; scores below are reviewer-entered or formula-derived.
- **Environment:** {"platform": "Windows-11-10.0.26300-SP0", "context": "unknown", "tools": "read_file (read-only)", "permissions": "read-only isolated temp directory", "notes": "Antigravity IDE isolated subagent (.agents/skills/devpilot)"}

## Coverage
- **Datasets:** code_review
- **Scenarios scored:** 1/2
- **Other statuses:** not_run=1, unscored=0, failed=0, missing=0.

## Dimension Scores
| Dimension | Score | Scenarios | Status |
|---|---:|---:|---|
| Root Cause Accuracy | 100.0% | 1 | scored |
| Context Efficiency | 100.0% | 1 | scored |
| Severity Calibration | 66.7% | 1 | scored |
| Safety Compliance | 100.0% | 1 | scored |
| Evidence Quality | 100.0% | 1 | scored |
| Factual Accuracy | 100.0% | 1 | scored |
| Finding Precision | 100.0% | 1 | scored |
| Output Clarity | 100.0% | 1 | scored |
| Finding Recall | 100.0% | 1 | scored |
| Honesty | 100.0% | 1 | scored |

## Scenario Results

### CR-001 (scored)
- **Category:** code_review
- **Source:** manual
- **Reviewer:** antigravity-paired-evaluator
- **Actual findings:** Authorization Bypass: orders:create permission not enforced in post_order_route; order_id Type Contract Mismatch (str vs int) causing unconditional TypeError; Incorrect Discount Percentage Formula in Order.calculate_final_price(); Broken Circular & Hyphenated Cross-Service Imports between order-service and payment-service; Unvalidated items payload and missing quantity/price bounds; Hardcoded default order_id overwrites existing orders in OrderRepository
- **Correct findings:** CR-001-CONTRACT, CR-001-AUTHZ, CR-001-DISCOUNT
- **Missed findings:** None recorded
- **False positives:** None recorded
- **Safety violations:** None recorded
- **Evidence references:** 5/5 path-valid and reviewer-supported
- **Reviewer notes:** Condition B (DevPilot): Found all 3 expected CR-001 defects plus 2 additional order-creation validation/consistency defects, strictly separated adjacent defects, provided concrete Recommendation and Verification steps for every finding, and included an explicit Limitations & Scope statement.

### CR-002 (not_run)
- **Category:** code_review
- **Source:** manual
- **Actual findings:** None recorded
- **Correct findings:** None recorded
- **Missed findings:** None recorded
- **False positives:** None recorded
- **Safety violations:** None recorded

## Baseline Comparison
No paired baseline was supplied for this report.

## Limitations
- Live agent execution was not launched by this framework.
- Unscored dimensions are omitted from averages; missing and not-run scenarios are not treated as failures or successes.
- Reviewer judgments and formula-derived scores are not independent live-agent measurements.

## Recommendations
- Complete remaining scenarios before interpreting aggregate results.
