# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Validate every skill in skills/ against the Agent Skills specification.

Checks frontmatter (https://agentskills.io/specification), that relative links
in a skill's Markdown resolve to files inside the skill, that every bundled file
is reachable from SKILL.md, and that each skill has evals.

    uv run scripts/validate_skills.py
"""

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_SKILL_LINES = 500
# Inline links and images: [text](target) or ![alt](target), ignoring an optional title.
LINK_PATTERN = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
FENCE_PATTERN = re.compile(r"^(```|~~~).*?^\1", re.MULTILINE | re.DOTALL)


def validate_frontmatter(skill_dir: Path, text: str) -> list[str]:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return ["SKILL.md must start with YAML frontmatter between --- lines"]
    try:
        meta = yaml.safe_load(match.group(1))
    except yaml.YAMLError as error:
        return [f"frontmatter is not valid YAML: {error}"]
    if not isinstance(meta, dict):
        return ["frontmatter must be a mapping"]

    errors = [f"unknown frontmatter field '{key}'" for key in sorted(meta.keys() - ALLOWED_FIELDS)]

    name = meta.get("name")
    if not isinstance(name, str) or not name:
        errors.append("'name' is required")
    else:
        if len(name) > 64 or not NAME_PATTERN.match(name):
            errors.append(
                f"'name' must be 1-64 lowercase letters, digits and single hyphens: {name!r}"
            )
        if name != skill_dir.name:
            errors.append(f"'name' ({name}) must match its directory ({skill_dir.name})")

    description = meta.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append("'description' is required")
    elif len(description) > 1024:
        errors.append(f"'description' is {len(description)} characters; the limit is 1024")

    if "license" in meta and not isinstance(meta["license"], str):
        errors.append("'license' must be a string")
    if "allowed-tools" in meta and not isinstance(meta["allowed-tools"], str):
        errors.append("'allowed-tools' must be a space-separated string")

    compatibility = meta.get("compatibility")
    if compatibility is not None and (
        not isinstance(compatibility, str) or not 1 <= len(compatibility) <= 500
    ):
        errors.append("'compatibility' must be a string of 1-500 characters")

    metadata = meta.get("metadata")
    if metadata is not None and not (
        isinstance(metadata, dict)
        and all(isinstance(k, str) and isinstance(v, str) for k, v in metadata.items())
    ):
        errors.append("'metadata' must map strings to strings")

    return errors


def local_link_targets(markdown: str) -> list[str]:
    """Relative link targets outside code blocks, without anchors."""
    prose = FENCE_PATTERN.sub("", markdown)
    targets = []
    for target in LINK_PATTERN.findall(prose):
        if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith(("#", "/")):
            continue
        targets.append(target.split("#", 1)[0])
    return targets


def validate_links(skill_dir: Path) -> list[str]:
    """Every relative link resolves inside the skill, and every file is reachable."""
    errors = []
    reachable = {skill_dir / "SKILL.md"}
    pending = [skill_dir / "SKILL.md"]
    while pending:
        doc = pending.pop()
        for target in local_link_targets(doc.read_text()):
            path = (doc.parent / target).resolve()
            label = f"{doc.relative_to(skill_dir)} links to '{target}'"
            if not path.is_relative_to(skill_dir):
                errors.append(f"{label}, which is outside the skill")
            elif not path.is_file():
                errors.append(f"{label}, which does not exist")
            elif path not in reachable:
                reachable.add(path)
                # Assets are templates whose links are placeholders, not references.
                if path.suffix == ".md" and "assets" not in path.relative_to(skill_dir).parts:
                    pending.append(path)

    for path in sorted(p for p in skill_dir.rglob("*") if p.is_file()):
        if path not in reachable:
            errors.append(f"{path.relative_to(skill_dir)} is not linked from SKILL.md")
    return errors


def validate_skill(skill_dir: Path, evals_root: Path) -> list[str]:
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return ["SKILL.md is missing"]

    text = skill_md.read_text()
    errors = validate_frontmatter(skill_dir, text)
    line_count = len(text.splitlines())
    if line_count > MAX_SKILL_LINES:
        errors.append(f"SKILL.md has {line_count} lines; keep it under {MAX_SKILL_LINES}")
    errors += validate_links(skill_dir)
    if not (evals_root / skill_dir.name / "evals.json").is_file():
        errors.append(f"evals/{skill_dir.name}/evals.json is missing")
    return errors


def main() -> int:
    skill_dirs = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
    if not skill_dirs:
        print("error: no skills found in skills/")
        return 1

    failed = False
    for skill_dir in skill_dirs:
        errors = validate_skill(skill_dir, ROOT / "evals")
        failed |= bool(errors)
        status = "FAIL" if errors else "ok"
        print(f"{status:4} skills/{skill_dir.name}")
        for error in errors:
            print(f"     - {error}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
