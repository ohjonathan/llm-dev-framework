---
id: v2-wave2-rp4-D.4-fix-summary
deliverable_id: v2-wave2-rp4
role: fix-author
family: claude
phase: D.4
canonical_verdict_consumed: review-board/v2-wave2-RP4-D.2-verdict.md
status: completed
---

# Fix Summary — v2-wave2-rp4 / D.4

The canonical D.3 verdict (`review-board/v2-wave2-RP4-D.2-verdict.md`) records **Preserved blockers:
None** — the five codex D.2 findings were fixed + regression-pinned in-wave and codex did not
re-raise them. This D.4 summary documents those five in-wave closures for the D.5 verifier / D.6 gate,
and records D2-CODEX-RP4-002 as a deferred should-fix per the verdict's adjudication.

## Per-blocker fix table

| Blocker ID | Fix | Regression test | File:line | Evidence |
|------------|-----|-----------------|-----------|----------|
| D2-CODEX-001 | `_strip_zero_width` now strips non-`Cf` default-ignorable splices via `_DEFAULT_IGNORABLE_EXTRA` before KV capture, so an invisible default-ignorable code point can no longer split a secret-bearing key. | `examples/v2-wave2-rp4-d2-splice-urlfrag-fixture.py` — no-space + spaced comment-key still caught, both `scan_text_for_secrets` AND `scan_route_profile` | scripts/_lib/route_redaction.py:120 | direct-run |
| D2-CODEX-002 | `#` demoted to an OPTIONAL comment marker that must follow a real boundary char (quote/space/brace/comma). No-space `#api_key:` is still captured; public URL fragments (`vault://…#api_key`) no longer false-positive. | `examples/v2-wave2-rp4-d2-splice-urlfrag-fixture.py` — benign URL/`cache_key`/`public_key`/`routing_key` clean cases, both scanners | scripts/_lib/route_redaction.py:289-304 | direct-run |
| D2-CODEX-003 | Completed the default-ignorable property: added supplemental variation selectors U+E0100..E01EF and the plane-14 tag block so the full invisible-splice class is normalized away. | `examples/v2-wave2-rp4-d2-splice-urlfrag-fixture.py` — splice pins, both scanners | scripts/_lib/route_redaction.py:120-147 | direct-run |
| D2-CODEX-004 | cli-probe `setsid` fallback no longer relies on `timeout`'s child grouping: the probed COMMAND is made the process-group leader with a shell watchdog; timeout drives a whole-group TERM→grace→KILL that reaps orphan descendants. | `examples/v2-wave2-rp4-cli-probe-bounded-completion-fixture.py` — orphan-pipe reaped under BOTH host `perl` supervisor AND the `setsid`+`timeout` fallback (perl hidden) | scripts/cli-probe.sh:163-173, 312-385 | direct-run |
| D2-CODEX-RP4-001 | Added `"` / `'` to the leading boundary class so a comment-key at the START of a JSON/quoted string value (`{"reason": "#api_key: …"}`) is captured instead of evading the boundary. | `examples/v2-wave2-rp4-d2-splice-urlfrag-fixture.py` — quoted-value-leading comment-key pins, both scanners | scripts/_lib/route_redaction.py:289-304 | direct-run |

## Test-anchor additions (v1.4+ S4)

Regression pins added / extended during the in-wave fix pass. Each ties to the blocker it closes;
these are secret-hygiene regression pins with no distinct spec §18 anchor.

| Test file:line | Test name | Closes blocker | Satisfies spec §18 anchor | Evidence |
|----------------|-----------|----------------|----------------------------|----------|
| examples/v2-wave2-rp4-d2-splice-urlfrag-fixture.py | splice / URL-fragment / quoted-value pins (both `scan_text_for_secrets` + `scan_route_profile`) | D2-CODEX-001, -002, -003, -RP4-001 | regression only — no §18 anchor | direct-run |
| examples/v2-wave2-rp4-cli-probe-bounded-completion-fixture.py | bounded-completion / orphan-pipe reap (host perl + setsid fallback) | D2-CODEX-004 | regression only — no §18 anchor | direct-run |

## Should-fix disposition

| Finding ID | Disposition | Rationale |
|------------|-------------|-----------|
| D2-CODEX-RP4-002 | deferred | VISIBLE combining-mark splice (`#apíkey:` renders with a visible accent) — human-detectable homoglyph/visible-obfuscation class, NOT the invisible-smuggling class this wave targets. Fix (strip/normalize all combining marks or widen the frozen key-capture char class) is broad + regression-prone, and the visible-obfuscation space is unbounded for a regex+normalizer scanner. codex's documented non-convergence on open security surfaces; consolidator adjudicates the tail with operator sign-off. Both non-author families (gemini, glm) Approve the fixed code; glm B.1 independently classed this as informational/out-of-scope (F1). Tracked follow-up, not a merge blocker. See `review-board/v2-wave2-RP4-D.2-verdict.md` § Documented should-fix residual. |

## Spec deviations declared

None. The fixes harden the existing detector within the approved Board A + Board D charters; no spec
section was amended.

## Scope-lock proof

- **Forbidden paths unchanged** (manifest `forbidden_paths`):
  `git diff --stat origin/main -- scripts/_lib/route_trust.py scripts/_lib/run_state_store.py`
  → empty (byte-unchanged). `route_trust.py` = no writer this wave; `run_state_store.py` = C1 spine
  off-limits, inherits hygiene via read-only import of `scan_text_for_secrets` /
  `validate_structured_redaction`.
- **Allowed paths touched only** (manifest `allowed_paths`): `scripts/_lib/route_redaction.py` +
  `scripts/cli-probe.sh`, plus the two regression fixtures and `manifest/v2-wave2-RP4.yaml`.
- **Cardinality assertions:** route_trust.py diff line count = 0 → PASS; run_state_store.py diff line
  count = 0 → PASS.
- **Forbidden symbols:** manifest `forbidden_symbols: []` — none to assert.

## Regression count (v1.4+ S4)

| Counter | Value |
|---------|-------|
| Preserved blockers CLOSED this round | 0 (all 5 codex findings were closed in-wave before D.3; D.3 preserved-blockers set is empty) |
| Preserved blockers REMAINING (re-deferred or not addressed) | 0 |
| Should-fix residuals deferred | 1 (D2-CODEX-RP4-002) |
| New tests added / extended | 2 fixtures (splice/URL-frag + cli-probe bounded-completion) |
| Lines changed (git diff --shortstat vs origin/main, scripts/) | +306 / -84 across `route_redaction.py` + `cli-probe.sh` (+ dispatch/verify helpers) |
| Commits carrying the 5 fixes | 3 (`89833cd1`, `61e14382`, `ecf2e70f`) |
| New blockers INTRODUCED by the fix pass (surfaced at D.5 r2) | 0 |

## Smoke checks after fix

| Check | Result | Evidence |
|-------|--------|----------|
| `bash scripts/verify-run-state.sh` (C1 g1-g3) | PASS | "verify-run-state: OK (all run-state Board-A + Wave-1 C1 checks passed)", exit 0 |
| `python3 examples/v2-wave2-rp4-d2-splice-urlfrag-fixture.py` | PASS | "PASS v2-wave2-rp4-d2-splice-urlfrag-fixture" (all splice/URL-frag/quoted-value + benign-clean pins) |
| `python3 examples/v2-wave2-rp4-cli-probe-bounded-completion-fixture.py` | PASS | "v2-wave2-rp4-cli-probe-bounded-completion-fixture: OK" (orphan-pipe reaped, both supervisors) |
| `route_trust.py` / `run_state_store.py` byte-unchanged | PASS | `git diff --stat origin/main` empty for both |

## Smoke-check re-baseline (v1.3+)

- [x] No fix in this summary changes the shape of an artifact that a manifest
  `smoke_checks[*].checks[*].command` regex consumes. `smoke_checks` as authored at Phase 0 remain
  correct (the `setsid`/process-group grep and the byte-unchanged diff-count checks still match the
  post-fix `cli-probe.sh` and the untouched forbidden paths).

## Commits

| SHA | Blocker addressed | Message |
|-----|-------------------|---------|
| 89833cd1 | D2-CODEX-001, D2-CODEX-002 | V2-RP-4: fix D2-CODEX-001 (default-ignorable splice) + D2-CODEX-002 (URL-fragment false positive) |
| 61e14382 | D2-CODEX-003, D2-CODEX-004 | V2-RP-4: fix D2-CODEX-003 (complete default-ignorable set) + D2-CODEX-004 (cli-probe command-as-PGID-leader) |
| ecf2e70f | D2-CODEX-RP4-001 | V2-RP-4: fix D2-CODEX-RP4-001 (comment-key at start of a JSON/quoted string value) |
