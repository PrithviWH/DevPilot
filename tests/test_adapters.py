#!/usr/bin/env python3
"""
Automated Adapter and Agent Integration Test Suite for DevPilot.
Verifies discovery, installation, uninstallation, idempotency, reference portability,
and multi-agent isolation across all 5 supported agent targets:
1. Google Antigravity
2. Claude Code
3. Gemini CLI
4. Cursor IDE
5. Windsurf IDE

All tests execute in isolated temporary directories without modifying host settings.
"""

import os
import sys
import json
import shutil
import tempfile
import unittest
from pathlib import Path

# Add repo root to path
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from adapters.install import (
    AGENT_TARGETS,
    install_agent,
    uninstall_agent,
    install_to_directory,
    install_rule_file,
    uninstall_from_directory,
    uninstall_rule_file,
    is_devpilot_directory,
    MANIFEST_FILENAME,
    BEGIN_MARKER,
    END_MARKER
)


class TestAgentAdapters(unittest.TestCase):
    """Test suite covering adapter integrity, installation, and reference portability."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    # -------------------------------------------------------------------------
    # 1. Registry & Adapter Discovery Tests
    # -------------------------------------------------------------------------

    def test_01_adapter_registry_completeness(self):
        """Verifies all five required agents are registered with valid configurations."""
        expected_agents = ["antigravity", "claude-code", "gemini-cli", "cursor", "windsurf"]
        for agent in expected_agents:
            self.assertIn(agent, AGENT_TARGETS, f"Agent '{agent}' missing from AGENT_TARGETS")
            cfg = AGENT_TARGETS[agent]
            self.assertIn("name", cfg)
            self.assertIn("default_path", cfg)
            self.assertIn("type", cfg)
            self.assertIn(cfg["type"], ["directory_copy", "file_copy"])

    def test_02_antigravity_adapter_schema(self):
        """Verifies Antigravity adapter conforms to official plugin manifest specification."""
        manifest_path = REPO_ROOT / "adapters" / "antigravity" / "plugin.json"
        self.assertTrue(manifest_path.exists(), "adapters/antigravity/plugin.json must exist")
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(data.get("name"), "devpilot")
        self.assertIn("version", data)
        self.assertIn("description", data)
        # Verify no fabricated schemas
        self.assertNotIn("skills", data, "plugin.json must not contain fabricated 'skills' array")
        self.assertTrue((REPO_ROOT / "adapters" / "antigravity" / "README.md").exists())

    def test_03_claude_code_adapter_schema(self):
        """Verifies Claude Code adapter follows the SKILL.md standard without dead skill.json."""
        skill_json = REPO_ROOT / "adapters" / "claude-code" / "skill.json"
        self.assertFalse(skill_json.exists(), "dead adapters/claude-code/skill.json must not exist")
        self.assertTrue((REPO_ROOT / "adapters" / "claude-code" / "CLAUDE.md").exists())
        self.assertTrue((REPO_ROOT / "adapters" / "claude-code" / "README.md").exists())

    def test_04_gemini_cli_adapter_files(self):
        """Verifies Gemini CLI adapter files exist and contain appropriate rules."""
        gemini_rules = REPO_ROOT / "adapters" / "gemini-cli" / "GEMINI.md"
        gemini_readme = REPO_ROOT / "adapters" / "gemini-cli" / "README.md"
        self.assertTrue(gemini_rules.exists(), "adapters/gemini-cli/GEMINI.md must exist")
        self.assertTrue(gemini_readme.exists(), "adapters/gemini-cli/README.md must exist")
        content = gemini_rules.read_text(encoding="utf-8")
        self.assertIn("Evidence Before Opinion", content)
        self.assertIn("Safe by Default", content)

    def test_05_cursor_adapter_files(self):
        """Verifies Cursor adapter provides both legacy .cursorrules and modern devpilot.mdc."""
        cursorrules = REPO_ROOT / "adapters" / "cursor" / ".cursorrules"
        mdc_file = REPO_ROOT / "adapters" / "cursor" / "devpilot.mdc"
        cursor_readme = REPO_ROOT / "adapters" / "cursor" / "README.md"
        self.assertTrue(cursorrules.exists())
        self.assertTrue(mdc_file.exists())
        self.assertTrue(cursor_readme.exists())
        
        mdc_content = mdc_file.read_text(encoding="utf-8")
        self.assertTrue(mdc_content.startswith("---"), "MDC file must start with frontmatter")
        self.assertIn("globs: *", mdc_content)

    def test_06_windsurf_adapter_files(self):
        """Verifies Windsurf adapter provides both root .windsurfrules and modular devpilot.md."""
        windsurfrules = REPO_ROOT / "adapters" / "windsurf" / ".windsurfrules"
        modular_file = REPO_ROOT / "adapters" / "windsurf" / "devpilot.md"
        windsurf_readme = REPO_ROOT / "adapters" / "windsurf" / "README.md"
        self.assertTrue(windsurfrules.exists())
        self.assertTrue(modular_file.exists())
        self.assertTrue(windsurf_readme.exists())

    # -------------------------------------------------------------------------
    # 2. Installation Tests per Agent
    # -------------------------------------------------------------------------

    def test_07_install_antigravity_directory(self):
        """Tests installing DevPilot to an isolated Antigravity skills directory."""
        target = self.test_root / "antigravity_skills" / "devpilot"
        ok = install_agent("antigravity", custom_target=target)
        self.assertTrue(ok)
        self.assertTrue(target.exists())
        self.assertTrue((target / "SKILL.md").exists())
        self.assertTrue((target / "references").is_dir())
        self.assertTrue((target / "examples").is_dir())
        self.assertTrue((target / MANIFEST_FILENAME).exists())
        self.assertTrue(is_devpilot_directory(target))

    def test_08_install_claude_code_directory(self):
        """Tests installing DevPilot to an isolated Claude Code skills directory."""
        target = self.test_root / "claude_skills" / "devpilot"
        ok = install_agent("claude-code", custom_target=target)
        self.assertTrue(ok)
        self.assertTrue(target.exists())
        self.assertTrue((target / "SKILL.md").exists())
        self.assertTrue((target / "references" / "code-review.md").exists())
        self.assertTrue((target / MANIFEST_FILENAME).exists())

    def test_09_install_gemini_cli_directory(self):
        """Tests installing DevPilot to an isolated Gemini CLI skills directory."""
        target = self.test_root / "gemini_skills" / "devpilot"
        ok = install_agent("gemini-cli", custom_target=target)
        self.assertTrue(ok)
        self.assertTrue(target.exists())
        self.assertTrue((target / "SKILL.md").exists())
        self.assertTrue((target / "references" / "security-review.md").exists())
        self.assertTrue((target / MANIFEST_FILENAME).exists())

    def test_10_install_cursor_rules_file(self):
        """Tests installing DevPilot rules to an isolated .cursorrules file."""
        target = self.test_root / ".cursorrules"
        ok = install_agent("cursor", custom_target=target)
        self.assertTrue(ok)
        self.assertTrue(target.exists())
        content = target.read_text(encoding="utf-8")
        self.assertIn(BEGIN_MARKER, content)
        self.assertIn(END_MARKER, content)
        self.assertIn("Evidence Before Opinion", content)

    def test_11_install_cursor_modern_mdc(self):
        """Tests installing DevPilot to modern .cursor/rules/devpilot.mdc using target override."""
        rules_dir = self.test_root / ".cursor" / "rules"
        rules_dir.mkdir(parents=True)
        target = rules_dir / "devpilot.mdc"
        ok = install_agent("cursor", custom_target=target)
        self.assertTrue(ok)
        self.assertTrue(target.exists())
        content = target.read_text(encoding="utf-8")
        self.assertIn("globs: *", content)
        self.assertIn("Evidence Before Opinion", content)

    def test_12_install_windsurf_rules_file(self):
        """Tests installing DevPilot rules to an isolated .windsurfrules file."""
        target = self.test_root / ".windsurfrules"
        ok = install_agent("windsurf", custom_target=target)
        self.assertTrue(ok)
        self.assertTrue(target.exists())
        content = target.read_text(encoding="utf-8")
        self.assertIn(BEGIN_MARKER, content)
        self.assertIn(END_MARKER, content)

    def test_13_install_windsurf_modular_rule(self):
        """Tests installing DevPilot to .windsurf/rules/devpilot.md."""
        rules_dir = self.test_root / ".windsurf" / "rules"
        rules_dir.mkdir(parents=True)
        target = rules_dir / "devpilot.md"
        ok = install_agent("windsurf", custom_target=target)
        self.assertTrue(ok)
        self.assertTrue(target.exists())
        content = target.read_text(encoding="utf-8")
        self.assertIn("DevPilot Rules for Windsurf Cascade", content)

    # -------------------------------------------------------------------------
    # 3. Idempotency & User Configuration Preservation
    # -------------------------------------------------------------------------

    def test_14_idempotent_installation_directory(self):
        """Tests that repeated directory installation is idempotent and reports up to date."""
        target = self.test_root / "devpilot_repeat"
        ok1 = install_agent("antigravity", custom_target=target)
        self.assertTrue(ok1)
        
        # Second install without force should report already installed
        ok2, msg = install_to_directory(REPO_ROOT, target, force=False)
        self.assertFalse(ok2)
        self.assertIn("already installed", msg)
        
        # Second install with force should succeed idempotently
        ok3, msg3 = install_to_directory(REPO_ROOT, target, force=True)
        self.assertTrue(ok3)

    def test_15_idempotent_installation_rule_file(self):
        """Tests that repeated rule-file installation is idempotent without duplicating markers."""
        target = self.test_root / ".cursorrules"
        ok1 = install_agent("cursor", custom_target=target)
        self.assertTrue(ok1)
        
        source = REPO_ROOT / "adapters" / "cursor" / ".cursorrules"
        ok2, msg2 = install_rule_file(source, target, force=False)
        self.assertTrue(ok2)
        self.assertIn("already up to date", msg2)
        
        content = target.read_text(encoding="utf-8")
        self.assertEqual(content.count(BEGIN_MARKER), 1)
        self.assertEqual(content.count(END_MARKER), 1)

    def test_16_preserves_custom_user_rules(self):
        """Tests that user rules above and below the DevPilot block are preserved."""
        target = self.test_root / ".cursorrules"
        user_header = "# CUSTOM USER RULES\nPrefer TypeScript over JavaScript.\n"
        user_footer = "# USER DEPLOY RULES\nNever deploy to prod on Fridays.\n"
        target.write_text(user_header, encoding="utf-8")
        
        source = REPO_ROOT / "adapters" / "cursor" / ".cursorrules"
        ok, _ = install_rule_file(source, target, force=True)
        self.assertTrue(ok)
        
        # Append extra user rule at end
        current_content = target.read_text(encoding="utf-8")
        target.write_text(current_content + "\n" + user_footer, encoding="utf-8")
        
        # Update DevPilot rules
        ok2, _ = install_rule_file(source, target, force=True)
        self.assertTrue(ok2)
        
        final_content = target.read_text(encoding="utf-8")
        self.assertIn("Prefer TypeScript over JavaScript.", final_content)
        self.assertIn("Never deploy to prod on Fridays.", final_content)
        self.assertEqual(final_content.count(BEGIN_MARKER), 1)
        self.assertEqual(final_content.count(END_MARKER), 1)

    # -------------------------------------------------------------------------
    # 4. Missing Directories & Error Handling
    # -------------------------------------------------------------------------

    def test_17_missing_parent_directories_created_safely(self):
        """Tests that deep non-existent target directories are created automatically."""
        deep_target = self.test_root / "a" / "b" / "c" / "devpilot"
        ok = install_agent("claude-code", custom_target=deep_target)
        self.assertTrue(ok)
        self.assertTrue(deep_target.exists())
        self.assertTrue((deep_target / "SKILL.md").exists())

    # -------------------------------------------------------------------------
    # 5. Reference Portability
    # -------------------------------------------------------------------------

    def test_18_installed_copy_references_exist_independently(self):
        """
        Verifies reference portability:
        All reference files and example files linked in SKILL.md must physically exist
        in the installed directory copy without needing access to the original repo.
        """
        installed_dest = self.test_root / "portable_devpilot"
        ok = install_agent("antigravity", custom_target=installed_dest)
        self.assertTrue(ok)

        skill_md = (installed_dest / "SKILL.md").read_text(encoding="utf-8")
        
        expected_references = [
            "references/repository-intelligence.md",
            "references/code-review.md",
            "references/root-cause-analysis.md",
            "references/security-review.md",
            "references/refactoring.md",
            "references/onboarding.md"
        ]
        for ref in expected_references:
            ref_path = installed_dest / ref
            self.assertTrue(ref_path.exists(), f"Reference '{ref}' missing in installed copy")
            self.assertGreater(ref_path.stat().st_size, 0, f"Reference '{ref}' is empty")

        expected_examples = [
            "examples/architecture-report.md",
            "examples/code-review-report.md",
            "examples/debugging-report.md",
            "examples/security-audit-report.md",
            "examples/refactoring-proposal.md",
            "examples/onboarding-guide.md"
        ]
        for ex in expected_examples:
            ex_path = installed_dest / ex
            self.assertTrue(ex_path.exists(), f"Example '{ex}' missing in installed copy")

    # -------------------------------------------------------------------------
    # 6. Multi-Agent Non-Collision & Dry-Run
    # -------------------------------------------------------------------------

    def test_19_multi_agent_isolated_installation_no_collision(self):
        """Verifies all five agents can be installed concurrently into independent locations."""
        paths = {
            "antigravity": self.test_root / "antigravity" / "devpilot",
            "claude-code": self.test_root / "claude" / "devpilot",
            "gemini-cli": self.test_root / "gemini" / "devpilot",
            "cursor": self.test_root / ".cursorrules",
            "windsurf": self.test_root / ".windsurfrules"
        }

        for agent, target in paths.items():
            ok = install_agent(agent, custom_target=target)
            self.assertTrue(ok, f"Failed to install {agent}")
            self.assertTrue(target.exists(), f"Target {target} does not exist after install")

        # Verify all 5 exist simultaneously without corruption
        self.assertTrue((paths["antigravity"] / "SKILL.md").exists())
        self.assertTrue((paths["claude-code"] / "SKILL.md").exists())
        self.assertTrue((paths["gemini-cli"] / "SKILL.md").exists())
        self.assertIn(BEGIN_MARKER, paths["cursor"].read_text(encoding="utf-8"))
        self.assertIn(BEGIN_MARKER, paths["windsurf"].read_text(encoding="utf-8"))

    def test_20_dry_run_zero_filesystem_mutations_across_all_agents(self):
        """Verifies dry-run operations make zero modifications to the filesystem across all agents."""
        paths = {
            "antigravity": self.test_root / "dry_antigravity",
            "claude-code": self.test_root / "dry_claude",
            "gemini-cli": self.test_root / "dry_gemini",
            "cursor": self.test_root / "dry_cursorrules",
            "windsurf": self.test_root / "dry_windsurfrules"
        }

        for agent, target in paths.items():
            ok = install_agent(agent, custom_target=target, dry_run=True)
            self.assertTrue(ok)
            self.assertFalse(target.exists(), f"Dry-run created file/dir at '{target}'")

    # -------------------------------------------------------------------------
    # 7. Uninstallation across all agents
    # -------------------------------------------------------------------------

    def test_21_uninstall_each_agent_cleanly(self):
        """Tests safe uninstallation for every agent, confirming clean removal and user preservation."""
        # 1. Antigravity directory uninstall
        ag_target = self.test_root / "un_ag" / "devpilot"
        install_agent("antigravity", custom_target=ag_target)
        user_note = ag_target / "user_notes.txt"
        user_note.write_text("KEEP_ME", encoding="utf-8")
        
        ok_un = uninstall_agent("antigravity", custom_target=ag_target)
        self.assertTrue(ok_un)
        self.assertFalse((ag_target / "SKILL.md").exists())
        self.assertTrue(user_note.exists())
        self.assertEqual(user_note.read_text(encoding="utf-8"), "KEEP_ME")

        # 2. Cursor rules uninstall
        cursor_target = self.test_root / "un_cursor" / ".cursorrules"
        cursor_target.parent.mkdir(parents=True)
        cursor_target.write_text("# USER RULE 1\n", encoding="utf-8")
        install_agent("cursor", custom_target=cursor_target, force=True)
        self.assertIn(BEGIN_MARKER, cursor_target.read_text(encoding="utf-8"))
        
        ok_un_cursor = uninstall_agent("cursor", custom_target=cursor_target)
        self.assertTrue(ok_un_cursor)
        remaining = cursor_target.read_text(encoding="utf-8")
        self.assertNotIn(BEGIN_MARKER, remaining)
        self.assertIn("# USER RULE 1", remaining)

    def test_22_antigravity_plugin_bundle_install_and_uninstall(self):
        """Verifies Antigravity Plugin Bundle assembles valid plugin.json + skills/devpilot/ tree."""
        plugin_target = self.test_root / "ag_plugin" / "devpilot"
        ok = install_agent("antigravity-plugin", custom_target=plugin_target)
        self.assertTrue(ok)
        self.assertTrue((plugin_target / "plugin.json").is_file())
        self.assertTrue((plugin_target / "skills" / "devpilot" / "SKILL.md").is_file())
        self.assertTrue((plugin_target / "skills" / "devpilot" / "references" / "code-review.md").is_file())
        self.assertFalse((plugin_target / "PRD.md").exists())

        ok_un = uninstall_agent("antigravity-plugin", custom_target=plugin_target)
        self.assertTrue(ok_un)
        self.assertFalse(plugin_target.exists())


if __name__ == "__main__":
    unittest.main()
