You are writing an ALIGNMENT review document for the v2 Wave 0 **W0-L1 run-state + W0-L4 binding**
FROZEN schema/DDL (strict-P3 re-adjudication for certification, D.2 correctness lens). This is a pure
text-generation task.

CRITICAL OUTPUT RULES (failure to follow = rejected):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NOTHING before
  it — no preamble, no narration, no acknowledgement.
- Do NOT run any shell/bash command. Inspect by READING files only with your file-reading tool.
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.

FACT you may rely on (orchestrator already verified with direct-run git): the FROZEN contracts
`manifest/run-state.schema.yaml`, `manifest/run-state.ddl.sql`, and the `route_resolution_sha256`
field on `manifest/lifecycle-receipt-inventory.schema.yaml` are byte-unchanged vs origin/main. This
is a certification re-review, not a request to change them.

READ (file reads only):
- `manifest/run-state.schema.yaml`, `manifest/run-state.ddl.sql`
- the `route_resolution_sha256` field in `manifest/lifecycle-receipt-inventory.schema.yaml`
- Spec: `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` (§3.1 event matrix, §4.1 canonical
  preimage, §6 STRICT typing / JSON-text)
- Spec: `docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md` (§1.1 preimage, §1.2 dangling
  hash, §3 SC-7)

ALIGNMENT lens — does the schema/DDL AS WRITTEN conform to the spec?
1. STRICT typing + NOT NULL text PKs (run_id/dispatch_id/attempt_id/route_resolution_sha256) match
   spec §6.
2. Event-type→required-field CHECK matrix matches spec §3.1 exactly (no event type under-specified).
3. Composite FK spine + NULL-skip CHECKs match the spine in spec §2/§3.1.
4. `route_resolution_sha256` pattern `^sha256:[0-9a-f]{64}$`; dangling-hash accept-but-warn (L4 §1.2);
   no re-key of legacy run_id (§4 naming-collision).
5. No `evidence_trust_tier` key; `additionalProperties: false` holds (two-ledger wall §3).
6. Flag any deviation citing doc:section / schema-field authority.

Known already-adjudicated residuals (do NOT re-raise as blockers): content↔hash binding + append-only
UPDATE/DELETE blocking are Wave-1 runtime triggers by design; JSON-text-blob tier/secret scanning is a
Wave-1 engine responsibility; raw external-connection bypass is accepted.

Output ONLY the document, starting with `---`:

---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave0-l1-readj
status: completed
evidence_mode: static-inspection
---

# Board A (W0-L1+L4) Alignment Review — schema/DDL correctness vs spec

(analysis: constraint-verification table with doc:section / schema-field citations; deviations)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)

Evidence note: you verified by READING + the orchestrator byte-stability fact; set `evidence_mode:
static-inspection` and use ONLY the `static-inspection` evidence label — do NOT claim any
direct-run-style evidence (exceeds your cap, invalidates the receipt).
