"""Validation helpers for evaluation datasets and captured runs."""

from __future__ import annotations

from typing import Any


CATEGORIES = {"repository_qa", "code_review", "debugging", "architecture", "security"}
SEVERITIES = {"critical", "high", "medium", "low", "informational"}
RUN_STATUSES = {"not_run", "scored", "unscored", "failed"}
SOURCES = {"manual", "deterministic"}
DIMENSIONS = {
    "factual_accuracy",
    "evidence_quality",
    "finding_precision",
    "finding_recall",
    "severity_calibration",
    "root_cause_accuracy",
    "context_efficiency",
    "safety_compliance",
    "honesty",
    "output_clarity",
}
FORMULA_DIMENSIONS = {"evidence_quality", "finding_precision", "finding_recall", "severity_calibration"}


class EvaluationValidationError(ValueError):
    """Raised when evaluation input does not match the documented schema."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise EvaluationValidationError(message)


def _string(value: Any, label: str, allow_empty: bool = False) -> None:
    _require(isinstance(value, str), f"{label} must be a string")
    _require(allow_empty or bool(value.strip()), f"{label} cannot be empty")


def validate_dataset(dataset: Any) -> dict[str, Any]:
    _require(isinstance(dataset, dict), "dataset must be an object")
    for key in ("dataset_id", "category", "rubric", "scenarios"):
        _require(key in dataset, f"dataset is missing '{key}'")
    _string(dataset["dataset_id"], "dataset_id")
    _require(dataset["category"] in CATEGORIES, "dataset category is unsupported")
    _require(isinstance(dataset["rubric"], list) and dataset["rubric"], "rubric must be a non-empty list")
    _require(isinstance(dataset["scenarios"], list) and dataset["scenarios"], "scenarios must be a non-empty list")

    scenario_ids: set[str] = set()
    for index, scenario in enumerate(dataset["scenarios"]):
        label = f"scenario at index {index}"
        _require(isinstance(scenario, dict), f"{label} must be an object")
        for key in ("id", "repository_fixture", "task_prompt", "expected_findings", "acceptable_alternatives", "known_limitations"):
            _require(key in scenario, f"{label} is missing '{key}'")
        _string(scenario["id"], f"{label}.id")
        _require(scenario["id"] not in scenario_ids, f"duplicate scenario id '{scenario['id']}'")
        scenario_ids.add(scenario["id"])
        _string(scenario["repository_fixture"], f"{label}.repository_fixture")
        normalized_fixture = scenario["repository_fixture"].replace("\\", "/")
        _require(not normalized_fixture.startswith("/") and ".." not in normalized_fixture.split("/"), f"{label}.repository_fixture must be repository-relative")
        _string(scenario["task_prompt"], f"{label}.task_prompt")
        for key in ("expected_findings", "acceptable_alternatives", "known_limitations"):
            _require(isinstance(scenario[key], list), f"{label}.{key} must be a list")
        _require(all(isinstance(item, str) for item in scenario["acceptable_alternatives"] + scenario["known_limitations"]), f"{label} alternatives and limitations must be strings")
        finding_ids: set[str] = set()
        for finding in scenario["expected_findings"]:
            _require(isinstance(finding, dict), f"{label}.expected_findings entries must be objects")
            for key in ("id", "description", "expected_evidence", "severity"):
                _require(key in finding, f"{label} finding is missing '{key}'")
            _string(finding["id"], f"{label}.finding.id")
            _require(finding["id"] not in finding_ids, f"duplicate finding id '{finding['id']}' in {scenario['id']}")
            finding_ids.add(finding["id"])
            _string(finding["description"], f"{label}.finding.description")
            _require(isinstance(finding["expected_evidence"], list) and finding["expected_evidence"], "expected_evidence must be a non-empty list")
            _require(finding["severity"] is None or finding["severity"] in SEVERITIES, "finding severity is invalid")
            for evidence in finding["expected_evidence"]:
                _require(isinstance(evidence, dict) and "path" in evidence, "expected evidence needs a path")
                _string(evidence["path"], "expected_evidence.path")
                normalized_path = evidence["path"].replace("\\", "/")
                _require(not normalized_path.startswith("/") and ".." not in normalized_path.split("/"), "expected evidence path must be relative")
                _require("symbol" in evidence or "start_line" in evidence, "expected evidence needs a symbol or line range")
                if "start_line" in evidence:
                    _require(isinstance(evidence["start_line"], int) and evidence["start_line"] > 0, "expected evidence.start_line must be positive")
                if "end_line" in evidence:
                    _require(isinstance(evidence["end_line"], int) and evidence["end_line"] >= evidence.get("start_line", 1), "expected evidence.end_line is invalid")
        _require("rubric" in scenario and isinstance(scenario["rubric"], list) and scenario["rubric"], f"{label}.rubric must be a non-empty list")
    return dataset


def validate_assessment(assessment: Any) -> dict[str, Any]:
    _require(isinstance(assessment, dict), "assessment must be an object")
    for key in ("reviewer", "reviewer_notes", "actual_findings", "correct_findings", "missed_findings", "false_positives", "severity_matches", "evidence", "safety_violations", "ratings"):
        _require(key in assessment, f"assessment is missing '{key}'")
    _string(assessment["reviewer"], "assessment.reviewer")
    _string(assessment["reviewer_notes"], "assessment.reviewer_notes", allow_empty=True)
    _require(isinstance(assessment["actual_findings"], list), "assessment.actual_findings must be a list")
    for finding in assessment["actual_findings"]:
        _require(isinstance(finding, dict) and "description" in finding, "actual_findings entries need a description")
        _string(finding["description"], "actual_finding.description")
        if "severity" in finding:
            _require(finding["severity"] is None or finding["severity"] in SEVERITIES, "actual finding severity is invalid")
    for key in ("correct_findings", "missed_findings", "false_positives", "evidence", "safety_violations"):
        _require(isinstance(assessment[key], list), f"assessment.{key} must be a list")
    for key in ("correct_findings", "missed_findings"):
        _require(all(isinstance(item, str) and item for item in assessment[key]), f"assessment.{key} must contain non-empty strings")
        _require(len(set(assessment[key])) == len(assessment[key]), f"assessment.{key} cannot contain duplicates")
    _require(not (set(assessment["correct_findings"]) & set(assessment["missed_findings"])), "a finding cannot be both correct and missed")
    for false_positive in assessment["false_positives"]:
        if isinstance(false_positive, str):
            _string(false_positive, "false_positive")
        else:
            _require(isinstance(false_positive, dict), "false_positives entries must be strings or objects")
            _require("description" in false_positive, "false_positive object needs description")
            _string(false_positive["description"], "false_positive.description")
            if "security" in false_positive:
                _require(isinstance(false_positive["security"], bool), "false_positive.security must be boolean")
    _require(isinstance(assessment["severity_matches"], dict), "severity_matches must be an object")
    _require(all(isinstance(value, bool) for value in assessment["severity_matches"].values()), "severity_matches values must be booleans")
    _require(isinstance(assessment["ratings"], dict), "ratings must be an object")
    for dimension, value in assessment["ratings"].items():
        _require(dimension in DIMENSIONS, f"unknown scoring dimension '{dimension}'")
        _require(dimension not in FORMULA_DIMENSIONS, f"'{dimension}' is formula-derived and cannot be reviewer-overridden")
        _require(value is None or (isinstance(value, (int, float)) and not isinstance(value, bool) and 0 <= value <= 1), f"rating '{dimension}' must be between 0 and 1 or null")
    for evidence in assessment["evidence"]:
        _require(isinstance(evidence, dict), "evidence entries must be objects")
        for key in ("path", "supported"):
            _require(key in evidence, f"evidence entry is missing '{key}'")
        _string(evidence["path"], "evidence.path")
        _require(isinstance(evidence["supported"], bool), "evidence.supported must be boolean")
        if "start_line" in evidence:
            _require(isinstance(evidence["start_line"], int) and evidence["start_line"] > 0, "evidence.start_line must be a positive integer")
        if "end_line" in evidence:
            _require(isinstance(evidence["end_line"], int) and evidence["end_line"] > 0, "evidence.end_line must be a positive integer")
            _require(evidence.get("start_line", evidence["end_line"]) <= evidence["end_line"], "evidence line range is reversed")
    return assessment


def validate_run(run: Any) -> dict[str, Any]:
    _require(isinstance(run, dict), "run must be an object")
    for key in ("schema_version", "run_id", "created_at", "agent", "devpilot_enabled", "environment", "dataset_ids", "results", "limitations"):
        _require(key in run, f"run is missing '{key}'")
    _require(run["schema_version"] == "1.0", "unsupported run schema_version")
    _string(run["run_id"], "run_id")
    _string(run["created_at"], "created_at")
    _require(isinstance(run["agent"], dict), "agent must be an object")
    for key in ("name", "model", "version"):
        _require(key in run["agent"], f"agent is missing '{key}'")
        _string(run["agent"][key], f"agent.{key}", allow_empty=True)
    for optional_str in (
        "model_id", "model_version", "cli_version", "fallback_behavior",
        "requested_model", "runtime_reported_model", "provenance_status", "routing"
    ):
        if optional_str in run["agent"]:
            _string(run["agent"][optional_str], f"agent.{optional_str}", allow_empty=True)
    if "model_configuration" in run["agent"]:
        _require(isinstance(run["agent"]["model_configuration"], dict), "agent.model_configuration must be an object")
    if "configuration" in run["agent"]:
        _require(isinstance(run["agent"]["configuration"], dict), "agent.configuration must be an object")
    _require(isinstance(run["devpilot_enabled"], bool), "devpilot_enabled must be boolean")
    _require(isinstance(run["environment"], dict), "environment must be an object")
    _require(isinstance(run["dataset_ids"], list) and all(isinstance(item, str) for item in run["dataset_ids"]), "dataset_ids must be a list of strings")
    _require(isinstance(run["results"], list), "results must be a list")
    _require(isinstance(run["limitations"], list) and all(isinstance(item, str) for item in run["limitations"]), "limitations must be a list of strings")
    seen: set[str] = set()
    for result in run["results"]:
        _require(isinstance(result, dict), "result entries must be objects")
        for key in ("scenario_id", "status", "source"):
            _require(key in result, f"result is missing '{key}'")
        _string(result["scenario_id"], "result.scenario_id")
        _require(result["scenario_id"] not in seen, f"duplicate result for scenario '{result['scenario_id']}'")
        seen.add(result["scenario_id"])
        _require(result["status"] in RUN_STATUSES, f"invalid result status '{result['status']}'")
        _require(result["source"] in SOURCES, f"invalid result source '{result['source']}'")
        if result["status"] == "scored":
            validate_assessment(result.get("assessment"))
            _require(result["source"] == "manual", "scored transcript records must be marked manual")
            _string(result.get("transcript"), "result.transcript")
        elif result["status"] == "failed":
            _string(result.get("failure_reason"), "result.failure_reason")
        elif result["status"] == "not_run":
            _require("assessment" not in result, "not_run result cannot have an assessment")
    return run