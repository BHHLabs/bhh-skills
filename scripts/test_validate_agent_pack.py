"""Tests for unsafe/missing references and ambiguous metadata."""
from pathlib import Path
import tempfile
import unittest

import validate_agent_pack as validator


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.skill = Path(self.temp.name) / "bhh-example"
        self.skill.mkdir()
        (self.skill / "agents").mkdir()
        (self.skill / "agents" / "openai.yaml").write_text(
            'interface:\n  display_name: "BHH Example"\n'
            '  short_description: "A useful skill for repeatable work"\n'
            '  default_prompt: "Use $bhh-example for this task."\n', encoding="utf-8")
        self.header = "---\nname: bhh-example\ndescription: A useful example for repeatable work.\n---\n"
        self.write_skill("# Example\nRead [details](references/details.md).\n")
        (self.skill / "references").mkdir()
        (self.skill / "references" / "details.md").write_text("# Details\n", encoding="utf-8")

    def write_skill(self, body):
        (self.skill / "SKILL.md").write_text(self.header + body, encoding="utf-8")

    def test_valid_skill(self):
        self.assertEqual(validator.validate_skill(self.skill, "bhh-example"), [])

    def test_missing_reference_is_found(self):
        (self.skill / "references" / "details.md").unlink()
        errors = validator.validate_skill(self.skill, "bhh-example")
        self.assertTrue(any("missing local reference" in error for error in errors))

    def test_reference_cannot_escape_even_when_file_exists(self):
        (self.skill.parent / "outside.md").write_text("private", encoding="utf-8")
        self.write_skill("Read [outside](../outside.md).\n")
        errors = validator.validate_skill(self.skill, "bhh-example")
        self.assertTrue(any("escapes the skill" in error for error in errors))

    def test_percent_encoded_escape_is_found(self):
        self.write_skill("Read [outside](%2e%2e/outside.md).\n")
        errors = validator.validate_skill(self.skill, "bhh-example")
        self.assertTrue(any("escapes the skill" in error for error in errors))

    def test_duplicate_frontmatter_rejected(self):
        self.header = "---\nname: bhh-example\nname: other\ndescription: Test.\n---\n"
        self.write_skill("# Test\n")
        errors = validator.validate_skill(self.skill, "bhh-example")
        self.assertTrue(any("duplicate" in error for error in errors))

    def test_optional_metadata_string_mapping(self):
        self.header = "---\nname: bhh-example\ndescription: Test.\nmetadata:\n  version: \"1.3.1\"\n  scope: \"web\"\n---\n"
        self.write_skill("# Test\n")
        self.assertEqual(validator.validate_skill(self.skill, "bhh-example"), [])

    def test_metadata_must_be_strings(self):
        for metadata in ("{version: 1.2}", "[web]", "{scope: {nested: value}}", "null"):
            with self.subTest(metadata=metadata):
                self.header = f"---\nname: bhh-example\ndescription: Test.\nmetadata: {metadata}\n---\n"
                self.write_skill("# Test\n")
                self.assertTrue(any("mapping of string" in e for e in validator.validate_skill(self.skill, "bhh-example")))

    def test_unknown_top_level_rejected(self):
        self.header = "---\nname: bhh-example\ndescription: Test.\nversion: '1.0.0'\n---\n"
        self.write_skill("# Test\n")
        self.assertTrue(any("optional metadata" in e for e in validator.validate_skill(self.skill, "bhh-example")))

    def test_duplicate_nested_metadata_rejected(self):
        self.header = "---\nname: bhh-example\ndescription: Test.\nmetadata:\n  scope: web\n  scope: other\n---\n"
        self.write_skill("# Test\n")
        self.assertTrue(any("duplicate" in e for e in validator.validate_skill(self.skill, "bhh-example")))

    def test_wrong_prompt_name_rejected(self):
        path = self.skill / "agents" / "openai.yaml"
        path.write_text(path.read_text().replace("$bhh-example", "$bhh-example-other"), encoding="utf-8")
        errors = validator.validate_skill(self.skill, "bhh-example")
        self.assertTrue(any("default_prompt" in error for error in errors))

    def test_bad_template_json_rejected(self):
        (self.skill / "assets").mkdir()
        (self.skill / "assets" / "example.json").write_text('{"a":1,"a":2}', encoding="utf-8")
        errors = validator.validate_skill(self.skill, "bhh-example")
        self.assertTrue(any("duplicate-key JSON" in error for error in errors))

    def test_external_and_code_example_links_are_not_missing_local_resources(self):
        self.write_skill("Read [official](https://example.org/docs).\n```markdown\n[example](not-real.md)\n```\n")
        self.assertEqual(validator.validate_skill(self.skill, "bhh-example"), [])


if __name__ == "__main__":
    unittest.main()
