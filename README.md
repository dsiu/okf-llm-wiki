# OKF LLM Wiki

An installable agent skill that applies [Andrej Karpathy's LLM-wiki workflow](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)—immutable source material compiled into an agent-maintained `wiki/`—and uses an Obsidian-linked profile of [Open Knowledge Format (OKF)](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md) v0.1 for the wiki's format and structure.

The agent compiles knowledge from one or more existing project **source folders** ("source roots") into Obsidian-linked knowledge under `wiki/`, answers from accumulated wiki knowledge, and records completed operations. Point it at whatever folder a project already keeps knowledge in—`docs/`, `notes/`, `papers/`, `data/`, or the original `raw/`. The validator checks structural OKF conformance and profile mechanics; the agent separately audits semantic wiki health.

## Architecture

```text
project/
├── docs/                 # a source folder: existing, immutable evidence (any folder; not required to be OKF)
└── wiki/                 # OKF v0.1 bundle, at the project root
    ├── index.md          # progressive-disclosure entry point; declares okf_version and source_roots
    ├── log.md            # newest-first operation history
    ├── schema.md         # domain-specific maintenance conventions
    ├── concepts/         # maintained topic knowledge
    ├── entities/         # maintained named-entity knowledge
    ├── syntheses/        # durable answers and analyses
    └── assets/           # optional presentation, chart, or canvas companions
```

The source folders are the source of truth. They are recorded as `source_roots` in `wiki/index.md` (defaulting to a sibling `raw/` folder when unset) and may list several folders. The skill compiles from existing folders only; it never fetches, creates, or rewrites source material—to add evidence, drop a file into a source folder. Generated wiki concepts cite source files and canonical external URLs directly. A per-source `Reference` or summary page is optional and should exist only when it adds durable analysis or navigation.

The wiki taxonomy is intentionally adaptable. Google's official examples organize concepts with domain nouns such as `datasets/` and `tables/`, and include `references/` only in bundles that need it. Distribute the source folders alongside `wiki/` when consumers need offline access to the underlying evidence.

All local links inside `wiki/` use Obsidian `[[target|label]]` syntax, including links to source-folder evidence. Standard Markdown links are used only for external URLs. This is an intentional profile choice; OKF consumers that require standard Markdown cross-links need conversion.

## Install

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) for the bundled Python scripts. To use the cross-platform [Skills CLI](https://github.com/vercel-labs/skills), install Node.js with `npx` available.

Let the CLI detect supported agents and install only this skill:

```console
npx skills add https://github.com/dsiu/okf-llm-wiki --skill okf-wiki
```

This installs at project scope by default. Add `--global` for a user-level installation, `--agent <agent>` to target a specific client, or `--copy` when symlinks are unsuitable.

The command also accepts a local checkout: run `npx skills add . --skill okf-wiki` from the repository root, or pass a path to `skills/okf-wiki`.

The bundled scripts declare their Python requirements and dependencies as inline metadata and ship adjacent lockfiles. Run them with `uv run --locked`; uv selects or downloads a compatible Python runtime and creates a reproducible isolated environment on macOS, Linux, and Windows. Start a new agent thread if the installed skill does not appear immediately.

## Use

```text
Use $okf-wiki to build an OKF wiki/ for this project; detect which folder to compile from.
Initialize a wiki/ that compiles from docs/ and data/.
Ingest this paper from docs/: update affected wiki concepts.
What does my wiki know about retrieval-time versus ingest-time synthesis?
Save that comparison as a Markdown table and Mermaid diagram.
Lint the concept graph, identify research gaps, and suggest primary sources.
Update the wiki schema with this stable review convention.
Migrate my existing LLM wiki without changing the original sources.
Lint wiki/ and report both OKF errors and semantic knowledge gaps.
```

Unsaved queries leave source evidence and compiled knowledge unchanged but add a concise `Query` activity entry to `wiki/log.md`. Say “read-only” or “no file changes” to suppress all writes. Ingests, retained outputs, lint passes, migrations, fixes, and schema changes are also recorded.

## Examples

- [Compounding retry guidance](examples/01-retry-guidance/) - Uses four sources to generate policy concepts, SDK entities, and a client-remediation synthesis.
- [Evolving cache-policy decision](examples/02-cache-policy-conflict/) - Uses five sources to generate service entities, preserve disagreement, and produce decision and rollout syntheses.

## Test

Run deterministic tests:

```console
uv lock --check
uv run --locked python -m unittest discover -s tests -v
```

Run graph-aware strict validation against both complete examples:

```console
uv run --locked skills/okf-wiki/scripts/validate_okf.py examples/01-retry-guidance/wiki --graph --strict
uv run --locked skills/okf-wiki/scripts/validate_okf.py examples/02-cache-policy-conflict/wiki --graph --strict
```

The unit suite includes an isolated end-to-end scaffold check using Python's cross-platform temporary-directory support. Script tests cannot prove that an agent follows the semantic workflow. Run [`evals/cases.json`](evals/cases.json) in fresh agent threads, inspect the source-folder and wiki diffs, and validate `wiki/`. The cases cover initialization, source-folder detection, ingest review and cascade behavior, contradictory sources, entity-page creation, logged and explicitly read-only queries, retained alternative outputs including an Obsidian canvas asset, graph lint, research gaps, schema evolution, and safe migration.

## Design sources

- [Andrej Karpathy's LLM Wiki gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
- [Google Cloud's OKF announcement](https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing)
- [Official OKF v0.1 specification](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md)
- [Official OKF bundles and examples](https://github.com/GoogleCloudPlatform/knowledge-catalog/tree/main/okf)
- [Agent Skills specification](https://agentskills.io/specification)

The workflow was informed by [`lewislulu/llm-wiki-skill`](https://github.com/lewislulu/llm-wiki-skill) and [`astro-han/karpathy-llm-wiki`](https://github.com/astro-han/karpathy-llm-wiki), while using Obsidian links and OKF reserved-file conventions inside `wiki/`.

## License

MIT. This project is an independent implementation and is not affiliated with Andrej Karpathy or Google.
