---
id: log_20260703_i143-route-attestation-sha-shape-binding-fix-stric
type: log
status: completed
event_type: fix
source: claude-code
branch: fix/i143-attestation-sha-binding
created: 2026-07-03
---

# i143 route_attestation SHA-shape binding fix — strict-P3 board certified, PR #148

## Goal

Fix issue #143: `validate_attestation_record()` in `scripts/_lib/route_attestation.py`
compared the same-capture `prompt_sha256` / `artifact_sha256` bindings with bare
prefix-stripped string equality (`_same_hash`) and never applied `SHA_RE` to them,
so non-SHA-shaped values passed attestation whenever the record, `live_probe`, and
sidecar agreed on the same strings (defense-in-isolation gap; EH-2 ratification #134
halt condition, EH2-B1-STOP-001). Strictness-tightening only, trust-predicate tier,
full strict-P3 board with author family `anthropic` excluded.

## Root Cause

The same-capture binding loop shape-checked nothing for the two hash fields: it
relied on string equality across the three locations. `SHA_RE` was already enforced
on `evidence_artifact_sha256` and `endpoint_origin_hash` elsewhere but never on the
prompt/artifact bindings.

## Fix Applied

- Added a type-strict `_sha_shaped(value)` helper (`isinstance(value, str)` +
  `SHA_RE.fullmatch(value)` on the **raw** value) and enforced it on the record-side
  expected value, the `live_probe` actual, and the sidecar actual for both hash
  bindings, each with a distinct fail-closed problem string.
- `fullmatch` (not `match`) closes a trailing-newline escape (`SHA_RE` ends in `$`,
  which `re.match` accepts before a final `\n`); matching the raw pre-`_text` value
  closes a YAML numeric-coercion path (an unquoted `1111_…` scalar PyYAML parses as
  an `int`, whose stringified form matches `[0-9a-f]{64}`).
- Extended `examples/route-attestation-profile-fixture.py` with additive negatives:
  malformed-but-consistent bindings, YAML numeric coercion, trailing newline, and
  the EH2-B1-001 sidecar-content forgery with a self-consistent
  `evidence_artifact_sha256`; plus a bare-vs-`sha256:`-prefixed equivalence positive.
- `scripts/_lib/route_trust.py` is byte-unchanged (`strict_p3_core` firewall).

## Key Decisions

- Two D.4 fix rounds were driven by legitimate codex D.2 adversarial findings in the
  same defect class as #143 (round 1: normalized-vs-raw YAML numeric coercion; round
  2: `SHA_RE.match` trailing-newline `$` escape). Both accepted as real merge-blockers
  and fixed; round history preserved as `.r1.md` / `.r2.md`. Final codex pass returned
  "No findings."
- Held the scope-lock: the fix is confined to the binding loop and additive fixture
  pins. Two other `SHA_RE.match(_text(...))` sites (`evidence_artifact_sha256`,
  `endpoint_origin_hash`) are safe today and out of the #143 same-capture class; a
  hardening-consistency follow-up (route them through `_sha_shaped`) was flagged as a
  separate future strict-P3 slice rather than widening this PR.
- Kept PR #148 exactly as certified/approved: the ontos session archive is a separate
  main commit, not folded into the reviewed diff.

## Impacts

- PR #148 merged to `main` (merge commit `ed29282a`). Issues #143 and #134 left OPEN
  (no auto-close). EH-2 ratification (#134, halted per PR #142) now re-runs as a fresh
  round-1 board over the fixed module and extended pins.
- Trust-predicate acceptance is tightened only: no previously-accepted well-formed
  record is now rejected; `sha256:`-prefixed vs bare equivalence preserved and pinned.

## Testing

- `python3 examples/route-attestation-profile-fixture.py` (old + new pins) — PASS.
- `git diff --check`, `bash scripts/verify-frontmatter.sh`, `bash scripts/verify-portability.sh` — OK.
- Targeted `examples/route-trust-derivation-fixture.py` and route-profile fixtures — PASS.
- Board B.1 + D.2 + D.5, roster codex + gemini-via-AGY + attested GLM
  (`neuralwatt-opencode-glm-5-2-v1`) — 3/3 Approve at every phase.
- `bash scripts/verify-family-dispatch.sh --require-complete --manifest manifest/i143-sha-binding.yaml` per bundle — OK.
- `bash scripts/verify-lifecycle.sh manifest/i143-sha-binding.yaml --mode strict-p3` → `strict_p3_review_complete`.
- `bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifest/i143-sha-binding.yaml review-board/i143-sha-binding-final-approval.md` → exit 0.
