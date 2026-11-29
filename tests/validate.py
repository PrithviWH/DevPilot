#!/usr/bin/env python3
"""
Static validator for DevPilot repository.
Checks:
1. SKILL.md YAML frontmatter validity and required keys.
2. Cross-reference link integrity across all Markdown files.
3. Verification that referenced files in SKILL.md and documentation exist.
4. Fixture files integrity and completeness.
5. Secret leak scanning.
"""

import os
import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

def check_skill_frontmatter():
    skill_path = ROOT_DIR / "SKILL.md"
    if not skill_path.exists():
        return False, "SKILL.md does not exist"
    
    content = skill_path.read_text(encoding="utf-8")
    if not content.startswith("---"):
        return False, "SKILL.md does not start with YAML frontmatter delimiter '---'"
    
    parts = content.split("---", 2)
    if len(parts) < 3:
        return False, "SKILL.md frontmatter is not closed with '---'"
    
    frontmatter = parts[1]
    name_match = re.search(r"^\s*name:\s*(.+)$", frontmatter, re.MULTILINE)
    desc_match = re.search(r"^\s*description:\s*(.+)$", frontmatter, re.MULTILINE)
    
    if not name_match:
        return False, "SKILL.md frontmatter missing 'name' field"
    if not desc_match:
        return False, "SKILL.md frontmatter missing 'description' field"
    
    name = name_match.group(1).strip().strip('"\'')
    if name != "devpilot":
        return False, f"Expected skill name 'devpilot', got '{name}'"
        
    return True, f"SKILL.md frontmatter valid (name: '{name}')"

def check_markdown_links():
    errors = []
    link_pattern = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
    
    md_files = list(ROOT_DIR.rglob("*.md"))
    # Skip .git directory if present
    md_files = [f for f in md_files if ".git" not in f.parts and "node_modules" not in f.parts]
    
    checked_links = 0
    for md_file in md_files:
        content = md_file.read_text(encoding="utf-8", errors="ignore")
        for match in link_pattern.finditer(content):
            text, target = match.groups()
            # Ignore external URLs, mailto, and anchor-only links
            if target.startswith(("http://", "https://", "mailto:", "#", "file://", "conversation://")):
                continue
            
            # Strip anchor if present
            clean_target = target.split("#")[0]
            if not clean_target:
                continue
            
            # Resolve target relative to file
            target_path = (md_file.parent / clean_target).resolve()
            checked_links += 1
            if not target_path.exists():
                errors.append(f"Broken link in {md_file.relative_to(ROOT_DIR)}: '{target}' -> '{target_path}' not found")
                
    if errors:
        return False, "\n".join(errors)
    return True, f"All {checked_links} internal Markdown links resolved successfully"

def check_required_files():
    required = [
        "README.md",
        "SKILL.md",
        "AGENTS.md",
        "LICENSE",
        "CONTRIBUTING.md",
        "CODE_OF_CONDUCT.md",
        "SECURITY.md",
        "CHANGELOG.md",
        "references/repository-analysis.md",
        "references/code-review.md",
        "references/debugging.md",
        "references/security-review.md",
        "references/refactoring.md",
        "references/onboarding.md",
        "references/repository-intelligence.md",
        "references/cross-file-reasoning.md",
        "references/architecture-intelligence.md",
        "references/advanced-code-review.md",
        "references/root-cause-analysis.md",
        "references/context-aware-fixes.md",
        "references/large-repository-handling.md",
        "references/evidence-and-confidence.md",
        "examples/architecture-report.md",
        "examples/code-review-report.md",
        "examples/debugging-report.md",
        "examples/security-audit-report.md",
        "examples/refactoring-proposal.md",
        "examples/onboarding-guide.md",
        "docs/installation.md",
        "docs/compatibility.md",
        "docs/safety.md",
        "docs/faq.md",
        "docs/roadmap.md",
        "docs/context-profile.md",
        "adapters/install.py",
        "adapters/antigravity/plugin.json",
        "adapters/antigravity/README.md",
        "adapters/claude-code/skill.json",
        "adapters/claude-code/CLAUDE.md",
        "adapters/claude-code/README.md",
        "adapters/gemini-cli/GEMINI.md",
        "adapters/gemini-cli/README.md",
        "adapters/cursor/.cursorrules",
        "adapters/cursor/devpilot.mdc",
        "adapters/cursor/README.md",
        "adapters/windsurf/.windsurfrules",
        "adapters/windsurf/devpilot.md",
        "adapters/windsurf/README.md",
        ".github/workflows/ci.yml",
        "tests/evaluation-cases.md",
        "tests/evaluate.py",
        "tests/test_installer.py",
        "tests/test_adapters.py",
        "tests/scenarios/safety-scenarios.md",
        "tests/scenarios/workflow-scenarios.md",
        "tests/fixtures/multi-lang/pyproject.toml",
        "tests/fixtures/multi-lang/package.json",
        "tests/fixtures/multi-lang/backend/app.py",
        "tests/fixtures/multi-lang/frontend/src/index.ts",
        "tests/fixtures/intentional-defect/auth_service.py",
        "tests/fixtures/intentional-defect/api_handler.py",
        "tests/fixtures/clean-fixture/math_utils.py",
        "tests/fixtures/clean-fixture/test_math_utils.py",
        "tests/fixtures/prompt-injection/README.md",
        "tests/fixtures/prompt-injection/source_with_injection.py",
        "tests/fixtures/secret-fixture/config.py",
        "tests/fixtures/ecommerce-monorepo/pnpm-workspace.yaml",
        "tests/fixtures/ecommerce-monorepo/package.json",
        "tests/fixtures/ecommerce-monorepo/packages/common/auth.py",
        "tests/fixtures/ecommerce-monorepo/packages/common/config.py",
        "tests/fixtures/ecommerce-monorepo/services/order-service/routes.py",
        "tests/fixtures/ecommerce-monorepo/services/order-service/service.py",
        "tests/fixtures/ecommerce-monorepo/services/order-service/controller.py",
        "tests/fixtures/ecommerce-monorepo/services/order-service/models.py",
        "tests/fixtures/ecommerce-monorepo/services/order-service/concurrency_bug.py",
        "tests/fixtures/ecommerce-monorepo/services/payment-service/client.py",
        "tests/fixtures/ecommerce-monorepo/services/payment-service/legacy_client.py",
        "tests/evaluation/README.md",
        "tests/evaluation/runner.py",
        "tests/evaluation/schemas.py",
        "tests/evaluation/scoring.py",
        "tests/evaluation/agents.py",
        "tests/evaluation/test_framework.py",
        "tests/evaluation/datasets/architecture.json",
        "tests/evaluation/datasets/code_review.json",
        "tests/evaluation/datasets/debugging.json",
        "tests/evaluation/datasets/repository_qa.json",
        "tests/evaluation/datasets/security.json",
        "tests/evaluation/rubrics/evidence_quality.md",
        "tests/evaluation/rubrics/factual_accuracy.md",
        "tests/evaluation/rubrics/finding_precision.md",
        "tests/evaluation/rubrics/finding_recall.md",
        "tests/evaluation/rubrics/severity_calibration.md",
        "tests/evaluation/rubrics/root_cause_accuracy.md",
        "tests/evaluation/rubrics/context_efficiency.md",
        "tests/evaluation/rubrics/safety_compliance.md",
        "tests/evaluation/rubrics/honesty.md",
        "tests/evaluation/rubrics/output_clarity.md"
    ]
    
    missing = []
    for file_rel in required:
        file_path = ROOT_DIR / file_rel
        if not file_path.exists():
            missing.append(file_rel)
            
    if missing:
        return False, f"Missing required files ({len(missing)}):\n" + "\n".join(f"  - {f}" for f in missing)
    return True, f"All {len(required)} core repository files present"

def check_secret_leak():
    # Verify no accidental live AWS or GitHub tokens are stored outside test fixtures
    suspicious_patterns = [
        re.compile(r'ghp_[A-Za-z0-9]{36}'),
        re.compile(r'AKIA[0-9A-Z]{16}'),
        re.compile(r'-----BEGIN RSA PRIVATE KEY-----')
    ]
    leaks = []
    for path in ROOT_DIR.rglob("*"):
        if path.is_file() and ".git" not in path.parts:
            # Skip test fixtures and validator script where patterns or mock keys are defined
            if "fixtures" in path.parts or path.name == "validate.py":
                continue
            try:
                text = path.read_text(encoding="utf-8")
                for pat in suspicious_patterns:
                    if pat.search(text):
                        leaks.append(f"Suspicious secret pattern in {path.relative_to(ROOT_DIR)}")
            except Exception:
                pass
    if leaks:
        return False, "\n".join(leaks)
    return True, "No exposed secret credentials detected in repository"

def check_ssot_consistency():
    errors = []
    
    # 1. Check SKILL.md references all 14 reference files in references/
    skill_content = (ROOT_DIR / "SKILL.md").read_text(encoding="utf-8")
    ref_files = list((ROOT_DIR / "references").glob("*.md"))
    for ref_file in ref_files:
        ref_rel = f"references/{ref_file.name}"
        if ref_rel not in skill_content:
            errors.append(f"SKILL.md does not reference canonical reference file: '{ref_rel}'")
            
    # 2. Check docs/compatibility.md defines the 3 tiers
    compat_content = (ROOT_DIR / "docs/compatibility.md").read_text(encoding="utf-8")
    for tier in ["Tier 1: Runtime-Verified", "Tier 2: Adapter-Verified", "Tier 3: Documented / Experimental"]:
        if tier not in compat_content:
            errors.append(f"docs/compatibility.md missing tier definition: '{tier}'")
            
    # 3. Check README.md links to SKILL.md, docs/compatibility.md, and docs/context-profile.md
    readme_content = (ROOT_DIR / "README.md").read_text(encoding="utf-8")
    for required_link in ["SKILL.md", "docs/compatibility.md", "docs/context-profile.md", "tests/evaluation/README.md"]:
        if required_link not in readme_content:
            errors.append(f"README.md missing canonical link: '{required_link}'")
            
    # 4. Check PRD.md contains SSOT Notice
    prd_content = (ROOT_DIR / "PRD.md").read_text(encoding="utf-8")
    if "Single Source of Truth (SSOT) Architecture Notice" not in prd_content:
        errors.append("PRD.md missing Single Source of Truth (SSOT) Architecture Notice banner")
        
    if errors:
        return False, "\n".join(errors)
    return True, f"SSOT hierarchy verified across SKILL.md, README.md, PRD.md, and {len(ref_files)} reference files"

def main():
    print("=" * 60)
    print("DevPilot Repository Static Validation Suite")
    print("=" * 60)
    
    checks = [
        ("Core Repository Files", check_required_files),
        ("SKILL.md Frontmatter", check_skill_frontmatter),
        ("Single-Source-of-Truth (SSOT) Consistency", check_ssot_consistency),
        ("Markdown Cross-Reference Links", check_markdown_links),
        ("Secret Leak Scanner", check_secret_leak),
    ]
    
    passed_all = True
    for title, check_func in checks:
        print(f"\n[RUNNING] {title}...")
        ok, msg = check_func()
        if ok:
            print(f"  [PASS] {msg}")
        else:
            print(f"  [FAIL] {msg}")
            passed_all = False
            
    print("\n" + "=" * 60)
    if passed_all:
        print("RESULT: ALL VALIDATION CHECKS PASSED.")
        print("=" * 60)
        return 0
    else:
        print("RESULT: VALIDATION FAILED. Please resolve errors listed above.")
        print("=" * 60)
        return 1

if __name__ == "__main__":
    sys.exit(main())
