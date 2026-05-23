# D.2 Alignment Review Prompt — v1.9.5 Framework-Slice Self-Receipting

You are an alignment reviewer for v1.9.5 of the llm-dev-framework.
The deliverable adds the framework-slice self-receipting convention.

## Diff under review

Same diff as the peer prompt at
[`.scratch-v1-9-5/d2-peer-prompt.md`](d2-peer-prompt.md).

## Review focus (alignment lens — doctrine conformance + no-drift)

1. **Strict-P3 invariant.** Confirm that v1.9.5 does NOT weaken
   strict-P3. The receipts side (B.1 / B.2 / D.2 / D.5 closed phase
   enum, XOR enforcement, author-family exclusion,
   cross-provider-adversarial guard) must be unchanged. The
   defensive `counts_toward_strict_p3: false` constant must be
   verifier-enforced.
2. **G-scope-1 invariant.** Confirm that `scripts/verify-family-dispatch.sh`
   is untouched. The v1.9.5 manifest's `forbidden_paths` must include
   it.
3. **No new evidence mode.** Confirm v1.9.5 reuses
   `provider_limited_fallback` rather than introducing a new mode.
4. **No new top-level manifest fields.** Confirm the only manifest
   schema change is the `manifest_version` enum bump. The convention
   is expressed via the existing `lifecycle_receipt_inventory_path`
   pointing at a v3 inventory.
5. **Receipts ⊥ orchestrator_artifacts separation.** Confirm
   orchestrator artifacts NEVER discharge a missing receipt tuple
   (verifier code path enforces this; spec § 2 Q1 answer is honest).
6. **v3 ⊇ v2 ⊇ v1 backward compat.** Confirm existing v1 / v2
   inventories validate unchanged under the v3-aware schema and the
   widened verifier guard.
7. **Doctrine refresh accuracy.** Confirm `framework.md`, `playbook.md`,
   `CHANGELOG.md`, `ROADMAP.md`, the v1.8 spec amendment, and the
   v1.9.5 spec atom all describe the convention with the same
   semantics and same vocabulary.
8. **Phase A answers (six questions).** Read the orchestrator prompt
   at `docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md`
   and verify the spec § 2 answers each of the six questions
   non-evasively.

## Mandatory commands to run

```bash
grep -c 'provider-limited-fallback\|operator-judged-fallback\|orchestrator_artifacts' \
  scripts/verify-family-dispatch.sh                  # must print 0
bash scripts/verify-all.sh                           # must PASSED
check-jsonschema --schemafile manifest/lifecycle-receipt-inventory.schema.yaml \
  examples/v1_8-fallback-fixtures/receipts-v18-valid-fallback.yaml         # backward compat
check-jsonschema --schemafile manifest/lifecycle-receipt-inventory.schema.yaml \
  examples/v1_8-fallback-fixtures/receipts-v18-operator-judged-clean.yaml  # backward compat
```

## Output

Emit your verdict at
`review-board/v1-9-5-framework-slice-self-receipting-D.2-codex-alignment.md`
with the same frontmatter / section shape as the peer prompt.
