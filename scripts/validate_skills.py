"""Check every skill in plugins/*/skills/ against docs/STANDARDS.md.

Errors fail the run. Warnings are printed but do not fail it.
Run: python scripts/validate_skills.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

# Fields accepted both by Claude Code and by skill upload on claude.ai.
PORTABLE_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
STATUSES = {"draft", "experimental", "proven"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_DESCRIPTION = 1024
MAX_LINES = 500


def parse_frontmatter(text: str) -> dict | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    data = yaml.safe_load(text[4:end])
    return data if isinstance(data, dict) else None


def check_skill(skill_dir: Path, errors: list[str], warnings: list[str]) -> None:
    rel = skill_dir.relative_to(ROOT)
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        errors.append(f"{rel}: missing SKILL.md")
        return

    text = skill_md.read_text(encoding="utf-8")
    fm = parse_frontmatter(text)
    if fm is None:
        errors.append(f"{rel}/SKILL.md: missing or invalid YAML frontmatter")
        return

    extra = set(fm) - PORTABLE_FIELDS
    if extra:
        errors.append(f"{rel}/SKILL.md: non-portable frontmatter fields {sorted(extra)}")

    name = fm.get("name")
    if name != skill_dir.name:
        errors.append(f"{rel}/SKILL.md: name '{name}' must match folder name '{skill_dir.name}'")
    elif not NAME_RE.match(name) or len(name) > 64:
        errors.append(f"{rel}/SKILL.md: name must be lowercase-hyphenated, at most 64 characters")

    desc = fm.get("description")
    if not isinstance(desc, str) or not desc.strip():
        errors.append(f"{rel}/SKILL.md: description is required")
    elif len(desc) > MAX_DESCRIPTION:
        errors.append(f"{rel}/SKILL.md: description is {len(desc)} characters (max {MAX_DESCRIPTION})")
    elif "<" in desc or ">" in desc:
        errors.append(f"{rel}/SKILL.md: description must not contain angle brackets")

    meta = fm.get("metadata") or {}
    status = meta.get("status") if isinstance(meta, dict) else None
    if status not in STATUSES:
        errors.append(f"{rel}/SKILL.md: metadata.status must be one of {sorted(STATUSES)}")
    if not isinstance(meta, dict) or not meta.get("last-verified"):
        errors.append(f"{rel}/SKILL.md: metadata.last-verified (YYYY-MM-DD) is required")

    lines = text.count("\n") + 1
    if lines > MAX_LINES:
        warnings.append(f"{rel}/SKILL.md: {lines} lines (target under {MAX_LINES}; move detail to references/)")

    if not (skill_dir / "evals" / "evals.json").is_file():
        warnings.append(f"{rel}: no evals/evals.json (needed before status can be proven)")

    # Relative links inside the skill must point at files that exist.
    for target in re.findall(r"\]\((?!https?://|#|mailto:)([^)\s]+)\)", text):
        if not (skill_dir / target.split("#")[0]).exists():
            errors.append(f"{rel}/SKILL.md: broken relative link '{target}'")


def check_marketplace(errors: list[str]) -> None:
    manifest = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    listed = {p["name"] for p in manifest.get("plugins", []) if isinstance(p.get("source"), str)}
    on_disk = {p.name for p in (ROOT / "plugins").iterdir() if p.is_dir()}
    for missing in sorted(on_disk - listed):
        errors.append(f"plugins/{missing}: not listed in .claude-plugin/marketplace.json")


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    check_marketplace(errors)
    skills = sorted(p for p in ROOT.glob("plugins/*/skills/*") if p.is_dir())
    for skill_dir in skills:
        check_skill(skill_dir, errors, warnings)

    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    print(f"Checked {len(skills)} skill(s): {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
