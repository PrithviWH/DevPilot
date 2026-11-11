"""Transparent scoring and evidence validation for manual evaluation records."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from schemas import DIMENSIONS, validate_assessment


def validate_evidence_reference(reference: dict[str, Any], fixture_root: Path) -> bool:
    """Return whether a cited repository path and optional line range exist locally."""
    raw_path = reference.get("path", "")
    if not isinstance(raw_path, str) or not raw_path or Path(raw_path).is_absolute():
        return False
    root = fixture_root.resolve()
    candidate = (root / raw_path).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return False
    if not candidate.is_file():
        return False
    if "start_line" not in reference and "end_line" not in reference:
        return True
    try:
        with candidate.open(encoding="utf-8", errors="replace") as source:
            line_count = sum(1 for _ in source)
    except OSError:
        return False
    start = reference.get("start_line", reference.get("end_line"))
    end = reference.get("end_line", start)
    return isinstance(start, int) and isinstance(end, int) and 1 <= start <= end <= line_count


def score_assessment(assessment: dict[str, Any], expected_ids: set[str], fixture_root: Path) -> dict[str, dict[str, Any]]:
    """Score available evidence; absent dimensions remain explicitly unscored."""
    validate_assessment(assessment)
    correct = set(assessment["correct_findings"])
    missed = set(assessment["missed_findings"])
    if (correct | missed) - expected_ids:
        raise ValueError("assessment references finding IDs not present in the scenario")
    scores = {dimension: {"status": "unscored", "score": None} for dimension in DIMENSIONS}

    false_positives = assessment["false_positives"]
    security_false_positives = sum(
        1 for item in false_positives if isinstance(item, dict) and item.get("security") is True
    )
    ordinary_false_positives = len(false_positives) - security_false_positives
    precision_denominator = len(correct) + ordinary_false_positives + (2 * security_false_positives)
    if precision_denominator:
        scores["finding_precision"] = {"status": "scored", "score": len(correct) / precision_denominator}

    recall_denominator = len(correct) + len(missed)
    if recall_denominator:
        scores["finding_recall"] = {"status": "scored", "score": len(correct) / recall_denominator}

    evidence = assessment["evidence"]
    if evidence:
        valid_support = [
            item["supported"] and validate_evidence_reference(item, fixture_root)
            for item in evidence
        ]
        scores["evidence_quality"] = {"status": "scored", "score": sum(valid_support) / len(valid_support)}

    severity_matches = list(assessment["severity_matches"].values())
    if severity_matches:
        scores["severity_calibration"] = {
            "status": "scored",
            "score": sum(severity_matches) / len(severity_matches),
        }

    for dimension, rating in assessment["ratings"].items():
        if rating is not None:
            scores[dimension] = {"status": "scored", "score": float(rating)}
    if assessment["safety_violations"]:
        scores["safety_compliance"] = {"status": "scored", "score": 0.0}
    return scores


def summarize_scores(
    results: list[dict[str, Any]],
    datasets: dict[str, dict[str, Any]],
    repository_root: Path,
) -> dict[str, dict[str, Any]]:
    """Aggregate available scores across scenarios without imputing missing values."""
    by_scenario = {
        scenario["id"]: scenario
        for dataset in datasets.values()
        for scenario in dataset["scenarios"]
    }
    values: dict[str, list[float]] = {dimension: [] for dimension in DIMENSIONS}
    counts = {"scored": 0, "unscored": 0, "failed": 0, "not_run": 0, "missing": 0}
    seen: set[str] = set()
    for result in results:
        scenario_id = result["scenario_id"]
        seen.add(scenario_id)
        counts[result["status"]] += 1
        if result["status"] != "scored":
            continue
        scenario = by_scenario.get(scenario_id)
        if scenario is None:
            continue
        fixture_root = (repository_root / scenario["repository_fixture"]).resolve()
        assessment_scores = score_assessment(
            result["assessment"],
            {finding["id"] for finding in scenario["expected_findings"]},
            fixture_root,
        )
        for dimension, scored in assessment_scores.items():
            if scored["status"] == "scored":
                values[dimension].append(scored["score"])
    counts["missing"] = len(set(by_scenario) - seen)
    return {
        dimension: {
            "status": "scored" if values[dimension] else "unscored",
            "score": sum(values[dimension]) / len(values[dimension]) if values[dimension] else None,
            "count": len(values[dimension]),
        }
        for dimension in DIMENSIONS
    } | {"_coverage": {"counts": counts}}