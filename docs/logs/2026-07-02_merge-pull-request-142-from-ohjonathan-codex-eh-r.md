---
id: log_20260702_merge-pull-request-142-from-ohjonathan-codex-eh-r
type: log
status: active
event_type: wave-2-pr-review
source: cli
branch: main
created: 2026-07-02
---

# Wave 2 PR Review: Slices V2-RP-2, V2-RP-4, V2-I94, and Tracker Updates

## Summary

Reviewed the Wave 2 implementation pull requests (#144, #145, #146, #147) in preparation for merge authorization to `main`.

## Goal

The goal is to review the complete Wave 2 implementation slices and verify that:
1. All core safety firewalls (SC-2, SC-9) and invariants are correctly implemented and verified.
2. The B.1/D.2/D.5 feedback has been successfully incorporated into the final commits (especially Codex adversarial feedback RP2-B1-01, RP2-B1-CX-01, and the RP4 zero-width/combining-mark findings).
3. The Q10 cache-side decision (read-time invalidation, no-restamp) is recorded and enforced.
4. All D.6 final-approval gates pass cleanly.

## Key Decisions

1. **Approved Q10 Cache Freshening Approach:** Validated the read-time invalidation mechanism in `CapabilityCache.lookup()` using `captured_at` supersession, coarse TTL check, and registry-owned fingerprint invalidation rather than mutable database deletions.
2. **Approved RP-4 De-obfuscation Layers:** Validated the introduction of `_strip_zero_width` in `route_redaction.py` to neutralize zero-width spaces/format characters and default-ignorable markers (including COMBINING GRAPHEME JOINER `U+034F` and plane-14 tags) that could splice secret keys.
3. **Approved Adjudication of D2-CODEX-RP4-002:** Concurred with the consolidator's choice to classify the visible combining mark homoglyph finding (`#apíkey:`) as an accepted should-fix follow-up rather than a merge blocker.
4. **Approved cli-probe setsid watchdog:** Hardened process group supervision in `cli-probe.sh` using `setsid` for perl-absent hosts, closing the `#109` orphan-pipe hang risk.

## Alternatives Considered

- **Restamping/Deletions for Cache Expiry:** We verified that a mutable/delete approach would violate append-only state rules, and confirmed the read-time supersession approach was the correct choice.
- **Combining mark normalizer:** Rejecting the PR due to Codex's visible combining-mark finding was considered but rejected because homoglyph detection is open-ended and the finding does not represent an invisible bypass.

## Impacts

- Authorizes the merge of PR #144, #145, #146, and #147.
- Clears the hard dependencies for Wave 3 kickoff (resolver + state recovery).

## Testing

- Evaluated the four D.6 final-approval gates (`review-board/v2-wave2-RP2-final-approval.md`, `review-board/v2-wave2-RP4-final-approval.md`, and `review-board/v2-wave2-I94-final-approval.md`) which confirm all unit tests, scope checks, and strict-P3 lifecycle checks are fully passing.