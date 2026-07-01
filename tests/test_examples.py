from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALIDATE = ROOT / "skills" / "okf-wiki" / "scripts" / "validate_okf.py"
EXAMPLES = {
    "01-retry-guidance": {
        "source_roots": ("engineering", "operations", "analytics", "clients"),
        "source_files": 4,
        "wiki_files": (
            "wiki/concepts/api-retry-policy.md",
            "wiki/concepts/retry-observability.md",
            "wiki/entities/android-client-sdk.md",
            "wiki/entities/ios-client-sdk.md",
            "wiki/syntheses/retry-client-remediation.md",
        ),
    },
    "02-cache-policy-conflict": {
        "source_roots": ("product", "reliability", "analytics", "platform"),
        "source_files": 5,
        "wiki_files": (
            "wiki/concepts/cache-ttl.md",
            "wiki/concepts/cache-rollout-guardrails.md",
            "wiki/entities/inventory-origin-service.md",
            "wiki/entities/cache-control-service.md",
            "wiki/syntheses/cache-policy-decision.md",
            "wiki/syntheses/cache-rollout-plan.md",
        ),
    },
}


class ExampleTests(unittest.TestCase):
    def test_examples_are_documented_complete_projects(self) -> None:
        for name, expected in EXAMPLES.items():
            with self.subTest(example=name):
                root = ROOT / "examples" / name
                guide = (root / "README.md").read_text(encoding="utf-8")
                self.assertIn("$okf-wiki", guide)
                self.assertFalse((root / "raw").exists(), "legacy raw/ folder should be gone")

                index_text = (root / "wiki" / "index.md").read_text(encoding="utf-8")
                self.assertIn("source_roots:", index_text)
                source_files = []
                for source_root in expected["source_roots"]:
                    self.assertIn(source_root, index_text, source_root)
                    source_dir = root / source_root
                    self.assertTrue(source_dir.is_dir(), source_root)
                    source_files.extend(
                        path
                        for path in source_dir.rglob("*")
                        if path.is_file() and not path.name.startswith(".")
                    )
                self.assertEqual(len(source_files), expected["source_files"])
                for relative in expected["wiki_files"]:
                    self.assertTrue((root / relative).is_file(), relative)
                entity_pages = list((root / "wiki" / "entities").glob("*.md"))
                synthesis_pages = list((root / "wiki" / "syntheses").glob("*.md"))
                self.assertGreater(len([path for path in entity_pages if path.name != "index.md"]), 0)
                self.assertGreater(len([path for path in synthesis_pages if path.name != "index.md"]), 0)

    def test_structured_sources_are_parseable(self) -> None:
        for path in (ROOT / "examples").rglob("*.json"):
            with self.subTest(source=path):
                json.loads(path.read_text(encoding="utf-8"))

    def test_example_wikis_are_strictly_valid(self) -> None:
        for name in EXAMPLES:
            with self.subTest(example=name):
                bundle = ROOT / "examples" / name / "wiki"
                result = subprocess.run(
                    [sys.executable, str(VALIDATE), str(bundle), "--graph", "--strict", "--json"],
                    check=False,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual(report["errors"], [])
                self.assertEqual(report["warnings"], [])


if __name__ == "__main__":
    unittest.main()
