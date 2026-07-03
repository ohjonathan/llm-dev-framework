# D.2 Code Correctness Review (adversarial) — v2-wave2-rp4 (cache/run-state secret hygiene)

You are the **codex adversarial** D.2 reviewer. Author family = anthropic (EXCLUDED).

This is a **D.2 line-level correctness audit** of the RP-4 (Wave 2 / T2) diff that extends
`route_redaction` secret-hygiene to the capability CACHE (**Board D**) and RUN-STATE snapshots
(**Board A**), hardens the comment-key residual, folds the EH-3 depth-audit pins, and closes the #109
cli-probe orphan-pipe residual. Attack the code AS WRITTEN — find a correctness hole.

FILES UNDER REVIEW (inspect the diff vs origin/main; you MAY run git):
- `scripts/_lib/route_redaction.py` (the redaction engine diff — focus on `_scan_secret_key_literals`,
  `_strip_zero_width`, `PROFILE_KV_RE`'s `#` leading boundary, `scan_text_for_secrets`,
  `scan_route_profile`)
- `scripts/cli-probe.sh` (the `setsid` process-group fix in the GNU-timeout fallback)
- `examples/v2-wave2-rp4-cache-run-state-hygiene-fixture.py`,
  `examples/v2-wave2-rp4-eh3-depth-audit-fixture.py`,
  `examples/v2-wave2-rp4-cli-probe-bounded-completion-fixture.py`

BOARD CHARTERS (both apply):
- **Board A (run-state):** no raw secret / secret-bearing endpoint persists into a run-state snapshot;
  the two-ledger wall + C1 gates stay intact (`verify-run-state.sh` g1-g3 still PASS). Includes the
  `#api_key:` no-space + zero-width comment-key residual in the run-state serialized-bytes scan
  (`run_state_store` calls `scan_text_for_secrets` READ-ONLY at Gate-3).
- **Board D (cache):** no raw secret / secret-bearing endpoint persists into the capability cache;
  redaction blocks it fail-closed.

CORRECTNESS CHECKLIST (try to break each):
1. **Comment-key coverage:** `PROFILE_KV_RE`'s leading boundary now includes `#`, so `#api_key:
   <literal>` (no space) is captured like `# api_key: <literal>`. Find any no-space / glued comment-key
   shape that still escapes. Confirm a `vault://…#api_key` fragment does NOT false-positive (no
   trailing `:`/`=`+value ⇒ KV tail never matches).
2. **Zero-width de-obfuscation:** `_strip_zero_width` drops the explicit zero-width set + every Unicode
   `Cf` code point at the entry of `scan_text_for_secrets`, per-line in the profile/shared scan, and
   in `_is_profile_secret_key`. Find a splice (directional-override, other `Cf`, combining) that
   still lets `api<X>key:` evade normalization to `api_key`.
3. **Additivity of the `_scan_secret_key_literals` refactor:** the shared helper is called by BOTH
   `scan_route_profile` (Pass 1) AND `scan_text_for_secrets`. Confirm it only ADDS findings (never
   suppresses one, never lowers a threshold) and that frozen profile semantics (to-EOL value capture,
   scan-all-pairs, flow-scalar trim, inline-comment trim, env-ref/redaction-marker allowance) are
   preserved. Find any REGRESSION vs the Wave-1 profile scan.
4. **No false positive:** non-secret look-alike keys (`cache_key` / `public_key` / `routing_key` /
   `primary_key`), env-refs (`{env:NAME}` / `$ENV{NAME}` / `${NAME}` / `$NAME`), redaction markers,
   model ids, short adopter-relative path fields, safe digests, public URLs must stay clean. Find one
   the shared helper now wrongly flags.
5. **Process-group kill:** in `cli-probe.sh`, the perl-absent fallback runs the bounded command as a
   new process-group LEADER via `setsid` and signals the WHOLE group (`kill -TERM/-KILL -- "-$leader"`,
   TERM → grace → KILL). Find a path where an orphan holding the captured pipe survives, the leader
   pid ≠ pgid assumption breaks, or the group-blind `-k` degrade is reached when `setsid` is actually
   present.
6. **C1 not weakened:** the diff keeps `scan_text_for_secrets` / `validate_structured_redaction`
   signatures + semantics backward-compatible so `run_state_store.py` needs no change and g1-g3 stay
   green. Find any signature/semantic break.

KNOWN + intended (NOT blockers — do not raise): `route_trust.py` and `run_state_store.py` are
byte-unchanged vs origin/main (EXPECTED — no writer / C1 spine off-limits); the shared-helper refactor
is deliberate; `scan_route_profile` `mode` accepts only `"strict"` by design.

You MAY inspect files / run git. Emit a verdict-shaped artifact: YAML frontmatter (`phase: D.2`,
`role: adversarial`, `family: codex`, `deliverable_id: v2-wave2-rp4`, `status: completed`), H1 title, a
findings table (id, location file:line, severity, authority), then a `## Verdict` heading whose first
non-blank line is exactly `Approve` (the code is correct; only known/intended items remain) or `Request
changes` (a GENUINE new correctness blocker — id + file:line + authority + required action).
