# B.1 Design Review (adversarial) — v2-wave0-l1-readj (W0-L1 + W0-L4)

You are the **codex adversarial** B.1 reviewer. Author family = anthropic (EXCLUDED).

This is a **B.1 spec/design review** (NOT a line-by-line schema audit — that is D.2). This is a
**strict-P3 re-adjudication for CERTIFICATION** of contracts that were FROZEN and merged in Wave 0
(PR #106) under a codex-only recommendation-only board. Your job: independently confirm (or refute)
that the DESIGN of the frozen W0-L1 run-state contract + the additive W0-L4 receipt↔resolution
binding is **sound** against its spec intent.

CONTRACTS UNDER REVIEW (FROZEN — byte-unchanged vs origin/main; this is EXPECTED and CORRECT — do
NOT propose edits to them):
- `manifest/run-state.schema.yaml` + `manifest/run-state.ddl.sql` (W0-L1 run-state)
- the `route_resolution_sha256` field on `manifest/lifecycle-receipt-inventory.schema.yaml` (W0-L4)

SPECS (the design intent to check against):
- `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` (§2 FK spine, §3/§3.1 two-ledger wall +
  event-type→required-field matrix, §4/§4.1 write-once content-address + JCS canonical preimage, §6
  DDL/STRICT-typing/JSON-text caveat)
- `docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md` (§1/§1.1 canonical preimage, §1.2
  dangling-hash ACCEPTED-but-WARNED policy, §3 SC-7 grandfathering, run_id naming-collision)

DESIGN-LEVEL QUESTIONS (adversarial lens — try to find a DESIGN flaw that makes the contract fail
to honor its intent):
1. Does the composite-FK spine (`run_id ⊃ dispatch_id ⊃ attempt_id ⊃ route_resolution_id`) actually
   prevent cross-run contamination, including the SQLite composite-FK NULL-skip path?
2. Is the **two-ledger wall** structural — `run_event_log` / `route_resolutions` carry NO
   `evidence_trust_tier`, and run-state-v1 has no evidence-receipt write path?
3. Is `route_resolution` genuinely write-once / content-addressed (the sha256 is the identity, so
   identical bytes collide rather than mutate)?
4. Is the L4 binding content-addressed over the §4.1 canonical (injective, JCS) preimage — NOT a
   re-key of the legacy freeform `run_id`? Is the dangling-hash policy safe (accept-but-warn, never
   silently trust)?
5. Scope: is anything that belongs to Wave-1 runtime enforcement (triggers, JSON-blob scan) honestly
   deferred and labeled, not silently assumed enforced by the frozen DDL?

KNOWN, ALREADY-ADJUDICATED residuals from the Wave-0 board — these are NOT new blockers; do not
re-raise them as merge-blocking:
- The frozen DDL enforces hash-SHAPE + UNIQUE/NOT-NULL + the event-type CHECK matrix, but the
  content↔hash binding and append-only UPDATE/DELETE blocking are **runtime (Wave-1) triggers**, by
  design (declarative-DDL boundary). Wave-1's C1 has since shipped those triggers.
- A determined caller using a raw external `sqlite3.connect(file)` can bypass engine-layer scans —
  accepted architectural limitation (SQL has no sha256/NFKC).

You MAY inspect files / run git in this worktree. Emit a verdict-shaped artifact: YAML frontmatter
(`phase: B.1`, `role: adversarial`, `family: codex`, `deliverable_id: v2-wave0-l1-readj`,
`status: completed`), an H1 title, a brief findings table, then a `## Verdict` heading whose first
non-blank line is exactly `Approve` (the design soundly realizes the frozen contract and the only
residuals are the known ones above) or `Request changes` (you found a GENUINE new design-level
soundness hole — which would be a contract re-open; state its ID, the exact authority doc:line, and
the required action).
