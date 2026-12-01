#!/usr/bin/env python3
"""
Cross-Platform Installer for DevPilot.
Installs DevPilot into compatible AI coding agent environments:
- Antigravity (~/.gemini/config/skills/devpilot or workspace)
- Claude Code (~/.claude/skills/devpilot or .claude/skills/devpilot)
- Gemini CLI (~/.gemini/skills/devpilot or .gemini/skills/devpilot)
- Cursor (.cursorrules / .cursor/rules/)
- Windsurf (.windsurfrules / .windsurf/rules/)

Features rigorous safety-by-default controls:
- Never deletes or overwrites existing user directories or files unconditionally.
- Verifies DevPilot ownership before updates or uninstallation.
- Preserves unrelated files and custom user rules.
- Creates timestamped backups in hidden backup directories before authorized replacements.
- Rejects dangerous destinations (root, home, cwd).
- Validates manifests against path traversal, symlink escapes, and corrupted entries.
- Prevents symlink-following overwrites via atomic file replacement.
- Rejects malformed or unbalanced rule markers to protect user rule content.
- Supports dry-run inspection without filesystem mutations.
"""

import os
import re
import sys
import json
import shutil
import argparse
import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Set, Any

ROOT_DIR = Path(__file__).resolve().parent.parent
USER_HOME = Path.home()

BEGIN_MARKER = "# >>> BEGIN DEVPILOT RULES >>>"
END_MARKER = "# <<< END DEVPILOT RULES <<<"

MANIFEST_FILENAME = ".devpilot-manifest.json"
BACKUP_DIRNAME = ".devpilot-backups"

SKILL_ROOT_FILES = ("SKILL.md", "LICENSE")
SKILL_CONTENT_DIRS = ("references", "examples")

EXCLUDE_PATTERNS = {
    ".git",
    "__pycache__",
    ".pytest_cache",
    "*.pyc",
    ".coverage",
    "htmlcov",
    "*.backup.*",
    "*.bak",
    "tests",
    ".github",
    ".DS_Store",
    "Thumbs.db",
    BACKUP_DIRNAME
}

AGENT_TARGETS = {
    "antigravity": {
        "name": "Google Antigravity",
        "default_path": USER_HOME / ".gemini" / "config" / "skills" / "devpilot",
        "type": "directory_copy"
    },
    "antigravity-plugin": {
        "name": "Google Antigravity (Plugin Bundle)",
        "default_path": USER_HOME / ".gemini" / "config" / "plugins" / "devpilot",
        "type": "plugin_bundle"
    },
    "claude-code": {
        "name": "Claude Code",
        "default_path": USER_HOME / ".claude" / "skills" / "devpilot",
        "type": "directory_copy"
    },
    "gemini-cli": {
        "name": "Gemini CLI",
        "default_path": USER_HOME / ".gemini" / "skills" / "devpilot",
        "type": "directory_copy"
    },
    "cursor": {
        "name": "Cursor IDE",
        "default_path": Path(".cursorrules"),
        "type": "file_copy",
        "source": ROOT_DIR / "adapters" / "cursor" / ".cursorrules"
    },
    "windsurf": {
        "name": "Windsurf IDE",
        "default_path": Path(".windsurfrules"),
        "type": "file_copy",
        "source": ROOT_DIR / "adapters" / "windsurf" / ".windsurfrules"
    }
}


class SecurityPathError(ValueError):
    """Raised when a target path resolves to a dangerous or prohibited system location."""
    pass


class ManifestSecurityError(ValueError):
    """Raised when a manifest contains untrusted, malformed, or escaping path entries."""
    pass


class RuleMarkerError(ValueError):
    """Raised when rule file markers are malformed, unbalanced, or reversed."""
    pass


def validate_destination_path(path: Path) -> Path:
    """
    Validates that path does not resolve to dangerous system locations:
    - Filesystem root (e.g. /, C:\\, etc.)
    - User home directory itself (~/)
    - Current working directory itself (.)
    Handles symlinks and normalizes paths across platforms.
    """
    if not str(path).strip():
        raise SecurityPathError("Target path cannot be empty.")

    resolved = path.resolve()

    # 1. Root check (cross-platform anchor check)
    if resolved == resolved.anchor or resolved.parent == resolved:
        raise SecurityPathError(f"Target path '{path}' resolves to filesystem root ('{resolved}'). Operation prohibited.")

    # 2. Home directory check
    user_home = Path.home().resolve()
    if resolved == user_home:
        raise SecurityPathError(f"Target path '{path}' resolves to user home directory ('{resolved}'). Operation prohibited.")

    # 3. Current working directory check
    cwd = Path.cwd().resolve()
    if resolved == cwd:
        raise SecurityPathError(f"Target path '{path}' resolves to current working directory ('{resolved}'). Operation prohibited.")

    # 4. Check if path is a symlink pointing to dangerous location
    if path.is_symlink():
        try:
            real_target = path.resolve(strict=True)
            if real_target == real_target.anchor or real_target == user_home or real_target == cwd:
                raise SecurityPathError(f"Symlink '{path}' points to dangerous location ('{real_target}'). Operation prohibited.")
        except FileNotFoundError:
            pass

    return resolved


def is_devpilot_directory(dir_path: Path) -> bool:
    """
    Determines whether an existing directory is demonstrably an installation of DevPilot.
    Checks for .devpilot-manifest.json or a valid SKILL.md with name: devpilot.
    """
    if not dir_path.exists() or not dir_path.is_dir():
        return False

    manifest_path = dir_path / MANIFEST_FILENAME
    if manifest_path.exists() and manifest_path.is_file():
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and data.get("name") == "devpilot":
                return True
        except Exception:
            pass

    for skill_path in (dir_path / "SKILL.md", dir_path / "skills" / "devpilot" / "SKILL.md"):
        if skill_path.exists() and skill_path.is_file():
            try:
                content = skill_path.read_text(encoding="utf-8", errors="ignore")[:1000]
                if re.search(r"^\s*name:\s*['\"]?devpilot['\"]?", content, re.MULTILINE):
                    return True
            except Exception:
                pass

    return False


def get_devpilot_manifest(dir_path: Path) -> Tuple[Optional[dict], Optional[str]]:
    """
    Retrieves and parses the installed DevPilot manifest if available.
    Returns (manifest_dict, error_string).
    """
    manifest_path = dir_path / MANIFEST_FILENAME
    if not manifest_path.exists():
        return None, None
    if not manifest_path.is_file():
        return None, f"Manifest '{manifest_path}' is not a regular file."

    try:
        content = manifest_path.read_text(encoding="utf-8")
        data = json.loads(content)
        if not isinstance(data, dict):
            return None, "Manifest JSON root must be an object."
        return data, None
    except Exception as e:
        return None, f"Corrupted or invalid manifest JSON: {e}"


def create_backup(target_path: Path, dry_run: bool = False) -> Optional[Path]:
    """
    Creates an automatic timestamped backup before modifying or replacing an existing file/directory.
    Backups are stored inside a dedicated hidden directory (.devpilot-backups) in the parent path
    to prevent polluting active agent skill discovery directories.
    Collision-proof: adds unique microsecond timestamps and increment counters.
    """
    if not target_path.exists():
        return None

    backup_dir = target_path.parent / BACKUP_DIRNAME
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    base_name = f"{target_path.name}.backup.{timestamp}"
    backup_path = backup_dir / base_name

    counter = 1
    while backup_path.exists():
        backup_path = backup_dir / f"{base_name}_{counter}"
        counter += 1

    if dry_run:
        print(f"  [DRY-RUN] Would create backup at: {backup_path}")
        return backup_path

    backup_dir.mkdir(parents=True, exist_ok=True)

    if target_path.is_dir():
        shutil.copytree(
            target_path,
            backup_path,
            symlinks=True,
            ignore=shutil.ignore_patterns(*EXCLUDE_PATTERNS)
        )
    else:
        shutil.copy2(target_path, backup_path, follow_symlinks=False)

    print(f"  [BACKUP] Created backup at: {backup_path}")
    return backup_path


def validate_manifest_entry(target_dir: Path, entry: Any) -> Path:
    """
    Validates a single file entry from .devpilot-manifest.json.
    Enforces strict security constraints:
    - Must be a non-empty string.
    - Cannot be absolute (POSIX or Windows drive-qualified).
    - Cannot contain traversal components ('..' or '.').
    - Must resolve strictly inside target_dir.
    - No parent directory component between target_dir and the file may be a symlink.
    """
    if not isinstance(entry, str) or not entry.strip():
        raise ManifestSecurityError(f"Manifest entry must be a non-empty string, got: {type(entry).__name__}")

    raw_path = entry.strip()

    # Reject absolute POSIX paths and Windows drive paths
    if raw_path.startswith(("/", "\\")) or re.match(r"^[a-zA-Z]:", raw_path) or Path(raw_path).is_absolute():
        raise ManifestSecurityError(f"Absolute paths in manifest are prohibited: '{raw_path}'")

    # Reject path traversal components
    path_obj = Path(raw_path)
    if ".." in path_obj.parts or "." in path_obj.parts or ".." in raw_path:
        raise ManifestSecurityError(f"Path traversal sequence detected in manifest entry: '{raw_path}'")

    target_resolved = target_dir.resolve()
    candidate = target_dir / path_obj

    # 1. Check that no parent component between target_dir and candidate is a symlink
    curr = candidate.parent
    while curr != target_dir and curr != curr.parent:
        if curr.is_symlink():
            raise ManifestSecurityError(f"Manifest entry '{raw_path}' traverses symlinked parent directory '{curr.name}'.")
        curr = curr.parent

    # 2. Containment check on resolved path
    candidate_resolved = candidate.resolve()
    try:
        candidate_resolved.relative_to(target_resolved)
        if candidate_resolved == target_resolved:
            raise ManifestSecurityError(f"Manifest entry '{raw_path}' resolves to installation root.")
    except ValueError:
        raise ManifestSecurityError(f"Manifest entry '{raw_path}' resolves outside installation directory.")

    return candidate


def safe_write_file(src_file: Path, target_file: Path, dest_dir: Path) -> None:
    """
    Safely writes src_file to target_file within dest_dir:
    - Validates that no intermediate parent directory is a symlink.
    - Unlinks target_file if it is an existing symlink (never writes through a symlink).
    - Writes to an atomic temporary file in target_file.parent and replaces atomically.
    """
    dest_resolved = dest_dir.resolve()
    
    # Check intermediate parent directories for symlinks
    curr = target_file.parent
    while curr != dest_dir and curr != curr.parent:
        if curr.is_symlink():
            raise SecurityPathError(
                f"Unsafe symlinked directory detected at '{curr}'. "
                "Installation refused to prevent overwriting external files."
            )
        curr = curr.parent

    target_file.parent.mkdir(parents=True, exist_ok=True)

    # If target is already a symlink leaf, remove the link so we never write through it
    if target_file.is_symlink():
        target_file.unlink()

    # Use atomic file replacement
    tmp_file = target_file.parent / f".devpilot-tmp-{target_file.name}.{os.getpid()}"
    try:
        shutil.copy2(src_file, tmp_file, follow_symlinks=False)
        os.replace(str(tmp_file), str(target_file))
    finally:
        if tmp_file.exists():
            try:
                tmp_file.unlink()
            except OSError:
                pass


def inspect_rule_markers(content: str) -> Tuple[str, Optional[Tuple[int, int]], Optional[str]]:
    """
    Strictly inspects rule markers in content:
    - Counts BEGIN and END markers.
    - Verifies marker order (BEGIN must precede END).
    - Rejects duplicate, unmatched, or reversed markers.
    Returns (status, (begin_idx, end_idx), error_message).
    Status is one of: 'clean', 'valid', or 'malformed'.
    """
    begin_count = content.count(BEGIN_MARKER)
    end_count = content.count(END_MARKER)

    if begin_count == 0 and end_count == 0:
        return "clean", None, None

    if begin_count != 1 or end_count != 1:
        details = []
        if begin_count > 1:
            details.append(f"multiple BEGIN markers ({begin_count})")
        if end_count > 1:
            details.append(f"multiple END markers ({end_count})")
        if begin_count == 1 and end_count == 0:
            details.append("orphaned BEGIN marker (missing END marker)")
        if begin_count == 0 and end_count == 1:
            details.append("orphaned END marker (missing BEGIN marker)")
        return "malformed", None, (
            f"Malformed DevPilot rule markers: {', '.join(details)}. "
            "Manual repair required to protect user rules."
        )

    begin_idx = content.find(BEGIN_MARKER)
    end_idx = content.find(END_MARKER)

    if end_idx < begin_idx:
        return "malformed", None, (
            "Malformed DevPilot rule markers: reversed marker ordering (END marker appears before BEGIN marker). "
            "Manual repair required to protect user rules."
        )

    return "valid", (begin_idx, end_idx), None


def _is_excluded_name(name: str) -> bool:
    """Returns True if a file or directory name matches EXCLUDE_PATTERNS."""
    if name.startswith(".") or name in EXCLUDE_PATTERNS:
        return True
    return any(
        name.endswith(pat.replace("*", ""))
        for pat in EXCLUDE_PATTERNS
        if pat.startswith("*")
    )


def collect_source_files(src_root: Path) -> List[Path]:
    """Collects relative paths of runtime skill files in src_root (excluding repo/dev/adapter files)."""
    installed_files: List[Path] = []

    for filename in SKILL_ROOT_FILES:
        candidate = src_root / filename
        if candidate.is_file():
            installed_files.append(Path(filename))

    for subdir in SKILL_CONTENT_DIRS:
        sub_path = src_root / subdir
        if not sub_path.is_dir():
            continue
        for root, dirs, files in os.walk(sub_path):
            rel_root = Path(root).relative_to(src_root)
            dirs[:] = [d for d in dirs if not _is_excluded_name(d)]
            for file in files:
                if not _is_excluded_name(file):
                    installed_files.append(rel_root / file)

    return sorted(installed_files)


def install_to_directory(
    src_root: Path,
    dest_dir: Path,
    force: bool = False,
    dry_run: bool = False,
    plugin_bundle: bool = False
) -> Tuple[bool, str]:
    """
    Safely installs DevPilot skill files to dest_dir.
    - Validates destination path against system roots and user home.
    - If dest_dir exists and is NOT DevPilot: unconditionally refuses (preserves user data).
    - If dest_dir exists and is DevPilot: refuses without --force; creates backup and updates with --force.
    - Prevents symlink-following overwrites via atomic file replacement.
    """
    try:
        resolved_dest = validate_destination_path(dest_dir)
    except SecurityPathError as err:
        return False, str(err)

    files_to_install = collect_source_files(src_root)
    if not files_to_install:
        return False, f"No installable source files found in {src_root}."

    file_mappings: List[Tuple[Path, Path]] = []
    if plugin_bundle:
        plugin_manifest = src_root / "adapters" / "antigravity" / "plugin.json"
        if not plugin_manifest.is_file():
            return False, f"Antigravity plugin manifest not found at {plugin_manifest}."
        file_mappings.append((plugin_manifest, Path("plugin.json")))
        skill_prefix = Path("skills") / "devpilot"
        for rel_path in files_to_install:
            file_mappings.append((src_root / rel_path, skill_prefix / rel_path))
    else:
        for rel_path in files_to_install:
            file_mappings.append((src_root / rel_path, rel_path))

    if dest_dir.exists():
        if not is_devpilot_directory(dest_dir):
            return False, (
                f"Destination '{dest_dir}' exists and is not an existing DevPilot installation. "
                "Refusing to overwrite unrelated user data."
            )

        if not force:
            return False, (
                f"DevPilot is already installed at '{dest_dir}'. "
                "Re-run with --force to authorize updating this installation."
            )

        if dry_run:
            print(f"  [DRY-RUN] Destination '{dest_dir}' is an existing DevPilot installation.")
            create_backup(dest_dir, dry_run=True)
            print(f"  [DRY-RUN] Would update {len(file_mappings)} skill files while preserving unrelated user files.")
            return True, f"Dry-run: would update DevPilot at {dest_dir}"

        # Create backup in hidden backup directory before updating
        create_backup(dest_dir, dry_run=False)

    if dry_run:
        print(f"  [DRY-RUN] Would create directory '{dest_dir}' and install {len(file_mappings)} skill files.")
        return True, f"Dry-run: would install DevPilot into {dest_dir}"

    dest_dir.mkdir(parents=True, exist_ok=True)
    manifest_paths = []

    for src_file, dest_rel in file_mappings:
        target_file = dest_dir / dest_rel
        try:
            safe_write_file(src_file, target_file, dest_dir)
        except SecurityPathError as spe:
            return False, str(spe)
        manifest_paths.append(str(dest_rel).replace("\\", "/"))

    # Write installation manifest atomically
    manifest_data = {
        "name": "devpilot",
        "version": "1.0.0",
        "installed_at": datetime.datetime.now().isoformat(),
        "files": manifest_paths
    }
    manifest_file = dest_dir / MANIFEST_FILENAME
    tmp_manifest = dest_dir / f".tmp-manifest.{os.getpid()}"
    try:
        tmp_manifest.write_text(json.dumps(manifest_data, indent=2), encoding="utf-8")
        os.replace(str(tmp_manifest), str(manifest_file))
    finally:
        if tmp_manifest.exists():
            try:
                tmp_manifest.unlink()
            except OSError:
                pass

    return True, f"Successfully installed DevPilot ({len(manifest_paths)} files) into {dest_dir}"


def install_rule_file(
    source_rule: Path,
    target_rule: Path,
    force: bool = False,
    dry_run: bool = False
) -> Tuple[bool, str]:
    """
    Safely installs DevPilot rules into target_rule (.cursorrules / .windsurfrules).
    - If target_rule does not exist: creates with delimited DevPilot rules block.
    - If target_rule exists:
      - Inspects rule markers. If malformed/unbalanced, unconditionally refuses automatic modification.
      - If clean (no markers): requires --force; creates backup in .devpilot-backups and appends block.
      - If valid: checks if up to date; requires --force to update; creates backup and updates block in place.
    """
    try:
        resolved_target = validate_destination_path(target_rule)
    except SecurityPathError as err:
        return False, str(err)

    if not source_rule.exists():
        return False, f"Source rule template not found at {source_rule}."

    source_content = source_rule.read_text(encoding="utf-8").strip()
    devpilot_block = f"{BEGIN_MARKER}\n{source_content}\n{END_MARKER}\n"

    if not target_rule.exists():
        if dry_run:
            print(f"  [DRY-RUN] Target rule file '{target_rule}' does not exist; would create with DevPilot block.")
            return True, f"Dry-run: would create {target_rule}"
        target_rule.parent.mkdir(parents=True, exist_ok=True)
        target_rule.write_text(devpilot_block, encoding="utf-8")
        return True, f"Created rule file '{target_rule}' with DevPilot rules."

    existing_text = target_rule.read_text(encoding="utf-8")
    status, marker_indices, marker_err = inspect_rule_markers(existing_text)

    if status == "malformed":
        return False, marker_err

    if status == "valid":
        begin_idx, end_idx = marker_indices
        pattern = re.compile(rf"{re.escape(BEGIN_MARKER)}.*?{re.escape(END_MARKER)}\n?", re.DOTALL)
        match = pattern.search(existing_text)
        if match and match.group(0).strip() == devpilot_block.strip():
            return True, f"DevPilot rules in '{target_rule}' are already up to date."

        if not force:
            return False, (
                f"Rule file '{target_rule}' contains existing DevPilot rules that differ. "
                "Re-run with --force to authorize updating the rules block."
            )

        if dry_run:
            create_backup(target_rule, dry_run=True)
            print(f"  [DRY-RUN] Would update DevPilot rules block in '{target_rule}', preserving all surrounding content.")
            return True, f"Dry-run: would update DevPilot block in {target_rule}"

        create_backup(target_rule, dry_run=False)
        new_text = pattern.sub(devpilot_block, existing_text)
        target_rule.write_text(new_text, encoding="utf-8")
        return True, f"Updated DevPilot rules in '{target_rule}', preserving surrounding user rules."

    # Status == 'clean' (existing user rules without markers)
    if not force:
        return False, (
            f"Existing rule file '{target_rule}' found with custom user rules. "
            "Re-run with --force to authorize merging DevPilot rules."
        )

    if dry_run:
        create_backup(target_rule, dry_run=True)
        print(f"  [DRY-RUN] Would append DevPilot rules block to '{target_rule}', preserving all existing user rules.")
        return True, f"Dry-run: would merge DevPilot block into {target_rule}"

    create_backup(target_rule, dry_run=False)
    merged_text = existing_text.rstrip() + "\n\n" + devpilot_block
    target_rule.write_text(merged_text, encoding="utf-8")
    return True, f"Safely merged DevPilot rules into '{target_rule}', preserving all existing user rules."


def uninstall_from_directory(
    target_dir: Path,
    dry_run: bool = False
) -> Tuple[bool, str]:
    """
    Safely uninstalls DevPilot from target_dir.
    - Verifies DevPilot ownership.
    - Validates manifest strictly against path traversal, symlink traversal, and absolute paths.
    - If manifest is corrupted or contains suspicious entries: refuses uninstallation immediately.
    - Removes only validated DevPilot-owned files.
    - Preserves all unrelated user files.
    - Cleans up empty directories only.
    """
    try:
        resolved_target = validate_destination_path(target_dir)
    except SecurityPathError as err:
        return False, str(err)

    if not target_dir.exists():
        return True, f"No installation found at '{target_dir}'. Skipped."

    if not is_devpilot_directory(target_dir):
        return False, (
            f"Directory '{target_dir}' does not appear to be a DevPilot installation (ownership ambiguous). "
            "Refusing to delete."
        )

    manifest, manifest_err = get_devpilot_manifest(target_dir)
    manifest_file = target_dir / MANIFEST_FILENAME

    if manifest_file.exists() and manifest_err:
        return False, f"Manifest validation error: {manifest_err} Refusing uninstallation to protect user files."

    files_to_remove: List[Path] = []

    if manifest and "files" in manifest:
        if not isinstance(manifest["files"], list):
            return False, "Manifest validation error: 'files' entry must be a list. Refusing uninstallation."

        for entry in manifest["files"]:
            try:
                valid_path = validate_manifest_entry(target_dir, entry)
                files_to_remove.append(valid_path)
            except ManifestSecurityError as mse:
                return False, f"Manifest security violation: {mse} Refusing uninstallation to protect user files."
    else:
        # Fallback to standard known files
        for item in ["SKILL.md", "README.md", "LICENSE"]:
            p = target_dir / item
            if p.exists() and p.is_file():
                files_to_remove.append(p)
        for folder in ["references", "examples", "docs", "adapters"]:
            p = target_dir / folder
            if p.exists() and p.is_dir():
                for sub in p.rglob("*"):
                    if sub.is_file() and not sub.is_symlink():
                        files_to_remove.append(sub)

    if manifest_file.exists():
        files_to_remove.append(manifest_file)

    existing_removals = [f for f in files_to_remove if f.exists()]

    if dry_run:
        print(f"  [DRY-RUN] Verified DevPilot installation at '{target_dir}'.")
        print(f"  [DRY-RUN] Would remove {len(existing_removals)} DevPilot-owned files.")
        print(f"  [DRY-RUN] Would preserve any unrelated files.")
        return True, f"Dry-run: would remove DevPilot from {target_dir}"

    removed_count = 0
    for f in existing_removals:
        try:
            if f.is_file() or f.is_symlink():
                f.unlink()
                removed_count += 1
        except Exception as e:
            print(f"  [WARNING] Failed to remove file {f}: {e}")

    # Clean up empty subdirectories bottom-up (skips non-empty user folders)
    for root, dirs, files in os.walk(target_dir, topdown=False):
        dp = Path(root)
        if dp != target_dir:
            try:
                dp.rmdir()
            except OSError:
                pass  # Directory not empty, preserve it

    # Check remaining items in target_dir
    remaining_items = [p for p in target_dir.iterdir() if p.name != BACKUP_DIRNAME]
    if not remaining_items:
        # Also clean empty backup dir if empty
        backup_dir = target_dir / BACKUP_DIRNAME
        if backup_dir.exists():
            try:
                backup_dir.rmdir()
            except OSError:
                pass
        try:
            target_dir.rmdir()
            return True, f"Removed DevPilot ({removed_count} files) and cleaned empty directory '{target_dir}'."
        except OSError:
            return True, f"Removed DevPilot ({removed_count} files) from '{target_dir}'."
    else:
        return True, (
            f"Removed DevPilot ({removed_count} files) from '{target_dir}'. "
            f"Preserved {len(remaining_items)} unrelated user files/directories."
        )


def uninstall_rule_file(
    target_rule: Path,
    dry_run: bool = False
) -> Tuple[bool, str]:
    """
    Safely removes DevPilot rules from target_rule.
    - Inspects markers. If malformed/unbalanced, unconditionally refuses automatic modification.
    - Strips only content between DevPilot markers.
    - Preserves all user rules outside markers.
    - Creates backup in .devpilot-backups before modification.
    - Cleans up file only if completely empty after removal.
    """
    try:
        resolved_target = validate_destination_path(target_rule)
    except SecurityPathError as err:
        return False, str(err)

    if not target_rule.exists():
        return True, f"No rule file found at '{target_rule}'. Skipped."

    content = target_rule.read_text(encoding="utf-8")
    status, marker_indices, marker_err = inspect_rule_markers(content)

    if status == "clean":
        return False, (
            f"Rule file '{target_rule}' does not contain DevPilot markers. "
            "Refusing to modify user file."
        )

    if status == "malformed":
        return False, marker_err

    if dry_run:
        print(f"  [DRY-RUN] Found DevPilot rules in '{target_rule}'.")
        print(f"  [DRY-RUN] Would create backup and remove DevPilot block, preserving all user rules.")
        return True, f"Dry-run: would remove DevPilot rules from {target_rule}"

    create_backup(target_rule, dry_run=False)
    pattern = re.compile(rf"\n?{re.escape(BEGIN_MARKER)}.*?{re.escape(END_MARKER)}\n?", re.DOTALL)
    remaining = pattern.sub("", content).strip()

    if not remaining:
        target_rule.unlink()
        return True, f"Removed DevPilot rules and cleaned empty file '{target_rule}'."
    else:
        target_rule.write_text(remaining + "\n", encoding="utf-8")
        return True, f"Removed DevPilot rules from '{target_rule}'. Preserved all surrounding user rules."


def install_agent(
    agent_key: str,
    custom_target: Optional[Path] = None,
    force: bool = False,
    dry_run: bool = False
) -> bool:
    """Executes installation for a single agent."""
    config = AGENT_TARGETS[agent_key]
    target_path = custom_target if custom_target else config["default_path"]
    print(f"[INSTALLING] {config['name']}...")

    if config["type"] == "directory_copy":
        success, message = install_to_directory(
            ROOT_DIR,
            target_path,
            force=force,
            dry_run=dry_run
        )
    elif config["type"] == "plugin_bundle":
        success, message = install_to_directory(
            ROOT_DIR,
            target_path,
            force=force,
            dry_run=dry_run,
            plugin_bundle=True
        )
    elif config["type"] == "file_copy":
        source_file = config["source"]
        if agent_key == "cursor" and target_path.suffix.lower() == ".mdc":
            mdc_source = ROOT_DIR / "adapters" / "cursor" / "devpilot.mdc"
            if mdc_source.exists():
                source_file = mdc_source
        elif agent_key == "windsurf" and (target_path.suffix.lower() == ".md" or "rules" in target_path.parts):
            windsurf_source = ROOT_DIR / "adapters" / "windsurf" / "devpilot.md"
            if windsurf_source.exists():
                source_file = windsurf_source

        success, message = install_rule_file(
            source_file,
            target_path,
            force=force,
            dry_run=dry_run
        )
    else:
        success, message = False, f"Unknown installation type for {agent_key}"

    if success:
        print(f"  [SUCCESS] {message}\n")
    else:
        print(f"  [ERROR] {message}\n")
    return success


def uninstall_agent(
    agent_key: str,
    custom_target: Optional[Path] = None,
    dry_run: bool = False
) -> bool:
    """Executes safe uninstallation for a single agent."""
    config = AGENT_TARGETS[agent_key]
    target_path = custom_target if custom_target else config["default_path"]
    print(f"[UNINSTALLING] {config['name']} from {target_path}...")

    if config["type"] in ("directory_copy", "plugin_bundle"):
        success, message = uninstall_from_directory(
            target_path,
            dry_run=dry_run
        )
    elif config["type"] == "file_copy":
        success, message = uninstall_rule_file(
            target_path,
            dry_run=dry_run
        )
    else:
        success, message = False, f"Unknown uninstallation type for {agent_key}"

    if success:
        print(f"  [SUCCESS] {message}\n")
    else:
        print(f"  [ERROR] {message}\n")
    return success


def main() -> int:
    parser = argparse.ArgumentParser(description="DevPilot Multi-Agent Safe Installer")
    parser.add_argument(
        "--agent",
        choices=["antigravity", "antigravity-plugin", "claude-code", "gemini-cli", "cursor", "windsurf", "all"],
        default="antigravity",
        help="Target AI coding agent (default: antigravity)"
    )
    parser.add_argument(
        "--target-dir",
        type=Path,
        default=None,
        help="Custom destination path (valid for single-agent operations only)"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Authorize updating or merging with existing DevPilot installations or rule files"
    )
    parser.add_argument(
        "--uninstall",
        action="store_true",
        help="Safely uninstall DevPilot from the target agent"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate installation or uninstallation without making any filesystem changes"
    )

    args = parser.parse_args()

    print("=" * 60)
    print("DevPilot Multi-Agent Safe Installation Tool")
    print("=" * 60 + "\n")

    if args.agent == "all" and args.target_dir:
        print("[ERROR] --target-dir cannot be combined with --agent all. Please specify a single agent when providing a custom destination path.\n")
        return 1

    agents_to_process = (
        [k for k in AGENT_TARGETS.keys() if k != "antigravity-plugin"]
        if args.agent == "all"
        else [args.agent]
    )
    overall_success = True

    for agent in agents_to_process:
        if args.uninstall:
            ok = uninstall_agent(
                agent,
                custom_target=args.target_dir,
                dry_run=args.dry_run
            )
        else:
            ok = install_agent(
                agent,
                custom_target=args.target_dir,
                force=args.force,
                dry_run=args.dry_run
            )
        if not ok:
            overall_success = False

    if overall_success:
        print("Operation completed successfully.")
        return 0
    else:
        print("Operation completed with one or more errors.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
