---
deliverable_id: eh15b-corpus
phase: board-preflight
role: implementation-orchestrator
family: codex
status: board-pending
---

# EH-15-B Board Preflight

## Implementation Plan Surfaced Before Dispatch

Scope:

- Add a shared EH-15-B must-fire negative-controls corpus scoped by guard class
  touched.
- Fold in the C4 `shadow_equivalence` fail-closed input-validation fix.
- Register the corpus verifier in `verify-all.sh` and the EH-15-A runnable
  regression fixture registry so D.4/D.6 can cite it as suite-exercised.
- Update the review-harness proposal Q4 ruling and the engineering-health
  tracker row.

No-touch boundaries:

- Do not change `strict_p3_core`, receipt schemas, deliverable manifest schema,
  historical receipts, trust tiers, evidence paths, EH-15-C lints, merge state,
  tags, or Template 14.
- Do not change C4 comparison semantics: no `==`, JCS, selected-field, or S5
  contract change.

## Strict-P3 Roster

Author family: `codex`. Codex holds no B.1/D.2/D.5 review seat.

| Phase | Family | Role | Route |
|---|---|---|---|
| B.1 | claude | adversarial | `--family claude --model opus` |
| B.1 | gemini | alignment | AGY (`expected_cli: agy`), frontmatter-first |
| B.1 | glm | peer | OpenCode GLM 5.2, attested Neuralwatt route |
| D.2 | claude | adversarial | `--family claude --model opus` |
| D.2 | gemini | alignment | AGY (`expected_cli: agy`), frontmatter-first |
| D.2 | glm | peer | OpenCode GLM 5.2, attested Neuralwatt route |
| D.5 | claude | verifier | `role: verifier` |
| D.5 | gemini | verifier | AGY (`expected_cli: agy`), frontmatter-first |
| D.5 | glm | verifier | OpenCode GLM 5.2, attested Neuralwatt route |

GLM dispatches are serialized by the advisory operator lock:
`/tmp/llm-dev-glm-dispatch.lock`.

## Route-Redaction Dispatch-ID Preflight

Command shape used:

```bash
python3 -c "import sys;sys.path.insert(0,'scripts/_lib');from route_redaction import scan_text_for_secrets as s;print(s('<dispatch-id>','x',context_key='dispatch_id'))"
```

All planned dispatch IDs returned `[]`:

| Dispatch ID | route_redaction |
|---|---|
| `eh15b-corpus-B.1-claude-adversarial` | `[]` |
| `eh15b-corpus-B.1-gemini-alignment` | `[]` |
| `eh15b-corpus-B.1-glm-peer` | `[]` |
| `eh15b-corpus-D.2-claude-adversarial` | `[]` |
| `eh15b-corpus-D.2-gemini-alignment` | `[]` |
| `eh15b-corpus-D.2-glm-peer` | `[]` |
| `eh15b-corpus-D.5-claude-verifier` | `[]` |
| `eh15b-corpus-D.5-gemini-verifier` | `[]` |
| `eh15b-corpus-D.5-glm-verifier` | `[]` |

## Board Status

Board status is pending. No review completion, verifier result, D.6 final
approval, lifecycle receipt, merge, or tag is claimed by this preflight
artifact.
