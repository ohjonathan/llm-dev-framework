---
deliverable_id: i205-sboxfs
phase: B.1
role: adversarial
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# B.1 GLM Adversarial Review (Round 4)

## Attack Surface

I attacked the ten claims against the two files I was permitted to read, the spec and the manifest. I did not run commands or open any other file. The attack probed whether either defined state overclaims descendant termination, whether the spool-protection overclaim is fully withdrawn, whether the sanitizer boundary and temporal rules are complete and honest, whether cleanup stays best-effort, whether an age discriminator was smuggled back, and whether the isolation fixture count is exactly seventeen with manifest agreement.

## Issues Found

I could not break any of the ten claims.

The two states are defined narrowly, and the spec states plainly, in three places plus the residuals and the fixture, that neither proves tree-wide descendant termination. The asymmetry between a descendant that keeps a capture pipe and one that closes the pipes but holds a data-or-state path is stated as a fail-closed outcome against an explicit unsolved residual. The same-user descriptor residual is withdrawn explicitly and named with the relevant host mechanisms, and I found no surface that still implies the spool is protected; the word private appears in the summary and watch item only for the runtime root at creation, which is genuinely per-capture and mode 0700 at creation, not a residue guarantee. Both spool creation modes are handled and the contract explicitly disclaims that a name always existed first. The close-on-exec and non-inheritance claims are exact and repeated, and stdin is consistently excluded from the capture-storage descriptor set and marked unchanged. The temporal rules are sound; the unblockable kill case honestly promises no rollback and admits a sanitized prefix may remain. Cleanup aborts on ambiguity, repopulation, or a non-empty directory, and no surface promises private residue. The producer obligation and the verifier pair-atomicity rule are coherent, gate only when a marker is present, and leave neither-key rows untouched with no age discriminator. The sanitizer boundary includes the version probe and supervisor diagnostics, hashes derive from sanitized bytes, route evidence is sanitized before persistence, and the spool is not reread. The isolation fixture enumerates exactly seventeen assertions and the manifest agrees at seventeen, with no scope expansion visible.

Two non-blocking observations, both reconcilable. First, the spec states that all persisted diagnostics derive only from the sanitized snapshot, while it also mandates that the local class is bound on raw pre-sanitization bytes because the real log path survives only before the scrub; this is reconcilable because the enumerated sanitizer surfaces are sanitized and the class label is a derived decision rather than a persisted capture byte, but the word all could be tightened. Second, the two files I read say only that existing stdin handling is unchanged and do not mention a null device mechanism there; the dispatch premise about a deliberately supplied null device is not substantiated by the contract text, though no inconsistency follows from the silence.

## Verdict

Approve
