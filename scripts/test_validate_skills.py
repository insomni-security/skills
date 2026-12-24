"""Tests for validate_skills.py.

    uv run --with pyyaml python -m unittest discover scripts
"""

import tempfile
import unittest
from pathlib import Path

from validate_skills import validate_skill

VALID_FRONTMATTER = "---\nname: demo\ndescription: Use when testing.\n---\n"


class ValidateSkillTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.skill = self.root / "skills" / "demo"
        self.skill.mkdir(parents=True)
        (self.root / "evals" / "demo").mkdir(parents=True)
        (self.root / "evals" / "demo" / "evals.json").write_text("{}")

    def write(self, relative_path, text):
        path = self.skill / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def errors(self):
        return validate_skill(self.skill, self.root / "evals")

    def test_valid_skill_with_linked_reference(self):
        self.write("SKILL.md", VALID_FRONTMATTER + "Read [the guide](references/guide.md#start).\n")
        self.write("references/guide.md", "See [the template](../assets/template.md).\n")
        self.write("assets/template.md", "# Template\n")
        self.assertEqual(self.errors(), [])

    def test_does_not_follow_placeholder_links_in_assets(self):
        self.write("SKILL.md", VALID_FRONTMATTER + "Copy [the template](assets/template.md).\n")
        self.write("assets/template.md", "[entry point](path/to/file)\n")
        self.assertEqual(self.errors(), [])

    def test_name_must_match_directory_and_pattern(self):
        self.write("SKILL.md", "---\nname: Demo--Skill\ndescription: Use when testing.\n---\n")
        errors = self.errors()
        self.assertTrue(any("lowercase" in e for e in errors), errors)
        self.assertTrue(any("must match its directory" in e for e in errors), errors)

    def test_missing_description_and_unknown_field(self):
        self.write("SKILL.md", "---\nname: demo\nversion: 1\n---\n")
        self.assertEqual(
            self.errors(), ["unknown frontmatter field 'version'", "'description' is required"]
        )

    def test_description_length_limit(self):
        self.write("SKILL.md", f"---\nname: demo\ndescription: {'x' * 1025}\n---\n")
        self.assertIn("'description' is 1025 characters; the limit is 1024", self.errors())

    def test_license_and_allowed_tools_must_be_strings(self):
        self.write(
            "SKILL.md",
            "---\nname: demo\ndescription: Use when testing.\n"
            "license: [MIT]\nallowed-tools: [Read, Bash]\n---\n",
        )
        self.assertEqual(
            self.errors(),
            [
                "'license' must be a string",
                "'allowed-tools' must be a space-separated string",
            ],
        )

    def test_line_limit_ignores_trailing_newline(self):
        body = "line\n" * (500 - VALID_FRONTMATTER.count("\n"))
        self.write("SKILL.md", VALID_FRONTMATTER + body)
        self.assertEqual(self.errors(), [])
        self.write("SKILL.md", VALID_FRONTMATTER + body + "line\n")
        self.assertEqual(self.errors(), ["SKILL.md has 501 lines; keep it under 500"])

    def test_broken_link_and_unlinked_file(self):
        self.write("SKILL.md", VALID_FRONTMATTER + "Read [missing](references/missing.md).\n")
        self.write("references/orphan.md", "# Orphan\n")
        self.assertEqual(
            self.errors(),
            [
                "SKILL.md links to 'references/missing.md', which does not exist",
                "references/orphan.md is not linked from SKILL.md",
            ],
        )

    def test_link_outside_skill(self):
        (self.root / "README.md").write_text("# Readme\n")
        self.write("SKILL.md", VALID_FRONTMATTER + "Read [readme](../../README.md).\n")
        self.assertEqual(
            self.errors(), ["SKILL.md links to '../../README.md', which is outside the skill"]
        )

    def test_ignores_urls_anchors_and_code_blocks(self):
        self.write(
            "SKILL.md",
            VALID_FRONTMATTER
            + "[spec](https://agentskills.io) [top](#top)\n\n"
            + "```markdown\n[code](app/web.py)\n```\n",
        )
        self.assertEqual(self.errors(), [])

    def test_missing_evals(self):
        (self.root / "evals" / "demo" / "evals.json").unlink()
        self.write("SKILL.md", VALID_FRONTMATTER)
        self.assertEqual(self.errors(), ["evals/demo/evals.json is missing"])


if __name__ == "__main__":
    unittest.main()
