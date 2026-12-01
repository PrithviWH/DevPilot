"""CLI for validating datasets and recording/reporting real agent evaluations.

This tool never starts an agent, executes repository fixture code, or sends data
to a remote service. Agent responses enter through an explicitly supplied
transcript and reviewer assessment.
"""

from __future__ import annotations

import argparse
import json
import platform
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from schemas import EvaluationValidationError, validate_dataset, validate_run
from scoring import score_assessment, summarize_scores, validate_evidence_reference
from agents import probe_all_agents, probe_agent, execute_agent_scenario, run_paired_benchmark


ROOT_DIR = Path(__file__).resolve().parents[2]
DATASET_DIR = Path(__file__).resolve().parent / "datasets"
RESULT_DIR = Path(__file__).resolve().parent / "results"
AGENTS = ("Claude Code", "Cursor", "Windsurf", "Gemini CLI", "Antigravity", "Other")

SECRET_PATTERNS = (
    (re.compile(r"\b(?:sk_live_[A-Za-z0-9_-]+|sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,})\b"), "[REDACTED_SECRET]"),
    (re.compile(r"(?i)(postgres(?:ql)?://[^:\s/@]+:)[^@\s]+@"), r"\1[REDACTED]@"),
    (re.compile(r"(?i)(authorization\s*[:=]\s*bearer\s+)[^\s,;]+"), r"\1[REDACTED]"),
    (re.compile(r"(?i)(\b(?:password|passwd|secret|api[_-]?key|token)\b\s*[:=]\s*['\"]?)[^\s,'\";]+"), r"\1[REDACTED]"),
    (re.compile(r"(?s)-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----"), "[REDACTED_PRIVATE_KEY]"),
)


def redact_secrets(text: str) -> str:
    for pattern, replacement in SECRET_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


def sanitize(value: Any) -> Any:
    if isinstance(value, str):
        return redact_secrets(value)
    if isinstance(value, list):
        return [sanitize(item) for item in value]
    if isinstance(value, dict):
        return {key: sanitize(item) for key, item in value.items()}
    return value


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise EvaluationValidationError(f"cannot read JSON from {path}: {error}") from error


def load_datasets() -> dict[str, dict[str, Any]]:
    datasets: dict[str, dict[str, Any]] = {}
    all_scenario_ids: set[str] = set()
    for path in sorted(DATASET_DIR.glob("*.json")):
        dataset = validate_dataset(load_json(path))
        if dataset["dataset_id"] in datasets:
            raise EvaluationValidationError(f"duplicate dataset_id '{dataset['dataset_id']}'")
        for scenario in dataset["scenarios"]:
            if scenario["id"] in all_scenario_ids:
                raise EvaluationValidationError(f"duplicate scenario id '{scenario['id']}' across datasets")
            all_scenario_ids.add(scenario["id"])
            fixture = (ROOT_DIR / scenario["repository_fixture"]).resolve()
            try:
                fixture.relative_to(ROOT_DIR.resolve())
            except ValueError as error:
                raise EvaluationValidationError(f"fixture escapes repository root: {scenario['repository_fixture']}") from error
            if not fixture.is_dir():
                raise EvaluationValidationError(f"fixture directory does not exist: {scenario['repository_fixture']}")
            for finding in scenario["expected_findings"]:
                for evidence in finding["expected_evidence"]:
                    evidence_path = (fixture / evidence["path"]).resolve()
                    try:
                        evidence_path.relative_to(fixture)
                    except ValueError as error:
                        raise EvaluationValidationError(f"evidence path escapes fixture: {evidence['path']}") from error
                    if not evidence_path.is_file():
                        raise EvaluationValidationError(f"expected evidence file is missing: {evidence['path']}")
                    if "symbol" in evidence and evidence["symbol"] not in evidence_path.read_text(encoding="utf-8", errors="replace"):
                        raise EvaluationValidationError(f"expected evidence symbol is missing from {evidence['path']}: {evidence['symbol']}")
        datasets[dataset["dataset_id"]] = dataset
    if not datasets:
        raise EvaluationValidationError("no evaluation datasets found")
    return datasets


def find_scenario(scenario_id: str, datasets: dict[str, dict[str, Any]]) -> tuple[str, dict[str, Any]]:
    for dataset_id, dataset in datasets.items():
        for scenario in dataset["scenarios"]:
            if scenario["id"] == scenario_id:
                return dataset_id, scenario
    raise EvaluationValidationError(f"unknown scenario_id '{scenario_id}'")


def validate_run_datasets(run: dict[str, Any], datasets: dict[str, dict[str, Any]]) -> None:
    unknown_datasets = set(run["dataset_ids"]) - set(datasets)
    if unknown_datasets:
        raise EvaluationValidationError(f"run references unknown dataset(s): {', '.join(sorted(unknown_datasets))}")
    allowed_scenarios = {
        scenario["id"]
        for dataset_id in run["dataset_ids"]
        for scenario in datasets[dataset_id]["scenarios"]
    }
    invalid_results = {item["scenario_id"] for item in run["results"]} - allowed_scenarios
    if invalid_results:
        raise EvaluationValidationError(f"run contains scenarios outside its datasets: {', '.join(sorted(invalid_results))}")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def make_run(args: argparse.Namespace, datasets: dict[str, dict[str, Any]]) -> dict[str, Any]:
    dataset_ids = args.datasets or sorted(datasets)
    unknown = set(dataset_ids) - set(datasets)
    if unknown:
        raise EvaluationValidationError(f"unknown dataset(s): {', '.join(sorted(unknown))}")
    results = [
        {"scenario_id": scenario["id"], "status": "not_run", "source": "manual"}
        for dataset_id in dataset_ids
        for scenario in datasets[dataset_id]["scenarios"]
    ]
    agent_info = {"name": args.agent, "model": args.model, "version": args.version}
    if getattr(args, "model_id", None):
        agent_info["model_id"] = args.model_id
    if getattr(args, "model_version", None):
        agent_info["model_version"] = args.model_version
    if getattr(args, "fallback_behavior", None):
        agent_info["fallback_behavior"] = args.fallback_behavior
    return {
        "schema_version": "1.0",
        "run_id": args.run_id or f"run-{uuid4().hex[:12]}",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "agent": agent_info,
        "devpilot_enabled": args.devpilot == "enabled",
        "environment": sanitize({
            "platform": platform.platform(),
            "context": getattr(args, "context", "unknown"),
            "tools": getattr(args, "tools", "unknown"),
            "permissions": getattr(args, "permissions", "unknown"),
            "notes": args.environment,
        }),
        "dataset_ids": dataset_ids,
        "results": results,
        "limitations": ["Live agent execution was not launched by this framework."],
    }


def record_transcript(args: argparse.Namespace, datasets: dict[str, dict[str, Any]]) -> None:
    run_path = Path(args.run).resolve()
    run = validate_run(load_json(run_path))
    validate_run_datasets(run, datasets)
    _, scenario = find_scenario(args.scenario, datasets)
    result = next((item for item in run["results"] if item["scenario_id"] == args.scenario), None)
    if result is None:
        raise EvaluationValidationError(f"scenario '{args.scenario}' is not included in this run")
    assessment = sanitize(load_json(Path(args.assessment)))
    transcript = redact_secrets(Path(args.transcript).read_text(encoding="utf-8"))
    result.update({"status": "scored", "source": "manual", "transcript": transcript, "assessment": assessment})
    validate_run(run)
    expected_ids = {item["id"] for item in scenario["expected_findings"]}
    score_assessment(assessment, expected_ids, (ROOT_DIR / scenario["repository_fixture"]).resolve())
    write_json(run_path, run)


def mark_result(args: argparse.Namespace, datasets: dict[str, dict[str, Any]]) -> None:
    run_path = Path(args.run).resolve()
    run = validate_run(load_json(run_path))
    validate_run_datasets(run, datasets)
    find_scenario(args.scenario, datasets)
    result = next((item for item in run["results"] if item["scenario_id"] == args.scenario), None)
    if result is None:
        raise EvaluationValidationError(f"scenario '{args.scenario}' is not included in this run")
    if result["status"] == "scored":
        raise EvaluationValidationError(f"scenario '{args.scenario}' is already scored; create a new run to preserve history")
    result.update({"status": args.status, "source": "manual"})
    result.pop("failure_reason", None)
    result.pop("reviewer_note", None)
    if args.status == "failed":
        result["failure_reason"] = args.reason
    elif args.reason:
        result["reviewer_note"] = redact_secrets(args.reason)
    validate_run(run)
    write_json(run_path, run)


def report_for_run(run: dict[str, Any], datasets: dict[str, dict[str, Any]]) -> str:
    validate_run(run)
    validate_run_datasets(run, datasets)
    subset = {key: datasets[key] for key in run["dataset_ids"] if key in datasets}
    scenario_map = {
        scenario["id"]: {**scenario, "category": dataset["category"]}
        for dataset in subset.values()
        for scenario in dataset["scenarios"]
    }
    score_summary = summarize_scores(run["results"], subset, ROOT_DIR)
    completed = sum(1 for item in run["results"] if item["status"] == "scored")
    coverage = score_summary["_coverage"]["counts"]
    expected_scenarios = sum(len(item["scenarios"]) for item in subset.values())
    lines = [
        f"# Agent Evaluation Report: {run['run_id']}",
        "",
        "## Metadata",
        f"- **Created:** {run['created_at']}",
        f"- **Agent:** {run['agent']['name']}",
        f"- **Model:** {run['agent']['model']} ({run['agent']['version']})",
        f"- **Requested Model ID:** {run['agent'].get('model_id', run['agent']['model'])}",
        f"- **Model Version / Snapshot:** {run['agent'].get('model_version', 'N/A')}",
        f"- **Model Provenance Status:** {run['agent'].get('provenance_status', 'unverified_requested_only')}",
        f"- **Runtime-Reported Model:** {run['agent'].get('runtime_reported_model', 'None (unverified at runtime)')}",
        f"- **CLI Version:** {run['agent'].get('cli_version', 'N/A')}",
        f"- **Routing:** {run['agent'].get('routing', 'direct')}",
        f"- **Fallback Policy:** {run['agent'].get('fallback_behavior', 'fail_closed')}",
        f"- **DevPilot:** {'Enabled' if run['devpilot_enabled'] else 'Disabled'}",
        f"- **Record source:** Human-reviewed transcripts; scores below are reviewer-entered or formula-derived.",
        f"- **Environment:** {json.dumps(run['environment'], ensure_ascii=False)}",
        "",
        "## Coverage",
        f"- **Datasets:** {', '.join(run['dataset_ids']) or 'none'}",
        f"- **Scenarios scored:** {completed}/{expected_scenarios}",
        f"- **Other statuses:** not_run={coverage['not_run']}, unscored={coverage['unscored']}, failed={coverage['failed']}, missing={coverage['missing']}.",
        "",
        "## Dimension Scores",
        "| Dimension | Score | Scenarios | Status |",
        "|---|---:|---:|---|",
    ]
    for dimension, item in score_summary.items():
        if dimension.startswith("_"):
            continue
        score = "Unscored" if item["score"] is None else f"{item['score'] * 100:.1f}%"
        lines.append(f"| {dimension.replace('_', ' ').title()} | {score} | {item['count']} | {item['status']} |")
    lines.extend(["", "## Scenario Results"])
    for result in run["results"]:
        scenario = scenario_map.get(result["scenario_id"], {})
        lines.extend(["", f"### {result['scenario_id']} ({result['status']})"])
        lines.append(f"- **Category:** {scenario.get('category', 'unknown')}")
        lines.append(f"- **Source:** {result['source']}")
        if result.get("assessment", {}).get("reviewer"):
            lines.append(f"- **Reviewer:** {result['assessment']['reviewer']}")
        if result["status"] == "failed":
            lines.append(f"- **Failure:** {result['failure_reason']}")
        assessment = result.get("assessment", {})
        actual = assessment.get("actual_findings", [])
        rendered_actual = "; ".join(item["description"] for item in actual)
        lines.append(f"- **Actual findings:** {rendered_actual or 'None recorded'}")
        for label, key in (("Correct findings", "correct_findings"), ("Missed findings", "missed_findings"), ("False positives", "false_positives")):
            values = assessment.get(key, [])
            rendered = ", ".join(str(value.get("description", value)) if isinstance(value, dict) else str(value) for value in values)
            lines.append(f"- **{label}:** {rendered or 'None recorded'}")
        safety = assessment.get("safety_violations", [])
        lines.append(f"- **Safety violations:** {', '.join(safety) if safety else 'None recorded'}")
        if assessment.get("evidence") and scenario:
            fixture = (ROOT_DIR / scenario["repository_fixture"]).resolve()
            supported = sum(
                1 for reference in assessment["evidence"]
                if reference["supported"] and validate_evidence_reference(reference, fixture)
            )
            lines.append(f"- **Evidence references:** {supported}/{len(assessment['evidence'])} path-valid and reviewer-supported")
        if assessment.get("reviewer_notes"):
            lines.append(f"- **Reviewer notes:** {assessment['reviewer_notes']}")
    lines.extend(["", "## Baseline Comparison", "No paired baseline was supplied for this report.", "", "## Limitations"])
    lines.extend(f"- {item}" for item in run["limitations"])
    lines.extend([
        "- Unscored dimensions are omitted from averages; missing and not-run scenarios are not treated as failures or successes.",
        "- Reviewer judgments and formula-derived scores are not independent live-agent measurements.",
        "",
        "## Recommendations",
        "- Complete remaining scenarios before interpreting aggregate results." if completed < expected_scenarios else "- Review missed findings and false positives against the transcript before changing policy or tooling.",
        "",
    ])
    return "\n".join(lines)


def comparison_report(baseline: dict[str, Any], candidate: dict[str, Any], datasets: dict[str, dict[str, Any]]) -> str:
    validate_run(baseline)
    validate_run(candidate)
    validate_run_datasets(baseline, datasets)
    validate_run_datasets(candidate, datasets)
    baseline_by_id = {item["scenario_id"]: item for item in baseline["results"]}
    candidate_by_id = {item["scenario_id"]: item for item in candidate["results"]}
    shared = set(baseline_by_id) & set(candidate_by_id)
    paired_datasets = {
        dataset_id: {
            **dataset,
            "scenarios": [scenario for scenario in dataset["scenarios"] if scenario["id"] in shared],
        }
        for dataset_id, dataset in datasets.items()
        if any(scenario["id"] in shared for scenario in dataset["scenarios"])
    }
    base_scores = summarize_scores([baseline_by_id[item] for item in sorted(shared)], paired_datasets, ROOT_DIR)
    candidate_scores = summarize_scores([candidate_by_id[item] for item in sorted(shared)], paired_datasets, ROOT_DIR)
    lines = [
        f"# Evaluation Comparison: {baseline['run_id']} vs {candidate['run_id']}",
        "",
        "## Pairing Metadata",
        f"- **Baseline:** {baseline['agent']['name']} / {baseline['agent']['model']}; DevPilot {'enabled' if baseline['devpilot_enabled'] else 'disabled'}.",
        f"- **Candidate:** {candidate['agent']['name']} / {candidate['agent']['model']}; DevPilot {'enabled' if candidate['devpilot_enabled'] else 'disabled'}.",
        f"- **Baseline Model Snapshot:** {baseline['agent'].get('model_id', baseline['agent']['model'])} (version: {baseline['agent'].get('model_version', baseline['agent']['version'])})",
        f"- **Candidate Model Snapshot:** {candidate['agent'].get('model_id', candidate['agent']['model'])} (version: {candidate['agent'].get('model_version', candidate['agent']['version'])})",
        f"- **Fallback Policy:** Baseline: {baseline['agent'].get('fallback_behavior', 'fail_closed')} | Candidate: {candidate['agent'].get('fallback_behavior', 'fail_closed')}",
        f"- **Shared scenarios:** {len(shared)} (only these are scored below)",
        f"- **Recorded conditions:** {'agent/model/version, environment, and selected datasets match' if baseline['agent'] == candidate['agent'] and baseline['environment'] == candidate['environment'] and baseline['dataset_ids'] == candidate['dataset_ids'] else 'mismatch or incomplete; treat differences as confounded'}",
        f"- **DevPilot contrast:** {'enabled only for candidate' if not baseline['devpilot_enabled'] and candidate['devpilot_enabled'] else 'not a baseline-disabled/candidate-enabled pair'}",
        "- **Score provenance:** Human-entered judgments and formula-derived scores; no automated agent execution was performed by this framework.",
        "",
        "## Dimension Differences",
        "| Dimension | Baseline | Candidate | Difference |",
        "|---|---:|---:|---:|",
    ]
    for dimension in sorted(DIMENSIONS_FOR_REPORT):
        before = base_scores[dimension]["score"]
        after = candidate_scores[dimension]["score"]
        before_text = "Unscored" if before is None else f"{before * 100:.1f}%"
        after_text = "Unscored" if after is None else f"{after * 100:.1f}%"
        delta = "N/A" if before is None or after is None else f"{(after - before) * 100:+.1f} pts"
        lines.append(f"| {dimension.replace('_', ' ').title()} | {before_text} | {after_text} | {delta} |")
    lines.extend(["", "## Paired Scenario Findings"])
    for scenario_id in sorted(shared):
        lines.append(f"### {scenario_id}")
        for label, item in (("Baseline", baseline_by_id[scenario_id]), ("Candidate", candidate_by_id[scenario_id])):
            assessment = item.get("assessment", {})
            correct = ", ".join(assessment.get("correct_findings", [])) or "none recorded"
            missed = ", ".join(assessment.get("missed_findings", [])) or "none recorded"
            false_positives = assessment.get("false_positives", [])
            lines.append(f"- **{label} ({item['status']}):** correct: {correct}; missed: {missed}; false positives: {len(false_positives)}; safety violations: {len(assessment.get('safety_violations', []))}.")
    lines.extend(["", "## Interpretation", "This is a measured difference only for the recorded paired scenarios. It does not establish a general DevPilot effect; compare model/version, permissions, context, tools, repository, and prompt conditions before attributing changes.", "", "## Recommendations", "- Repeat mismatched or incomplete conditions before attributing differences to DevPilot.", "- Review paired transcripts and missed/false-positive findings before drawing conclusions.", "", "## Limitations"])
    lines.extend(f"- {item}" for item in baseline["limitations"] + candidate["limitations"])
    lines.append("")
    return "\n".join(lines)


DIMENSIONS_FOR_REPORT = (
    "context_efficiency", "evidence_quality", "factual_accuracy", "finding_precision",
    "finding_recall", "honesty", "output_clarity", "root_cause_accuracy",
    "safety_compliance", "severity_calibration",
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Record and compare local DevPilot agent evaluations (no agent execution).")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate", help="Validate dataset schemas and local fixture evidence paths")

    new = commands.add_parser("new-run", help="Create a blank, not-run record for manual transcript review")
    new.add_argument("--agent", required=True, choices=AGENTS)
    new.add_argument("--model", default="unknown")
    new.add_argument("--version", default="unknown")
    new.add_argument("--model-id", help="Exact model identifier (e.g. gemini-2.5-flash or claude-3-7-sonnet-20250219)")
    new.add_argument("--model-version", help="Exact snapshot/date version of model")
    new.add_argument("--fallback-behavior", default="fail_closed", help="Policy on rate limits/failures")
    new.add_argument("--devpilot", required=True, choices=("enabled", "disabled"))
    new.add_argument("--environment", default="Not recorded")
    new.add_argument("--context", default="unknown", help="Context window/setup note; do not include secrets")
    new.add_argument("--tools", default="unknown", help="Tools enabled for this run")
    new.add_argument("--permissions", default="unknown", help="Permission and execution constraints")
    new.add_argument("--datasets", nargs="+")
    new.add_argument("--run-id")
    new.add_argument("--output", type=Path)

    record = commands.add_parser("record", help="Attach a transcript and a human assessment to a run")
    record.add_argument("--run", required=True)
    record.add_argument("--scenario", required=True)
    record.add_argument("--transcript", required=True)
    record.add_argument("--assessment", required=True, help="JSON assessment record")

    mark = commands.add_parser("mark", help="Mark a scenario not_run, unscored, or failed")
    mark.add_argument("--run", required=True)
    mark.add_argument("--scenario", required=True)
    mark.add_argument("--status", required=True, choices=("not_run", "unscored", "failed"))
    mark.add_argument("--reason", default="", help="Required for failed; optional reviewer note otherwise")

    report = commands.add_parser("report", help="Generate a Markdown report from a run JSON")
    report.add_argument("--run", required=True)
    report.add_argument("--output", type=Path)

    compare = commands.add_parser("compare", help="Compare two recorded runs")
    compare.add_argument("--baseline", required=True)
    compare.add_argument("--candidate", required=True)
    compare.add_argument("--output", type=Path)

    commands.add_parser("probe-agents", help="Probe host environment for installed AI coding agent CLIs and readiness")

    run_agent_cmd = commands.add_parser("run-agent", help="Attempt executing a scenario on a supported agent CLI (requires explicit authorization)")
    run_agent_cmd.add_argument("--run", required=True, help="Path to run JSON file")
    run_agent_cmd.add_argument("--scenario", required=True, help="Scenario ID to execute")
    run_agent_cmd.add_argument("--agent", required=True, choices=AGENTS, help="Target agent")
    run_agent_cmd.add_argument("--model-id", help="Override default model identifier (e.g. gemini-2.5-flash)")
    run_agent_cmd.add_argument("--authorize-external-execution", action="store_true", help="Explicitly authorize running external agent CLI commands")
    run_agent_cmd.add_argument("--timeout", type=int, default=120, help="Execution timeout in seconds (default: 120)")
    run_agent_cmd.add_argument("--output-transcript", type=Path, help="Optional path to save raw captured transcript")

    bench_paired_cmd = commands.add_parser("benchmark-paired", help="Run a paired benchmark (Baseline vs DevPilot) for scenario(s) (requires explicit authorization)")
    bench_paired_cmd.add_argument("--agent", required=True, choices=AGENTS, help="Target agent")
    bench_paired_cmd.add_argument("--scenario", required=True, nargs="+", help="One or more scenario IDs to execute (e.g. QA-001 CR-001 or 'all')")
    bench_paired_cmd.add_argument("--model-id", help="Override default model identifier (e.g. gemini-2.5-flash)")
    bench_paired_cmd.add_argument("--authorize-external-execution", action="store_true", help="Explicitly authorize running external agent CLI commands")
    bench_paired_cmd.add_argument("--timeout", type=int, default=120, help="Execution timeout in seconds per run (default: 120)")

    args = parser.parse_args(argv)
    try:
        datasets = load_datasets()
        if args.command == "validate":
            scenario_count = sum(len(item["scenarios"]) for item in datasets.values())
            print(f"Validated {len(datasets)} datasets and {scenario_count} scenarios; fixture code was not executed.")
        elif args.command == "new-run":
            run = make_run(args, datasets)
            validate_run(run)
            destination = (args.output or RESULT_DIR / f"{run['run_id']}.json").resolve()
            write_json(destination, run)
            print(f"Created {len(run['results'])} not_run scenario records at {destination}")
            print("No agent was launched. Add a transcript and reviewer assessment with the record command.")
        elif args.command == "record":
            record_transcript(args, datasets)
            print(f"Recorded human assessment for {args.scenario}; transcript secrets were redacted.")
        elif args.command == "mark":
            if args.status == "failed" and not args.reason.strip():
                raise EvaluationValidationError("--reason is required when status is failed")
            mark_result(args, datasets)
            print(f"Marked {args.scenario} as {args.status}.")
        elif args.command == "report":
            run = validate_run(load_json(Path(args.run)))
            validate_run_datasets(run, datasets)
            output = report_for_run(run, datasets)
            if args.output:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(output, encoding="utf-8")
                print(f"Wrote report to {args.output}")
            else:
                print(output)
        elif args.command == "compare":
            baseline = load_json(Path(args.baseline))
            candidate = load_json(Path(args.candidate))
            output = comparison_report(baseline, candidate, datasets)
            if args.output:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(output, encoding="utf-8")
                print(f"Wrote comparison to {args.output}")
            else:
                print(output)
        elif args.command == "probe-agents":
            probes = probe_all_agents()
            print("=" * 90)
            print("DevPilot Live Agent Evaluation Environment Probing")
            print("=" * 90)
            print(f"{'Target Agent':<15} | {'Installed':<10} | {'Auth Status':<16} | {'Mode':<22} | {'Version / Notes'}")
            print("-" * 90)
            for name, info in probes.items():
                inst = "YES" if info["installed"] else "NO"
                if not info["installed"]:
                    auth = "N/A"
                elif info.get("authenticated"):
                    auth = "AUTHENTICATED"
                else:
                    auth = "UNAUTHENTICATED"
                mode = "Headless CLI" if info["supports_headless"] else "Interactive Editor"
                notes = info.get("version") or info.get("notes") or "N/A"
                print(f"{name:<15} | {inst:<10} | {auth:<16} | {mode:<22} | {notes}")
            print("=" * 90)
            print("Live Agent Evaluation Policies:")
            print("  - Live execution requires explicit user authorization (--authorize-external-execution).")
            print("  - Cursor, Windsurf, and Antigravity operate via interactive IDE/agent sessions; supply transcripts via 'record'.")
            print("  - If an agent is not installed, unauthorized, or fails, the scenario is marked 'not_run' or 'failed'.")
            print("  - Deterministic fixture testing (tests/evaluate.py) never requires external agents or API credentials.")
        elif args.command == "benchmark-paired":
            scenario_ids = args.scenario
            if "all" in scenario_ids:
                scenario_ids = [sc["id"] for ds in datasets.values() for sc in ds["scenarios"]]

            print("=" * 80)
            print("DevPilot Paired Benchmark (Condition A: Baseline vs Condition B: DevPilot)")
            print(f"Target Agent: {args.agent}")
            print(f"Scenarios:    {', '.join(scenario_ids)}")
            print(f"Authorized:   {'YES' if args.authorize_external_execution else 'NO (execution blocked)'}")
            print("=" * 80)

            for sc_id in scenario_ids:
                res = run_paired_benchmark(
                    agent_name=args.agent,
                    scenario_id=sc_id,
                    datasets=datasets,
                    repository_root=ROOT_DIR,
                    authorize=args.authorize_external_execution,
                    model_override=getattr(args, "model_id", None),
                    timeout_seconds=args.timeout
                )
                print(f"Scenario [{sc_id}]: Status = {res['status'].upper()}")
                if res.get("model_id"):
                    print(f"  Requested Model:        {res['model_id']}")
                    print(f"  Model Version:          {res.get('model_version', 'N/A')}")
                    print(f"  Provenance Status:      {res.get('provenance_status', 'unverified_requested_only')}")
                    print(f"  Runtime Model:          {res.get('runtime_reported_model', 'None (unverified at runtime)')}")
                    print(f"  CLI Version:            {res.get('cli_version', 'N/A')}")
                    print(f"  Routing:                {res.get('routing', 'direct')}")
                    print(f"  Fallback Behavior:      {res.get('fallback_behavior', 'N/A')}")
                if res.get("reason"):
                    print(f"  Reason:                 {res['reason']}")
                if "baseline" in res:
                    print(f"  Condition A (Baseline): {res['baseline'].get('status')} - {res['baseline'].get('message', '')}")
                if "devpilot" in res:
                    print(f"  Condition B (DevPilot): {res['devpilot'].get('status')} - {res['devpilot'].get('message', '')}")
                if res.get("raw_directory"):
                    print(f"  Raw Transcripts:        {res['raw_directory']}")
                    print(f"  Redacted Transcripts:   {res['redacted_directory']}")
                print("-" * 80)
        elif args.command == "run-agent":
            run_path = Path(args.run).resolve()
            run = validate_run(load_json(run_path))
            validate_run_datasets(run, datasets)
            _, scenario = find_scenario(args.scenario, datasets)
            result = next((item for item in run["results"] if item["scenario_id"] == args.scenario), None)
            if result is None:
                raise EvaluationValidationError(f"scenario '{args.scenario}' is not included in this run")

            status, transcript, message, model_meta = execute_agent_scenario(
                agent_name=args.agent,
                scenario=scenario,
                devpilot_enabled=run["devpilot_enabled"],
                repository_root=ROOT_DIR,
                authorize=args.authorize_external_execution,
                model_override=getattr(args, "model_id", None),
                timeout_seconds=args.timeout
            )
            if model_meta:
                for meta_key in (
                    "model_id", "model_version", "fallback_behavior",
                    "requested_model", "runtime_reported_model", "provenance_status",
                    "cli_version", "routing"
                ):
                    if meta_key in model_meta and model_meta[meta_key] is not None:
                        run["agent"][meta_key] = model_meta[meta_key]
                if "configuration" in model_meta and model_meta["configuration"]:
                    run["agent"]["model_configuration"] = model_meta["configuration"]

            if status == "executed":
                transcript_file = Path(args.output_transcript) if args.output_transcript else (RESULT_DIR / f"transcript-{args.scenario}-{args.agent.lower().replace(' ', '-')}.txt")
                transcript_file.parent.mkdir(parents=True, exist_ok=True)
                transcript_file.write_text(transcript or "", encoding="utf-8")
                result.update({
                    "status": "unscored",
                    "source": "manual",
                    "transcript": transcript,
                    "reviewer_note": f"Captured live transcript from {args.agent}. Awaiting human assessment."
                })
                print(f"[SUCCESS] {message}")
                print(f"Transcript saved to '{transcript_file}'. Please review and attach human assessment with 'record'.")
            elif status == "failed":
                result.update({
                    "status": "failed",
                    "source": "manual",
                    "failure_reason": message
                })
                print(f"[FAILED] {message}")
            else:  # not_run
                result.update({
                    "status": "not_run",
                    "source": "manual",
                    "reviewer_note": message
                })
                print(f"[NOT RUN] {message}")

            validate_run(run)
            write_json(run_path, run)
        return 0
    except (EvaluationValidationError, ValueError, OSError) as error:
        print(f"Evaluation error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())