# Goal Cards

Goal cards are operator-facing launch aids for goal-capable runtimes. They turn
existing framework context into bounded objective text a human orchestrator can
review and paste into Codex, Claude Code, AGY, or another compatible surface.

They are not lifecycle artifacts and are never evidence. A goal card cannot
certify review, change verdict or authority semantics, create receipts, add a
lifecycle phase or gate, approve D.6, authorize merge, or authorize release.
Framework artifacts and verifiers remain the only source for those decisions.

## Command

```text
scripts/llm-dev goal-card <kind> [options]
```

Kinds:

| Kind | Required context | Purpose |
| --- | --- | --- |
| `orchestrator` | `--handoff`, `--manifest`, or `--tracker --slice` | Produce an operator-owned orchestration objective. |
| `worker` | `--manifest --phase --role --family` | Produce a one-role-per-session objective from manifest context. |
| `continuation` | `--halt-report`, plus phase/role/family in frontmatter or flags | Produce a bounded resume objective. |
| `verify` | `--manifest` | Produce a verification objective that points back to canonical command emitters. |

Common options:

```text
--surface plain|codex|claude|agy
--max-chars <n>
--output-dir <path>
```

`plain` emits only portable objective text. `codex`, `claude`, and `agy` add a
thin `/goal` wrapper around the same objective. If the exact pasteable text
exceeds `--max-chars`, the command writes a persisted card and prints only a
pointer to the file.

Persisted cards must declare:

```yaml
goal_card_version: 1
lifecycle_effect: none
evidence_effect: none
operator_owned: true
```

The persisted-card frontmatter is closed: do not add source, review, status,
approval, receipt, lifecycle, merge, or release fields there. Put ordinary
operator context in the card body instead. `scripts/verify-goal-card.sh`
enforces the exact metadata block, the canonical card labels, and the pinned
hard-boundaries text. It also emits advisory warnings when operator-controlled
fields contain normalized target/status co-occurrences that could read like
evidence, review certification, strict-P3 status, D.6 approval, merge/release
readiness, receipt/lifecycle claims, or authority changes.

## Examples

```text
scripts/llm-dev goal-card orchestrator \
  --handoff docs/v2/handoffs/2026-07-05_v2-0-batch-kickoffs.md \
  --surface codex
```

```text
scripts/llm-dev goal-card worker \
  --manifest manifest/example-manifest.yaml \
  --phase D.2 --role peer --family claude \
  --surface plain
```

```text
scripts/llm-dev goal-card verify \
  --manifest manifest/example-manifest.yaml \
  --max-chars 500 --output-dir /tmp/goal-cards
```

Human review stays load-bearing: read the generated card, edit it if needed,
and paste it manually. The runtime's goal status is not framework verification.
