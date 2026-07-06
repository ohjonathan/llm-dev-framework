---
deliverable_id: eh14-advslot
phase: board-preflight
role: implementation-orchestrator
family: codex
status: board-pending
---

# EH-14 Board Preflight

## Implementation Plan Surfaced Before Dispatch

Scope:

- Update only Template 05, EH-14 fixture coverage, verify-all registration,
  the EH-14 tracker row, and new EH-14 manifest/review-board artifacts.
- Keep `scripts/dispatch-family-review.sh`, Templates 03/04/06,
  strict-P3 semantics, evidence labels, receipt schemas, and historical
  artifacts unchanged.
- Certify with a strict-P3 board after pre-board verification is green.

Template 05 contract:

- Version `1.1.0`.
- Inputs: operational preflight, diff/artifact bytes, and spec/governing
  reference.
- No substantive-facts slot.
- `AUTHOR_RISK_LEVEL` removed; `EVIDENCE_CAP` retained.
- Outcome claims are withheld from the adversarial preflight; ambiguous facts
  default to substantive.
- The fixed falsification stance, four generic hunt-list classes, and
  repro-required-per-finding are carried in the prompt body.

Fixture contract:

- `examples/eh14-adversarial-slot-asymmetry-fixture.py` proves the clean
  adversarial sample is exact declared blocks only.
- The clean sample passes `verify-blind-review.sh --max-residual-bytes 0`.
- The fixture rejects canonical substantive operational-preflight phrases
  inside its own assertions.
- The fixture confirms Templates 03/04 retain their substantive-intake
  surfaces and Template 06 retains P5 preserve/downgrade rules.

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
| `eh14-advslot-B.1-claude-adversarial` | `[]` |
| `eh14-advslot-B.1-gemini-alignment` | `[]` |
| `eh14-advslot-B.1-glm-peer` | `[]` |
| `eh14-advslot-D.2-claude-adversarial` | `[]` |
| `eh14-advslot-D.2-gemini-alignment` | `[]` |
| `eh14-advslot-D.2-glm-peer` | `[]` |
| `eh14-advslot-D.5-claude-verifier` | `[]` |
| `eh14-advslot-D.5-gemini-verifier` | `[]` |
| `eh14-advslot-D.5-glm-verifier` | `[]` |

## Board Status

Board status is pending. No verifier result, D.2 verdict, D.5 verifier
artifact, D.6 final approval, lifecycle receipt, merge, or tag is claimed by
this preflight artifact.
