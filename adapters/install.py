#!/usr/bin/env python3
"""
Cross-Platform Installer for DevPilot.
Installs DevPilot into compatible AI coding agent environments:
- Antigravity (global or workspace)
- Claude Code (.claude/skills/)
- Cursor (.cursorrules / .cursor/rules/)
- Windsurf (.windsurfrules)
"""

import os
import sys
import shutil
import argparse
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
USER_HOME = Path.home()

AGENT_TARGETS = {
    "antigravity": {
        "name": "Google Antigravity",
        "default_path": USER_HOME / ".gemini" / "config" / "skills" / "devpilot",
        "type": "directory_copy"
    },
    "claude-code": {
        "name": "Claude Code",
        "default_path": USER_HOME / ".claude" / "skills" / "devpilot",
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

EXCLUDE_PATTERNS = {".git", "__pycache__", ".pytest_cache", "*.pyc"}

def copy_directory(src: Path, dest: Path, dry_run: bool = False):
    print(f"  -> Installing skill directory to: {dest}")
    if dry_run:
        return
    if dest.exists():
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        src,
        dest,
        ignore=shutil.ignore_patterns(*EXCLUDE_PATTERNS)
    )

def copy_rule_file(src: Path, dest: Path, dry_run: bool = False):
    print(f"  -> Writing rule file to: {dest}")
    if dry_run:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)

def install_agent(agent_key: str, custom_target: Path = None, dry_run: bool = False):
    config = AGENT_TARGETS[agent_key]
    target_path = custom_target if custom_target else config["default_path"]
    print(f"[INSTALLING] {config['name']}...")
    
    if config["type"] == "directory_copy":
        copy_directory(ROOT_DIR, target_path, dry_run=dry_run)
    elif config["type"] == "file_copy":
        copy_rule_file(config["source"], target_path, dry_run=dry_run)
        
    print(f"  [SUCCESS] Successfully installed DevPilot for {config['name']}\n")

def uninstall_agent(agent_key: str, custom_target: Path = None):
    config = AGENT_TARGETS[agent_key]
    target_path = custom_target if custom_target else config["default_path"]
    print(f"[UNINSTALLING] {config['name']} from {target_path}...")
    if target_path.exists():
        if target_path.is_dir():
            shutil.rmtree(target_path)
        else:
            target_path.unlink()
        print(f"  [SUCCESS] Removed DevPilot from {config['name']}\n")
    else:
        print(f"  [SKIPPED] No installation found at {target_path}\n")

def main():
    parser = argparse.ArgumentParser(description="DevPilot Multi-Agent Installer")
    parser.add_argument(
        "--agent",
        choices=["antigravity", "claude-code", "cursor", "windsurf", "all"],
        default="antigravity",
        help="Target AI coding agent (default: antigravity)"
    )
    parser.add_argument(
        "--target-dir",
        type=Path,
        default=None,
        help="Custom destination path"
    )
    parser.add_argument(
        "--uninstall",
        action="store_true",
        help="Uninstall DevPilot from the target agent"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate installation without writing files"
    )

    args = parser.parse_args()

    print("=" * 60)
    print("DevPilot Multi-Agent Installation Tool")
    print("=" * 60 + "\n")

    agents_to_process = list(AGENT_TARGETS.keys()) if args.agent == "all" else [args.agent]

    for agent in agents_to_process:
        if args.uninstall:
            uninstall_agent(agent, args.target_dir)
        else:
            install_agent(agent, args.target_dir, dry_run=args.dry_run)

    print("Installation workflow completed.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
