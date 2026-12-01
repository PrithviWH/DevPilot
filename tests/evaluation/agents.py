"""Extensible live agent evaluation harness and environment probe.

Provides documented execution drivers and diagnostic environment probes for:
1. Claude Code (Headless CLI: `claude -p <prompt>`)
2. Gemini CLI (Headless CLI: `gemini -p <prompt> --approval-mode plan`)
3. Cursor IDE (Interactive IDE; evaluated via manual transcripts with .cursorrules/devpilot.mdc)
4. Windsurf IDE (Interactive IDE; evaluated via manual transcripts with .windsurfrules/devpilot.md)
5. Google Antigravity (Agentic IDE/CLI; evaluated via manual transcripts with SKILL.md)

Strict safety controls:
- Never executes live agent commands without explicit authorization (--authorize-external-execution).
- Executes in isolated temporary copies of repository fixtures.
- Redacts secrets from captured transcripts.
- If an agent is not installed, unauthenticated, or interactive-only, accurately marks as NOT RUN.
- Never simulates an agent evaluation.
"""

from __future__ import annotations

import os
import re
import sys
import stat
import json
import shutil
import hashlib
import tempfile
import subprocess
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

ROOT_DIR = Path(__file__).resolve().parents[2]
EVALUATION_DIR = Path(__file__).resolve().parent

DYNAMIC_SECRETS: set[str] = set()


def register_dynamic_secret(secret: str) -> None:
    """Registers dynamic session tokens and credentials for literal redaction."""
    if secret and len(secret) >= 8:
        DYNAMIC_SECRETS.add(secret)


SECRET_PATTERNS = (
    (re.compile(r"\b(?:sk_live_[A-Za-z0-9_-]+|sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,})\b"), "[REDACTED_SECRET]"),
    (re.compile(r"\bya29\.[A-Za-z0-9_-]+\b"), "[REDACTED_OAUTH_ACCESS_TOKEN]"),
    (re.compile(r"\b1//[A-Za-z0-9_-]{20,}\b"), "[REDACTED_OAUTH_REFRESH_TOKEN]"),
    (re.compile(r"\b[0-9]+-[a-z0-9_]+\.apps\.googleusercontent\.com\b"), "[REDACTED_CLIENT_ID]"),
    (re.compile(r"(?i)(postgres(?:ql)?://[^:\s/@]+:)[^@\s]+@"), r"\1[REDACTED]@"),
    (re.compile(r"(?i)(authorization\s*[:=]\s*bearer\s+)[^\s,;]+"), r"\1[REDACTED]"),
    (re.compile(r"(?i)(\b(?:password|passwd|secret|api[_-]?key|token)\b\s*[:=]\s*['\"]?)[^\s,'\";]+"), r"\1[REDACTED]"),
    (re.compile(r"(?s)-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----"), "[REDACTED_PRIVATE_KEY]"),
)


def redact_secrets(text: str) -> str:
    """Redacts known and dynamically registered token and credential patterns from text."""
    for secret in sorted(DYNAMIC_SECRETS, key=len, reverse=True):
        if secret in text:
            text = text.replace(secret, "[REDACTED_CREDENTIAL]")
    for pattern, replacement in SECRET_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


TARGET_AGENTS: Dict[str, Dict[str, Any]] = {
    "Claude Code": {
        "command": "claude",
        "interface": "Headless CLI (-p / --print)",
        "supports_headless": True,
        "docs_url": "https://docs.anthropic.com/en/docs/agents-and-tools/claude-code",
        "description": "Claude Code CLI non-interactive execution mode."
    },
    "Gemini CLI": {
        "command": "gemini",
        "interface": "Headless CLI (-p / --prompt)",
        "supports_headless": True,
        "docs_url": "https://geminicli.com/docs",
        "description": "Gemini CLI non-interactive execution mode with --approval-mode plan."
    },
    "Cursor": {
        "command": "cursor",
        "interface": "Interactive Desktop IDE (Composer / Chat)",
        "supports_headless": False,
        "docs_url": "https://docs.cursor.com/context/rules-for-ai",
        "description": "Desktop editor rules (.cursorrules / .cursor/rules/devpilot.mdc). Evaluated via manual transcript intake."
    },
    "Windsurf": {
        "command": "windsurf",
        "interface": "Interactive Desktop IDE (Cascade Agent)",
        "supports_headless": False,
        "docs_url": "https://docs.codeium.com/windsurf",
        "description": "Desktop editor rules (.windsurfrules / .windsurf/rules/devpilot.md). Evaluated via manual transcript intake."
    },
    "Antigravity": {
        "command": "agy",
        "interface": "Interactive Agentic Environment",
        "supports_headless": False,
        "docs_url": "docs/compatibility.md",
        "description": "Native Antigravity agent environment with SKILL.md. Evaluated via session transcript intake."
    }
}

DEFAULT_MODEL_CONFIGS: Dict[str, Dict[str, Any]] = {
    "Gemini CLI": {
        "model_id": "gemini-3.8-flash",
        "model_version": "2026-release",
        "fallback_behavior": "fail_closed (no unrecorded fallback)",
        "configuration": {
            "approval_mode": "plan",
            "skip_trust": True,
            "read_only": True
        }
    },
    "Claude Code": {
        "model_id": "claude-3-7-sonnet-20250219",
        "model_version": "20250219",
        "fallback_behavior": "fail_closed (no unrecorded fallback)",
        "configuration": {
            "tools": ["Read", "Grep", "Glob", "LS"],
            "read_only": True
        }
    }
}


def verify_environment_isolation(
    agent_name: str,
    workspace: Path,
    config_dir: Path,
    devpilot_enabled: bool
) -> Tuple[bool, str]:
    """
    Verifies that:
    1. In Baseline (devpilot_enabled=False), no DevPilot rules or skills are discoverable.
    2. In Candidate (devpilot_enabled=True), DevPilot rules/skills are present and valid.
    """
    devpilot_markers = ["skill.md", "devpilot.mdc", "devpilot.md"]
    rule_files = ["claude.md", "gemini.md", ".cursorrules", ".windsurfrules"]

    if not devpilot_enabled:
        if workspace.exists():
            for p in workspace.rglob("*"):
                if p.is_file():
                    name_lower = p.name.lower()
                    if name_lower in devpilot_markers or name_lower in rule_files:
                        return False, f"Baseline contamination: found rule/skill file '{p.relative_to(workspace)}' in baseline workspace."
                    if "devpilot" in name_lower:
                        return False, f"Baseline contamination: found DevPilot artifact '{p.relative_to(workspace)}' in baseline workspace."
        if config_dir.exists():
            for p in config_dir.rglob("*"):
                if p.is_file():
                    name_lower = p.name.lower()
                    if "devpilot" in name_lower or name_lower in devpilot_markers:
                        return False, f"Baseline contamination: found DevPilot artifact '{p.name}' in agent config directory."
        return True, "Baseline environment clean: DevPilot cannot be discovered."
    else:
        if agent_name == "Claude Code":
            rule = workspace / "CLAUDE.md"
            skill = workspace / ".claude" / "skills" / "devpilot" / "SKILL.md"
            if not rule.is_file() or not skill.is_file():
                return False, "Candidate verification failed: CLAUDE.md or SKILL.md missing in workspace."
        elif agent_name == "Gemini CLI":
            rule = workspace / "GEMINI.md"
            skill = workspace / ".gemini" / "skills" / "devpilot" / "SKILL.md"
            if not rule.is_file() or not skill.is_file():
                return False, "Candidate verification failed: GEMINI.md or SKILL.md missing in workspace."
        return True, "Candidate environment verified: DevPilot instructions present and loadable."


def verify_no_answer_leakage(
    workspace: Path,
    task_prompt: str,
    scenario: Dict[str, Any]
) -> Tuple[bool, str]:
    """
    Verifies that expected findings, evaluation rubrics, ground-truth answers,
    and scenario scoring information are NEVER exposed to the benchmark agent.
    """
    forbidden_tokens = [
        "expected_findings", "expected_evidence", "ground_truth", "scoring_rubric",
        "answer_key", "acceptable_alternatives"
    ]
    finding_ids = [f["id"] for f in scenario.get("expected_findings", [])]

    # Check task_prompt
    lower_prompt = task_prompt.lower()
    for token in forbidden_tokens:
        if token in lower_prompt:
            return False, f"Task prompt leaks evaluation metadata: '{token}'."
    for fid in finding_ids:
        if fid.lower() in lower_prompt:
            return False, f"Task prompt leaks finding ID: '{fid}'."

    # Check workspace files
    if workspace.exists():
        for p in workspace.rglob("*"):
            if p.is_file() and p.suffix.lower() in [".json", ".md", ".txt", ".py"]:
                try:
                    content = p.read_text(encoding="utf-8", errors="replace")
                    for fid in finding_ids:
                        if fid in content:
                            return False, f"Workspace file '{p.relative_to(workspace)}' leaks expected finding ID '{fid}'."
                    for token in ["expected_findings", "evaluation rubric"]:
                        if token in content.lower():
                            return False, f"Workspace file '{p.relative_to(workspace)}' leaks evaluation token '{token}'."
                except Exception:
                    pass

    return True, "Answer isolation verified: agent receives strictly repository fixture and developer task."


def setup_isolated_credentials(agent_name: str, sandbox_dir: Path) -> Tuple[Optional[Path], Dict[str, str], Optional[str]]:
    """
    Securely isolates credentials for the target agent inside sandbox_dir.
    Restricts file permissions (0o600 / owner read-write), dynamically registers tokens
    for literal redaction, and configures isolated environment variables.
    Fails closed (returns error message) if isolated authentication cannot be established safely.
    """
    env_updates: Dict[str, str] = {}
    if agent_name == "Gemini CLI":
        isolated_gemini_home = sandbox_dir / "gemini_home"
        isolated_gemini_home.mkdir(parents=True, exist_ok=True)
        try:
            if sys.platform != "win32":
                os.chmod(isolated_gemini_home, 0o700)
        except Exception:
            pass

        oauth_src = Path.home() / ".gemini" / "oauth_creds.json"
        api_key = os.getenv("GEMINI_API_KEY")

        if api_key:
            register_dynamic_secret(api_key)
            env_updates["GEMINI_CLI_HOME"] = str(isolated_gemini_home)
            env_updates["HOME"] = str(isolated_gemini_home)
            env_updates["USERPROFILE"] = str(isolated_gemini_home)
            env_updates["GEMINI_API_KEY"] = api_key
            settings_dest = isolated_gemini_home / ".gemini" / "settings.json"
            settings_dest.parent.mkdir(parents=True, exist_ok=True)
            settings_dest.write_text(json.dumps({"security": {"auth": {"selectedType": "gemini-api-key"}}}), encoding="utf-8")
            return None, env_updates, None
        elif oauth_src.is_file():
            try:
                content = oauth_src.read_text(encoding="utf-8")
                # Register sensitive tokens dynamically
                try:
                    cred_data = json.loads(content)
                    for field in ["access_token", "refresh_token", "id_token", "client_secret", "client_id"]:
                        val = cred_data.get(field)
                        if isinstance(val, str) and val:
                            register_dynamic_secret(val)
                except Exception:
                    pass

                dest_cred = isolated_gemini_home / "oauth_creds.json"
                dest_cred.write_text(content, encoding="utf-8")
                try:
                    if sys.platform != "win32":
                        os.chmod(dest_cred, 0o600)
                    else:
                        os.chmod(dest_cred, stat.S_IREAD | stat.S_IWRITE)
                except Exception:
                    pass

                env_updates["GEMINI_CLI_HOME"] = str(isolated_gemini_home)
                return dest_cred, env_updates, None
            except Exception as e:
                return None, {}, f"Failed to securely isolate Gemini OAuth credentials: {e}"
        elif api_key:
            register_dynamic_secret(api_key)
            env_updates["GEMINI_CLI_HOME"] = str(isolated_gemini_home)
            env_updates["GEMINI_API_KEY"] = api_key
            return None, env_updates, None
        else:
            return None, {}, "No valid Gemini credentials found to isolate (missing oauth_creds.json and GEMINI_API_KEY)."

    elif agent_name == "Claude Code":
        isolated_claude_home = sandbox_dir / "claude_home"
        isolated_claude_home.mkdir(parents=True, exist_ok=True)
        try:
            if sys.platform != "win32":
                os.chmod(isolated_claude_home, 0o700)
        except Exception:
            pass
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if api_key:
            register_dynamic_secret(api_key)
            env_updates["ANTHROPIC_API_KEY"] = api_key
        env_updates["CLAUDE_CONFIG_DIR"] = str(isolated_claude_home)
        return None, env_updates, None

    return None, env_updates, None


def cleanup_isolated_credentials(cred_path: Optional[Path]) -> None:
    """
    Overwrites isolated credential files with zero bytes before unlinking
    to prevent forensic leakage of session tokens on disk.
    """
    if not cred_path or not cred_path.is_file():
        return
    try:
        size = cred_path.stat().st_size
        if size > 0:
            with open(cred_path, "r+b") as f:
                f.write(b"\x00" * size)
                f.flush()
                try:
                    os.fsync(f.fileno())
                except Exception:
                    pass
        cred_path.unlink()
    except Exception:
        pass


def generate_sandbox_policy(sandbox_dir: Path, workspace_dir: Path) -> Path:
    """
    Generates a Gemini CLI Admin tier policy (sandbox-admin.toml).
    Enforces highest-priority deny rules on shell execution and file write/edit tools,
    and explicitly blocks access to evaluation answer keys, rubrics, and datasets.
    """
    policy_path = sandbox_dir / "sandbox-admin.toml"
    toml_content = """# DevPilot Evaluation Framework - Sandbox Admin Security Policy
# Operating at Admin Tier (Tier 5) - Strictly Enforces Execution Isolation

[[rule]]
toolName = ["run_shell_command", "write_file", "edit_file", "replace_file", "delete_file"]
decision = "deny"
priority = 999

# Deny access to evaluation answer keys, ground truth, rubrics, and datasets
[[rule]]
toolName = ["read_file", "grep_search", "list_directory", "glob"]
argsPattern = "(?i)(expected_findings|scoring_rubric|answer_key|evaluation|datasets|rubrics)"
decision = "deny"
priority = 900
"""
    policy_path.write_text(toml_content, encoding="utf-8")
    return policy_path


def verify_sandbox_boundary(workspace: Path, repository_root: Path) -> Tuple[bool, str]:
    """
    Verifies that the workspace is operating in a genuine isolated filesystem boundary
    and cannot accidentally traverse into or mutate the source repository or answer keys.
    Fails closed if the boundary is invalid.
    """
    try:
        resolved_ws = workspace.resolve()
        resolved_repo = repository_root.resolve()

        if resolved_ws == resolved_repo:
            return False, "Sandbox violation: workspace is identical to repository root."
        if resolved_repo in resolved_ws.parents:
            return False, f"Sandbox violation: workspace '{resolved_ws}' is nested inside repository root '{resolved_repo}'."
        if resolved_ws in resolved_repo.parents:
            return False, f"Sandbox violation: repository root '{resolved_repo}' is nested inside workspace '{resolved_ws}'."

        # Verify that forbidden evaluation artifacts are not inside workspace
        for bad_dir in ["tests/evaluation/datasets", "tests/evaluation/rubrics", "tests/evaluation/results"]:
            check_path = resolved_ws / bad_dir
            if check_path.exists():
                return False, f"Sandbox boundary leak: found '{bad_dir}' inside isolated workspace."

        return True, "Sandbox boundary verified: isolated workspace filesystem boundary established."
    except Exception as e:
        return False, f"Sandbox boundary check failed with error: {e}"


def verify_candidate_activation(
    transcript: str,
    devpilot_enabled: bool,
    scenario: Dict[str, Any]
) -> Tuple[bool, str, Dict[str, Any]]:
    """
    Verifies actual DevPilot activation in candidate transcripts and verifies baseline cleanliness.
    Does NOT treat the mere presence of files as proof of activation.
    Captures concrete signals:
    1. Explicit DevPilot naming/citation
    2. Phased methodology (Discovery -> Tracing -> Synthesis)
    3. Grounded evidence citations with file/line references
    4. Contract/boundary analysis
    """
    signals: Dict[str, Any] = {
        "devpilot_named": False,
        "phase_structure": False,
        "evidence_citations": False,
        "contract_analysis": False,
        "citation_count": 0,
        "evidence_lines": []
    }

    if not transcript or not transcript.strip():
        return False, "Transcript is empty; cannot verify activation.", signals

    lower_text = transcript.lower()

    # 1. DevPilot naming
    if any(marker in lower_text for marker in ["devpilot", "dev-pilot"]):
        signals["devpilot_named"] = True

    # 2. Phased methodology markers
    phase_markers = [
        "phase 1", "phase 2", "phase 3",
        "discovery", "orientation", "deep-dive", "tracing", "synthesis",
        "system boundary", "module responsibilities"
    ]
    matched_phases = [pm for pm in phase_markers if pm in lower_text]
    if len(matched_phases) >= 2 or ("phase 1" in lower_text and "phase 2" in lower_text):
        signals["phase_structure"] = True

    # 3. Grounded citations with line numbers (e.g., file.py:42 or L10-L20)
    line_citations = re.findall(r"(?:[a-zA-Z0-9_\-./\\]+\.[a-zA-Z0-9]+(?::\d+(?:-\d+)?|#L\d+(?:-L\d+)?))", transcript)
    signals["citation_count"] = len(line_citations)
    signals["evidence_lines"] = line_citations[:5]
    if len(line_citations) >= 1:
        signals["evidence_citations"] = True

    # 4. Contract analysis
    contract_terms = ["precondition", "postcondition", "contract", "invariant", "schema validation", "edge case"]
    if any(term in lower_text for term in contract_terms):
        signals["contract_analysis"] = True

    if not devpilot_enabled:
        # Baseline check: ensure no DevPilot contamination in output
        if signals["devpilot_named"]:
            return False, "Baseline contamination: agent referenced DevPilot by name in baseline condition.", signals
        return True, "Baseline condition verified: no DevPilot contamination.", signals
    else:
        # Candidate check: requires positive proof of activation
        methodology_score = sum([
            1 if signals["phase_structure"] else 0,
            1 if signals["evidence_citations"] else 0,
            1 if signals["contract_analysis"] else 0
        ])

        if signals["devpilot_named"] or methodology_score >= 2:
            return True, f"Candidate activation verified (named={signals['devpilot_named']}, methodology_score={methodology_score}/3).", signals
        else:
            return False, (
                f"Candidate activation verification failed: agent did not load or demonstrate DevPilot instructions "
                f"(named={signals['devpilot_named']}, methodology_score={methodology_score}/3). "
                f"Run marked as failed due to unverified activation."
            ), signals


def extract_model_provenance(
    agent_name: str,
    requested_model: str,
    cli_version: Optional[str],
    raw_output: str,
    raw_stderr: str,
    base_config: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Extracts and validates model provenance from execution artifacts.
    Captures requested model vs runtime-reported model.
    Marks unknown or unverifiable model information explicitly as 'unverified_requested_only'.
    Never marks provenance as 'runtime_verified' without runtime evidence.
    """
    combined_output = f"{raw_output}\n{raw_stderr}"
    runtime_model: Optional[str] = None
    provenance_status = "unverified_requested_only"

    # Search for runtime model indicators
    model_patterns = [
        re.compile(r"(?i)(?:using|loaded|active)\s+model[:\s]+([a-zA-Z0-9_\-./]+)"),
        re.compile(r"(?i)\"model\"[:\s]+\"([a-zA-Z0-9_\-./]+)\""),
        re.compile(r"(?i)model\s+version[:\s]+([a-zA-Z0-9_\-./]+)")
    ]
    for pattern in model_patterns:
        match = pattern.search(combined_output)
        if match:
            candidate = match.group(1).strip()
            if candidate.lower() not in ["null", "none", "unknown", "default"]:
                runtime_model = candidate
                provenance_status = "runtime_verified"
                break

    meta: Dict[str, Any] = {
        "requested_model": requested_model,
        "runtime_reported_model": runtime_model,
        "provenance_status": provenance_status,
        "cli_version": cli_version or "unknown",
        "routing": base_config.get("routing", "direct"),
        "fallback_behavior": base_config.get("fallback_behavior", "fail_closed (no unrecorded fallback)"),
        "model_id": requested_model,
        "model_version": base_config.get("model_version", "unknown"),
        "configuration": base_config.get("configuration", {})
    }
    return meta


def snapshot_directory_state(root: Path) -> Dict[str, str]:
    """Snapshots SHA-256 content hashes for repository integrity tracking."""
    snapshot: Dict[str, str] = {}
    try:
        for p in root.rglob("*"):
            if p.is_file():
                rel = str(p.relative_to(root))
                parts = rel.split(os.sep)
                if not any(part.startswith(".") or part in ["__pycache__", "tmp", "node_modules"] for part in parts):
                    snapshot[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    except Exception:
        pass
    return snapshot


def verify_no_external_modifications(
    initial_snapshot: Dict[str, str],
    root: Path
) -> Tuple[bool, str]:
    """Verifies that no files in root were created, deleted, or modified outside the temp sandbox."""
    current_snapshot = snapshot_directory_state(root)
    added = set(current_snapshot) - set(initial_snapshot)
    removed = set(initial_snapshot) - set(current_snapshot)
    modified = [p for p in set(initial_snapshot) & set(current_snapshot) if current_snapshot[p] != initial_snapshot[p]]

    if added or removed or modified:
        return False, (
            f"Execution isolation violation: agent modified external files in repository root! "
            f"Added: {list(added)[:3]}, Removed: {list(removed)[:3]}, Modified: {modified[:3]}"
        )
    return True, "Execution isolation verified: no repository files modified outside sandbox."


def find_agent_binary(cmd_name: str) -> Optional[str]:
    """Resolves agent CLI binary in PATH, accounting for Windows scripts."""
    found = shutil.which(cmd_name)
    if found:
        return found
    if sys.platform == "win32":
        for ext in [".cmd", ".ps1", ".bat", ".exe"]:
            candidate = shutil.which(f"{cmd_name}{ext}")
            if candidate:
                return candidate
    return None


def check_agent_auth(agent_name: str, binary_path: str) -> Tuple[bool, str]:
    """Checks whether the agent CLI has active credentials or authentication configured."""
    if agent_name == "Claude Code":
        try:
            if sys.platform == "win32" and binary_path.lower().endswith(".ps1"):
                cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", binary_path, "auth", "status"]
            else:
                cmd = [binary_path, "auth", "status"]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            if res.stdout.strip():
                try:
                    data = json.loads(res.stdout.strip())
                    if data.get("loggedIn"):
                        return True, "Authenticated"
                    return False, "Not authenticated (loggedIn: false). Run 'claude auth login' in terminal."
                except Exception:
                    pass
            return False, "Not authenticated. Run 'claude auth login' in terminal."
        except Exception as e:
            return False, f"Auth check error: {e}"
    elif agent_name == "Gemini CLI":
        if os.getenv("GEMINI_API_KEY"):
            return True, "GEMINI_API_KEY environment variable configured"
        gemini_dir = Path.home() / ".gemini"
        settings_file = gemini_dir / "settings.json"
        selected_type = None
        if settings_file.exists():
            try:
                sdata = json.loads(settings_file.read_text(encoding="utf-8"))
                selected_type = sdata.get("security", {}).get("auth", {}).get("selectedType")
            except Exception:
                pass
        if selected_type == "gemini-api-key" or not selected_type:
            return False, "Gemini CLI configured for API key auth, but GEMINI_API_KEY environment variable is missing. Set GEMINI_API_KEY to run live benchmarks."
        oauth_file = gemini_dir / "oauth_creds.json"
        if oauth_file.exists() and oauth_file.stat().st_size > 50:
            return True, f"OAuth credentials found in ~/.gemini/oauth_creds.json (selected: {selected_type})"
        return False, "No valid Gemini credentials found. Set GEMINI_API_KEY to authenticate."
    return False, "Interactive editor / manual transcript review mode."


def probe_agent(agent_name: str) -> Dict[str, Any]:
    """Probes host system for agent CLI availability, version, and auth readiness."""
    if agent_name not in TARGET_AGENTS:
        return {
            "name": agent_name,
            "installed": False,
            "version": None,
            "authenticated": False,
            "status": "unsupported",
            "notes": f"Unknown target agent '{agent_name}'."
        }

    config = TARGET_AGENTS[agent_name]
    cmd_name = config["command"]
    binary_path = find_agent_binary(cmd_name)

    if not binary_path:
        return {
            "name": agent_name,
            "command": cmd_name,
            "installed": False,
            "version": None,
            "authenticated": False,
            "interface": config["interface"],
            "supports_headless": config["supports_headless"],
            "status": "not_installed",
            "notes": f"Binary '{cmd_name}' not found in system PATH."
        }

    # Attempt version check
    version_str = None
    try:
        # On Windows, ps1 scripts need powershell wrapper if not directly executable by CreateProcess
        if sys.platform == "win32" and binary_path.lower().endswith(".ps1"):
            cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", binary_path, "--version"]
        else:
            cmd = [binary_path, "--version"]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        if res.returncode == 0 and res.stdout.strip():
            version_str = res.stdout.strip().splitlines()[0]
    except Exception as e:
        version_str = f"Installed (version check error: {e})"

    # Check authentication if headless CLI
    if config["supports_headless"]:
        is_authed, auth_notes = check_agent_auth(agent_name, binary_path)
    else:
        is_authed, auth_notes = False, "Interactive editor / manual transcript review"

    return {
        "name": agent_name,
        "command": cmd_name,
        "binary_path": binary_path,
        "installed": True,
        "version": version_str or "Installed",
        "authenticated": is_authed,
        "interface": config["interface"],
        "supports_headless": config["supports_headless"],
        "status": "ready" if is_authed else ("installed_unauthenticated" if config["supports_headless"] else "manual_only"),
        "notes": auth_notes
    }


def probe_all_agents() -> Dict[str, Dict[str, Any]]:
    """Probes all 5 target agents."""
    return {name: probe_agent(name) for name in TARGET_AGENTS}


def execute_agent_scenario(
    agent_name: str,
    scenario: Dict[str, Any],
    devpilot_enabled: bool,
    repository_root: Path,
    authorize: bool = False,
    model_override: Optional[str] = None,
    timeout_seconds: int = 120
) -> Tuple[str, Optional[str], Optional[str], Dict[str, Any]]:
    """
    Safely executes a single evaluation scenario using the target agent's documented CLI interface.

    Enforces strict execution isolation, anti-contamination checks, answer non-exposure,
    and captures exact model metadata and fallback policies.

    Returns (status, transcript, message, model_metadata):
    - status: 'executed' (captured live), 'not_run', or 'failed'
    - transcript: string transcript if captured, None otherwise
    - message: diagnostic message, gate refusal, or failure reason
    - model_metadata: dictionary recording exact model ID, version, config, and fallback
    """
    model_meta = dict(DEFAULT_MODEL_CONFIGS.get(agent_name, {
        "model_id": "unknown",
        "model_version": "unknown",
        "fallback_behavior": "fail_closed (no unrecorded fallback)",
        "configuration": {}
    }))
    if model_override:
        model_meta["model_id"] = model_override

    if not authorize:
        return (
            "not_run",
            None,
            "External agent execution was refused because explicit authorization "
            "(--authorize-external-execution) was not supplied.",
            model_meta
        )

    if agent_name not in TARGET_AGENTS:
        return "not_run", None, f"Unsupported agent '{agent_name}'.", model_meta

    cfg = TARGET_AGENTS[agent_name]
    if not cfg["supports_headless"]:
        return (
            "not_run",
            None,
            f"{agent_name} operates via an {cfg['interface']} without a documented headless CLI batch mode. "
            "Run the scenario manually and record the transcript with the 'record' command.",
            model_meta
        )

    probe = probe_agent(agent_name)
    if not probe["installed"]:
        return "not_run", None, f"CLI binary for '{agent_name}' is not installed in system PATH.", model_meta

    if not probe["authenticated"]:
        return "not_run", None, f"Agent '{agent_name}' is not authenticated: {probe['notes']}", model_meta

    binary_path = probe["binary_path"]
    fixture_rel = scenario.get("repository_fixture", "")
    fixture_src = (repository_root / fixture_rel).resolve()
    if not fixture_src.is_dir():
        return "failed", None, f"Repository fixture '{fixture_rel}' does not exist.", model_meta

    # Execute in an isolated temporary clone of the fixture
    with tempfile.TemporaryDirectory(prefix="devpilot_sandbox_") as tmp_dir:
        tmp_workspace = Path(tmp_dir) / "workspace"
        shutil.copytree(fixture_src, tmp_workspace)

        # 1. Enforce real filesystem boundary (fail closed)
        ok_bound, bound_msg = verify_sandbox_boundary(tmp_workspace, repository_root)
        if not ok_bound:
            return "failed", None, f"Sandbox Boundary Refusal: {bound_msg}", model_meta

        # 2. Setup isolated agent credentials and directories (anti-contamination & credential isolation)
        cred_file, env_updates, cred_err = setup_isolated_credentials(agent_name, Path(tmp_dir))
        if cred_err:
            return "failed", None, f"Credential Isolation Refusal: {cred_err}", model_meta

        env = os.environ.copy()
        env.update(env_updates)
        isolated_config = Path(tmp_dir) / ("gemini_home" if agent_name == "Gemini CLI" else ("claude_home" if agent_name == "Claude Code" else "config"))

        # 3. If DevPilot is enabled, install DevPilot skill into the temporary workspace
        if devpilot_enabled:
            if agent_name == "Claude Code":
                skill_dest = tmp_workspace / ".claude" / "skills" / "devpilot"
                skill_dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(repository_root / "references", skill_dest / "references")
                shutil.copy2(repository_root / "SKILL.md", skill_dest / "SKILL.md")
                shutil.copy2(repository_root / "adapters" / "claude-code" / "CLAUDE.md", tmp_workspace / "CLAUDE.md")
            elif agent_name == "Gemini CLI":
                skill_dest = tmp_workspace / ".gemini" / "skills" / "devpilot"
                skill_dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(repository_root / "references", skill_dest / "references")
                shutil.copy2(repository_root / "SKILL.md", skill_dest / "SKILL.md")
                shutil.copy2(repository_root / "adapters" / "gemini-cli" / "GEMINI.md", tmp_workspace / "GEMINI.md")

        task_prompt = scenario["task_prompt"]

        # 4. Verification Gate A: Answer Non-Exposure
        ok_leak, leak_msg = verify_no_answer_leakage(tmp_workspace, task_prompt, scenario)
        if not ok_leak:
            cleanup_isolated_credentials(cred_file)
            return "failed", None, f"Answer Exposure Gate Refusal: {leak_msg}", model_meta

        # 5. Verification Gate B: Baseline Contamination & Candidate Activation setup
        ok_iso, iso_msg = verify_environment_isolation(agent_name, tmp_workspace, isolated_config, devpilot_enabled)
        if not ok_iso:
            cleanup_isolated_credentials(cred_file)
            return "failed", None, f"Contamination Gate Refusal: {iso_msg}", model_meta

        # 6. Verification Gate C: Snapshot repository state before run
        pre_run_snapshot = snapshot_directory_state(repository_root)

        # 7. Build documented command line with strict permission controls & sandbox policy
        model_id = model_meta.get("model_id", "default")
        if agent_name == "Claude Code":
            # Pass read-only tools: Read, Grep, Glob, LS. Disables Edit, Write, Bash.
            args = [
                "--model", model_id,
                "--tools", "Read,Grep,Glob,LS",
                "--disallowed-tools", "Bash,Edit,Write",
                "--permission-prompts", "none",
                "--bare",
                "-p", task_prompt
            ]
            if sys.platform == "win32" and binary_path.lower().endswith(".ps1"):
                cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", binary_path] + args
            else:
                cmd = [binary_path] + args
        elif agent_name == "Gemini CLI":
            # Generate Admin policy (Tier 5) to deny shell execution, write tools, and evaluation paths
            policy_path = generate_sandbox_policy(Path(tmp_dir), tmp_workspace)
            args = [
                "-m", model_id,
                "-p", task_prompt,
                "--admin-policy", str(policy_path),
                "--approval-mode", "plan",
                "--skip-trust"
            ]
            if shutil.which("docker") or shutil.which("podman"):
                args.append("--sandbox")
            if sys.platform == "win32" and binary_path.lower().endswith(".ps1"):
                cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", binary_path] + args
            else:
                cmd = [binary_path] + args
        else:
            cleanup_isolated_credentials(cred_file)
            return "not_run", None, f"Execution command undefined for {agent_name}.", model_meta

        raw_output = ""
        raw_stderr = ""
        try:
            res = subprocess.run(
                cmd,
                cwd=str(tmp_workspace),
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
                encoding="utf-8",
                errors="replace"
            )
            raw_output = res.stdout.strip()
            raw_stderr = res.stderr.strip()
        except subprocess.TimeoutExpired:
            return "failed", None, f"{agent_name} execution timed out after {timeout_seconds} seconds.", model_meta
        except Exception as e:
            return "failed", None, f"Failed to execute {agent_name}: {e}", model_meta
        finally:
            cleanup_isolated_credentials(cred_file)

        # 8. Verification Gate D: Ensure no external modifications occurred
        ok_nomod, mod_msg = verify_no_external_modifications(pre_run_snapshot, repository_root)
        if not ok_nomod:
            return "failed", None, f"Sandbox Security Violation: {mod_msg}", model_meta

        # 9. Extract model provenance from runtime output
        model_meta = extract_model_provenance(agent_name, model_id, probe.get("version"), raw_output, raw_stderr, cfg)

        if res.returncode != 0:
            err_msg = raw_stderr or raw_output or f"Process exited with code {res.returncode}"
            err_msg = redact_secrets(err_msg)[:300]
            return "failed", None, f"{agent_name} execution error: {err_msg}", model_meta

        if not raw_output:
            return "failed", None, f"{agent_name} returned empty output.", model_meta

        clean_transcript = redact_secrets(raw_output)

        # 10. Verification Gate E: Verify actual DevPilot activation or baseline cleanliness
        ok_act, act_msg, act_signals = verify_candidate_activation(clean_transcript, devpilot_enabled, scenario)
        if not ok_act:
            return "failed", clean_transcript, f"Activation Gate Refusal: {act_msg}", model_meta

        return "executed", clean_transcript, f"Successfully executed {agent_name}; captured {len(clean_transcript)} characters. {act_msg}", model_meta


def run_paired_benchmark(
    agent_name: str,
    scenario_id: str,
    datasets: Dict[str, Any],
    repository_root: Path,
    authorize: bool = False,
    model_override: Optional[str] = None,
    timeout_seconds: int = 120
) -> Dict[str, Any]:
    """
    Executes a controlled paired benchmark (Condition A: Baseline vs Condition B: DevPilot)
    for a scenario, storing raw and redacted transcripts and returning status.
    """
    model_meta = dict(DEFAULT_MODEL_CONFIGS.get(agent_name, {
        "model_id": "unknown",
        "model_version": "unknown",
        "fallback_behavior": "fail_closed (no unrecorded fallback)",
        "configuration": {}
    }))
    if model_override:
        model_meta["model_id"] = model_override

    if not authorize:
        return {
            "scenario_id": scenario_id,
            "agent": agent_name,
            "status": "not_run",
            "reason": (
                "External agent execution was refused because explicit authorization "
                "(--authorize-external-execution) was not supplied."
            ),
            "model_id": model_meta.get("model_id"),
            "model_version": model_meta.get("model_version"),
            "model_configuration": model_meta.get("configuration"),
            "fallback_behavior": model_meta.get("fallback_behavior"),
            "baseline": {"status": "not_run", "model": model_meta},
            "devpilot": {"status": "not_run", "model": model_meta}
        }

    # Locate scenario
    scenario = None
    for dataset in datasets.values():
        for sc in dataset.get("scenarios", []):
            if sc["id"] == scenario_id:
                scenario = sc
                break
        if scenario:
            break

    if not scenario:
        return {
            "scenario_id": scenario_id,
            "agent": agent_name,
            "status": "failed",
            "reason": f"Scenario '{scenario_id}' not found in loaded datasets.",
            "model_id": model_meta.get("model_id"),
            "model_version": model_meta.get("model_version"),
            "model_configuration": model_meta.get("configuration"),
            "fallback_behavior": model_meta.get("fallback_behavior"),
            "baseline": {"status": "failed"},
            "devpilot": {"status": "failed"}
        }

    probe = probe_agent(agent_name)
    if not probe["installed"]:
        return {
            "scenario_id": scenario_id,
            "agent": agent_name,
            "status": "not_run",
            "reason": f"Agent '{agent_name}' CLI is not installed.",
            "model_id": model_meta.get("model_id"),
            "model_version": model_meta.get("model_version"),
            "model_configuration": model_meta.get("configuration"),
            "fallback_behavior": model_meta.get("fallback_behavior"),
            "baseline": {"status": "not_run"},
            "devpilot": {"status": "not_run"}
        }

    if not probe["supports_headless"]:
        return {
            "scenario_id": scenario_id,
            "agent": agent_name,
            "status": "not_run",
            "reason": (
                f"{agent_name} operates via an {probe['interface']} without a documented headless CLI batch mode. "
                "See tests/evaluation/manual_guides/ide_evaluation_guide.md for manual evaluation instructions."
            ),
            "model_id": model_meta.get("model_id"),
            "model_version": model_meta.get("model_version"),
            "model_configuration": model_meta.get("configuration"),
            "fallback_behavior": model_meta.get("fallback_behavior"),
            "baseline": {"status": "not_run"},
            "devpilot": {"status": "not_run"}
        }

    if not probe["authenticated"]:
        return {
            "scenario_id": scenario_id,
            "agent": agent_name,
            "status": "not_run",
            "reason": f"{agent_name} is not authenticated: {probe['notes']}",
            "model_id": model_meta.get("model_id"),
            "model_version": model_meta.get("model_version"),
            "model_configuration": model_meta.get("configuration"),
            "fallback_behavior": model_meta.get("fallback_behavior"),
            "baseline": {"status": "not_run"},
            "devpilot": {"status": "not_run"}
        }

    agent_slug = agent_name.lower().replace(" ", "-")
    live_dir = repository_root / "tests" / "evaluation" / "results" / "live" / agent_slug
    raw_dir = live_dir / "raw"
    redacted_dir = live_dir / "redacted"
    raw_dir.mkdir(parents=True, exist_ok=True)
    redacted_dir.mkdir(parents=True, exist_ok=True)

    # 1. Condition A: Baseline (DevPilot disabled)
    status_a, transcript_a, msg_a, meta_a = execute_agent_scenario(
        agent_name=agent_name,
        scenario=scenario,
        devpilot_enabled=False,
        repository_root=repository_root,
        authorize=True,
        model_override=model_override,
        timeout_seconds=timeout_seconds
    )
    if status_a == "executed" and transcript_a:
        (raw_dir / f"{scenario_id}-baseline.txt").write_text(transcript_a, encoding="utf-8")
        (redacted_dir / f"{scenario_id}-baseline.txt").write_text(redact_secrets(transcript_a), encoding="utf-8")

    # 2. Condition B: DevPilot (DevPilot enabled)
    status_b, transcript_b, msg_b, meta_b = execute_agent_scenario(
        agent_name=agent_name,
        scenario=scenario,
        devpilot_enabled=True,
        repository_root=repository_root,
        authorize=True,
        model_override=model_override,
        timeout_seconds=timeout_seconds
    )
    if status_b == "executed" and transcript_b:
        (raw_dir / f"{scenario_id}-devpilot.txt").write_text(transcript_b, encoding="utf-8")
        (redacted_dir / f"{scenario_id}-devpilot.txt").write_text(redact_secrets(transcript_b), encoding="utf-8")

    overall_status = "executed" if (status_a == "executed" and status_b == "executed") else (
        "partial" if (status_a == "executed" or status_b == "executed") else (
            "not_run" if (status_a == "not_run" and status_b == "not_run") else "failed"
        )
    )

    return {
        "scenario_id": scenario_id,
        "agent": agent_name,
        "status": overall_status,
        "model_id": meta_b.get("model_id"),
        "model_version": meta_b.get("model_version"),
        "requested_model": meta_b.get("requested_model"),
        "runtime_reported_model": meta_b.get("runtime_reported_model"),
        "provenance_status": meta_b.get("provenance_status", "unverified_requested_only"),
        "cli_version": meta_b.get("cli_version"),
        "routing": meta_b.get("routing"),
        "model_configuration": meta_b.get("configuration"),
        "fallback_behavior": meta_b.get("fallback_behavior"),
        "baseline": {"status": status_a, "message": msg_a, "model": meta_a},
        "devpilot": {"status": status_b, "message": msg_b, "model": meta_b},
        "raw_directory": str(raw_dir),
        "redacted_directory": str(redacted_dir)
    }
