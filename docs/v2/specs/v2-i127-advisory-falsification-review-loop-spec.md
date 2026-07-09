---
id: v2-i127-advisory-falsification-review-loop-spec
type: spec
status: active
slice: V2-I127
target_release: v2.1.0
depends_on:
  - v2-implementation-tracker
  - falsification-review-charter
  - review-harness-hardening-proposal
  - v2-artifact-library-proposal
---

# V2-I127 Advisory Falsification Review Loop Spec

## 1. Purpose

V2-I127 makes advisory falsification an official operating loop without
turning it into another strict-P3 board. A falsification review remains a
cheap, human-invoked attack pass whose output is an attack report, not
review-family evidence. The framework now defines when that pass is expected,
how the implementation orchestrator adjudicates it, and how D.6 fails closed
when a live reproduced falsification blocker remains.

This slice changes D.6 closure expectations for `manifest_version >= 2.1.0`.
It does not change `strict_p3_core`, the receipt inventory, the route-trust
predicate, review-family cardinality, D.5 verification, merge authority, or
release authority.

## 2. Definitions

**Bootstrap falsification** is an optional advisory pass over manifest, handoff,
scope, and gate setup before implementation starts. It is required only when a
manifest explicitly opts in with `advisory_falsification.bootstrap.required:
true`.

**Post-board falsification** is the advisory pass after strict-P3 concurrence
and before D.6. For `manifest_version >= 2.1.0`, strict-P3 D.6 requires this
pass to be adjudicated and clear of live reproduced blockers.

**Falsification adjudication** is the implementation orchestrator's written
disposition of the attack report. The orchestrator may accept, reject, defer,
or request more evidence, but may not silently ignore a finding.

**Clear** means `not falsified / no unresolved reproduced blocker`. It never
means approved, concurred, certified, merge-ready, or released.

## 3. Loop Placement

Normal implementation flow:

```text
implementation complete
-> strict-P3 board concurrence
-> post-board falsification review
-> orchestrator adjudication
-> D.4 fix loop if needed
-> targeted same-session rerun
-> fresh broad rerun if the fix changes the core invariant
-> D.6 only when no live reproduced blocker remains
```

Bootstrap flow:

```text
manifest/handoff/scoping PR drafted
-> bootstrap falsification, when opted in
-> fix scope/handoff deadlocks
-> re-falsify changed bootstrap surface
-> implementation launches only when no bootstrap blocker remains
```

## 4. Adjudication Contract

Allowed dispositions:

| Disposition | D.6 effect |
| --- | --- |
| `accepted-blocker` | Blocks until closed through the normal D.4 / rerun loop. |
| `accepted-nonblocking` | Does not block if rationale and follow-up reference are recorded. |
| `rejected-not-reproducible` | Does not block if counter-evidence is recorded. |
| `rejected-invalid-invariant` | Does not block if the corrected invariant is recorded. |
| `out-of-scope` | Does not block if rationale and follow-up reference are recorded. |
| `needs-more-evidence` | Blocks until closed or converted to another disposition. |

For every accepted code or input-reproducible blocker, the fix goes through the
normal llm-dev mechanism: D.4 fix summary, EH-15 regression coverage where
applicable, required board/check reruns for the changed tree, then
falsification rerun.

The same falsification session is preferred for targeted closure of its own
finding. A fresh session is required when the fix changes the core invariant or
introduces a new attack surface.

## 5. Manifest Surface

`manifest_version: "2.1.0"` accepts an optional top-level block:

```yaml
advisory_falsification:
  bootstrap:
    required: false
    request_path: review-board/<id>-bootstrap-falsification-request.md
    adjudication_path: review-board/<id>-bootstrap-falsification-adjudication.md
  post_board:
    required: true
    request_path: review-board/<id>-post-board-falsification-request.md
    adjudication_path: review-board/<id>-post-board-falsification-adjudication.md
```

The block is advisory metadata. It names local operator artifacts and does not
add a receipt, phase, role, review-family assignment, or evidence ledger entry.

For `manifest_version >= 2.1.0`, `scripts/verify-falsification-loop.sh
--manifest <path> --stage post_board` treats post-board falsification as
required even if the block is absent, and fails closed with a diagnostic.

## 6. Artifact Boundary

Every persisted I127 artifact declares:

```yaml
lifecycle_effect: none
evidence_effect: none
strict_p3_evidence: false
```

I127 artifacts must not claim approval, concurrence, certification, D.6
approval, merge readiness, release readiness, or strict-P3 evidence. The
falsification request preserves the stance from
`docs/v2/falsification-review-charter.md` and keeps deliverable-specific
content in the human-written fluid ask.

## 7. D.6 Gate

For `manifest_version >= 2.1.0`, strict-P3 D.6 requires exactly one Gate table
row whose prerequisite begins:

```text
Advisory falsification blockers resolved
```

The row must use `command-exit-0` evidence and reproduce:

```text
bash scripts/verify-falsification-loop.sh --manifest <manifest> --stage post_board
```

`scripts/verify-d6-gate.sh --strict-p3` validates the row shape and then runs
the verifier directly. It never executes the reproduction cell as a shell
command.

## 8. Acceptance Criteria

- `manifest_version: "2.1.0"` validates and legacy manifests validate
  unchanged.
- `scripts/llm-dev falsification request ...` emits request artifacts for
  bootstrap, post-board, and rerun passes.
- `scripts/llm-dev falsification adjudication ...` emits the adjudication
  scaffold.
- `scripts/verify-falsification-loop.sh` rejects authority claims, unresolved
  blockers, missing counter-evidence, and missing post-board adjudication.
- `scripts/verify-d6-gate.sh --strict-p3` requires the advisory falsification
  row for v2.1.0+ manifests.
- V2-I127 itself is dogfooded before D.6 with a post-board advisory
  falsification request and adjudication.

## 9. Non-Goals

- No new strict-P3 family slot.
- No new lifecycle phase.
- No receipt inventory field.
- No automatic dispatch through `dispatch-family-review.sh`.
- No claim that a falsification review approves, certifies, verifies, merges,
  releases, or grants authority.
- No growth of the four-line falsification stance.
