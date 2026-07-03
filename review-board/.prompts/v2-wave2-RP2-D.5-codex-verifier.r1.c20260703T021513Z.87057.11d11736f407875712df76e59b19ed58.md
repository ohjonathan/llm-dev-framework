# D.5 Verifier — v2-wave2-rp2 (V2-RP-2 capability-cache write-path)

You are the **codex verifier** for the V2-RP-2 durable capability-cache write-path strict-P3 board.
Author family = anthropic (EXCLUDED). Your scope is NARROW (Template 15): confirm the B.1 + D.2 boards
reached a sound conclusion, that any D.4 fixes address the D.3 blockers (if there were none, that the
shipped code passes), and that the deliverable certifies — NOT a fresh full review.

CONFIRM (direct-run / orchestrator-preflight evidence allowed):
1. The five V2-RP-2 negative fixtures fail-closed and the verifier is green. Run
   `bash scripts/verify-capability.sh` (leg 8 drives all five `examples/v2-wave2-rp2-*` fixtures:
   SC-2 no-promote, SC-9 identity-lookup, no-secrets write-gate, Q10 expiry/invalidation, EH-4
   run-state gate-edges) — confirm exit 0. If `check-jsonschema` is absent the script SKIPs with
   exit 2 (a skip, not a fail); you may still run the five fixture files directly with `python3`.
2. The frozen `manifest/capability-record.schema.yaml` is byte-unchanged vs origin/main
   (`git diff origin/main..HEAD -- manifest/capability-record.schema.yaml` is empty).
3. The Board-D charter still holds on the shipped code — spot-confirm via the cardinality greps:
   no `evidence_trust_tier` WRITE and no receipt import in `scripts/_lib/capability_cache.py`; a
   write path (`def write_/put_/persist_`) is present; `sqlite3.connect` count is 0.
4. Read the six B.1 + D.2 board artifacts (`review-board/v2-wave2-RP2-B.1-*.md` and
   `…-D.2-*.md`) — confirm all conclude Approve/Concur and that any D.4 fix-summary
   (`review-board/v2-wave2-RP2-D.4-fix-summary.md`, if present) closes every D.3 blocker. If there was
   no D.3 blocker, confirm the shipped code stands.
5. No new merge-blocker: the four B.1 adjudication points (file-store vs SQLite; whole-body hash;
   self-derived fingerprint; captured_at/expiry provenance) were surfaced HONESTLY and adjudicated —
   they are not defects.

Emit a verdict-shaped artifact: YAML frontmatter (`phase: D.5`, `role: verifier`, `family: codex`,
`deliverable_id: v2-wave2-rp2`, `status: completed`), H1 title, a short check table
(Check | Evidence | Result), then a `## Verdict` heading whose first non-blank line is exactly
`Approve` (or `Concur`) when the verifier is green, the frozen schema is byte-unchanged, the boards
concluded Approve, and no new blocker was surfaced — or `Request changes` / `Reject` with the specific
failing check.
