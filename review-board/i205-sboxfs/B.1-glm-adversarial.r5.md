---
deliverable_id: i205-sboxfs
phase: B.1
role: adversarial
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# B.1 GLM Adversarial Review (Round 5)

## Attack Surface

I re-attacked the frozen contract fresh against all ten claims, reading only the spec and its manifest. Round four produced nothing countable, so each claim was treated as raised for the first time. I checked the two-states definition, the pipe-EOF asymmetry, the withdrawn isolation overclaim, the two spool creation modes, the descriptor and stdin claims, the temporal and kill semantics, the best-effort cleanup rule, the producer and verifier marker obligations, the sanitizer ordering, and the seventeen-assertion count — each for internal consistency across the spec, its acceptance block, and the manifest cardinality gates.

The two files agree on every enumerated count. The spec lists seventeen isolation assertions, the acceptance criteria require seventeen, and the manifest enforces seventeen. The supervisor, local-class, and historical-compat blocks likewise agree on ten, six, and four. The manifest scope guards forbid rebinding HOME, XDG_CONFIG_HOME, and XDG_CACHE_HOME, and the forbidden paths list the shared attestation and verify libraries, matching the spec's unchanged-preservation list.

## Issues Found

No breaks found. Each of the ten claims is substantiated by the two files I read.

The two states are defined exactly, and each is hedged in the residuals section and the "what these do and do not prove" block — neither is treated anywhere as proof of tree-wide descendant termination. The asymmetry is stated in three independent places, the residuals, the state definitions, and two fixture assertions, where a pipe-retaining escape blocks EOF and fails closed, while a pipe-closing but path-retaining descendant is recorded as an unsolved residual.

The withdrawn overclaim is retracted in plain terms. The spec says unlinking is not a portable same-UID isolation mechanism, names the cross-process descriptor mechanisms as explicit residuals, and adds that the deterministic post-capture snapshot is not hostile-same-UID integrity. No surviving surface re-asserts spool protection. The prompt-close statement is labeled hygiene only, and capture-stable is said not to attest spool integrity.

Both spool creation modes are handled distinctly. The spec names never-linked and unlinked-before-spawn as the two modes and adds that it does not assert a pathname always first existed. The fixture conditions the reopen-fails assertion on a creation pathname having existed, while giving the never-linked mode no creation pathname.

The close-on-exec and non-inheritance claims are exact and carried from the state section into a fixture assertion and an acceptance criterion. The stdin handling is stated unchanged in three places and the contract deliberately does not specify its source — so the null-device framing rests on an unstated premise the contract neither affirms nor contradicts. This is a gloss on the dispatch side, not a contract defect.

The temporal rules hold. Nothing capture-derived persists before the first write, a wrapper kill arriving after persistence begins promises no rollback and admits a sanitized prefix, a supervisor kill to the child group is treated as a distinct event, and the residue language never promises preserved private mode.

Cleanup is best-effort across all four surfaces — the spec section, the residuals, the fixture assertion, and the acceptance criteria. It aborts on identity or boundary ambiguity, on repopulation, or on a non-empty directory, and no surface promises the 0700 mode survives after creation.

The producer obligation and the verifier pair-atomicity rule are coherent. When either marker key is present, both must match exactly; rows with neither key are historical-compatible. No age field or age-keyed rule exists, so no discriminator is smuggled in. The sanitizer boundary enumerates the version probe and supervisor diagnostics among its covered surfaces, states that all hashes derive from sanitized bytes, sanitizes route evidence before persistence, and says the spool is not reread for persistence.

## Verdict

Approve

No scope expansion returned. Projections, leases, quarantines, transactions, discriminators, and the read-only tool policy are absent from both files, and the manifest scope guards reinforce that boundary. This seat certifies green at round five.
