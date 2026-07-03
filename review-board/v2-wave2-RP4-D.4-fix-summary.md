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

---

# G1 fix — hash-pinned at-rest redaction exemption (Meta-Orchestrator merge-gating defect)

## The defect (G1)

T2's hardened KV-literal / comment-key scanner (`route_redaction.scan_text_for_secrets` →
`_scan_secret_key_literals`) is correct at capture time, but on the **integration tree** the
committed-artifact RE-SCAN in `scripts/verify-family-dispatch.sh` (which re-reads and re-scans already
committed board artifacts) now FAILS on **four historical GLM bundles** that validated clean before the
hardening. The flagged bytes are **illustrative fake secrets** in historical GLM review PROSE / stderr
sidecars — e.g. `#api_key: abcd1234efgh5678`, `token: <literal>`, `api-key: <literal>` — written to
DOCUMENT the very `#api_key:` comment-key bypass this wave closes. This breaches runbook **§8**
("existing receipts validate unchanged") and **§11** (grandfathered historical receipts). Editing those
artifacts to satisfy the new scanner is a **§2 hard stop** (no restamping receipts).

The four bundles (all attested-GLM, so `record_requires_file_scan` puts them in redaction re-scan scope):
`eh-1-route-trust-pins-D.2-glm-peer` (merged via PR #142, on origin/main), and the Wave-1 trio
`v2-wave1-RP4-B.1-glm-peer`, `v2-wave1-RP4-D.2-glm-peer`, `v2-wave1-RP4-D.5-glm-verifier`.

## The fix — an at-rest-only, hash-pinned exemption (IN-SLICE; route_redaction.py is T2's sole-writer)

1. **Exemption registry** `manifest/redaction-at-rest-exemptions.yaml` — pins each historical capture
   file by exact repo-relative path + content `sha256`. **9 entries** (one per file the pre-fix
   verify-all reported flagged): eh-1 (stderr); B.1 (artifact + prompt + stderr); D.2 (artifact +
   stderr); D.5 (artifact + prompt + stderr).
2. **`route_redaction.py`** — added, WITHOUT touching `scan_text_for_secrets`:
   `load_at_rest_exemptions(bundle_root)` (a minimal stdlib line-parser for the fixed-shape registry —
   the module stays stdlib-only; no `yaml` import; cached per bundle root; tolerates a missing file) and
   `scan_committed_artifact(path, content, label, bundle_root)` — computes
   `sha256(content_bytes)`, returns `[]` iff `(path, sha)` is registered, else delegates to the
   unchanged `scan_text_for_secrets`. This is the **only** function that consults the registry.
3. **`scripts/verify-family-dispatch.sh`** — the two committed-file re-scan sites (the artifact `.md`,
   line ~3789; and the prompt/stdin/raw_output/stderr loop, line ~4168) now call
   `scan_committed_artifact(<repo-relative path via canonical_repo_path_key>, text, label,
   bundle_root=repo_root)`. No other scan changed: `validate_record_redaction` and all capture-time /
   cache / run-state paths still call `scan_text_for_secrets` directly.

**Scope guarantee.** The registry is consulted ONLY by the committed-artifact re-scan. Capture-time
scanning of NEW dispatch output (`dispatch-family-review`) and the cache / run-state persist path
(`run_state_store.scan_json_blob`, `capability_cache`) call `scan_text_for_secrets` directly and NEVER
see the registry — a new secret is caught exactly as before. **Void on edit:** the key pins the content
hash, so any byte change to an exempted file yields a different sha256, misses the registry, and is
scanned in full.

## Regression pin — negative fixture

`examples/v2-wave2-rp4-at-rest-exemption-fixture.py` (self-contained; builds a throwaway bundle root
with its own tiny registry; no real credentials) proves all three required properties plus the positive:

| Assertion | Proves |
|-----------|--------|
| registered `(path, sha256)` → `scan_committed_artifact` returns `[]` | (+) genuine exemption works |
| identical secret-shaped content at a NON-exempt path → FLAGGED | (a) exemption keys on path, not content alone |
| exempted path with EDITED content (different sha) → FLAGGED | (b) void on edit |
| `scan_text_for_secrets` directly on exempt content → FLAGGED; `scan_committed_artifact` on an unregistered path → FLAGGED | (c) registry not consulted at capture time |
| missing registry → `load_at_rest_exemptions` returns `{}`; content still FLAGGED | loader tolerates absent file |

## Registration (runbook §6 — orchestrator owns the shared verify-all surface)

- `examples/v2-wave2-rp4-at-rest-exemption-fixture.py` registered in `scripts/verify-all.sh` and in the
  manifest `cardinality_assertions` (plus a `grep -c '^- path:' == 9` assertion pinning the registry
  entry count).
- All 11 Wave-2 fixtures registered in `scripts/verify-all.sh`: T2's 5 (`v2-wave2-rp4-*`) fail-closed on
  this branch; T1's 6 (`v2-wave2-rp2-*`) are registered but SKIP-if-absent (they live on the RP-2 branch
  `v2/w2-rp2-cache`), so they run green once RP-2 also merges.

## Evidence

- **Before:** on the integration tree (origin/main + this branch merged), a credential-free
  `verify-all.sh` FAILS with 73 `route-redaction` violations across the 4 bundles (exit 1).
- **After:** the same 4 bundles verify clean (0 route-redaction violations, exit 0 each); the only
  remaining non-green in `verify-all.sh` is the operator-local neuralwatt live-probe.
- `route_trust.py` + `run_state_store.py` remain byte-unchanged vs origin/main; strict-P3 lifecycle =
  `strict_p3_review_complete`; D.6 gate exit 0.

## Commits (G1)

| SHA | Addressed | Message |
|-----|-----------|---------|
| _(see branch tip)_ | G1 | V2-RP-4: G1 hash-pinned at-rest redaction exemption (§11 historical GLM receipts) |

---

# Addendum — Meta re-review round 2 (2026-07-03)

The Meta re-review cleared the G1 fix as sound end-to-end and asked for **two majors + fold-ins**,
**no new board** (all fixture / gate-artifact work; scanner LOGIC untouched). Recorded here for the
D.5 / D.6 audit trail.

## Round-2 changes (this slice / PR #145)

| # | Change | Kind | File(s) |
|---|--------|------|---------|
| M1 | **Closed-set pin on the exemption registry** — new fixture asserts `manifest/redaction-at-rest-exemptions.yaml` holds EXACTLY the 9 shipped `(path, sha256)` pairs (exact set + count + raw `- path:` line count); fails-closed on any add/remove/hash-change, verified adversarially. EH-6 drift-pin discipline applied to the allowlist, so a future exemption entry cannot land without a reviewed fixture diff. | fixture + gate | `examples/v2-wave2-rp4-at-rest-registry-closed-set-fixture.py`; registered in `scripts/verify-all.sh`; manifest `cardinality_assertions` (closed-set assertion) |
| M2 | **Regenerated the D.6 final-approval artifact** for the delta round — now describes the G1 fix + exemption registry + round-2 delta board and states the D.5 outcome HONESTLY (gemini + glm Approve; codex Request-changes on a mid-review sequencing note, adjudicated resolved in the D.3 verdict). The prior artifact pre-dated G1 and contradicted the committed codex D.5. | gate artifact | `review-board/v2-wave2-RP4-final-approval.md` |
| F5 | **Void-on-edit docstring de-overclaim** — `route_redaction.scan_committed_artifact` hashes the UTF-8-encoded DECODED content it is handed, not raw file bytes; the raw-byte void-on-edit guarantee is anchored by the call sites (`verify-family-dispatch` gates raw-byte `sha256_file` == receipt `artifact_sha256` before the re-scan). Docstring + module comment corrected to say so. **Docstring/comment only — no logic change.** | doc | `scripts/_lib/route_redaction.py` |
| F6 | **rp2 SKIP branch now appends to `skipped`** — the absent-until-#144 `v2-wave2-rp2-*` fixtures print SKIP AND record into the `skipped` array, so `verify-all` reports them honestly instead of silently green (no-silent-caps discipline). | gate | `scripts/verify-all.sh` |

Wave-2 fixture count on the shared `verify-all` surface is now **12** — **6** T2 `rp4-*`
(fail-closed on this branch: cache/run-state hygiene, EH-3 depth-audit, cli-probe bounded-completion,
D.2 splice/URL-frag, at-rest exemption, **at-rest registry closed-set**) + **6** T1 `rp2-*`
(SKIP-and-recorded until RP-2 (#144) merges).

## Receipt-inventory practice of the delta round (for the record — NOT a certification defect)

The G1 delta re-dispatched D.2 (×3) and D.5 (×3) with fresh wrapper-attested receipts. Two
book-keeping irregularities are noted so the audit trail is honest:

1. **Superseded pre-G1 receipts were DROPPED from the inventory, not archived.** The pre-G1 D.2/D.5
   verifier **artifacts** were preserved on disk as `*.pre-g1.md` sidecars (evidence retained), but the
   pre-G1 **receipt-inventory entries** in `review-board/v2-wave2-RP4-receipts.yaml` were overwritten by
   the delta capture rather than retained as an archived superseded round (e.g. under an incremented
   round label or an `_invalidated/` archive). The inventory therefore records only the delta round.
2. **Round labels are inconsistent across surfaces.** The delta receipts + `D.5-dispatch-result.yaml`
   label the round `round: 1` / `dispatch_batch_id: …-round-1` (correct from the fresh re-dispatch's
   own view), while the glm D.5 verifier artifact self-labels `round: 2` (counting the delta as the 2nd
   human round) and the codex + gemini D.5 artifacts omit the `round:` field entirely.

**Impact: none on certification.** The captured receipts are internally consistent and COMPLETE —
`verify-lifecycle.sh --mode strict-p3` = `strict_p3_review_complete` and
`verify-family-dispatch.sh --require-complete --manifest` exit 0 over the present inventory, which is
what the arbiters key on; the pre-G1 artifacts remain on disk. A future delta round should (a) retain
superseded receipts under an incremented round or an explicit archive rather than overwriting, and
(b) stamp ONE consistent round number across artifact frontmatter + inventory + dispatch-result.
