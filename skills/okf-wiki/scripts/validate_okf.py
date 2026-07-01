#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = [
#     "markdown-it-py>=3.0,<5",
#     "pyyaml>=6.0,<7",
# ]
# ///
"""Validate an Obsidian-linked OKF v0.1 wiki/ bundle and its source folders.

Source folders ("source roots") hold the immutable evidence the wiki compiles from.
They are recorded as ``source_roots`` in the bundle-root ``index.md`` frontmatter and may
be overridden with ``--source-root``. When unset they default to a sibling ``raw/`` folder,
preserving Karpathy's original layout.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from datetime import date, datetime
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any, Dict, Optional, Sequence, Tuple
from urllib.parse import unquote, urlparse

DEFAULT_SOURCE_ROOTS: Tuple[str, ...] = ("raw",)

try:
    import yaml
except ImportError:
    yaml = None

try:
    from markdown_it import MarkdownIt
except ImportError:
    MarkdownIt = None

FRONTMATTER = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", re.DOTALL)
DATE_HEADING = re.compile(r"^## (\d{4}-\d{2}-\d{2})\s*$")
ANY_H2 = re.compile(r"^##\s+(.+?)\s*$")
ISO_TIMESTAMP = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$")
OBSIDIAN_LINK = re.compile(r"!?\[\[([^\[\]\n]+)\]\]")
MARKDOWN_PARSER = MarkdownIt("commonmark") if MarkdownIt is not None else None


@dataclass(frozen=True)
class Issue:
    severity: str
    code: str
    path: str
    message: str


def split_frontmatter(text: str) -> Tuple[Optional[str], str]:
    match = FRONTMATTER.match(text)
    if not match:
        return None, text
    return match.group(1), text[match.end() :]


def parse_yaml(block: str) -> Dict[str, Any]:
    if yaml is None:
        raise RuntimeError("PyYAML is required to parse OKF frontmatter")
    try:
        data = yaml.safe_load(block)
    except yaml.YAMLError as exc:
        raise ValueError(str(exc)) from exc

    if not isinstance(data, dict):
        raise ValueError("frontmatter must be a YAML mapping")
    return data


def normalize_source_root(value: Any) -> Optional[str]:
    """Return a clean project-relative source root, or None when invalid."""
    if not isinstance(value, str):
        return None
    name = value.strip().rstrip("/\\")
    path = PurePosixPath(name.replace("\\", "/"))
    windows_path = PureWindowsPath(name)
    if (
        not name
        or PurePosixPath(name).is_absolute()
        or windows_path.drive
        or any(part in {".", ".."} for part in path.parts)
        or (path.parts and path.parts[0] == "wiki")
    ):
        return None
    return path.as_posix()


def normalize_source_roots(value: Any) -> Tuple[str, ...]:
    """Clean a source_roots value into ordered, project-relative folder names.

    Returns the default sibling ``raw/`` root when no usable names remain.
    """
    if isinstance(value, str):
        items: Sequence[Any] = [value]
    elif isinstance(value, (list, tuple)):
        items = value
    else:
        return DEFAULT_SOURCE_ROOTS

    cleaned: list[str] = []
    for item in items:
        name = normalize_source_root(item)
        if name is not None and name not in cleaned:
            cleaned.append(name)
    return tuple(cleaned) or DEFAULT_SOURCE_ROOTS


def invalid_source_roots(value: Any) -> list[str]:
    """Return invalid entries from a configured source_roots value."""
    if isinstance(value, str):
        items: Sequence[Any] = [value]
    elif isinstance(value, (list, tuple)):
        items = value
    else:
        return [repr(value)]
    if not items:
        return [repr(value)]

    invalid: list[str] = []
    for item in items:
        if normalize_source_root(item) is None:
            invalid.append(repr(item))
    return invalid


def read_source_roots(bundle: Path) -> Tuple[str, ...]:
    """Read ``source_roots`` from the bundle-root index.md, defaulting to ``raw/``."""
    index = bundle / "index.md"
    if not index.is_file() or yaml is None:
        return DEFAULT_SOURCE_ROOTS
    try:
        block, _ = split_frontmatter(index.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        return DEFAULT_SOURCE_ROOTS
    if block is None:
        return DEFAULT_SOURCE_ROOTS
    try:
        metadata = parse_yaml(block)
    except ValueError:
        return DEFAULT_SOURCE_ROOTS
    return normalize_source_roots(metadata.get("source_roots"))


def markdown_links(text: str) -> list[str]:
    if MARKDOWN_PARSER is None:
        raise RuntimeError("markdown-it-py is required to parse Markdown links")

    links: list[str] = []
    for token in MARKDOWN_PARSER.parse(text):
        for child in token.children or []:
            if child.type != "link_open":
                continue
            target = child.attrGet("href")
            if target:
                links.append(target)
    return links


def obsidian_links(text: str) -> list[str]:
    if MARKDOWN_PARSER is None:
        raise RuntimeError("markdown-it-py is required to parse Obsidian links")

    links: list[str] = []
    for token in MARKDOWN_PARSER.parse(text):
        for child in token.children or []:
            if child.type != "text":
                continue
            for match in OBSIDIAN_LINK.finditer(child.content):
                target = match.group(1).split("|", 1)[0].strip()
                if target:
                    links.append(target)
    return links


def first_nonempty_line(body: str) -> str:
    return next((line.strip() for line in body.splitlines() if line.strip()), "")


def resolve_link(bundle: Path, document: Path, target: str) -> Optional[Path]:
    target = target.strip()
    if target.startswith("<") and ">" in target:
        target = target[1 : target.index(">")]
    target = target.split(" ", 1)[0]
    parsed = urlparse(target)
    if parsed.scheme or target.startswith("//") or target.startswith("#"):
        return None
    path_part = unquote(target.split("#", 1)[0].split("?", 1)[0])
    if not path_part:
        return None
    if path_part.startswith("/"):
        candidate = bundle / path_part.lstrip("/")
    else:
        candidate = document.parent / path_part
    if candidate.is_dir():
        candidate = candidate / "index.md"
    return candidate.resolve(strict=False)


def resolve_obsidian_link(
    bundle: Path, target: str, source_roots: Sequence[str] = DEFAULT_SOURCE_ROOTS
) -> Optional[Path]:
    target = unquote(target.strip())
    path_part = target.split("#", 1)[0].strip()
    if not path_part:
        return None

    sibling_prefixes = tuple(f"{root}/" for root in source_roots) + ("wiki/",)
    if path_part.startswith("/"):
        candidate = bundle / path_part.lstrip("/")
    elif path_part.startswith(sibling_prefixes):
        candidate = bundle.parent / path_part
    else:
        candidate = bundle / path_part

    if candidate.is_dir():
        candidate = candidate / "index.md"
    elif not candidate.suffix:
        markdown_candidate = Path(f"{candidate}.md")
        if markdown_candidate.exists():
            candidate = markdown_candidate
        elif "/" not in path_part:
            matches = list(bundle.rglob(f"{path_part}.md"))
            for root in source_roots:
                source_root = bundle.parent / root
                if source_root.is_dir():
                    matches.extend(source_root.rglob(f"{path_part}.md"))
            if len(matches) == 1:
                candidate = matches[0]
            else:
                candidate = markdown_candidate
        else:
            candidate = markdown_candidate

    return candidate.resolve(strict=False)


def markdown_files(bundle: Path) -> list[Path]:
    return sorted(path for path in bundle.rglob("*.md") if path.is_file())


def validate_concept(bundle: Path, path: Path, relative: str, text: str) -> list[Issue]:
    issues: list[Issue] = []
    block, _ = split_frontmatter(text)
    if block is None:
        return [Issue("error", "missing-frontmatter", relative, "Concept document must start with YAML frontmatter.")]
    try:
        metadata = parse_yaml(block)
    except ValueError as exc:
        return [Issue("error", "invalid-frontmatter", relative, str(exc))]

    concept_type = metadata.get("type")
    if not isinstance(concept_type, str) or not concept_type.strip():
        issues.append(Issue("error", "missing-type", relative, "Frontmatter must contain a non-empty string 'type'."))

    timestamp = metadata.get("timestamp")
    if timestamp is not None:
        rendered = timestamp.isoformat() if isinstance(timestamp, (date, datetime)) else str(timestamp)
        if not ISO_TIMESTAMP.match(rendered):
            issues.append(
                Issue(
                    "warning",
                    "timestamp-format",
                    relative,
                    "timestamp should be an ISO 8601 datetime with timezone.",
                )
            )
    return issues


def validate_index(bundle: Path, path: Path, relative: str, text: str) -> list[Issue]:
    issues: list[Issue] = []
    block, body = split_frontmatter(text)
    if block is not None:
        if path != bundle / "index.md":
            issues.append(Issue("error", "nested-index-frontmatter", relative, "Only the bundle-root index may have frontmatter."))
        else:
            try:
                metadata = parse_yaml(block)
            except ValueError as exc:
                issues.append(Issue("error", "invalid-index-frontmatter", relative, str(exc)))
            else:
                version = metadata.get("okf_version")
                if version is not None and str(version) != "0.1":
                    issues.append(
                        Issue("warning", "okf-version", relative, f"Validator targets OKF 0.1, not {version!r}.")
                    )
                if "source_roots" in metadata:
                    invalid = invalid_source_roots(metadata["source_roots"])
                    if invalid:
                        issues.append(
                            Issue(
                                "error",
                                "invalid-source-root",
                                relative,
                                "source_roots entries must be project-relative folders outside wiki/: "
                                + ", ".join(invalid),
                            )
                        )

    if not first_nonempty_line(body).startswith("# "):
        issues.append(Issue("error", "index-heading", relative, "Index body must start with an H1 section heading."))
    return issues


def validate_log(relative: str, text: str) -> list[Issue]:
    issues: list[Issue] = []
    block, body = split_frontmatter(text)
    if block is not None:
        issues.append(Issue("error", "log-frontmatter", relative, "Reserved log.md files must not have frontmatter."))
    if not first_nonempty_line(body).startswith("# "):
        issues.append(Issue("error", "log-heading", relative, "Log body must start with an H1 heading."))

    dates: list[str] = []
    for line in body.splitlines():
        match = ANY_H2.match(line)
        if not match:
            continue
        date_match = DATE_HEADING.match(line)
        if not date_match:
            issues.append(
                Issue("error", "log-date-heading", relative, f"Log H2 heading must be YYYY-MM-DD: {match.group(1)!r}.")
            )
            continue
        value = date_match.group(1)
        try:
            date.fromisoformat(value)
        except ValueError:
            issues.append(Issue("error", "log-date", relative, f"Invalid ISO date heading: {value}."))
        dates.append(value)

    if not dates:
        issues.append(Issue("warning", "empty-log", relative, "Log has no YYYY-MM-DD entries."))
    elif dates != sorted(dates, reverse=True):
        issues.append(Issue("error", "log-order", relative, "Log date headings must be newest first."))
    return issues


def collect_index_targets(
    bundle: Path, documents: Mapping[Path, str], source_roots: Sequence[str] = DEFAULT_SOURCE_ROOTS
) -> set[Path]:
    targets: set[Path] = set()
    for path, text in documents.items():
        if path.name != "index.md":
            continue
        _, body = split_frontmatter(text)
        for raw_target in obsidian_links(body):
            resolved = resolve_obsidian_link(bundle, raw_target, source_roots)
            if resolved is not None:
                targets.add(resolved)
        for raw_target in markdown_links(body):
            resolved = resolve_link(bundle, path, raw_target)
            if resolved is not None:
                targets.add(resolved)
    return targets


def validate_links(
    bundle: Path, documents: Mapping[Path, str], source_roots: Sequence[str] = DEFAULT_SOURCE_ROOTS
) -> list[Issue]:
    issues: list[Issue] = []
    bundle_root = bundle.resolve()
    source_root_paths = [(bundle.parent / root).resolve() for root in source_roots]
    source_roots_label = ", ".join(f"{root}/" for root in source_roots)

    def validate_resolved(relative: str, raw_target: str, resolved: Path) -> None:
        try:
            resolved.relative_to(bundle_root)
        except ValueError:
            for source_root in source_root_paths:
                try:
                    resolved.relative_to(source_root)
                except ValueError:
                    continue
                if not resolved.exists():
                    issues.append(
                        Issue(
                            "warning",
                            "broken-source-link",
                            relative,
                            f"Source link target does not exist: {raw_target}.",
                        )
                    )
                return
            issues.append(
                Issue(
                    "warning",
                    "out-of-bundle-link",
                    relative,
                    f"Link leaves wiki/ and source folders ({source_roots_label}): {raw_target}.",
                )
            )
            return
        if not resolved.exists():
            issues.append(Issue("warning", "broken-link", relative, f"Link target does not exist: {raw_target}."))

    for path, text in documents.items():
        relative = path.relative_to(bundle).as_posix()

        for raw_target in obsidian_links(text):
            resolved = resolve_obsidian_link(bundle, raw_target, source_roots)
            if resolved is not None:
                validate_resolved(relative, raw_target, resolved)

        for raw_target in markdown_links(text):
            resolved = resolve_link(bundle, path, raw_target)
            if resolved is None:
                continue
            issues.append(
                Issue(
                    "warning",
                    "markdown-local-link",
                    relative,
                    f"Local links must use Obsidian [[target|label]] syntax: {raw_target}.",
                )
            )
            validate_resolved(relative, raw_target, resolved)
    return issues


def validate_graph(
    bundle: Path, documents: Mapping[Path, str], source_roots: Sequence[str] = DEFAULT_SOURCE_ROOTS
) -> list[Issue]:
    issues: list[Issue] = []
    concepts = {
        path.resolve(): path
        for path in documents
        if path.name not in {"index.md", "log.md"}
    }
    inbound: dict[Path, set[Path]] = {path: set() for path in concepts}

    for source, text in documents.items():
        if source.name in {"index.md", "log.md"}:
            continue
        source_resolved = source.resolve()
        resolved_targets: list[Path] = []
        for target in obsidian_links(text):
            resolved = resolve_obsidian_link(bundle, target, source_roots)
            if resolved is not None:
                resolved_targets.append(resolved)
        for target in markdown_links(text):
            resolved = resolve_link(bundle, source, target)
            if resolved is not None:
                resolved_targets.append(resolved)

        for target in resolved_targets:
            if target in concepts and target != source_resolved:
                inbound[target].add(source_resolved)

    for resolved, path in concepts.items():
        block, _ = split_frontmatter(documents[path])
        concept_type = ""
        if block is not None:
            try:
                concept_type = str(parse_yaml(block).get("type", ""))
            except ValueError:
                pass
        if concept_type == "Wiki Schema":
            continue
        if not inbound[resolved]:
            issues.append(
                Issue(
                    "warning",
                    "no-concept-inbound-link",
                    path.relative_to(bundle).as_posix(),
                    "Concept is indexed but has no inbound link from another concept.",
                )
            )
    return issues


def validate_bundle(
    bundle: Path, graph: bool = False, source_roots: Optional[Sequence[str]] = None
) -> list[Issue]:
    issues: list[Issue] = []
    if not bundle.exists() or not bundle.is_dir():
        return [Issue("error", "bundle-not-found", ".", f"Bundle directory does not exist: {bundle}")]

    missing_dependencies: list[str] = []
    if yaml is None:
        missing_dependencies.append("PyYAML")
    if MARKDOWN_PARSER is None:
        missing_dependencies.append("markdown-it-py")
    if missing_dependencies:
        packages = ", ".join(missing_dependencies)
        return [
            Issue(
                "error",
                "missing-dependency",
                ".",
                f"Missing validator dependencies: {packages}. Run with uv: uv run {Path(__file__).resolve()}.",
            )
        ]

    if source_roots is None:
        resolved_roots = read_source_roots(bundle)
    else:
        invalid = invalid_source_roots(list(source_roots))
        if invalid:
            issues.append(
                Issue(
                    "error",
                    "invalid-source-root",
                    ".",
                    "--source-root values must be project-relative folders outside wiki/: "
                    + ", ".join(invalid),
                )
            )
        resolved_roots = normalize_source_roots(list(source_roots))

    files = markdown_files(bundle)
    if not files:
        return [Issue("error", "empty-bundle", ".", "Bundle contains no Markdown documents.")]

    documents: dict[Path, str] = {}
    for path in files:
        relative = path.relative_to(bundle).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            issues.append(Issue("error", "encoding", relative, "Markdown document is not valid UTF-8."))
            continue
        documents[path] = text

        if path.name == "index.md":
            issues.extend(validate_index(bundle, path, relative, text))
        elif path.name == "log.md":
            issues.extend(validate_log(relative, text))
        else:
            issues.extend(validate_concept(bundle, path, relative, text))

    issues.extend(validate_links(bundle, documents, resolved_roots))
    if graph:
        issues.extend(validate_graph(bundle, documents, resolved_roots))
    indexed = collect_index_targets(bundle, documents, resolved_roots)
    for path in documents:
        if path.name in {"index.md", "log.md"}:
            continue
        if path.resolve() not in indexed:
            issues.append(
                Issue(
                    "warning",
                    "not-indexed",
                    path.relative_to(bundle).as_posix(),
                    "Concept is not linked from any index.md.",
                )
            )
    return sorted(issues, key=lambda item: (item.severity != "error", item.path, item.code, item.message))


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path, help="OKF bundle root, normally <project-root>/wiki")
    parser.add_argument(
        "--source-root",
        action="append",
        dest="source_roots",
        metavar="DIR",
        help=(
            "Project-relative source folder holding evidence (repeatable). "
            "Overrides source_roots in index.md; defaults to a sibling raw/ folder."
        ),
    )
    parser.add_argument(
        "--graph",
        action="store_true",
        help="Add profile warnings for concepts with no inbound link from another concept",
    )
    parser.add_argument("--strict", action="store_true", help="Return exit code 2 when warnings are present")
    parser.add_argument("--json", action="store_true", dest="json_output", help="Emit machine-readable JSON")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    bundle = args.bundle.expanduser().resolve()
    issues = validate_bundle(bundle, graph=args.graph, source_roots=args.source_roots or None)
    errors = [issue for issue in issues if issue.severity == "error"]
    warnings = [issue for issue in issues if issue.severity == "warning"]

    if args.json_output:
        print(
            json.dumps(
                {
                    "bundle": str(bundle),
                    "okf_version": "0.1",
                    "graph_checked": args.graph,
                    "valid": not errors,
                    "errors": [asdict(issue) for issue in errors],
                    "warnings": [asdict(issue) for issue in warnings],
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    else:
        for issue in issues:
            print(f"{issue.severity.upper()} [{issue.code}] {issue.path}: {issue.message}")
        print(f"OKF 0.1: {len(errors)} error(s), {len(warnings)} warning(s)")

    if errors:
        return 1
    if warnings and args.strict:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
