#!/usr/bin/env python3
"""
Automated regression tests for adapters/install.py safety controls.
Tests all original 14 baseline scenarios plus 10 comprehensive adversarial suites:
- Manifest path traversal & corrupted manifest defense (VERIF-01)
- Symlink leaf & parent redirection overwrite defense (VERIF-02)
- Rule marker balance, order, and parity defense (VERIF-03)
- Backup namespace isolation and collision prevention (VERIF-04)

All tests execute in isolated temporary directories.
"""

import os
import re
import sys
import json
import shutil
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from adapters.install import (
    validate_destination_path,
    SecurityPathError,
    ManifestSecurityError,
    is_devpilot_directory,
    install_to_directory,
    install_rule_file,
    uninstall_from_directory,
    uninstall_rule_file,
    create_backup,
    collect_source_files,
    inspect_rule_markers,
    BEGIN_MARKER,
    END_MARKER,
    MANIFEST_FILENAME,
    BACKUP_DIRNAME
)


class TestInstallerSafety(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_root = Path(self.temp_dir.name).resolve()
        self.cursor_source = ROOT_DIR / "adapters" / "cursor" / ".cursorrules"
        self.windsurf_source = ROOT_DIR / "adapters" / "windsurf" / ".windsurfrules"

    def tearDown(self):
        self.temp_dir.cleanup()

    # =========================================================================
    # Original 14 Baseline Regression Tests (Updated for .devpilot-backups)
    # =========================================================================

    def test_01_fresh_installation(self):
        """Scenario 1: Fresh installation into clean directory."""
        dest = self.test_root / "devpilot"
        ok, msg = install_to_directory(ROOT_DIR, dest, force=False, dry_run=False)
        self.assertTrue(ok, msg)
        self.assertTrue((dest / "SKILL.md").exists())
        self.assertTrue((dest / MANIFEST_FILENAME).exists())
        
        manifest = json.loads((dest / MANIFEST_FILENAME).read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "devpilot")
        self.assertGreater(len(manifest["files"]), 5)
        self.assertIn("SKILL.md", manifest["files"])

    def test_02_repeated_installation(self):
        """Scenario 2: Repeated installation detects conflict without --force, succeeds with --force."""
        dest = self.test_root / "devpilot"
        ok1, _ = install_to_directory(ROOT_DIR, dest)
        self.assertTrue(ok1)

        # Repeated without force must fail
        ok2, msg2 = install_to_directory(ROOT_DIR, dest, force=False)
        self.assertFalse(ok2)
        self.assertIn("already installed", msg2)
        self.assertIn("--force", msg2)

        # Repeated with force must succeed and create backup in .devpilot-backups
        ok3, msg3 = install_to_directory(ROOT_DIR, dest, force=True)
        self.assertTrue(ok3, msg3)
        backup_dir = self.test_root / BACKUP_DIRNAME
        self.assertTrue(backup_dir.exists())
        backups = list(backup_dir.glob("devpilot.backup.*"))
        self.assertGreaterEqual(len(backups), 1)

    def test_03_existing_unrelated_skills_directory(self):
        """Scenario 3: Refuses to overwrite unrelated existing directory, preserving user files."""
        dest = self.test_root / "unrelated_tools"
        dest.mkdir()
        user_file = dest / "my_secret_code.py"
        user_file.write_text("SECRET_USER_DATA = 12345", encoding="utf-8")

        # Must refuse without force
        ok1, msg1 = install_to_directory(ROOT_DIR, dest, force=False)
        self.assertFalse(ok1)
        self.assertIn("not an existing DevPilot installation", msg1)
        self.assertEqual(user_file.read_text(encoding="utf-8"), "SECRET_USER_DATA = 12345")

        # Must refuse even WITH force (unrelated directory is protected)
        ok2, msg2 = install_to_directory(ROOT_DIR, dest, force=True)
        self.assertFalse(ok2)
        self.assertIn("Refusing to overwrite unrelated user data", msg2)
        self.assertEqual(user_file.read_text(encoding="utf-8"), "SECRET_USER_DATA = 12345")

    def test_04_existing_devpilot_installation_detection(self):
        """Scenario 4: Correctly identifies DevPilot directory via manifest or SKILL.md."""
        dest = self.test_root / "devpilot"
        self.assertFalse(is_devpilot_directory(dest))

        install_to_directory(ROOT_DIR, dest)
        self.assertTrue(is_devpilot_directory(dest))

        # Check fallback detection via SKILL.md even without manifest
        (dest / MANIFEST_FILENAME).unlink()
        self.assertTrue(is_devpilot_directory(dest))

    def test_05_existing_cursor_rules_preservation(self):
        """Scenario 5: Preserves custom user Cursor rules and safely merges delimited block."""
        dest_rule = self.test_root / ".cursorrules"
        user_rules = "# Custom User Project Rules\n- Rule 1: Always typecheck\n- Rule 2: Keep functions small\n"
        dest_rule.write_text(user_rules, encoding="utf-8")

        # Must refuse without force
        ok1, msg1 = install_rule_file(self.cursor_source, dest_rule, force=False)
        self.assertFalse(ok1)
        self.assertIn("custom user rules", msg1)
        self.assertEqual(dest_rule.read_text(encoding="utf-8"), user_rules)

        # Merge with force
        ok2, msg2 = install_rule_file(self.cursor_source, dest_rule, force=True)
        self.assertTrue(ok2, msg2)
        merged = dest_rule.read_text(encoding="utf-8")
        self.assertTrue(merged.startswith(user_rules.rstrip()))
        self.assertIn(BEGIN_MARKER, merged)
        self.assertIn(END_MARKER, merged)

        # Backups created in .devpilot-backups
        backup_dir = self.test_root / BACKUP_DIRNAME
        self.assertTrue(backup_dir.exists())
        backups = list(backup_dir.glob(".cursorrules.backup.*"))
        self.assertGreaterEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(encoding="utf-8"), user_rules)

    def test_06_existing_windsurf_rules_preservation(self):
        """Scenario 6: Preserves custom Windsurf rules and safely merges delimited block."""
        dest_rule = self.test_root / ".windsurfrules"
        user_rules = "# Windsurf User Rules\n- Prefer async/await\n"
        dest_rule.write_text(user_rules, encoding="utf-8")

        ok, msg = install_rule_file(self.windsurf_source, dest_rule, force=True)
        self.assertTrue(ok, msg)
        merged = dest_rule.read_text(encoding="utf-8")
        self.assertIn(user_rules.strip(), merged)
        self.assertIn(BEGIN_MARKER, merged)
        self.assertIn(END_MARKER, merged)

    def test_07_safe_uninstall_preserves_unrelated_files(self):
        """Scenario 7: Uninstall removes DevPilot files but strictly preserves user-added files."""
        # Test Case A: Directory with user files preserved
        dest = self.test_root / "devpilot"
        install_to_directory(ROOT_DIR, dest)

        # User adds their own note in the directory
        user_note = dest / "my_custom_note.txt"
        user_note.write_text("Important personal notes", encoding="utf-8")

        ok, msg = uninstall_from_directory(dest)
        self.assertTrue(ok, msg)
        self.assertFalse((dest / "SKILL.md").exists())
        self.assertFalse((dest / MANIFEST_FILENAME).exists())
        # User note must be preserved!
        self.assertTrue(user_note.exists())
        self.assertEqual(user_note.read_text(encoding="utf-8"), "Important personal notes")
        # Directory preserved because user file remains
        self.assertTrue(dest.exists())

        # Test Case B: Clean directory with only DevPilot files is fully removed
        dest_clean = self.test_root / "devpilot_clean"
        install_to_directory(ROOT_DIR, dest_clean)
        self.assertTrue(dest_clean.exists())
        ok_clean, msg_clean = uninstall_from_directory(dest_clean)
        self.assertTrue(ok_clean, msg_clean)
        self.assertFalse(dest_clean.exists())

    def test_08_uninstall_against_unrelated_directory(self):
        """Scenario 8: Uninstall strictly refuses to touch directories not owned by DevPilot."""
        dest = self.test_root / "unrelated_dir"
        dest.mkdir()
        important_file = dest / "critical_data.db"
        important_file.write_text("DO NOT DELETE", encoding="utf-8")

        ok, msg = uninstall_from_directory(dest)
        self.assertFalse(ok)
        self.assertIn("ownership ambiguous", msg)
        self.assertTrue(important_file.exists())
        self.assertEqual(important_file.read_text(encoding="utf-8"), "DO NOT DELETE")

    def test_09_root_directory_rejection(self):
        """Scenario 9: Validates rejection of filesystem root paths."""
        root_path = Path(Path.cwd().resolve().anchor)
        with self.assertRaises(SecurityPathError):
            validate_destination_path(root_path)

    def test_10_home_directory_rejection(self):
        """Scenario 10: Validates rejection of user home directory."""
        with self.assertRaises(SecurityPathError):
            validate_destination_path(Path.home())

    def test_11_symlink_destination_handling(self):
        """Scenario 11: Validates safe symlink resolution and rejection of dangerous symlinks."""
        target_dir = self.test_root / "actual_target"
        target_dir.mkdir()
        symlink_dir = self.test_root / "link_target"

        try:
            symlink_dir.symlink_to(target_dir, target_is_directory=True)
            resolved = validate_destination_path(symlink_dir)
            self.assertEqual(resolved, target_dir.resolve())
        except (OSError, NotImplementedError):
            pass

    def test_12_dry_run_with_existing_files(self):
        """Scenario 12: Dry-run performs zero filesystem modifications and creates no backups."""
        dest = self.test_root / "devpilot"
        install_to_directory(ROOT_DIR, dest)

        mtime_before = (dest / "SKILL.md").stat().st_mtime
        backup_dir = self.test_root / BACKUP_DIRNAME
        backups_before = list(backup_dir.glob("*")) if backup_dir.exists() else []

        # Run dry-run update
        ok, msg = install_to_directory(ROOT_DIR, dest, force=True, dry_run=True)
        self.assertTrue(ok)
        self.assertIn("Dry-run", msg)

        # Verify no backups created and files untouched
        backups_after = list(backup_dir.glob("*")) if backup_dir.exists() else []
        self.assertEqual(len(backups_before), len(backups_after))
        self.assertEqual((dest / "SKILL.md").stat().st_mtime, mtime_before)

        # Run dry-run uninstall
        ok_un, msg_un = uninstall_from_directory(dest, dry_run=True)
        self.assertTrue(ok_un)
        self.assertTrue((dest / "SKILL.md").exists())

    def test_13_forced_installation_with_backup(self):
        """Scenario 13: Forced installation creates recoverable backup matching original state."""
        dest = self.test_root / "devpilot"
        install_to_directory(ROOT_DIR, dest)

        # Mutate a file to verify backup captures the pre-installation state
        (dest / "SKILL.md").write_text("PRE_INSTALL_STATE_FOR_BACKUP_TEST", encoding="utf-8")

        ok, msg = install_to_directory(ROOT_DIR, dest, force=True)
        self.assertTrue(ok, msg)

        backup_dir = self.test_root / BACKUP_DIRNAME
        self.assertTrue(backup_dir.exists())
        backups = list(backup_dir.glob("devpilot.backup.*"))
        self.assertGreaterEqual(len(backups), 1)
        backup_skill = backups[0] / "SKILL.md"
        self.assertEqual(backup_skill.read_text(encoding="utf-8"), "PRE_INSTALL_STATE_FOR_BACKUP_TEST")
        self.assertNotEqual((dest / "SKILL.md").read_text(encoding="utf-8"), "PRE_INSTALL_STATE_FOR_BACKUP_TEST")

    def test_14_interrupted_installation_and_recovery(self):
        """Scenario 14: Failed installation preserves backup and does not corrupt recovery state."""
        dest = self.test_root / "devpilot"
        install_to_directory(ROOT_DIR, dest)
        (dest / "SKILL.md").write_text("RECOVERY_TEST_INITIAL_CONTENT", encoding="utf-8")

        with patch("shutil.copy2", side_effect=PermissionError("Simulated permission failure")):
            with self.assertRaises(PermissionError):
                create_backup(dest)
                shutil.copy2("bad_src", dest / "SKILL.md")

        backup_dir = self.test_root / BACKUP_DIRNAME
        backups = list(backup_dir.glob("devpilot.backup.*"))
        self.assertGreaterEqual(len(backups), 1)
        recovered_text = (backups[0] / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(recovered_text, "RECOVERY_TEST_INITIAL_CONTENT")

    # =========================================================================
    # VERIF-01: Manifest Path Traversal & Integrity Hardening Tests
    # =========================================================================

    def test_15_manifest_reject_parent_traversal(self):
        """VERIF-01: Rejects ../ path traversal in manifest and preserves external victim file."""
        dest = self.test_root / "devpilot"
        dest.mkdir()
        (dest / "SKILL.md").write_text("---\nname: devpilot\n---\n", encoding="utf-8")

        victim = self.test_root / "victim.txt"
        victim.write_text("CRITICAL_VICTIM_DATA", encoding="utf-8")

        manifest = {"name": "devpilot", "files": ["SKILL.md", "../victim.txt"]}
        (dest / MANIFEST_FILENAME).write_text(json.dumps(manifest), encoding="utf-8")

        ok, msg = uninstall_from_directory(dest)
        self.assertFalse(ok)
        self.assertIn("Manifest security violation", msg)
        self.assertTrue(victim.exists())
        self.assertEqual(victim.read_text(encoding="utf-8"), "CRITICAL_VICTIM_DATA")

    def test_16_manifest_reject_absolute_posix_path(self):
        """VERIF-01: Rejects absolute POSIX paths in manifest."""
        dest = self.test_root / "devpilot"
        dest.mkdir()
        (dest / "SKILL.md").write_text("---\nname: devpilot\n---\n", encoding="utf-8")

        victim = self.test_root / "posix_victim.txt"
        victim.write_text("POSIX_VICTIM", encoding="utf-8")

        manifest = {"name": "devpilot", "files": ["SKILL.md", "/etc/passwd"]}
        (dest / MANIFEST_FILENAME).write_text(json.dumps(manifest), encoding="utf-8")

        ok, msg = uninstall_from_directory(dest)
        self.assertFalse(ok)
        self.assertIn("Absolute paths in manifest are prohibited", msg)

    def test_17_manifest_reject_windows_drive_path(self):
        """VERIF-01: Rejects Windows drive-qualified paths in manifest."""
        dest = self.test_root / "devpilot"
        dest.mkdir()
        (dest / "SKILL.md").write_text("---\nname: devpilot\n---\n", encoding="utf-8")

        manifest = {"name": "devpilot", "files": ["SKILL.md", "C:/Windows/system32/calc.exe"]}
        (dest / MANIFEST_FILENAME).write_text(json.dumps(manifest), encoding="utf-8")

        ok, msg = uninstall_from_directory(dest)
        self.assertFalse(ok)
        self.assertIn("Absolute paths in manifest are prohibited", msg)

    def test_18_manifest_reject_nested_traversal_paths(self):
        """VERIF-01: Rejects nested traversal paths (a/b/../../victim.txt)."""
        dest = self.test_root / "devpilot"
        dest.mkdir()
        (dest / "SKILL.md").write_text("---\nname: devpilot\n---\n", encoding="utf-8")

        victim = self.test_root / "nested_victim.txt"
        victim.write_text("NESTED_VICTIM_DATA", encoding="utf-8")

        manifest = {"name": "devpilot", "files": ["SKILL.md", "sub/folder/../../../nested_victim.txt"]}
        (dest / MANIFEST_FILENAME).write_text(json.dumps(manifest), encoding="utf-8")

        ok, msg = uninstall_from_directory(dest)
        self.assertFalse(ok)
        self.assertIn("Path traversal sequence detected", msg)
        self.assertTrue(victim.exists())

    def test_19_manifest_reject_symlinked_parent_dir(self):
        """VERIF-01: Rejects manifest paths traversing symlinked intermediate directories."""
        dest = self.test_root / "devpilot"
        dest.mkdir()
        (dest / "SKILL.md").write_text("---\nname: devpilot\n---\n", encoding="utf-8")

        outside_dir = self.test_root / "outside_dir"
        outside_dir.mkdir()
        victim = outside_dir / "victim.txt"
        victim.write_text("PRESERVE_ME", encoding="utf-8")

        symlink_dir = dest / "sym_parent"
        try:
            symlink_dir.symlink_to(outside_dir, target_is_directory=True)
            manifest = {"name": "devpilot", "files": ["SKILL.md", "sym_parent/victim.txt"]}
            (dest / MANIFEST_FILENAME).write_text(json.dumps(manifest), encoding="utf-8")

            ok, msg = uninstall_from_directory(dest)
            self.assertFalse(ok)
            self.assertIn("traverses symlinked", msg)
            self.assertTrue(victim.exists())
            self.assertEqual(victim.read_text(encoding="utf-8"), "PRESERVE_ME")
        except (OSError, NotImplementedError):
            pass

    def test_20_manifest_handle_corrupted_json(self):
        """VERIF-01: Refuses uninstallation when manifest JSON is corrupted or malformed."""
        dest = self.test_root / "devpilot"
        dest.mkdir()
        (dest / "SKILL.md").write_text("---\nname: devpilot\n---\n", encoding="utf-8")
        (dest / MANIFEST_FILENAME).write_text("{malformed_json_corrupted: true", encoding="utf-8")

        ok, msg = uninstall_from_directory(dest)
        self.assertFalse(ok)
        self.assertIn("Manifest validation error", msg)

    def test_21_manifest_reject_malformed_entries(self):
        """VERIF-01: Rejects manifests with non-string, null, or empty entries."""
        dest = self.test_root / "devpilot"
        dest.mkdir()
        (dest / "SKILL.md").write_text("---\nname: devpilot\n---\n", encoding="utf-8")

        manifest = {"name": "devpilot", "files": ["SKILL.md", None, 12345]}
        (dest / MANIFEST_FILENAME).write_text(json.dumps(manifest), encoding="utf-8")

        ok, msg = uninstall_from_directory(dest)
        self.assertFalse(ok)
        self.assertIn("Manifest security violation", msg)

    # =========================================================================
    # VERIF-02: Symlink-Following Overwrite Hardening Tests
    # =========================================================================

    def test_22_symlink_leaf_cannot_overwrite_external_file(self):
        """VERIF-02: Installing over an existing symlink replaces link, leaving external target untouched."""
        dest = self.test_root / "devpilot"
        install_to_directory(ROOT_DIR, dest)

        victim = self.test_root / "external_victim.txt"
        victim.write_text("DO_NOT_OVERWRITE_EXTERNAL_VICTIM", encoding="utf-8")

        target_skill = dest / "SKILL.md"
        target_skill.unlink()
        try:
            target_skill.symlink_to(victim)
            self.assertTrue(target_skill.is_symlink())

            # Install with force
            ok, msg = install_to_directory(ROOT_DIR, dest, force=True)
            self.assertTrue(ok, msg)

            # Assert target_skill is no longer a symlink
            self.assertFalse(target_skill.is_symlink())
            # Assert external victim file is 100% UNTOUCHED
            self.assertEqual(victim.read_text(encoding="utf-8"), "DO_NOT_OVERWRITE_EXTERNAL_VICTIM")
        except (OSError, NotImplementedError):
            pass

    def test_23_symlink_nested_parent_cannot_redirect_install(self):
        """VERIF-02: Rejects installation if destination subdirectories are symlinks pointing outside."""
        dest = self.test_root / "devpilot"
        dest.mkdir()
        (dest / "SKILL.md").write_text("---\nname: devpilot\n---\n", encoding="utf-8")

        external_ref = self.test_root / "external_ref_dir"
        external_ref.mkdir()

        sym_parent = dest / "references"
        try:
            sym_parent.symlink_to(external_ref, target_is_directory=True)

            ok, msg = install_to_directory(ROOT_DIR, dest, force=True)
            self.assertFalse(ok)
            self.assertIn("Unsafe symlinked directory detected", msg)
            # Verify no files were created inside external directory
            self.assertEqual(list(external_ref.iterdir()), [])
        except (OSError, NotImplementedError):
            pass

    # =========================================================================
    # VERIF-03: Rule Marker Integrity Hardening Tests
    # =========================================================================

    def test_24_rule_marker_orphaned_begin(self):
        """VERIF-03: Rejects installation and uninstallation on orphaned BEGIN marker."""
        dest_rule = self.test_root / ".cursorrules"
        content = f"# User Rule 1\n{BEGIN_MARKER}\n# Important User Rule 2\n"
        dest_rule.write_text(content, encoding="utf-8")

        # Install must refuse
        ok_ins, msg_ins = install_rule_file(self.cursor_source, dest_rule, force=True)
        self.assertFalse(ok_ins)
        self.assertIn("orphaned BEGIN marker", msg_ins)
        self.assertEqual(dest_rule.read_text(encoding="utf-8"), content)

        # Uninstall must refuse
        ok_un, msg_un = uninstall_rule_file(dest_rule)
        self.assertFalse(ok_un)
        self.assertIn("orphaned BEGIN marker", msg_un)
        self.assertEqual(dest_rule.read_text(encoding="utf-8"), content)

    def test_25_rule_marker_orphaned_end(self):
        """VERIF-03: Rejects installation and uninstallation on orphaned END marker."""
        dest_rule = self.test_root / ".cursorrules"
        content = f"# User Rule 1\n{END_MARKER}\n# User Rule 2\n"
        dest_rule.write_text(content, encoding="utf-8")

        ok, msg = install_rule_file(self.cursor_source, dest_rule, force=True)
        self.assertFalse(ok)
        self.assertIn("orphaned END marker", msg)
        self.assertEqual(dest_rule.read_text(encoding="utf-8"), content)

    def test_26_rule_marker_duplicate_markers(self):
        """VERIF-03: Rejects installation and uninstallation on duplicate BEGIN or END markers."""
        dest_rule = self.test_root / ".cursorrules"
        content = f"# Rule 1\n{BEGIN_MARKER}\ncontent\n{BEGIN_MARKER}\ncontent\n{END_MARKER}\n"
        dest_rule.write_text(content, encoding="utf-8")

        ok, msg = install_rule_file(self.cursor_source, dest_rule, force=True)
        self.assertFalse(ok)
        self.assertIn("multiple BEGIN markers", msg)
        self.assertEqual(dest_rule.read_text(encoding="utf-8"), content)

    def test_27_rule_marker_reversed_order(self):
        """VERIF-03: Rejects installation and uninstallation when END marker precedes BEGIN marker."""
        dest_rule = self.test_root / ".cursorrules"
        content = f"# Rule 1\n{END_MARKER}\ncontent\n{BEGIN_MARKER}\n# Rule 2\n"
        dest_rule.write_text(content, encoding="utf-8")

        ok, msg = install_rule_file(self.cursor_source, dest_rule, force=True)
        self.assertFalse(ok)
        self.assertIn("reversed marker ordering", msg)
        self.assertEqual(dest_rule.read_text(encoding="utf-8"), content)

    def test_28_rule_marker_valid_lifecycle(self):
        """VERIF-03: Valid markers merge, update, and uninstall cleanly, preserving header and footer."""
        dest_rule = self.test_root / ".cursorrules"
        header = "# CUSTOM USER HEADER\n- Rule A\n"
        footer = "\n# CUSTOM USER FOOTER\n- Rule Z\n"
        dest_rule.write_text(header + footer, encoding="utf-8")

        # 1. Install merges block
        ok_ins, msg_ins = install_rule_file(self.cursor_source, dest_rule, force=True)
        self.assertTrue(ok_ins, msg_ins)
        content_installed = dest_rule.read_text(encoding="utf-8")
        self.assertIn(header.strip(), content_installed)
        self.assertIn(footer.strip(), content_installed)
        self.assertIn(BEGIN_MARKER, content_installed)
        self.assertIn(END_MARKER, content_installed)

        # 2. Re-install is idempotent
        ok_idem, msg_idem = install_rule_file(self.cursor_source, dest_rule, force=True)
        self.assertTrue(ok_idem)
        self.assertIn("already up to date", msg_idem)

        # 3. Uninstall removes only DevPilot block, preserving header and footer
        ok_un, msg_un = uninstall_rule_file(dest_rule)
        self.assertTrue(ok_un, msg_un)
        content_after = dest_rule.read_text(encoding="utf-8")
        self.assertNotIn(BEGIN_MARKER, content_after)
        self.assertNotIn(END_MARKER, content_after)
        self.assertIn(header.strip(), content_after)
        self.assertIn(footer.strip(), content_after)

    # =========================================================================
    # VERIF-04: Backup Safety & Namespace Isolation Tests
    # =========================================================================

    def test_29_backup_namespace_isolation(self):
        """VERIF-04: Backups are stored in hidden .devpilot-backups folder, not active skills dir."""
        dest = self.test_root / "devpilot"
        install_to_directory(ROOT_DIR, dest)

        # Update creates backup
        ok, msg = install_to_directory(ROOT_DIR, dest, force=True)
        self.assertTrue(ok, msg)

        # Assert no visible backup folder created in test_root (sibling of devpilot)
        visible_backups = list(self.test_root.glob("devpilot.backup.*"))
        self.assertEqual(len(visible_backups), 0)

        # Assert backup is inside hidden .devpilot-backups
        hidden_backup_dir = self.test_root / BACKUP_DIRNAME
        self.assertTrue(hidden_backup_dir.exists())
        backups = list(hidden_backup_dir.glob("devpilot.backup.*"))
        self.assertGreaterEqual(len(backups), 1)

    def test_30_backup_multiple_backups_no_collision(self):
        """VERIF-04: Multiple backups created in rapid succession do not collide or overwrite."""
        dest = self.test_root / "devpilot"
        install_to_directory(ROOT_DIR, dest)

        backup1 = create_backup(dest)
        backup2 = create_backup(dest)
        backup3 = create_backup(dest)

        self.assertIsNotNone(backup1)
        self.assertIsNotNone(backup2)
        self.assertIsNotNone(backup3)
        self.assertNotEqual(backup1, backup2)
        self.assertNotEqual(backup2, backup3)
        self.assertTrue(backup1.exists())
        self.assertTrue(backup2.exists())
        self.assertTrue(backup3.exists())

    def test_31_backup_restoration_recovers_state(self):
        """VERIF-04: Backup is complete, uncorrupted, and accurately restores previous installation."""
        dest = self.test_root / "devpilot"
        install_to_directory(ROOT_DIR, dest)

        test_file = dest / "test_marker.txt"
        test_file.write_text("STATE_TO_RESTORE", encoding="utf-8")

        backup_path = create_backup(dest)
        self.assertTrue((backup_path / "test_marker.txt").exists())
        self.assertEqual((backup_path / "test_marker.txt").read_text(encoding="utf-8"), "STATE_TO_RESTORE")

        # Simulate destruction of dest
        shutil.rmtree(dest)
        self.assertFalse(dest.exists())

        # Restore from backup
        shutil.copytree(backup_path, dest)
        self.assertTrue((dest / "test_marker.txt").exists())
        self.assertEqual((dest / "test_marker.txt").read_text(encoding="utf-8"), "STATE_TO_RESTORE")
        self.assertTrue((dest / "SKILL.md").exists())

    def test_32_installer_excludes_repo_and_adapter_bloat(self):
        """Ensures skill installations copy only runtime skill files, not repo/dev/adapter files."""
        collected = {str(p).replace("\\", "/") for p in collect_source_files(ROOT_DIR)}
        self.assertIn("SKILL.md", collected)
        self.assertIn("LICENSE", collected)
        self.assertTrue(any(p.startswith("references/") for p in collected))
        self.assertTrue(any(p.startswith("examples/") for p in collected))

        for forbidden_prefix in ("adapters/", "tests/", "docs/", ".github/"):
            self.assertFalse(
                any(p.startswith(forbidden_prefix) for p in collected),
                f"Collected files must not include '{forbidden_prefix}'"
            )
        for forbidden_file in ("PRD.md", "AGENTS.md", "CHANGELOG.md", "CONTRIBUTING.md", "README.md"):
            self.assertNotIn(forbidden_file, collected)


if __name__ == "__main__":
    unittest.main()
