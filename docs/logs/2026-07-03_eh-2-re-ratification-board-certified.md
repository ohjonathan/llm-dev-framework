---
id: log_20260703_eh-2-re-ratification-board-certified
type: log
status: active
event_type: release
source: codex
branch: codex/eh-2-reratification
created: 2026-07-03
---

# EH-2 re-ratification board certified

## Goal

Re-ratify EH-2 / issue #134 after PR #148 fixed the issue #143
`route_attestation.py` SHA-shape binding defect. The board reviewed the
merged `examples/route-attestation-profile-fixture.py` against the fixed
current `scripts/_lib/route_attestation.py` semantics without editing
`route_attestation.py` or `route_trust.py`.

## Key Decisions

- Used a fresh board id, `eh-2-route-attestation-pins-reratification`, so
  the 2026-07-02 `eh-2-route-attestation-pins` halt artifacts remain the
  historical record for `EH2-B1-STOP-001`.
- Recorded the current checked-in fixture count as 57 PASS assertions; the
  earlier 46-pin prompt wording was stale.
- Ran B.1, D.2, and D.5 with codex + gemini-via-AGY + attested GLM,
  excluding the anthropic author family. Every GLM dispatch used a fresh
  `XDG_DATA_HOME` and held `/tmp/llm-dev-glm-dispatch.lock`.
- Accepted wrapper-promoted codex and GLM artifacts (`artifact_source:
  raw_transcript_promoted`) because the dispatch wrapper captured the raw
  transcripts, hashes, result entries, and receipts, and
  `verify-family-dispatch.sh` validated those R30-B bindings.
- Recorded the Gemini-via-AGY evidence limit: its receipts show
  `resolved_model: cli-default-unknown` and `evidence_cap:
  static-inspection`, so Gemini contributed static inspection rather than
  direct command-execution evidence.
- Retained the failed/wedged first B.1 codex attempt as audit history and
  superseded it with a completed same-round codex redispatch before
  certification.
- Redispatched the D.5 GLM verifier as round 2 after PR feedback identified
  a trailing-space frontmatter opener in the promoted round-1 artifact. The
  round-1 GLM receipt/result remain superseded historical evidence; the
  active round-2 GLM capture was produced under the same mkdir mutex and
  fresh `XDG_DATA_HOME` discipline.
- Treated the repeated endpoint-origin `match` observation as non-blocking:
  both GLM reviews classified it as pre-existing, audit-only, and not a
  current EH-2 trust-predicate blocker.

## Alternatives Considered

- Reusing the original `eh-2-route-attestation-pins` board id was rejected
  because it would overwrite or blur the preserved halt record.
- Editing `route_attestation.py` or `route_trust.py` was out of scope. No
  new module-level trust-predicate defect surfaced, so the board continued.
- A bare `verify-family-dispatch --require-complete --manifest <manifest>`
  sweep was not used as the certification command because this repo form
  scans unrelated historical review-board intents; the scoped B.1/D.2/D.5
  manifest-aware bundle checks all passed.
- No D.4 fixture repair, D.4 fix summary, or retro artifact was produced:
  no fixture-only defect survived review, and the manifest's `fix_summary`
  and `retro` entries are conventional artifact slots rather than evidence
  required for this no-repair re-ratification.

## Impacts

- EH-2 is now board-ratified with `strict_p3_review_complete`, satisfying
  the RP-3 entry criterion from the engineering-health register.
- `docs/trackers/engineering-health.md` now marks EH-2 board-ratified and
  cites the new D.2 verdict/final approval while preserving the old halt
  evidence.
- Added a new #134 closure proposal document. No issue closure or merge was
  performed.

## Testing

- `python3 examples/route-attestation-profile-fixture.py` — PASS, 57 PASS
  assertions.
- GLM live probe with fresh `XDG_DATA_HOME` under the shared mutex — PASS.
- D.5 GLM round-2 redispatch with fresh `XDG_DATA_HOME` under the shared
  mutex — PASS; round-1 GLM verifier receipt/result superseded.
- `bash scripts/verify-family-dispatch.sh --require-complete --intent ... --result ... --manifest manifest/eh-2-route-attestation-pins-reratification.yaml`
  for B.1, D.2, and D.5 — all OK.
- `bash scripts/verify-lifecycle.sh manifest/eh-2-route-attestation-pins-reratification.yaml --mode strict-p3`
  — `strict_p3_review_complete`.
- `bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifest/eh-2-route-attestation-pins-reratification.yaml review-board/eh-2-route-attestation-pins-reratification-final-approval.md`
  — OK.
- `bash scripts/verify-schema.sh --manifest manifest/eh-2-route-attestation-pins-reratification.yaml`,
  `git diff --check origin/main...HEAD`, `bash scripts/verify-frontmatter.sh`,
  `bash scripts/verify-portability.sh`, and
  `bash scripts/verify-p3.sh manifest/eh-2-route-attestation-pins-reratification.yaml`
  — OK.
- Secret scan of EH-2 codex/gemini raw and stderr transcript files for
  API-key, bearer-token, and provider-key patterns — OK; no secret values
  found.
