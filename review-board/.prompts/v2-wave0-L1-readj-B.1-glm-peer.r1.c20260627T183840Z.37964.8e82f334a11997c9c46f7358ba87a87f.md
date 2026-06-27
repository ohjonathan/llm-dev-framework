# B.1 Design Review (peer) — v2-wave0-l1-readj (W0-L1 + W0-L4)

You are the **glm peer** B.1 reviewer. Author family = anthropic (EXCLUDED). Minimal tool use: READ
the files below, then emit your verdict to stdout. Do not write files unless needed.

This is a **B.1 design review** (not a line audit — that is D.2) for **certification** of contracts
FROZEN + merged in Wave 0 (PR #106). The frozen files are byte-unchanged vs origin/main (expected +
correct — do NOT propose edits). Assess whether the DESIGN of the W0-L1 run-state contract + the
additive W0-L4 receipt↔resolution binding soundly realizes its spec intent.

READ:
- `manifest/run-state.schema.yaml` + `manifest/run-state.ddl.sql` (W0-L1)
- the `route_resolution_sha256` field in `manifest/lifecycle-receipt-inventory.schema.yaml` (W0-L4)
- Spec: `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` (§2 FK spine, §3/§3.1 two-ledger wall
  + event matrix, §4/§4.1 canonical preimage, §6 STRICT typing)
- Spec: `docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md` (§1.1 preimage, §1.2
  dangling-hash policy, §3 SC-7)

PEER lens — design quality + completeness:
1. Composite FK spine + NULL-skip backstop prevents cross-run contamination.
2. Two-ledger wall is structural (no `evidence_trust_tier` in run-state; no evidence write path).
3. route_resolution is write-once / content-addressed; L4 binds over the injective §4.1 JCS preimage
   (not a legacy run_id re-key); dangling-hash is accept-but-warn.
4. Event-type→required-field matrix is complete and mirrored in the DDL.
5. Scope is honest — Wave-1 runtime enforcement (triggers, JSON-blob scan) is deferred + labeled,
   not silently assumed.

Known already-adjudicated residuals (NOT new blockers): content↔hash binding + append-only
UPDATE/DELETE blocking are Wave-1 runtime triggers by design; raw external-connection bypass is an
accepted limitation.

Emit a verdict-shaped artifact to stdout: YAML frontmatter (`phase: B.1`, `role: peer`,
`family: glm`, `deliverable_id: v2-wave0-l1-readj`, `status: completed`), an H1 title, a brief
findings table, then a `## Verdict` heading whose first non-blank line is exactly `Approve` (or
`Concur`) when the design soundly realizes the frozen contract, or `Request changes` if you found a
GENUINE new design-level soundness hole (state its ID + authority + required action — that is a
contract re-open).
