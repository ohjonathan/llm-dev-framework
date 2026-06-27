---
phase: D.3
role: consolidator
family: claude
deliverable_id: v2-wave0-l1-readj
status: completed
consolidation_mode: fast-path
---

# D.3 Canonical Verdict — v2-wave0-l1-readj (W0-L1 + W0-L4 re-adjudication, strict-P3)

Cross-provider strict-P3 **re-adjudication for certification** of the FROZEN W0-L1 run-state
contract (`manifest/run-state.schema.yaml` + `manifest/run-state.ddl.sql`) and the additive W0-L4
receipt↔resolution binding (`route_resolution_sha256` on
`manifest/lifecycle-receipt-inventory.schema.yaml`). Author family `anthropic` excluded → **codex**
(adversarial / openai), **gemini** (alignment / google), **glm** (peer / neuralwatt,
attested-third-party) across **B.1** design-vs-intent + **D.2** schema/DDL correctness, with
codex / gemini / glm **D.5** verifiers. The frozen contracts are byte-unchanged vs `origin/main`
(this is a re-review, not a re-author). **All three families Approve on every phase.**

## Board outcome

| Phase | codex | gemini | glm |
|---|---|---|---|
| B.1 (design-vs-frozen-contract) | Approve | Approve | Approve |
| D.2 (schema/DDL correctness) | Approve | Approve | Approve |
| D.5 (verification) | Approve | Approve | Approve |

The Wave-0 codex-only board's conclusion is independently confirmed by two additional non-author
families. codex re-ran live draft-07 + SQLite probes (NULL text PKs, REAL/TEXT integer inserts,
cross-run FK tuples, under-specified event-matrix fields, bad hash shapes all rejected); gemini
confirmed conformance to L1 §3.1 / §4.1 and L4 §1.1 / §1.2 by static inspection; glm confirmed the
composite-FK spine + NULL-skip CHECKs, the event-type→required-field matrix in both the DDL and the
YAML `allOf`, the `^sha256:[0-9a-f]{64}$` pattern, the L4 dangling-hash accept-but-warn / SC-7
no-restamp policy, and the `additionalProperties:false` two-ledger wall.

## Documented residuals (already-adjudicated in Wave 0 — non-blocking, by design)

- **R1** — content↔hash binding + append-only UPDATE/DELETE immutability + live CAS sequence
  allocation are Wave-1 runtime triggers (the frozen DDL is declarative-only; the
  declarative-DDL/runtime boundary). Already shipped + enforced by Wave-1 C1.
- **R2** — JSON-text blobs (`execution_policy`, `capability_record_ref`, `operator_decision`) are
  opaque TEXT to SQL; the embedded-tier-key + secret scan is a Wave-1 engine responsibility
  (structural backstop today is `additionalProperties:false`).
- **R3** — the legacy freeform receipt `run_id` is grandfathered distinct from the v2 token-shaped
  `run_id`; the binding is content-addressed, never `run_id` string-equality. A raw external
  `sqlite3.connect(file)` connection is an accepted out-of-process limitation.

These are pre-existing, by-design Wave-0/Wave-1 boundary items — not introduced or altered by this
re-adjudication.

## Preserved blockers

None. No family surfaced a new merge-blocking finding in the frozen contract; no contract re-open.

## Verdict

Approve
