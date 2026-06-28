# Example 1: Compound operational guidance from multiple sources

This example starts with a design-review note, then compounds it with an incident retrospective, structured telemetry, and an SDK conformance audit. Four raw sources update policy and observability concepts, generate SDK entity pages, and produce a remediation synthesis.

## Prompts

```text
Use $okf-wiki to ingest raw/engineering/retry-guidance.md. Reuse the existing
raw file, compile focused retry guidance under wiki/, update navigation and
history, and validate the result.
```

```text
Use $okf-wiki to ingest raw/operations/retry-storm-retrospective.md into the
same project. Revise affected guidance and preserve any newly resolved or open
questions.
```

```text
Use $okf-wiki to ingest raw/analytics/retry-outcomes.csv. Integrate the
measurements into existing knowledge, create focused monitoring guidance where
useful, and validate the wiki.
```

```text
Use $okf-wiki to ingest raw/clients/sdk-conformance-audit.json. Create entity
pages for independently maintained SDKs, update affected concepts, and save a
prioritized remediation synthesis.
```

## Follow-up query

```text
Using only this wiki and its linked evidence, how should API clients retry 429
and 503 responses? This operation is read-only: do not save the answer or
change any files.
```

The final wiki demonstrates cumulative updates across all layers: concepts maintain policy and monitoring knowledge, entity pages track Android and iOS SDK state, and `retry-client-remediation.md` preserves a durable cross-source action plan.

Validate it from the repository root:

```bash
uv run --locked skills/okf-wiki/scripts/validate_okf.py \
  examples/01-retry-guidance/wiki \
  --graph \
  --strict
```
