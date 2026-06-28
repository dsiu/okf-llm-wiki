#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = []
# ///
"""Create additive raw/ and OKF wiki/ layers for an LLM-wiki project."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict


ISO_INPUT_TIMESTAMP = re.compile(
    r"^(?P<year>\d{4})-?(?P<month>\d{2})-?(?P<day>\d{2})"
    r"T(?P<hour>\d{2}):?(?P<minute>\d{2}):?(?P<second>\d{2})"
    r"(?P<fraction>[\.,]\d+)?(?P<zone>Z|[+-]\d{2}:?\d{2})$"
)


def yaml_string(value: str) -> str:
    """Return a JSON string, which is also a valid YAML string."""
    return json.dumps(value, ensure_ascii=False)


def build_files(title: str, scope: str, timestamp: str) -> Dict[str, str]:
    date = timestamp[:10]
    q_title = yaml_string(f"{title} schema")
    q_description = yaml_string(f"Scope and maintenance rules for {title}.")
    return {
        "raw/.gitkeep": "",
        "wiki/index.md": f"""---
okf_version: "0.1"
---

# {title}

{scope}

## Navigate

* [[schema|Wiki schema]] - Scope, conventions, and open questions.
* [[concepts/index|Concepts]] - Compiled topic knowledge.
* [[entities/index|Entities]] - People, organizations, tools, places, and other named entities.
* [[syntheses/index|Syntheses]] - Durable analyses produced from wiki knowledge.
* [[log|Update log]] - Newest-first history of ingests, queries, lint passes, and other operations.
""",
        "wiki/log.md": f"""# Update Log

## {date}

* **Initialization**: Created sibling `raw/` and OKF `wiki/` layers for {title}.
""",
        "wiki/schema.md": f"""---
type: Wiki Schema
title: {q_title}
description: {q_description}
tags: [meta, governance]
timestamp: {timestamp}
created: {date}
---

# Scope

{scope}

## Architecture

* Preserve source-of-truth evidence under sibling `raw/`.
* Compile and maintain OKF knowledge under `wiki/`.
* Cite preserved raw files and canonical external sources from compiled wiki concepts.

## Exclusions

* Add subjects this wiki intentionally does not cover.

# Conventions

* Never rewrite existing raw sources during compilation.
* Use Obsidian `[[target|label]]` links for local wiki and raw files.
* Use standard Markdown links only for external URLs.
* Cite raw artifacts and canonical URLs for material external claims.
* Record unresolved disagreements instead of forcing consensus.
* Discuss takeaways before high-impact or ambiguous ingests; continue directly for routine ingests unless review-first operation is requested.
* Record completed ingests, queries, saved outputs, lint passes, migrations, fixes, and schema changes in `wiki/log.md` unless the user explicitly requests no file changes.
* Keep durable query outputs in typed Markdown concepts; use `wiki/assets/` only for optional companion files.
* Revisit this schema when repeated work establishes a stable maintenance convention.

# Concept types

* `Concept` - Maintained knowledge about a stable subject.
* `Entity` - Maintained knowledge about a named entity.
* `Synthesis` - A durable answer, comparison, or analysis.
* `Reference` - Optional analysis of a source when that page adds knowledge.
* `Wiki Schema` - Scope and governance for the wiki.

# Open Questions

* Add questions that should guide future sourcing and synthesis.
""",
        "wiki/concepts/index.md": """# Concepts

Compiled knowledge pages, grouped by topic.
""",
        "wiki/entities/index.md": """# Entities

People, organizations, tools, places, works, and other named entities.
""",
        "wiki/syntheses/index.md": """# Syntheses

Durable comparisons, analyses, and archived answers.
""",
    }


def scaffold(root: Path, files: Dict[str, str], dry_run: bool = False) -> tuple[list[str], list[str]]:
    created: list[str] = []
    preserved: list[str] = []

    if root.exists() and not root.is_dir():
        raise ValueError(f"Project root exists and is not a directory: {root}")

    for relative, content in files.items():
        destination = root / relative
        if destination.exists():
            preserved.append(relative)
            continue
        created.append(relative)
        if not dry_run:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(content, encoding="utf-8")

    return created, preserved


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_root", type=Path, help="Project root that will contain raw/ and wiki/")
    parser.add_argument("--title", required=True, help="Human-readable wiki title")
    parser.add_argument(
        "--scope",
        default="A compounding knowledge base maintained from curated raw sources.",
        help="One-sentence scope written into wiki/index.md and wiki/schema.md",
    )
    parser.add_argument(
        "--timestamp",
        help="ISO 8601 timestamp with timezone for deterministic runs (default: current UTC time)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Report changes without writing")
    return parser.parse_args(argv)


def normalize_timestamp(value: str) -> str:
    match = ISO_INPUT_TIMESTAMP.fullmatch(value)
    if match is None:
        raise ValueError("--timestamp must be an ISO 8601 calendar datetime with timezone")

    zone = match.group("zone")
    if zone != "Z" and ":" not in zone:
        zone = f"{zone[:3]}:{zone[3:]}"
    fraction = (match.group("fraction") or "").replace(",", ".")
    canonical = (
        f"{match.group('year')}-{match.group('month')}-{match.group('day')}"
        f"T{match.group('hour')}:{match.group('minute')}:{match.group('second')}"
        f"{fraction}{zone}"
    )
    try:
        parsed = datetime.fromisoformat(canonical.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("--timestamp must be an ISO 8601 calendar datetime with timezone") from exc
    normalized = parsed.astimezone(timezone.utc).isoformat()
    return normalized.replace("+00:00", "Z")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    title = args.title.strip()
    scope = args.scope.strip()
    if not title:
        print("error: --title must not be empty", file=sys.stderr)
        return 2
    if not scope:
        print("error: --scope must not be empty", file=sys.stderr)
        return 2

    raw_timestamp = args.timestamp or datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    try:
        timestamp = normalize_timestamp(raw_timestamp)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    try:
        created, preserved = scaffold(
            args.project_root.expanduser(),
            build_files(title, scope, timestamp),
            dry_run=args.dry_run,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    action = "Would create" if args.dry_run else "Created"
    for path in created:
        print(f"{action}: {path}")
    for path in preserved:
        print(f"Preserved: {path}")
    if not created:
        print("No changes needed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
