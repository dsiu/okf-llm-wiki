# Obsidian-linked OKF v0.1 profile for a source-to-wiki workflow

This skill targets Google's official [OKF specification and examples](https://github.com/GoogleCloudPlatform/knowledge-catalog/tree/main/okf). OKF governs `wiki/`; the configured **source folders** ("source roots") are the immutable evidence layer from Karpathy's LLM-wiki workflow. Source roots are recorded as `source_roots` in `wiki/index.md` and default to a sibling `raw/` folder when unset.

This profile deliberately uses Obsidian `[[target|label]]` syntax for every local link. It satisfies OKF v0.1's structural conformance rules, but OKF defines interoperable concept links as standard Markdown links. Generic OKF consumers therefore need a conversion step before they can traverse this profile's local graph or local citations. External URLs remain standard Markdown links.

## Project layout

```text
project/
├── docs/                         # A source folder (any existing folder; e.g. docs/, notes/, data/, raw/)
│   └── <topic>/<existing-source>
└── wiki/                         # OKF bundle root, at the project root
    ├── index.md                  # declares okf_version and source_roots
    ├── log.md
    ├── schema.md
    ├── concepts/
    ├── entities/
    ├── syntheses/
    └── assets/                    # Optional non-Markdown query-output companions
```

Source-folder files are pre-existing, source-of-truth evidence and need not be Markdown or OKF. The skill compiles from existing folders and never creates or rewrites them. `wiki/` contains compiled knowledge, not a mandatory mirror of source files. A wiki may draw from several source folders, each listed in `source_roots`.

Optional files under `wiki/assets/` are companions to retained query outputs, not standalone OKF concepts. Every durable presentation, chart, image, or canvas must have a typed Markdown entry point that explains it, cites its evidence, and links or embeds it with Obsidian syntax.

The directory taxonomy is a producer decision. Google's sample bundles use domain nouns such as `datasets/`, `tables/`, and sometimes `references/`. Keep `concepts/`, `entities/`, and `syntheses/` as useful defaults, but change or extend them when the domain has better categories. A `references/` directory is optional.

## Hard requirements inside wiki

- Encode every wiki concept as UTF-8 Markdown.
- Give every non-reserved wiki `.md` file parseable YAML frontmatter with a non-empty `type`.
- Reserve `index.md` for directory listings and `log.md` for update history.
- Put no frontmatter in an index except `wiki/index.md`, which may declare `okf_version: "0.1"` and `source_roots`.
- Use `## YYYY-MM-DD` headings in logs, newest first.
- Tolerate unknown types, extra metadata, broken links, and absent indexes when consuming OKF.
- Use Obsidian links for local `wiki/` and source-folder targets; reserve Markdown links for external URLs.

Broken links and missing optional fields are not OKF conformance failures. The validator reports them as profile warnings because they weaken a maintained wiki.

## Concept frontmatter

```yaml
---
type: Concept
title: Retrieval-augmented generation
description: How retrieval-time context differs from compiled wiki knowledge.
tags: [llm, knowledge-systems]
timestamp: 2026-06-28T09:30:00Z
created: 2026-06-28
---
```

Use `timestamp` as the OKF last-modified time. Use optional `resource` for the canonical URI of an asset the concept describes. Producer-defined fields such as `created` are allowed.

## Citations to source evidence

OKF defines citations as links to external sources. For this profile, list the project source file and canonical external source together:

```markdown
# Citations

[1] [[docs/papers/example-paper|Source]] — [Original](https://example.org/paper)
```

Write source targets from the project root with a configured source-root prefix (here `docs/`) and without `.md`; nesting depth inside `wiki/` does not change the link. The validator resolves any prefix listed in `source_roots` (default `raw/`) against the project root.

When no canonical URL exists, cite the source file and identify its author, date, or origin in the link text or surrounding prose. When the wiki is distributed without its source folders, those local citations will not resolve; distribute the source folders alongside `wiki/` when offline evidence matters.

Create a `Reference` concept only when the source merits an agent-maintained summary, analysis, or navigation page:

```yaml
---
type: Reference
title: Example paper
description: Analytical summary of the example paper.
resource: https://example.org/paper
tags: [paper, example]
timestamp: 2026-06-28T09:30:00Z
---
```

This is optional and must add knowledge rather than duplicate the source file.

## Indexes and logs

Use bundle-root Obsidian targets in indexes and copy each concept's description:

```markdown
# Concepts

## Knowledge systems

* [[concepts/knowledge-systems/compiled-knowledge|Compiled knowledge]] - Why synthesis happens during ingest.
```

Use a root wiki log for completed ingests, queries, saved outputs, lint passes, migrations, fixes, and schema changes:

```markdown
# Update Log

## 2026-06-28

* **Ingest**: Compiled `docs/papers/example-paper.md` into [[concepts/knowledge-systems/compiled-knowledge|Compiled knowledge]].
* **Query**: Answered a retrieval question without saving a synthesis.
* **Lint**: Checked contradictions and graph orphans; no fixes applied.
```

Group same-day operations under one date and keep dates newest first.
