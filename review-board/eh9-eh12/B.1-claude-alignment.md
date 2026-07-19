---
id: eh9-eh12-B.1-claude-alignment
deliverable_id: eh9-eh12
phase: B.1
role: alignment
family: claude
evidence_labels_used: [static-inspection]
self_review: true
advisory_only: true
covers_blocked_family: gemini
status: completed
---

# B.1 Claude Advisory Alignment Review (covering blocked Gemini)

## Alignment Assessment

- **EH-9 (#138) round-trip contract**: `examples/eh9-first-party-round-trip-fixture.py`
  drives the real entrypoints (`scripts/dispatch-family-review.sh` with
  `--cli-binary`/`--test-mode`/`--append-receipt`, then
  `scripts/verify-lifecycle.sh --mode provider-limited-fallback`) end to end via
  a synthetic first-party `claude` stub. `python3
  examples/eh9-first-party-round-trip-fixture.py` → PASS (8/8: producer rc=0;
  single appended receipt shaped `strict_p3_candidate=False` /
  `provider_limited_fallback=True`; no router/attestation keys present, i.e.
  plain first-party; artifact/result/receipt mutually bound by sha256;
  positive accept reports `provider_limited_fallback_complete`; negative-A
  (receipt removed) → rc=1; negative-B (hash corrupted) → rc=1 +
  `hash-mismatch`; bypass guard refused rc=64 without
  `LLM_DEV_TEST_FIXTURE=1`). Matches the spec's acceptance matrix line for
  line — non-vacuous negative control and bypass guard both hold.
- **EH-12 runner contract**: `scripts/verify-all.sh:1701-1714` is a single
  ordered `python_fixtures=()` array (`IFS='|' read` loop) carrying the five
  migrated EH-1/2/5/6/7 headings byte-identical and in order, plus the new
  `eh9-first-party-round-trip-fixture.py|EH-9` row appended after EH-7 — one
  declarative line, as required. `bash examples/eh12-runner-order-fixture.sh`
  → PASS (8/8: array shape, exact order/labels, exit-2 honest-skip branch,
  sequential loop with no backgrounding, heading order, and correct 0/2/5
  exit-code routing into pass/`skipped[]`/`failed[]`).
- **Frozen-scope contract**: `git diff --quiet
  d0119453c30a8a395d7ea26e89d8e6581c2f2165 -- scripts/dispatch-family-review.sh
  scripts/verify-lifecycle.sh scripts/verify-family-dispatch.sh
  manifest/lifecycle-receipt-inventory.schema.yaml scripts/_lib/route_trust.py
  scripts/_lib/route_attestation.py` → rc=0 (byte-unchanged). `bash
  scripts/verify-changed-path-scope.sh --manifest manifests/eh9-eh12.yaml
  --base d0119453c30a8a395d7ea26e89d8e6581c2f2165` → `OK (45 changed path(s)
  within scope)`. EH-9 is registered exactly once
  (`grep -c eh9-first-party-round-trip-fixture.py scripts/verify-all.sh` = 1)
  and the array itself appears exactly once.
- **Provider-limited-fallback framing**: `manifests/eh9-eh12.yaml` sets
  `provider_limited_review_exception.strict_p3_certified: false`, carries an
  explicit non-strict `caveat_text`, and a `watch_item` reiterating the same;
  the fixture's internal synthetic `LIFECYCLE_MANIFEST` repeats the identical
  caveat. No document in scope claims strict-P3 closure.
- **Cross-check against non-author seats**: this advisory concurs with the
  independently-arrived codex round-3 peer verdict
  (`B.1-codex-peer.r3.md`, Approve) and the glm round-2 adversarial verdict
  (`B.1-glm-adversarial.md`, Approve), both of which re-ran the same
  commands and reported the same pass/fail shape.

## Concerns (if any)

None load-bearing. Noting for the record only (no action required at B.1):
the Gemini seat remains harness-blocked (AGY 1.0.8 < 1.1.1) and this review
does not and cannot discharge it — it is advisory, author-family, and
non-countable, per `manifests/eh9-eh12.yaml`'s `re_adjudication_queue`
(`ra-gemini-eh9-eh12`).

## Verdict

Concur

Every command specified for this review passes, the EH-9 and EH-12
acceptance matrices in the spec are satisfied by direct re-run, no frozen
surface is touched, and the provider-limited-fallback framing is consistently
warning-only. This advisory concurs with the codex/glm seats but does NOT
satisfy the strict-P3 Gemini alignment seat and must not be treated as such;
it stands in only until Gemini is re-adjudicated when AGY ≥1.1.1 is restored.
