---
id: log_20260703_eh-2-reratification-review-feedback
type: log
status: active
event_type: fix
source: codex
branch: codex/eh-2-reratification
created: 2026-07-03
---

# EH-2 reratification review feedback

## Goal

Address Gemini and GLM feedback on PR #154 without changing the EH-2 trust
modules or disturbing the preserved 2026-07-02 halt artifacts.

## Key Decisions

- Kept `scripts/_lib/route_attestation.py` and `scripts/_lib/route_trust.py`
  read-only; all fixes were evidence, metadata, or review-board artifacts.
- Updated the EH tracker's honest-status note so it no longer contradicted
  the re-ratified EH-2 row.
- Corrected the canonical verdict heading from D.2 to D.3 to match its
  consolidator frontmatter.
- Replaced the D.5 GLM verifier's trailing-space frontmatter opener through
  an attested round-2 GLM redispatch under `/tmp/llm-dev-glm-dispatch.lock`
  with a fresh `XDG_DATA_HOME`, preserving the round-1 GLM capture as
  superseded historical evidence.
- Added manifest/log/final-approval provenance caveats for promoted
  transcripts, Gemini-via-AGY static-inspection evidence, the superseded B.1
  codex attempt, and the absence of D.4/retro artifacts in this no-repair
  certification.

## Alternatives Considered

- Manually rebinding the D.5 GLM artifact hash was rejected because the
  S6a live-probe sidecar is same-capture evidence; a real redispatch keeps
  provenance cleaner.
- Running a repo-wide bare `verify-family-dispatch --require-complete
  --manifest` sweep was still rejected because it scans unrelated historical
  board intents in this checkout; the scoped B.1/D.2/D.5 manifest-aware
  checks are the certification evidence.

## Impacts

- PR #154 now addresses the linked Gemini and GLM review feedback.
- The active strict-P3 lifecycle status remains
  `strict_p3_review_complete`.
- The branch remains zero-diff against `origin/main...HEAD` for
  `scripts/_lib/route_attestation.py` and `scripts/_lib/route_trust.py`.

## Testing

- Scoped `verify-family-dispatch.sh --require-complete --intent ... --result
  ... --manifest ...` for B.1, D.2, and D.5 — OK.
- `bash scripts/verify-lifecycle.sh
  manifest/eh-2-route-attestation-pins-reratification.yaml --mode strict-p3`
  — `strict_p3_review_complete`.
- `bash scripts/verify-d6-gate.sh --strict-p3 --manifest
  manifest/eh-2-route-attestation-pins-reratification.yaml
  review-board/eh-2-route-attestation-pins-reratification-final-approval.md`
  — OK.
- `git diff --check origin/main...HEAD`,
  `bash scripts/verify-frontmatter.sh`, `bash scripts/verify-portability.sh`,
  `bash scripts/verify-schema.sh --manifest
  manifest/eh-2-route-attestation-pins-reratification.yaml`, and
  `bash scripts/verify-p3.sh
  manifest/eh-2-route-attestation-pins-reratification.yaml` — OK.
- `python3 examples/route-attestation-profile-fixture.py` — PASS with 57
  PASS assertions.
- EH-2 codex/gemini raw transcript secret-pattern scan — OK.
