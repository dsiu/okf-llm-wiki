from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "okf-wiki"


class PackageTests(unittest.TestCase):
    def test_skill_has_complete_metadata_and_no_placeholders(self) -> None:
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        frontmatter = text.split("---\n", 2)[1]
        self.assertRegex(frontmatter, r"(?m)^name: okf-wiki$")
        self.assertRegex(frontmatter, r"(?m)^description: \S")
        self.assertNotIn("TODO", text)
        self.assertIn("source_roots", text)
        self.assertIn("sibling `raw/` folder", text)
        self.assertIn("Treat only `wiki/` as the OKF v0.1 bundle", text)
        self.assertIn("Obsidian `[[target|label]]`", text)
        self.assertIn("**Query**", text)
        self.assertIn("**Lint**", text)
        self.assertIn("## Evolve the schema", text)
        self.assertIn("no inbound link from another concept", text)
        self.assertIn("concrete questions or search queries", text)
        self.assertNotIn("Do not require Obsidian wikilinks", text)
        self.assertNotIn("wiki/sources/", text)

    def test_skill_reference_links_exist(self) -> None:
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        references = re.findall(r"\]\((references/[^)]+)\)", text)
        self.assertGreaterEqual(len(references), 2)
        for reference in references:
            self.assertTrue((SKILL / reference).is_file(), reference)

    def test_package_is_platform_neutral(self) -> None:
        self.assertFalse((ROOT / "plugins").exists())
        self.assertFalse((ROOT / ".agents").exists())
        self.assertFalse((SKILL / "agents").exists())
        self.assertFalse(any(ROOT.rglob(".codex-plugin")))

    def test_uv_manages_dependencies_and_runtime(self) -> None:
        project = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        validator = (SKILL / "scripts" / "validate_okf.py").read_text(encoding="utf-8")
        scaffold = (SKILL / "scripts" / "scaffold_wiki.py").read_text(encoding="utf-8")
        self.assertTrue((ROOT / "uv.lock").is_file())
        self.assertEqual((ROOT / ".python-version").read_text(encoding="utf-8").strip(), "3.14")
        self.assertFalse((SKILL / "requirements.txt").exists())
        self.assertTrue((SKILL / "scripts" / "validate_okf.py.lock").is_file())
        self.assertTrue((SKILL / "scripts" / "scaffold_wiki.py.lock").is_file())
        self.assertIn('requires-python = ">=3.14"', project)
        self.assertIn('"markdown-it-py>=3.0,<5"', project)
        self.assertIn('"pyyaml>=6.0,<7"', project)
        self.assertIn('# requires-python = ">=3.14"', validator)
        self.assertIn('#     "markdown-it-py>=3.0,<5"', validator)
        self.assertIn('#     "pyyaml>=6.0,<7"', validator)
        self.assertIn('# requires-python = ">=3.14"', scaffold)
        self.assertIn("# dependencies = []", scaffold)

    def test_docs_and_ci_use_uv(self) -> None:
        for path in (ROOT / "README.md", SKILL / "SKILL.md", ROOT / ".github" / "workflows" / "ci.yml"):
            text = path.read_text(encoding="utf-8")
            self.assertIn("uv run", text, path)
            self.assertNotIn("pip install", text, path)
        self.assertNotIn("Plain queries are read-only.", (ROOT / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
