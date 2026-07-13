---
deliverable_id: i205-sboxfs
phase: B.1
role: adversarial
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# B.1 GLM Adversarial Review (Round 7)

## Attack Surface

I read the spec and the manifest and attacked the narrowed sanitizer boundary together with the standing bounds.

I pressed these targets hardest.

- The carve-out scope — whether only model-written worker_file and the F38 promoted bytes truly sit outside the sanitizer, and whether F36 is kept inside.
- Whether the narrowing resolves the contradiction between the earlier absolute sanitized-snapshot wording and the exact-byte artifact bindings, at every place the old claim could survive.
- Whether the integrity bindings genuinely bind the final accepted on-disk artifact bytes and the verifier rehashes them.
- Whether the serialized result, receipt, and attestation surfaces are themselves sanitized while a generated root never appears in their own bytes.
- The two-state honesty, the pipe-EOF asymmetry, the cross-process descriptor residual, both spool creation modes, the temporal table, the marker split with no age discriminator, the sanitizer ordering, and the fixture counts.

## Issues Found

No substantiated defects.

The primary target — the narrowed boundary.

The sanitized-snapshot guarantee is now scoped, not absolute. It governs the enumerated capture-derived surfaces and the hashes, metadata, and diagnostics derived from them. The narrowing lands consistently wherever the old absolute wording could have survived — the post-capture paragraph, the boundary section, the model-bytes section, the preserved-semantics section, the round-two re-adjudication, and fixture items thirteen and fifteen. Each either scopes the claim explicitly or pairs it with the carve-out. No surface retains the unqualified promise.

The carve-out names only model-written worker_file and the F38 promoted artifact bytes, nothing broader. F36 promotes raw stdout, which is a capture, so F36 is treated as capture-derived, stays inside the boundary, and its input is sanitized before any downstream use. The distinction is principled — F36 derives from sanitized capture bytes, while F38 is the model-written bytes themselves — and no surface blurs it.

The integrity bindings bind the final accepted on-disk artifact bytes, byte-for-byte — the primary artifact hash, the F38 promoted hash, the receipt output-artifact hash, and the live-probe artifact hash. The verifier rehashes them. Running the capture sanitizer over the artifact would change its digest and break these bindings, so it is not done, and the spec states this plainly. The serialized result, receipt, and attestation documents are themselves sanitized surfaces; an artifact hash may be recorded in them, but artifact content is never inlined, so a generated root in a model verdict cannot reach a sanitized document through the hash. Internally consistent.

A generated-root string can legally appear inside a model-written artifact and, because the artifact is not sanitized, persist in its bytes. The contract acknowledges this and does not promise otherwise — the existing gates, including the existing secret scans, may independently reject such an artifact for their own reasons. The slice adds no new runtime-root-specific sanitizer and no new rejection predicate. This is honest, not an overclaim.

The standing bounds.

The two defined states mean exactly what the contract says and no more; neither is treated anywhere as proof of tree-wide descendant termination, and the spec, the residuals, and the acceptance criteria each say so. The asymmetry holds — an escaped descendant retaining a capture pipe blocks EOF and forces a fail-closed outcome, while a detached descendant that closes the pipes but retains a data-or-state path is recorded as an unsolved residual. The same-UID cross-process descriptor residual is stated completely across the overclaim-withdrawn paragraph, the residuals, and the acceptance criteria; no surface still implies the spool is protected. Both spool creation modes are handled — never linked, or unlinked before spawn with the link count at zero — and the close-on-exec, non-inheritance, and standard-input claims are exact. The temporal table is sound, cleanup is genuinely best-effort with residue permitted, the producer-and-verifier marker split carries no age discriminator, and the sanitizer ordering is complete with a fail-closed sentinel assertion. The fixture enumerates seventeen isolation, ten supervisor, six local-class, and four historical compatibility items, and the manifest cardinality assertions agree. No scope expansion has crept back.

## Verdict

Approve
