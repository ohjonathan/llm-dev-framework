# V2-RP-4 (Wave 2) — B.1 design-vs-contract note

**Deliverable:** `v2-wave2-rp4` — extend route_redaction secret-hygiene from the
route PROFILE (landed Wave 1) to the capability CACHE (Board D) and RUN-STATE
snapshots (Board A); harden the RP-4 comment-key residual; fold the EH-3
route_redaction depth-audit pins; close the #109 cli-probe orphan-pipe residual.

**Author family:** anthropic (claude-opus, Phase C). Excluded from review.

**Sole writer this wave:** `scripts/_lib/route_redaction.py` +
`scripts/cli-probe.sh` (scope-add) + `examples/v2-wave2-rp4-*` fixtures + this
manifest/design pair.

---

## 1. The contract this must not break

Two engines import from the surfaces I touch, and both are HARD scope-locks:

- **`scripts/_lib/route_trust.py`** (strict_p3_core trust firewall) — NO writer
  this wave. My changes must not alter, and do not import into, the accept/reject
  predicate. **Verified byte-unchanged:**
  `git diff origin/main..HEAD -- scripts/_lib/route_trust.py | wc -l` = 0.
- **`scripts/_lib/run_state_store.py`** (C1 spine engine) — off-limits. It
  imports `route_redaction.scan_text_for_secrets` and
  `route_redaction.validate_structured_redaction` READ-ONLY for its Gate-3
  JSON-blob scan. My edits keep BOTH signatures and semantics backward
  compatible (additive detection only), so the C1 engine needs no change.
  **Verified byte-unchanged:**
  `git diff origin/main..HEAD -- scripts/_lib/run_state_store.py | wc -l` = 0.

The C1 integrity gates that must stay green after my edits:

- **g1** route_resolution immutability + §4.1 content-address check,
- **g2** run_event_log append-only + CAS sequence + event-type matrix,
- **g3** JSON-text-blob scan (embedded tier/strict-P3 key wall + secret scan).

`bash scripts/verify-run-state.sh` exercises all three plus SC-6/SC-7 and PASSES
after every commit in this branch.

---

## 2. Redaction extension — cache + run-state, without weakening C1

### 2.1 Why this is additive by construction

Cache and run-state hygiene reuse the SAME detector the route-evidence and C1
paths already trust: `validate_record_redaction` /
`validate_structured_redaction` for structured records, and
`scan_text_for_secrets` for serialized bytes. I did not add a parallel scanner;
I made the existing one catch two residual shapes and de-obfuscate one smuggling
trick. Every change can only turn a HIDDEN secret into a visible (flagged) one —
it never suppresses an existing finding and never lowers a threshold:

1. **No-space comment-key `#api_key:`** — Wave-1 `PROFILE_KV_RE` matched the
   spaced `# api_key:` (its leading space satisfied `[\s]`) but not the
   glued-to-`#` form. Fix: add `#` to the leading-boundary class. A secret-store
   URI fragment (`vault://…#api_key`) stays clean because the fragment token has
   no trailing `:`/`=` + value, so the KV tail never matches.

2. **Zero-width-obfuscated key `api<ZWSP>key:`** — a zero-width/invisible-format
   code point spliced into the key so the visible glyphs read `apikey` but the
   raw token no longer normalizes to `api_key`. Fix: `_strip_zero_width()` drops
   the common zero-width run plus every Unicode `Cf` (format) code point, applied
   at the entry of `scan_text_for_secrets`, per-line in the profile scan, and
   defensively in `_is_profile_secret_key`. Invisible code points have no
   legitimate place in a key name / run-state field, so stripping cannot mask a
   real value.

3. **Comment-key literal on the run-state / cache surface** — `scan_text_for_secrets`
   (the run_state_store Gate-3 serialized scan and the cache hygiene path) caught
   token/URL/high-entropy shapes but NOT a short, low-entropy secret-bearing
   comment-key literal (`#api_key: <short-literal>`). Only the profile scanner
   did. Fix: extract the profile Pass-1 KV-literal scan into a shared
   `_scan_secret_key_literals()` helper (ONE source of truth) and call it from
   BOTH `scan_route_profile` AND `scan_text_for_secrets`. This is the specific
   change that makes the Board-A run-state residual and Board-D cache residual
   fail closed.

### 2.2 Why no false positives on benign C1 / cache metadata

The KV-literal scan only fires when the key normalizes (case + `-`/`.`/zero-width
folding) to a secret name AND the value is a raw literal. It preserves the
frozen allowances:

- env-refs (`{env:NAME}` / `$ENV{NAME}` / `${NAME}` / `$NAME`) and redaction
  markers (`<redacted:secret>`) after a secret key are allowed;
- non-secret look-alike keys (`cache_key`, `public_key`, `routing_key`,
  `primary_key`, …) are excluded via the shared NON_SECRET sets;
- model ids, short adopter-relative path fields, safe digests, and public URLs
  stay clean (the #108 exemptions are inherited unchanged).

Confirmed by fixtures: the clean cache record and the de-planted run-state
snapshot both scan clean, and the C1 store fixture (which serializes real
run-state blobs) still passes all three gates.

### 2.3 Why the trust predicate is untouched

Hygiene answers "is a secret persisted here?"; it never derives or mutates
`evidence_trust_tier` / effective tier. All new code lives in the detection
helpers (`_scan_secret_key_literals`, `_strip_zero_width`) and the shared KV
scan — none of which is on `route_trust.py`'s accept/reject path. Trust stays
verifier-derived; a hygiene FAIL blocks persistence, it does not re-tier a route.

---

## 3. cli-probe.sh process-group fix (scope-add)

**Defect (#109 D2-CODEX-U3-1 orphan-pipe class → 8h hangs):** the perl-absent
GNU-`timeout` fallback signalled only its DIRECT child, not the child's process
group. A probed CLI's `--help`/`--version` can fork an orphan descendant that
inherits the captured `$(...)` pipe (fds 1/2); the immediate child exiting does
not close that pipe, so the caller's command substitution never sees EOF and
hangs.

**Fix:** when `setsid` is present, run the bounded command as a new
process-group LEADER (pgid == leader pid) via `setsid`, then signal the WHOLE
group — TERM → ~2s grace → non-catchable KILL — so no descendant outlives the
probe holding the pipe. The perl process-group supervisor stays the PRIMARY
(unchanged). Only when BOTH perl AND `setsid` are absent does the fallback
degrade to the group-blind `-k` direct-child mode, and it says so at runtime.

**Test seam:** a narrow `LLM_DEV_PROBE_SELFTEST_TIMEOUT` hook (never on the
normal probe path) lets the fixture drive the REAL `run_with_timeout` helper.
The bounded-completion fixture proves BOTH the perl primary and the
setsid+timeout fallback (forced via a shimmed PATH that hides perl and provides
faithful `setsid`/`timeout` shims) return within a tight wall-clock bound AND
reap the orphan, for an orphan-exits-promptly CLI and a TERM-ignoring
hard-timeout CLI.

This change is confined to `scripts/cli-probe.sh`; it does not touch redaction,
trust, or the C1 spine.

---

## 4. Evidence (fixtures, all PASS / fail-closed as designed)

- `examples/v2-wave2-rp4-cache-run-state-hygiene-fixture.py` — Board D cache
  secret/endpoint/comment-key blocked; Board A run-state no-space + zero-width
  comment-key residual blocked (each variant independently); C1 g1-g3 still PASS.
- `examples/v2-wave2-rp4-eh3-depth-audit-fixture.py` — EH-3 pins: entropy,
  decode/suppression branches, URL-query scanning, endpoint-origin logic,
  per-detector adversarial false-negatives.
- `examples/v2-wave2-rp4-cli-probe-bounded-completion-fixture.py` — bounded
  completion + orphan reaped on both the perl primary and the setsid fallback.
- `examples/route-profile-hygiene-fixture.py`,
  `examples/model-routing-redaction-fixture.py`,
  `examples/v2-wave0-run-state-redaction-fixture.py` — no Wave-1 / #108 / W0
  regression.

**Scope-lock proof:** `route_trust.py` and `run_state_store.py` are both
byte-unchanged vs `origin/main` (0 diff lines each).
