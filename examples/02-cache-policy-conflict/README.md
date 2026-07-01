# Example 2: Preserve disagreement and save a synthesis

This example draws evidence from four independently maintained source folders —
`product/`, `reliability/`, `analytics/`, and `platform/` — declared as
`source_roots` in `wiki/index.md`. It begins with two incompatible cache-TTL
recommendations from product and reliability, then adds support replay data, a
controlled load test, and a platform readiness review. The five sources generate
system entities and move the synthesis from unresolved conflict to a staged,
guarded 10-minute trial without erasing earlier positions.

## Prompts

```text
Use $okf-wiki to ingest product/freshness-target.md.
```

```text
Use $okf-wiki to ingest reliability/origin-protection.md into the same
project. Reconcile it with existing knowledge without hiding disagreement.
```

```text
Use $okf-wiki to ingest analytics/staleness-replay.csv and
reliability/expiry-load-test.md. Integrate the new measurements, revise
affected concepts and synthesis, and retain the original disagreement as
history.
```

```text
Use $okf-wiki to ingest platform/invalidation-readiness.md. Create entity
pages for named systems and save a staged rollout-plan synthesis that connects
system readiness to existing guardrails.
```

```text
Using only this wiki and its linked evidence, what cache TTL should we ship?
Save the answer as a synthesis, including what remains unresolved.
```

Inspect `wiki/concepts/cache-ttl.md` for the evidence evolution, `wiki/entities/` for system state, and `wiki/syntheses/` for the durable decision and rollout plan.

Validate it from the repository root:

```bash
uv run --locked skills/okf-wiki/scripts/validate_okf.py \
  examples/02-cache-policy-conflict/wiki \
  --graph \
  --strict
```
