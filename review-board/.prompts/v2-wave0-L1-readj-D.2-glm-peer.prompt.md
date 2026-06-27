# D.2 Schema/DDL Correctness Review (peer) — v2-wave0-l1-readj (W0-L1 + W0-L4)

You are the **glm peer** D.2 reviewer. Author family = anthropic (EXCLUDED).

CRITICAL OUTPUT RULES (failure to follow = rejected, artifact not promoted):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NOTHING before
  it — no preamble, no "I'll read…", no "I have read the files", no "Here is my verdict".
- Do NOT wrap your output in a markdown code fence. No ``` anywhere. Output the RAW document only.
- Your ENTIRE reply IS the document, streamed to stdout. Read efficiently (minimal tool use); the
  verdict is your final and only output.

This is a **D.2 line-level correctness audit** of the FROZEN schema/DDL (strict-P3 re-adjudication for
CERTIFICATION; merged Wave 0 / PR #106). The frozen files are byte-unchanged vs origin/main (expected
+ correct — do NOT propose edits).

READ (efficiently): `manifest/run-state.ddl.sql` and `manifest/run-state.schema.yaml` (W0-L1); the
`route_resolution_sha256` field in `manifest/lifecycle-receipt-inventory.schema.yaml` (W0-L4). Spec
anchors for authority: L1 spec §3.1 (event matrix), §4.1 (preimage), §6 (STRICT typing); L4 spec
§1.1/§1.2 (preimage + dangling-hash), §3 (SC-7).

PEER correctness checklist — confirm each (cite file:line):
1. STRICT typing on every table; `sequence INTEGER NOT NULL` + `CHECK(>= 0)`.
2. NOT NULL text PKs: run_id, dispatch_id, attempt_id, route_resolution_sha256.
3. Composite FK spine + NULL-skip CHECKs reject cross-run children at every level.
4. Event-type→required-field CHECK matrix matches L1 spec §3.1 (route_resolved full spine; attempt_*;
   dispatch_created; operator_decision payload).
5. Hash pattern `^sha256:[0-9a-f]{64}$`; L4 route_resolution_sha256 dangling-hash accept-but-warn,
   never restamped (SC-7).
6. No `evidence_trust_tier` key in run-state; `additionalProperties: false` on nested objects.

Known already-adjudicated residuals (NOT new blockers): content↔hash binding + append-only
UPDATE/DELETE blocking = Wave-1 runtime triggers by design; JSON-text-blob tier/secret scan = Wave-1
engine job; raw external-connection / legacy-receipt bypass accepted.

Output ONLY the document, starting with `---` at the very first character:

---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave0-l1-readj
status: completed
---

# Board A (W0-L1+L4) Peer Review — schema/DDL correctness

(a findings table: id, file:line, severity, authority — confirm checklist items 1-6)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject —
use Approve/Concur if the schema/DDL is correct and only the known residuals remain)
