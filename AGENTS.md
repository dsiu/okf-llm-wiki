# Project Instructions

## Mission

Maintain a pure, cross-platform Agent Skill that combines:

- Karpathy's LLM-wiki workflow: immutable source evidence compiled into a persistent, agent-maintained wiki. Evidence lives in one or more existing project source folders ("source roots") recorded as `source_roots` in `wiki/index.md`, defaulting to a sibling `raw/` folder.
- Google's Open Knowledge Format v0.1: typed Markdown concepts, progressive indexes, and newest-first logs.
- An intentional Obsidian profile: every local wiki or source-folder link uses `[[target|label]]`; standard Markdown links are only for external URLs.

Keep the distinction explicit: the wiki is structurally OKF-conformant, while generic OKF consumers need conversion before they can traverse Obsidian links.

## Read Before Editing

Read only the material relevant to the change, starting with:

1. `README.md` for the package contract.
2. `skills/okf-wiki/SKILL.md` for agent behavior.
3. `skills/okf-wiki/references/okf-profile.md` for structure, metadata, links, citations, indexes, and logs.
4. `skills/okf-wiki/references/workflows.md` for ingest, query, lint, research, schema evolution, and migration behavior.
5. Relevant tests, eval cases, and examples.

Use the upstream sources when interpreting requirements:

- [Karpathy's LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
- [OKF v0.1 specification](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md)

## Non-Negotiable Boundaries

### Pure Agent Skill

- Do not add a Codex plugin, `.codex-plugin`, plugin manifest, MCP server, app connector, or client-specific runtime dependency.
- Do not add `.agents/` or `skills/okf-wiki/agents/`; the package must remain usable by Agent Skills-compatible clients.
- Keep agent-specific operational behavior in `SKILL.md` and its direct references.
- Keep `SKILL.md` concise and below 500 lines. Put detailed procedures in `references/`.
- Do not add auxiliary documentation inside the skill such as a nested README or changelog.

### Python and uv

- Use `uv` for all Python dependency management and execution.
- Do not use bare `python`, `python3`, `py`, `pip`, virtualenv, or `requirements.txt` in project instructions.
- Keep `.python-version`, `pyproject.toml`, and `uv.lock` authoritative for repository development.
- Keep each bundled script's PEP 723 metadata and adjacent `.lock` file authoritative for installed-skill execution.
- When dependencies change, update the root lock and the affected script lock. Do not relock for code-only changes.
- Target only the latest stable Python (3.14). Test on that single version.

### Source and Wiki Layers

- Source folders ("source roots") are existing project directories the wiki compiles from, recorded as `source_roots` in `wiki/index.md` and defaulting to a sibling `raw/` folder. Treat their files as immutable, read-only evidence; never rewrite, move, or delete them. The skill compiles from existing folders only and never fetches, creates, or preserves new external sources—new material is added by the user dropping a file into a source folder.
- Treat only `wiki/`, placed at the project root, as the OKF bundle. Source files do not need OKF frontmatter.
- Do not mechanically create one wiki page per source file. Create source-centric `Reference` or `Summary` pages only when they add durable analysis or navigation.
- Preserve unknown OKF types, extra frontmatter, and domain-specific directory taxonomies.
- Keep optional non-Markdown output companions under `wiki/assets/`; give every durable output a typed Markdown entry point.

### OKF and Obsidian Profile

- Give every non-reserved wiki Markdown document parseable YAML frontmatter with a non-empty `type`.
- Reserve `index.md` for progressive navigation and `log.md` for operation history.
- Permit frontmatter only in the bundle-root `index.md`, where `okf_version: "0.1"` and `source_roots` may be declared.
- Use `## YYYY-MM-DD` log headings in newest-first order.
- Use Obsidian links for every local wiki, source-folder, or asset target.
- Use standard Markdown links only for external URLs.
- Cite material claims under `# Citations` using source-folder evidence and a canonical external URL when available.
- Treat broken links, missing optional fields, unknown types, and index absence as soft OKF conditions; profile validation may still warn.

## Operational Semantics

- Ingest one source at a time unless the user explicitly requests a batch.
- Before consequential or ambiguous ingest, discuss provenance, takeaways, proposed page changes, contradictions, and gaps. Routine ingest may continue after a progress update.
- Cascade material evidence changes through affected concepts, entities, syntheses, indexes, timestamps, and the log.
- Attribute conflicting claims and preserve unresolved disagreement. Never average incompatible values or silently select a preferred source.
- Unsaved queries leave source evidence and compiled knowledge unchanged but add one `Query` log entry by default.
- Explicit “read-only” or “no file changes” instructions suppress all writes, including the query or lint log entry.
- Retained answers require a typed Markdown concept, citations, index coverage, and one combined query/output log entry.
- Lint with deterministic validation first, then inspect semantic contradictions, unsupported claims, stale synthesis, graph orphans, missing concepts, weak cross-links, and research gaps.
- Do not add search results or model memory directly to wiki knowledge. Place an authorized external source into a source folder before integrating its claims.
- Update `wiki/schema.md` only for stable, reusable conventions, not one-off preferences.

## Change Discipline

- Make the smallest coherent change and preserve unrelated user content.
- Keep scripts deterministic and platform-neutral; prefer `pathlib` and avoid shell-specific behavior in bundled functionality.
- Update documentation, scaffold output, validator behavior, tests, eval assertions, and examples together when a contract changes.
- Add tests for every deterministic bug fix or new validator/scaffold behavior.
- Add or update eval cases for semantic workflows that unit tests cannot prove.
- Do not claim that passing structural tests proves semantic correctness.
- Do not modify `.obsidian/` workspace or appearance state unless explicitly requested.

## Required Verification

Run the checks relevant to the change from the repository root:

```bash
uv lock --check
uv run --locked skills/okf-wiki/scripts/validate_okf.py \
  examples/01-retry-guidance/wiki --graph --strict
uv run --locked skills/okf-wiki/scripts/validate_okf.py \
  examples/02-cache-policy-conflict/wiki --graph --strict
PYTHONDONTWRITEBYTECODE=1 uv run --locked \
  python -m unittest discover -s tests -v
uv sync --locked
```

Also verify changed JSON parses, local links inside example wikis remain Obsidian links, and no `__pycache__`, `.pyc`, build, or distribution artifacts are introduced.

## Semantic Review Checklist

For any changed example or generated wiki:

- Confirm every cited source name, date, version, and provenance is present in source-folder evidence or explicitly marked as unknown.
- Recalculate derived totals, percentages, thresholds, and date ranges.
- Check that conclusions do not overstate measurements or erase remaining uncertainty.
- Check that later evidence updates every concept or synthesis whose meaning materially changes.
- Create entity pages for independently maintained named subjects when their state affects decisions.
- Ensure every synthesis distinguishes evidence, inference, decision, and unresolved gaps.
- Confirm every concept is indexed and, unless intentionally documented as an entry point, linked from another concept.
- Confirm `wiki/log.md` describes only operations that actually completed.
