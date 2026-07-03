# B.1 Design Review (peer) — v2-wave2-rp4 (Wave-2 cache/run-state secret hygiene)

You are the **codex peer** B.1 reviewer. Author family = anthropic (EXCLUDED).

This is a **B.1 spec/design review** (NOT a line audit — that is D.2) of the RP-4 (Wave 2 / T2)
deliverable that extends `route_redaction` secret-hygiene from the route PROFILE (landed Wave 1) to
the capability CACHE (**Board D**) and RUN-STATE snapshots (**Board A**). Assess whether the DESIGN
soundly realizes BOTH board charters without weakening C1 or touching the trust predicate.

DESIGN NOTE UNDER REVIEW: `review-board/v2-wave2-RP4-B.1-design.md`
CODE the design describes (for context — you MAY inspect / run git):
`scripts/_lib/route_redaction.py`, `scripts/cli-probe.sh`, and the three
`examples/v2-wave2-rp4-*` fixtures. Manifest: `manifest/v2-wave2-RP4.yaml`.

BOARD CHARTERS (this deliverable spans BOTH — judge the design against each):
- **Board A (run-state hygiene):** no raw secret / secret-bearing endpoint persists into a run-state
  snapshot; the two-ledger wall + C1 integrity gates stay intact — hygiene must NOT weaken them, and
  `verify-run-state.sh` g1-g3 (route_resolution immutability + §4.1 content-address; run_event_log
  append-only + CAS + event-type matrix; JSON-text-blob embedded-tier/secret scan) still PASS. Covers
  the `#api_key:` no-space + zero-width comment-key residual now caught in the run-state serialized-
  bytes scan (`run_state_store` calls `scan_text_for_secrets` READ-ONLY at Gate-3).
- **Board D (cache hygiene):** no raw secret / secret-bearing endpoint persists into the capability
  cache; redaction blocks it fail-closed.

DESIGN-LEVEL QUESTIONS (peer — quality + completeness):
1. Is the extension **additive by construction** — does it reuse the SAME detector C1 already trusts
   (`validate_structured_redaction` / `scan_text_for_secrets`) rather than a parallel scanner, so it
   can only turn a HIDDEN secret visible, never suppress a finding or lower a threshold?
2. Is the `_scan_secret_key_literals` refactor (sharing the profile Pass-1 KV-literal scan across
   `scan_route_profile` + `scan_text_for_secrets`) a single-source-of-truth with NO regression and NO
   false positive on `cache_key` / `public_key` / `routing_key` / env-refs (`{env:NAME}`) / model ids?
3. Do the two comment-key fixes (no-space `#` leading boundary; `_strip_zero_width` for the
   `api<ZWSP>key:` sibling) close the residual without false-positiving a `vault://…#api_key` fragment
   (no trailing `:`/`=`+value ⇒ KV tail never matches)?
4. Is the **route_trust.py trust predicate UNTOUCHED** (byte-unchanged; hygiene answers "is a secret
   persisted?", never derives/mutates `evidence_trust_tier`)? Is `run_state_store.py` byte-unchanged
   (C1 spine off-limits; compatible via READ-ONLY import)?
5. Is the `cli-probe.sh` `setsid` process-group fix (#109 orphan-pipe) sound — perl PRIMARY unchanged,
   the perl-absent GNU-timeout fallback runs the bounded command as a new process-group LEADER and
   signals the WHOLE group (TERM → grace → KILL), degrading to group-blind `-k` only when BOTH perl
   AND setsid are absent (and saying so)?
6. Are the EH-3 route_redaction depth-audit pins (entropy / decode-suppression / URL-query /
   endpoint-origin / adversarial false-negatives) covered as regression guards?

KNOWN + intended (NOT blockers — do not raise): `route_trust.py` and `run_state_store.py` being
byte-unchanged is EXPECTED and CORRECT; the shared-helper refactor is deliberate; `mode` on
`scan_route_profile` accepts only `"strict"` by design (never silently downgrades).

You MAY inspect files / run git. Emit a verdict-shaped artifact: YAML frontmatter (`phase: B.1`,
`role: peer`, `family: codex`, `deliverable_id: v2-wave2-rp4`, `status: completed`), H1 title, a
findings table, then a `## Verdict` heading whose first non-blank line is exactly `Approve` (or
`Concur`) when the design soundly realizes both charters and only known/intended items remain, or
`Request changes` for a GENUINE new design soundness hole (id + doc:section / charter authority +
required action).
