from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "okf-wiki"
SCAFFOLD = SKILL / "scripts" / "scaffold_wiki.py"
VALIDATE = SKILL / "scripts" / "validate_okf.py"
TIMESTAMP = "2026-06-28T00:00:00Z"


def run_script(script: Path, *args: object) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *(str(arg) for arg in args)],
        check=False,
        capture_output=True,
        text=True,
    )


class ScaffoldAndValidateTests(unittest.TestCase):
    def scaffold(self, project: Path) -> subprocess.CompletedProcess[str]:
        return run_script(
            SCAFFOLD,
            project,
            "--title",
            "Test Wiki",
            "--scope",
            "A deterministic test wiki.",
            "--timestamp",
            TIMESTAMP,
        )

    def test_scaffold_is_strictly_valid(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            result = self.scaffold(project)
            self.assertEqual(result.returncode, 0, result.stderr)
            # Source folders are existing evidence; the scaffold must not create raw/.
            self.assertFalse((project / "raw").exists())
            self.assertTrue((bundle / "schema.md").is_file())
            self.assertFalse((bundle / "sources").exists())
            self.assertNotIn("source_roots", (bundle / "index.md").read_text(encoding="utf-8"))
            self.assertIn("[[schema|Wiki schema]]", (bundle / "index.md").read_text(encoding="utf-8"))
            self.assertIn("[[log|Update log]]", (bundle / "index.md").read_text(encoding="utf-8"))

            validation = run_script(VALIDATE, bundle, "--graph", "--strict", "--json")
            self.assertEqual(validation.returncode, 0, validation.stdout + validation.stderr)
            report = json.loads(validation.stdout)
            self.assertTrue(report["valid"])
            self.assertEqual(report["errors"], [])
            self.assertEqual(report["warnings"], [])

    def test_scaffold_preserves_existing_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            schema = bundle / "schema.md"
            schema.write_text("user-owned content\n", encoding="utf-8")
            raw = project / "raw" / "existing-source.md"
            raw.parent.mkdir(parents=True)
            raw.write_text("immutable evidence\n", encoding="utf-8")

            result = self.scaffold(project)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Preserved: wiki/schema.md", result.stdout)
            self.assertEqual(schema.read_text(encoding="utf-8"), "user-owned content\n")
            self.assertEqual(raw.read_text(encoding="utf-8"), "immutable evidence\n")

    def test_raw_markdown_is_outside_okf_validation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            (project / "raw").mkdir()
            (project / "raw" / "untyped.md").write_text(
                "# Raw Markdown\n\nRaw files do not require OKF frontmatter.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--strict", "--json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_scaffold_rejects_timestamp_without_timezone(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = run_script(
                SCAFFOLD,
                Path(directory) / "project",
                "--title",
                "Test Wiki",
                "--timestamp",
                "2026-06-28T00:00:00",
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("with timezone", result.stderr)

    def test_scaffold_normalizes_basic_iso_timestamp(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            result = run_script(
                SCAFFOLD,
                project,
                "--title",
                "Test Wiki",
                "--timestamp",
                "20260628T000000+0000",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("timestamp: 2026-06-28T00:00:00Z", (bundle / "schema.md").read_text(encoding="utf-8"))
            self.assertIn("## 2026-06-28", (bundle / "log.md").read_text(encoding="utf-8"))

            validation = run_script(VALIDATE, bundle, "--strict", "--json")
            self.assertEqual(validation.returncode, 0, validation.stdout + validation.stderr)

    def test_scaffold_rejects_empty_title_and_scope(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            empty_title = run_script(SCAFFOLD, root / "title", "--title", "   ")
            empty_scope = run_script(
                SCAFFOLD,
                root / "scope",
                "--title",
                "Test Wiki",
                "--scope",
                "   ",
            )
            self.assertEqual(empty_title.returncode, 2)
            self.assertIn("--title must not be empty", empty_title.stderr)
            self.assertEqual(empty_scope.returncode, 2)
            self.assertIn("--scope must not be empty", empty_scope.stderr)

    def test_valid_nested_yaml_metadata_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            concept = bundle / "concepts" / "nested.md"
            concept.write_text(
                """---
type: Concept
title: Nested metadata
metadata:
  owner: example-team
  labels:
    - portability
    - okf
---

Valid producer-defined YAML metadata.
""",
                encoding="utf-8",
            )
            index = bundle / "concepts" / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8")
                + "\n* [[concepts/nested|Nested metadata]] - Valid nested metadata.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--strict", "--json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_malformed_yaml_is_a_conformance_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            concept = bundle / "concepts" / "malformed.md"
            concept.write_text(
                "---\ntype: Concept\ntags: [broken\n---\n\nMalformed YAML.\n",
                encoding="utf-8",
            )
            index = bundle / "concepts" / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8")
                + "\n* [[concepts/malformed|Malformed]] - Invalid frontmatter.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertIn("invalid-frontmatter", {item["code"] for item in report["errors"]})

    def test_invalid_utf8_returns_structured_encoding_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            (bundle / "concepts" / "invalid.md").write_bytes(b"\xff\xfe")

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertIn("encoding", {item["code"] for item in report["errors"]})

    def test_obsidian_links_are_parsed_without_code_false_positives(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            concept = bundle / "concepts" / "reference_(draft).md"
            concept.write_text(
                """---
type: Concept
title: Obsidian-link target
description: A concept indexed with Obsidian link syntax.
---

See [[concepts/reference_(draft)|this concept]].

`[[concepts/missing-inline|Inline code]]`

```markdown
[[concepts/missing-fenced|Fenced code]]
```

[External source](https://example.org/reference)
""",
                encoding="utf-8",
            )
            index = bundle / "concepts" / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8")
                + "\n* [[concepts/reference_(draft)|Obsidian-link target]] - An Obsidian index entry.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--strict", "--json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["warnings"], [])

    def test_embedded_mermaid_block_validates_and_is_not_parsed_as_links(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            (bundle / "concepts" / "hub.md").write_text(
                f"""---
type: Synthesis
title: Lease comparison
timestamp: {TIMESTAMP}
---

Prose link to [[concepts/leaf|Leaf]] keeps the graph connected.

```mermaid
graph TD
  A[Leader leases] --> B[10s design note]
  A --> C[30s ops review]
  C -.-> D[[concepts/does-not-exist]]
```
""",
                encoding="utf-8",
            )
            (bundle / "concepts" / "leaf.md").write_text(
                f"---\ntype: Concept\ntitle: Leaf\ntimestamp: {TIMESTAMP}\n---\n\nBack to [[concepts/hub|Lease comparison]].\n",
                encoding="utf-8",
            )
            index = bundle / "concepts" / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8")
                + "\n* [[concepts/hub|Lease comparison]] - Embeds a mermaid diagram.\n"
                + "* [[concepts/leaf|Leaf]] - Linked from the diagrammed page.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--graph", "--strict", "--json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["errors"], [])
            # The [[...]] inside the fenced mermaid block must not surface as a broken link.
            self.assertEqual(report["warnings"], [])

    def test_local_markdown_link_is_profile_warning(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            concept = bundle / "concepts" / "markdown-link.md"
            concept.write_text(
                """---
type: Concept
title: Markdown local link
---

See the [wiki schema](../schema.md).
""",
                encoding="utf-8",
            )
            index = bundle / "concepts" / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8")
                + "\n* [[concepts/markdown-link|Markdown local link]] - A local Markdown-link violation.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertIn("markdown-local-link", {item["code"] for item in report["warnings"]})
            strict = run_script(VALIDATE, bundle, "--strict")
            self.assertEqual(strict.returncode, 2)

    def test_graph_lint_detects_index_only_orphan(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)

            concepts = {
                "hub.md": """---
type: Concept
title: Hub
---

See [[concepts/leaf|Leaf]].
""",
                "leaf.md": """---
type: Concept
title: Leaf
---

See [[concepts/hub|Hub]].
""",
                "orphan.md": """---
type: Concept
title: Index-only orphan
---

This page has no concept-level inbound link.
""",
            }
            for name, content in concepts.items():
                (bundle / "concepts" / name).write_text(content, encoding="utf-8")

            index = bundle / "concepts" / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8")
                + "\n* [[concepts/hub|Hub]] - Links to the leaf.\n"
                + "* [[concepts/leaf|Leaf]] - Links to the hub.\n"
                + "* [[concepts/orphan|Index-only orphan]] - Has no concept-level inbound link.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--graph", "--json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            graph_warnings = [
                item for item in report["warnings"] if item["code"] == "no-concept-inbound-link"
            ]
            self.assertEqual([item["path"] for item in graph_warnings], ["concepts/orphan.md"])

            strict = run_script(VALIDATE, bundle, "--graph", "--strict")
            self.assertEqual(strict.returncode, 2)

    def test_missing_type_is_a_conformance_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            concept = bundle / "concepts" / "broken.md"
            concept.write_text("---\ntitle: Broken\n---\n\nNo type.\n", encoding="utf-8")

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 1)
            report = json.loads(result.stdout)
            self.assertIn("missing-type", {item["code"] for item in report["errors"]})

    def test_unknown_type_is_allowed_and_broken_link_is_warning(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            concept = bundle / "concepts" / "custom.md"
            concept.write_text(
                f"""---
type: Domain-Specific Artifact
title: Custom
timestamp: {TIMESTAMP}
---

See [[concepts/future|future knowledge]].
""",
                encoding="utf-8",
            )
            index = bundle / "concepts" / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8") + "\n* [[concepts/custom|Custom]] - A custom type.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 0, result.stdout)
            report = json.loads(result.stdout)
            self.assertEqual(report["errors"], [])
            self.assertIn("broken-link", {item["code"] for item in report["warnings"]})
            strict = run_script(VALIDATE, bundle, "--strict")
            self.assertEqual(strict.returncode, 2)

    def test_concept_citation_resolves_sibling_raw_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            raw = project / "raw" / "papers" / "example.md"
            raw.parent.mkdir(parents=True)
            raw.write_text("immutable evidence\n", encoding="utf-8")
            concept = bundle / "concepts" / "example.md"
            concept.write_text(
                f"""---
type: Concept
title: Example concept
description: Knowledge compiled from the example paper.
timestamp: {TIMESTAMP}
---

# Citations

[1] [[raw/papers/example|Preserved raw source]] — [Original](https://example.org/paper)
""",
                encoding="utf-8",
            )
            index = bundle / "concepts" / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8")
                + "\n* [[concepts/example|Example concept]] - Compiled knowledge.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--strict", "--json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["errors"], [])
            self.assertEqual(report["warnings"], [])

    def test_missing_raw_citation_is_warning(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            concept = bundle / "concepts" / "missing.md"
            concept.write_text(
                f"""---
type: Concept
title: Missing evidence
timestamp: {TIMESTAMP}
---

# Citations

[[raw/missing|Open the raw source]].
""",
                encoding="utf-8",
            )
            index = bundle / "concepts" / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8")
                + "\n* [[concepts/missing|Missing evidence]] - Concept with unavailable evidence.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 0)
            report = json.loads(result.stdout)
            codes = {item["code"] for item in report["warnings"]}
            self.assertIn("broken-source-link", codes)

    def test_nested_index_frontmatter_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            (bundle / "concepts" / "index.md").write_text(
                '---\nokf_version: "0.1"\n---\n\n# Concepts\n',
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 1)
            report = json.loads(result.stdout)
            self.assertIn("nested-index-frontmatter", {item["code"] for item in report["errors"]})

    def test_log_requires_iso_date_headings(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            (bundle / "log.md").write_text(
                "# Update Log\n\n## [2026-06-28] ingest\n\n* Added a source.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 1)
            report = json.loads(result.stdout)
            self.assertIn("log-date-heading", {item["code"] for item in report["errors"]})

    def test_log_must_be_newest_first(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            (bundle / "log.md").write_text(
                "# Update Log\n\n## 2026-06-01\n\n* Older.\n\n## 2026-06-28\n\n* Newer.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertIn("log-order", {item["code"] for item in report["errors"]})

    def test_reserved_log_rejects_frontmatter_and_requires_heading(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            (bundle / "log.md").write_text(
                "---\ntype: Log\n---\n\nNo H1 and no dated entries.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            error_codes = {item["code"] for item in report["errors"]}
            self.assertIn("log-frontmatter", error_codes)
            self.assertIn("log-heading", error_codes)
            self.assertIn("empty-log", {item["code"] for item in report["warnings"]})

    def test_concept_without_frontmatter_is_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            (bundle / "concepts" / "bare.md").write_text(
                "# Bare concept\n\nNo YAML frontmatter at all.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertIn("missing-frontmatter", {item["code"] for item in report["errors"]})

    def test_root_index_requires_h1_and_flags_unknown_okf_version(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            (bundle / "index.md").write_text(
                '---\nokf_version: "9.9"\n---\n\nNo level-one heading here.\n',
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertIn("index-heading", {item["code"] for item in report["errors"]})
            self.assertIn("okf-version", {item["code"] for item in report["warnings"]})

    def test_concept_absent_from_indexes_is_warning(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            (bundle / "concepts" / "hidden.md").write_text(
                f"---\ntype: Concept\ntitle: Hidden\ntimestamp: {TIMESTAMP}\n---\n\nNot linked from any index.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            not_indexed = [item for item in report["warnings"] if item["code"] == "not-indexed"]
            self.assertEqual([item["path"] for item in not_indexed], ["concepts/hidden.md"])

    def test_self_link_does_not_satisfy_graph_inbound(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            (bundle / "concepts" / "solo.md").write_text(
                f"""---
type: Concept
title: Solo
timestamp: {TIMESTAMP}
---

This page links only to [[concepts/solo|itself]].
""",
                encoding="utf-8",
            )
            index = bundle / "concepts" / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8") + "\n* [[concepts/solo|Solo]] - Self-link only.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--graph", "--json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            orphans = [item for item in report["warnings"] if item["code"] == "no-concept-inbound-link"]
            self.assertEqual([item["path"] for item in orphans], ["concepts/solo.md"])

    def test_malformed_root_index_frontmatter_is_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            (bundle / "index.md").write_text(
                "---\nokf_version: [unclosed\n---\n\n# Root\n", encoding="utf-8"
            )

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertIn("invalid-index-frontmatter", {item["code"] for item in report["errors"]})

    def test_calendar_invalid_log_date_is_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            (bundle / "log.md").write_text(
                "# Update Log\n\n## 2026-13-45\n\n* Impossible date.\n", encoding="utf-8"
            )

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertIn("log-date", {item["code"] for item in report["errors"]})

    def test_non_iso_timestamp_is_warning(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            concept = bundle / "concepts" / "ts.md"
            concept.write_text(
                "---\ntype: Concept\ntitle: Bad timestamp\ntimestamp: yesterday\n---\n\nBody.\n",
                encoding="utf-8",
            )
            index = bundle / "concepts" / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8") + "\n* [[concepts/ts|Bad timestamp]] - Non-ISO ts.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertIn("timestamp-format", {item["code"] for item in report["warnings"]})
            self.assertEqual(report["errors"], [])
            self.assertEqual(run_script(VALIDATE, bundle, "--strict").returncode, 2)

    def test_link_outside_wiki_and_raw_is_warning(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            concept = bundle / "concepts" / "escape.md"
            concept.write_text(
                f"---\ntype: Concept\ntitle: Escape\ntimestamp: {TIMESTAMP}\n---\n\nSee [[../../outside|elsewhere]].\n",
                encoding="utf-8",
            )
            index = bundle / "concepts" / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8") + "\n* [[concepts/escape|Escape]] - Leaves the bundle.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertIn("out-of-bundle-link", {item["code"] for item in report["warnings"]})

    def scaffold_with_roots(
        self, project: Path, *roots: str
    ) -> subprocess.CompletedProcess[str]:
        root_args: list[object] = []
        for root in roots:
            root_args.extend(["--source-root", root])
        return run_script(
            SCAFFOLD,
            project,
            "--title",
            "Test Wiki",
            "--scope",
            "A deterministic test wiki.",
            "--timestamp",
            TIMESTAMP,
            *root_args,
        )

    def test_scaffold_records_source_roots_and_creates_no_raw(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            result = self.scaffold_with_roots(project, "docs", "data")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((project / "raw").exists())
            self.assertIn(
                'source_roots: ["docs", "data"]',
                (bundle / "index.md").read_text(encoding="utf-8"),
            )

            validation = run_script(VALIDATE, bundle, "--graph", "--strict", "--json")
            self.assertEqual(validation.returncode, 0, validation.stdout + validation.stderr)

    def test_scaffold_rejects_unsafe_source_roots(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            for source_root in (
                "wiki",
                "wiki/evidence",
                "../outside",
                "/absolute",
                r"C:\absolute",
                r"C:relative",
            ):
                with self.subTest(source_root=source_root):
                    result = self.scaffold_with_roots(project, source_root)
                    self.assertEqual(result.returncode, 2)
                    self.assertIn("project-relative folder outside wiki/", result.stderr)

    def test_validator_rejects_unsafe_source_roots(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold(project).returncode, 0)
            index = bundle / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8").replace(
                    'okf_version: "0.1"',
                    'okf_version: "0.1"\nsource_roots: ["../outside"]',
                ),
                encoding="utf-8",
            )

            configured = run_script(VALIDATE, bundle, "--json")
            self.assertEqual(configured.returncode, 1, configured.stdout + configured.stderr)
            self.assertIn(
                "invalid-source-root",
                {item["code"] for item in json.loads(configured.stdout)["errors"]},
            )

            overridden = run_script(
                VALIDATE, bundle, "--source-root", "../outside", "--json"
            )
            self.assertEqual(overridden.returncode, 1, overridden.stdout + overridden.stderr)
            self.assertIn(
                "invalid-source-root",
                {item["code"] for item in json.loads(overridden.stdout)["errors"]},
            )

    def test_validator_resolves_configured_source_root_citation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            self.assertEqual(self.scaffold_with_roots(project, "docs").returncode, 0)
            source = project / "docs" / "papers" / "example.md"
            source.parent.mkdir(parents=True)
            source.write_text("immutable evidence\n", encoding="utf-8")
            concept = bundle / "concepts" / "example.md"
            concept.write_text(
                f"""---
type: Concept
title: Example concept
description: Knowledge compiled from the docs folder.
timestamp: {TIMESTAMP}
---

# Citations

[1] [[docs/papers/example|Source]] — [Original](https://example.org/paper)
""",
                encoding="utf-8",
            )
            index = bundle / "concepts" / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8")
                + "\n* [[concepts/example|Example concept]] - Compiled knowledge.\n",
                encoding="utf-8",
            )

            result = run_script(VALIDATE, bundle, "--strict", "--json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["errors"], [])
            self.assertEqual(report["warnings"], [])

    def test_source_root_flag_overrides_index_configuration(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            # Default scaffold records no source_roots, so it falls back to raw/.
            self.assertEqual(self.scaffold(project).returncode, 0)
            source = project / "docs" / "note.md"
            source.parent.mkdir(parents=True)
            source.write_text("evidence\n", encoding="utf-8")
            concept = bundle / "concepts" / "uses-docs.md"
            concept.write_text(
                f"---\ntype: Concept\ntitle: Uses docs\ntimestamp: {TIMESTAMP}\n---\n\n"
                "# Citations\n\n[1] [[docs/note|Source]]\n",
                encoding="utf-8",
            )
            index = bundle / "concepts" / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8")
                + "\n* [[concepts/uses-docs|Uses docs]] - Cites the docs folder.\n",
                encoding="utf-8",
            )

            # Under the raw/ default, docs/ is not a source root, so the link is broken.
            default = json.loads(run_script(VALIDATE, bundle, "--json").stdout)
            self.assertIn("broken-link", {item["code"] for item in default["warnings"]})

            # Overriding with --source-root docs resolves the citation cleanly.
            overridden = run_script(VALIDATE, bundle, "--source-root", "docs", "--strict", "--json")
            self.assertEqual(overridden.returncode, 0, overridden.stdout + overridden.stderr)
            report = json.loads(overridden.stdout)
            self.assertEqual(report["warnings"], [])

    def test_scaffold_rejects_project_root_that_is_a_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "not-a-dir"
            target.write_text("x", encoding="utf-8")
            result = run_script(
                SCAFFOLD, target, "--title", "Test Wiki", "--timestamp", TIMESTAMP
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("not a directory", result.stderr)

    def test_missing_and_empty_bundles_are_errors(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            missing = run_script(VALIDATE, Path(directory) / "absent", "--json")
            self.assertEqual(missing.returncode, 1, missing.stdout + missing.stderr)
            self.assertIn(
                "bundle-not-found", {item["code"] for item in json.loads(missing.stdout)["errors"]}
            )

            empty_bundle = Path(directory) / "empty"
            empty_bundle.mkdir()
            empty = run_script(VALIDATE, empty_bundle, "--json")
            self.assertEqual(empty.returncode, 1, empty.stdout + empty.stderr)
            self.assertIn(
                "empty-bundle", {item["code"] for item in json.loads(empty.stdout)["errors"]}
            )

    def test_scaffold_dry_run_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            result = run_script(
                SCAFFOLD,
                project,
                "--title",
                "Dry Run Wiki",
                "--scope",
                "A deterministic test wiki.",
                "--timestamp",
                TIMESTAMP,
                "--dry-run",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Would create: wiki/index.md", result.stdout)
            self.assertFalse(project.exists())

    def test_scaffold_normalizes_timezone_offset_to_utc(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            bundle = project / "wiki"
            result = run_script(
                SCAFFOLD,
                project,
                "--title",
                "Offset Wiki",
                "--timestamp",
                "2026-06-28T05:30:00+05:30",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(
                "timestamp: 2026-06-28T00:00:00Z", (bundle / "schema.md").read_text(encoding="utf-8")
            )
            self.assertIn("## 2026-06-28", (bundle / "log.md").read_text(encoding="utf-8"))

            validation = run_script(VALIDATE, bundle, "--graph", "--strict", "--json")
            self.assertEqual(validation.returncode, 0, validation.stdout + validation.stderr)

    def test_scaffold_rejects_invalid_calendar_date(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = run_script(
                SCAFFOLD,
                Path(directory) / "project",
                "--title",
                "Bad Date Wiki",
                "--timestamp",
                "2026-13-01T00:00:00Z",
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("ISO 8601 calendar datetime", result.stderr)


if __name__ == "__main__":
    unittest.main()
