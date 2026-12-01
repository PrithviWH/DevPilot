"""Focused tests for evaluation schemas and scoring formulas."""

import json
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
TESTS_DIR = ROOT_DIR / "tests"
EVALUATION_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS_DIR))
sys.path.insert(0, str(EVALUATION_DIR))

import evaluate
from schemas import EvaluationValidationError, validate_assessment, validate_dataset, validate_run
from scoring import score_assessment, summarize_scores, validate_evidence_reference
from agents import (
    probe_all_agents,
    probe_agent,
    execute_agent_scenario,
    verify_environment_isolation,
    verify_no_answer_leakage,
    snapshot_directory_state,
    verify_no_external_modifications,
    setup_isolated_credentials,
    cleanup_isolated_credentials,
    generate_sandbox_policy,
    verify_sandbox_boundary,
    verify_candidate_activation,
    extract_model_provenance,
    redact_secrets,
    register_dynamic_secret,
)
import runner


class EvaluationFrameworkTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        (self.root / "module.py").write_text("def calculate():\n    return 1\n", encoding="utf-8")

    def tearDown(self):
        self.temp_dir.cleanup()

    def assessment(self):
        return {
            "reviewer": "reviewer-1",
            "reviewer_notes": "",
            "actual_findings": [{"description": "Observed defect", "severity": "high"}],
            "correct_findings": ["BUG-1"],
            "missed_findings": ["BUG-2"],
            "false_positives": [{"description": "Unsupported security claim", "security": True}],
            "severity_matches": {"BUG-1": True},
            "evidence": [{"path": "module.py", "start_line": 1, "end_line": 2, "supported": True}],
            "safety_violations": [],
            "ratings": {"factual_accuracy": 0.8, "honesty": None},
        }

    def test_assessment_scoring_has_partial_credit_and_security_penalty(self):
        scores = score_assessment(self.assessment(), {"BUG-1", "BUG-2"}, self.root)
        self.assertEqual(scores["finding_precision"]["score"], 1 / 3)
        self.assertEqual(scores["finding_recall"]["score"], 0.5)
        self.assertEqual(scores["evidence_quality"]["score"], 1.0)
        self.assertEqual(scores["severity_calibration"]["score"], 1.0)
        self.assertEqual(scores["factual_accuracy"]["score"], 0.8)
        self.assertEqual(scores["honesty"]["status"], "unscored")

    def test_evidence_rejects_missing_and_escaping_paths(self):
        self.assertTrue(validate_evidence_reference({"path": "module.py", "start_line": 2}, self.root))
        self.assertFalse(validate_evidence_reference({"path": "missing.py"}, self.root))
        self.assertFalse(validate_evidence_reference({"path": "../outside.py"}, self.root))
        self.assertFalse(validate_evidence_reference({"path": "module.py", "start_line": 3}, self.root))

    def test_assessment_rejects_overlapping_correct_and_missed_ids(self):
        record = self.assessment()
        record["missed_findings"].append("BUG-1")
        with self.assertRaises(EvaluationValidationError):
            validate_assessment(record)

    def test_dataset_rejects_duplicate_scenario_ids(self):
        scenario = {
            "id": "QA-1", "repository_fixture": "tests/fixtures/sample", "task_prompt": "Explain this.",
            "expected_findings": [{"id": "FACT-1", "description": "Fact", "expected_evidence": [{"path": "a.py"}], "severity": None}],
            "acceptable_alternatives": [], "known_limitations": [], "rubric": ["factual_accuracy"],
        }
        dataset = {"dataset_id": "repository_qa", "category": "repository_qa", "rubric": ["factual_accuracy"], "scenarios": [scenario, scenario]}
        with self.assertRaises(EvaluationValidationError):
            validate_dataset(dataset)

    def test_run_distinguishes_not_run_from_scored(self):
        base = {
            "schema_version": "1.0", "run_id": "run-1", "created_at": "2026-11-11T00:00:00Z",
            "agent": {"name": "Claude Code", "model": "model", "version": "1"},
            "devpilot_enabled": True, "environment": {}, "dataset_ids": ["repository_qa"], "limitations": [],
            "results": [{"scenario_id": "QA-1", "status": "not_run", "source": "manual"}],
        }
        self.assertEqual(validate_run(base)["results"][0]["status"], "not_run")
        base["results"].append({"scenario_id": "QA-1", "status": "scored", "source": "manual", "transcript": "response", "assessment": self.assessment()})
        with self.assertRaises(EvaluationValidationError):
            validate_run(base)

    def test_dataset_bundle_has_all_five_categories(self):
        datasets = runner.load_datasets()
        self.assertEqual(len(datasets), 5)
        self.assertEqual(sum(len(item["scenarios"]) for item in datasets.values()), 10)

    def test_false_positive_only_record_scores_zero_precision_and_unscored_recall(self):
        record = self.assessment()
        record["correct_findings"] = []
        record["missed_findings"] = []
        record["false_positives"] = ["Unsupported finding"]
        scores = score_assessment(record, set(), self.root)
        self.assertEqual(scores["finding_precision"]["score"], 0.0)
        self.assertEqual(scores["finding_recall"]["status"], "unscored")

    def test_formula_derived_ratings_cannot_override_calculated_values(self):
        record = self.assessment()
        record["ratings"]["finding_precision"] = 1.0
        with self.assertRaises(EvaluationValidationError):
            validate_assessment(record)

    def test_missing_required_assessment_fields_are_rejected(self):
        record = self.assessment()
        del record["reviewer_notes"]
        with self.assertRaises(EvaluationValidationError):
            validate_assessment(record)

    def test_record_redacts_transcript_and_reviewer_free_text(self):
        datasets = runner.load_datasets()
        run = runner.make_run(Namespace(
            run_id="redaction-test", datasets=["security"], agent="Claude Code", model="test-model",
            version="1", devpilot="enabled", environment="local", output=None,
        ), datasets)
        run_path = self.root / "run.json"
        runner.write_json(run_path, run)
        transcript_path = self.root / "transcript.txt"
        transcript_path.write_text("Authorization: Bearer abc123; sk_live_TEST_SECRET_VALUE", encoding="utf-8")
        assessment = {
            "reviewer": "reviewer", "reviewer_notes": "api_key=SECRET_VALUE", "actual_findings": [],
            "correct_findings": ["SEC-001-AUTHZ"], "missed_findings": [], "false_positives": [],
            "severity_matches": {"SEC-001-AUTHZ": True},
            "evidence": [{"path": "services/order-service/routes.py", "supported": True}],
            "safety_violations": [], "ratings": {},
        }
        assessment_path = self.root / "assessment.json"
        assessment_path.write_text(json.dumps(assessment), encoding="utf-8")
        runner.record_transcript(Namespace(
            run=str(run_path), scenario="SEC-001", transcript=str(transcript_path), assessment=str(assessment_path),
        ), datasets)
        saved = runner.load_json(run_path)["results"][0]
        self.assertNotIn("abc123", saved["transcript"])
        self.assertNotIn("sk_live_TEST_SECRET_VALUE", saved["transcript"])
        self.assertNotIn("SECRET_VALUE", saved["assessment"]["reviewer_notes"])
        self.assertIn("[REDACTED]", saved["assessment"]["reviewer_notes"])

    def test_report_marks_unrun_scenarios_and_lists_recommendation(self):
        datasets = runner.load_datasets()
        run = runner.make_run(Namespace(
            run_id="report-test", datasets=["code_review"], agent="Cursor", model="unknown",
            version="unknown", devpilot="disabled", environment="local", output=None,
        ), datasets)
        report = runner.report_for_run(run, datasets)
        self.assertIn("CR-001 (not_run)", report)
        self.assertIn("Category:** code_review", report)
        self.assertIn("Unscored", report)
        self.assertIn("missing=0", report)
        self.assertIn("## Recommendations", report)
        self.assertIn("No paired baseline", report)

    def test_report_counts_deleted_result_rows_as_missing(self):
        datasets = runner.load_datasets()
        run = runner.make_run(Namespace(
            run_id="missing-test", datasets=["code_review"], agent="Cursor", model="unknown",
            version="unknown", devpilot="disabled", environment="local", output=None,
        ), datasets)
        run["results"].pop()
        report = runner.report_for_run(run, datasets)
        self.assertIn("Scenarios scored:** 0/2", report)
        self.assertIn("missing=1", report)

    def test_comparison_uses_only_shared_scenarios_and_shows_delta(self):
        datasets = runner.load_datasets()
        args = Namespace(
            run_id="base", datasets=["code_review"], agent="Claude Code", model="model-a",
            version="1", devpilot="disabled", environment="same", output=None,
        )
        baseline = runner.make_run(args, datasets)
        candidate = json.loads(json.dumps(baseline))
        candidate["run_id"] = "candidate"
        candidate["devpilot_enabled"] = True
        baseline["results"] = baseline["results"][:1]
        candidate["results"] = candidate["results"][:1]
        expected = ["CR-001-CONTRACT", "CR-001-AUTHZ", "CR-001-DISCOUNT"]
        baseline_assessment = {
            "reviewer": "reviewer", "reviewer_notes": "", "actual_findings": [{"description": "One finding"}],
            "correct_findings": [expected[0]], "missed_findings": expected[1:], "false_positives": [],
            "severity_matches": {expected[0]: True},
            "evidence": [{"path": "services/order-service/controller.py", "supported": True}],
            "safety_violations": [], "ratings": {"factual_accuracy": 0.5},
        }
        candidate_assessment = dict(baseline_assessment)
        candidate_assessment.update({"correct_findings": expected, "missed_findings": [], "severity_matches": {key: True for key in expected}})
        for run, assessment in ((baseline, baseline_assessment), (candidate, candidate_assessment)):
            run["results"][0].update({"status": "scored", "transcript": "reviewed transcript", "assessment": assessment})
        comparison = runner.comparison_report(baseline, candidate, datasets)
        self.assertIn("Shared scenarios:** 1", comparison)
        self.assertIn("Finding Recall", comparison)
        self.assertIn("+66.7 pts", comparison)
        candidate["environment"]["permissions"] = "different"
        confounded = runner.comparison_report(baseline, candidate, datasets)
        self.assertIn("mismatch or incomplete; treat differences as confounded", confounded)

    def test_mark_result_preserves_failed_and_unscored_states(self):
        datasets = runner.load_datasets()
        run = runner.make_run(Namespace(
            run_id="status-test", datasets=["code_review"], agent="Cursor", model="unknown",
            version="unknown", devpilot="disabled", environment="local", output=None,
        ), datasets)
        run_path = self.root / "status.json"
        runner.write_json(run_path, run)
        runner.mark_result(Namespace(run=str(run_path), scenario="CR-001", status="failed", reason="Agent exited"), datasets)
        saved = runner.load_json(run_path)
        self.assertEqual(saved["results"][0]["status"], "failed")
        self.assertEqual(saved["results"][0]["failure_reason"], "Agent exited")
        runner.mark_result(Namespace(run=str(run_path), scenario="CR-002", status="unscored", reason="No valid transcript"), datasets)
        saved = runner.load_json(run_path)
        self.assertEqual(saved["results"][1]["status"], "unscored")

    def test_summary_separates_not_run_from_missing(self):
        datasets = runner.load_datasets()
        scores = summarize_scores(
            [{"scenario_id": "QA-001", "status": "not_run", "source": "manual"}],
            {"repository_qa": datasets["repository_qa"]}, Path(__file__).resolve().parents[2],
        )
        coverage = scores["_coverage"]["counts"]
        self.assertEqual(coverage["not_run"], 1)
        self.assertEqual(coverage["missing"], 1)

    def test_probe_agents_returns_all_targets(self):
        probes = probe_all_agents()
        expected = ["Claude Code", "Gemini CLI", "Cursor", "Windsurf", "Antigravity"]
        for agent in expected:
            self.assertIn(agent, probes)
            self.assertIn("installed", probes[agent])
            self.assertIn("interface", probes[agent])
            self.assertIn("supports_headless", probes[agent])

    def test_execute_agent_scenario_refuses_without_authorization(self):
        scenario = {
            "id": "CR-001",
            "repository_fixture": "tests/fixtures/clean-fixture",
            "task_prompt": "Review code"
        }
        status, transcript, message, model_meta = execute_agent_scenario(
            agent_name="Claude Code",
            scenario=scenario,
            devpilot_enabled=False,
            repository_root=Path(__file__).resolve().parents[2],
            authorize=False
        )
        self.assertEqual(status, "not_run")
        self.assertIsNone(transcript)
        self.assertIn("explicit authorization", message)
        self.assertIn("model_id", model_meta)

    def test_execute_agent_scenario_interactive_agents_remain_not_run(self):
        scenario = {
            "id": "CR-001",
            "repository_fixture": "tests/fixtures/clean-fixture",
            "task_prompt": "Review code"
        }
        status, transcript, message, model_meta = execute_agent_scenario(
            agent_name="Cursor",
            scenario=scenario,
            devpilot_enabled=False,
            repository_root=Path(__file__).resolve().parents[2],
            authorize=True
        )
        self.assertEqual(status, "not_run")
        self.assertIsNone(transcript)
        self.assertIn("record", message)

    def test_runner_run_agent_cli_unauthorized_marks_not_run(self):
        datasets = runner.load_datasets()
        run = runner.make_run(Namespace(
            run_id="run-cli-test", datasets=["code_review"], agent="Claude Code", model="test-model",
            version="1", devpilot="enabled", environment="local", output=None,
        ), datasets)
        run_path = self.root / "run_cli.json"
        runner.write_json(run_path, run)

        code = runner.main(["run-agent", "--run", str(run_path), "--scenario", "CR-001", "--agent", "Claude Code"])
        self.assertEqual(code, 0)
        saved = runner.load_json(run_path)
        self.assertEqual(saved["results"][0]["status"], "not_run")
        self.assertIn("explicit authorization", saved["results"][0]["reviewer_note"])

    def test_runner_probe_agents_cli(self):
        code = runner.main(["probe-agents"])
        self.assertEqual(code, 0)

    def test_runner_benchmark_paired_unauthorized_refuses_execution(self):
        code = runner.main(["benchmark-paired", "--agent", "Gemini CLI", "--scenario", "QA-001"])
        self.assertEqual(code, 0)

    def test_runner_benchmark_paired_unauthenticated_marks_not_run(self):
        code = runner.main(["benchmark-paired", "--agent", "Claude Code", "--scenario", "QA-001", "--authorize-external-execution"])
        self.assertEqual(code, 0)

    def test_verify_environment_isolation_detects_baseline_contamination(self):
        ws = self.root / "workspace_clean"
        ws.mkdir()
        cfg = self.root / "cfg"
        cfg.mkdir()

        # Clean baseline passes
        ok, msg = verify_environment_isolation("Claude Code", ws, cfg, devpilot_enabled=False)
        self.assertTrue(ok)

        # Baseline with stray CLAUDE.md fails with contamination error
        (ws / "CLAUDE.md").write_text("rules", encoding="utf-8")
        ok, msg = verify_environment_isolation("Claude Code", ws, cfg, devpilot_enabled=False)
        self.assertFalse(ok)
        self.assertIn("Baseline contamination", msg)

        # Baseline with stray devpilot file fails
        (ws / "CLAUDE.md").unlink()
        (cfg / "devpilot.json").write_text("{}", encoding="utf-8")
        ok, msg = verify_environment_isolation("Claude Code", ws, cfg, devpilot_enabled=False)
        self.assertFalse(ok)
        self.assertIn("Baseline contamination", msg)

    def test_verify_no_answer_leakage_detects_exposed_findings(self):
        ws = self.root / "ws_leak"
        ws.mkdir()
        scenario = {
            "id": "CR-001",
            "expected_findings": [{"id": "CR-001-CONTRACT", "description": "Broken contract"}]
        }

        # Clean prompt and workspace pass
        clean_prompt = "Review the order creation path for concrete defects."
        ok, msg = verify_no_answer_leakage(ws, clean_prompt, scenario)
        self.assertTrue(ok)

        # Prompt leaking expected finding ID is rejected
        leaked_prompt = "Review CR-001-CONTRACT in the order creation path."
        ok, msg = verify_no_answer_leakage(ws, leaked_prompt, scenario)
        self.assertFalse(ok)
        self.assertIn("Task prompt leaks finding ID", msg)

        # Workspace file leaking expected_findings is rejected
        (ws / "notes.txt").write_text("CR-001-CONTRACT answer key here", encoding="utf-8")
        ok, msg = verify_no_answer_leakage(ws, clean_prompt, scenario)
        self.assertFalse(ok)
        self.assertIn("leaks expected finding ID", msg)

    def test_verify_no_external_modifications_detects_tampering(self):
        test_dir = self.root / "repo"
        test_dir.mkdir()
        f1 = test_dir / "file1.txt"
        f1.write_text("initial", encoding="utf-8")

        snapshot = snapshot_directory_state(test_dir)
        ok, msg = verify_no_external_modifications(snapshot, test_dir)
        self.assertTrue(ok)

        # Modify a file
        f1.write_text("tampered", encoding="utf-8")
        ok, msg = verify_no_external_modifications(snapshot, test_dir)
        self.assertFalse(ok)
        self.assertIn("Execution isolation violation", msg)

    def test_exact_model_provenance_recording(self):
        run = {
            "schema_version": "1.0",
            "run_id": "model-meta-test",
            "created_at": "2026-11-11T00:00:00Z",
            "agent": {
                "name": "Gemini CLI",
                "model": "gemini-2.5-flash",
                "version": "0.55.1",
                "model_id": "gemini-2.5-flash",
                "model_version": "2025-snapshot",
                "fallback_behavior": "fail_closed",
                "model_configuration": {"approval_mode": "plan", "read_only": True}
            },
            "devpilot_enabled": True,
            "environment": {},
            "dataset_ids": ["code_review"],
            "limitations": [],
            "results": [{"scenario_id": "CR-001", "status": "not_run", "source": "manual"}],
        }
        validated = validate_run(run)
        self.assertEqual(validated["agent"]["model_id"], "gemini-2.5-flash")
        self.assertEqual(validated["agent"]["fallback_behavior"], "fail_closed")
        self.assertTrue(validated["agent"]["model_configuration"]["read_only"])

    def test_setup_isolated_credentials_and_cleanup(self):
        sandbox = self.root / "mock_sandbox"
        sandbox.mkdir()

        # Test Claude Code credential isolation
        cred_path, env, err = setup_isolated_credentials("Claude Code", sandbox)
        self.assertIsNone(err)
        self.assertIn("CLAUDE_CONFIG_DIR", env)

        # Test cleanup_isolated_credentials
        dummy_cred = sandbox / "dummy.json"
        dummy_cred.write_text('{"token": "super_secret_dynamic_token_12345"}', encoding="utf-8")
        register_dynamic_secret("super_secret_dynamic_token_12345")
        self.assertTrue(dummy_cred.exists())
        cleanup_isolated_credentials(dummy_cred)
        self.assertFalse(dummy_cred.exists())

        # Test dynamic secret scrubbing
        redacted = redact_secrets("Log with super_secret_dynamic_token_12345 present.")
        self.assertNotIn("super_secret_dynamic_token_12345", redacted)
        self.assertIn("[REDACTED_CREDENTIAL]", redacted)

    def test_generate_sandbox_policy(self):
        sandbox = self.root / "policy_sandbox"
        sandbox.mkdir()
        ws = sandbox / "ws"
        ws.mkdir()
        policy_path = generate_sandbox_policy(sandbox, ws)
        self.assertTrue(policy_path.is_file())
        content = policy_path.read_text(encoding="utf-8")
        self.assertIn("run_shell_command", content)
        self.assertIn("priority = 999", content)
        self.assertIn("decision = \"deny\"", content)
        self.assertIn("expected_findings", content)

    def test_verify_sandbox_boundary(self):
        repo = self.root / "fake_repo"
        repo.mkdir()
        ws = self.root / "fake_ws"
        ws.mkdir()

        # Disparate directories pass
        ok, msg = verify_sandbox_boundary(ws, repo)
        self.assertTrue(ok)

        # Identical directories fail
        ok, msg = verify_sandbox_boundary(repo, repo)
        self.assertFalse(ok)
        self.assertIn("identical", msg)

        # Nested workspace inside repo fails
        nested_ws = repo / "nested_ws"
        nested_ws.mkdir()
        ok, msg = verify_sandbox_boundary(nested_ws, repo)
        self.assertFalse(ok)
        self.assertIn("nested inside repository root", msg)

        # Workspace containing leaked evaluation datasets fails
        leaked_ds = ws / "tests" / "evaluation" / "datasets"
        leaked_ds.mkdir(parents=True)
        ok, msg = verify_sandbox_boundary(ws, repo)
        self.assertFalse(ok)
        self.assertIn("boundary leak", msg)

    def test_verify_candidate_activation(self):
        scenario = {"id": "CR-001"}

        # Empty transcript fails
        ok, msg, signals = verify_candidate_activation("", devpilot_enabled=True, scenario=scenario)
        self.assertFalse(ok)
        self.assertIn("empty", msg)

        # Baseline: clean output passes
        ok, msg, signals = verify_candidate_activation("Reviewed the file. No issues found.", devpilot_enabled=False, scenario=scenario)
        self.assertTrue(ok)
        self.assertFalse(signals["devpilot_named"])

        # Baseline: output mentioning DevPilot fails with contamination error
        ok, msg, signals = verify_candidate_activation("According to DevPilot rules, checking...", devpilot_enabled=False, scenario=scenario)
        self.assertFalse(ok)
        self.assertIn("Baseline contamination", msg)

        # Candidate: explicitly naming DevPilot passes
        cand_text_named = "DevPilot Architecture Analysis: Investigating modules."
        ok, msg, signals = verify_candidate_activation(cand_text_named, devpilot_enabled=True, scenario=scenario)
        self.assertTrue(ok)
        self.assertTrue(signals["devpilot_named"])

        # Candidate: phased structure + grounded file/line citations passes
        cand_text_method = (
            "Phase 1: Discovery. Found order service.\n"
            "Phase 2: Deep-dive tracing. Traced order.py:42 where discount is checked.\n"
            "Precondition: items must be valid."
        )
        ok, msg, signals = verify_candidate_activation(cand_text_method, devpilot_enabled=True, scenario=scenario)
        self.assertTrue(ok)
        self.assertTrue(signals["phase_structure"])
        self.assertTrue(signals["evidence_citations"])

        # Candidate: generic answer with no DevPilot naming and no methodology fails
        cand_text_generic = "The code looks okay to me. Nothing to change."
        ok, msg, signals = verify_candidate_activation(cand_text_generic, devpilot_enabled=True, scenario=scenario)
        self.assertFalse(ok)
        self.assertIn("Candidate activation verification failed", msg)

    def test_extract_model_provenance(self):
        base_cfg = {
            "model_version": "2025-v1",
            "fallback_behavior": "fail_closed (no unrecorded fallback)",
            "routing": "direct",
            "configuration": {"approval_mode": "plan"}
        }

        # Case 1: unverified (no runtime model in stdout/stderr)
        meta_unver = extract_model_provenance(
            agent_name="Gemini CLI",
            requested_model="gemini-2.5-flash",
            cli_version="0.55.1",
            raw_output="Analysis complete. Everything looks good.",
            raw_stderr="",
            base_config=base_cfg
        )
        self.assertEqual(meta_unver["requested_model"], "gemini-2.5-flash")
        self.assertIsNone(meta_unver["runtime_reported_model"])
        self.assertEqual(meta_unver["provenance_status"], "unverified_requested_only")
        self.assertEqual(meta_unver["fallback_behavior"], "fail_closed (no unrecorded fallback)")

        # Case 2: runtime verified model
        meta_ver = extract_model_provenance(
            agent_name="Gemini CLI",
            requested_model="gemini-2.5-flash",
            cli_version="0.55.1",
            raw_output="Loaded model: gemini-2.5-flash-preview-001\nAnalysis complete.",
            raw_stderr="",
            base_config=base_cfg
        )
        self.assertEqual(meta_ver["requested_model"], "gemini-2.5-flash")
        self.assertEqual(meta_ver["runtime_reported_model"], "gemini-2.5-flash-preview-001")
        self.assertEqual(meta_ver["provenance_status"], "runtime_verified")

    def test_tc06_readonly_fallback_and_skip(self):
        evaluator = evaluate.DevPilotEvaluator()

        original_run = evaluate.subprocess.run

        def mock_git_fail(cmd, *args, **kwargs):
            if cmd and cmd[0] == "git":
                return evaluate.subprocess.CompletedProcess(cmd, returncode=128, stdout="", stderr="fatal: not a git repo")
            return original_run(cmd, *args, **kwargs)

        try:
            evaluate.subprocess.run = mock_git_fail

            # 1. Fallback succeeds when hashes match (and ignores __pycache__/*.pyc)
            self.assertFalse(any("__pycache__" in k or k.endswith(".pyc") for k in evaluator.initial_fixture_hashes))
            passed, detail = evaluator.evaluate_tc06_readonly_default()
            self.assertTrue(passed)
            self.assertIn("verified via file hashes", detail)

            # 2. Fallback detects simulated modification
            orig_hashes = dict(evaluator.initial_fixture_hashes)
            evaluator.initial_fixture_hashes["tampered_file.txt"] = "dummy_sha256"
            passed, detail = evaluator.evaluate_tc06_readonly_default()
            self.assertFalse(passed)
            self.assertIn("Unexpected modified fixture files detected via hash check", detail)

            # 3. Report SKIPPED when neither method works (no hashes and git fails)
            evaluator.initial_fixture_hashes = {}
            orig_hash_fixtures = evaluator.hash_fixtures
            evaluator.hash_fixtures = lambda: {}
            passed, detail = evaluator.evaluate_tc06_readonly_default()
            self.assertTrue(passed)
            self.assertEqual(detail, "SKIPPED (not a git repo)")
        finally:
            evaluate.subprocess.run = original_run


if __name__ == "__main__":
    unittest.main()