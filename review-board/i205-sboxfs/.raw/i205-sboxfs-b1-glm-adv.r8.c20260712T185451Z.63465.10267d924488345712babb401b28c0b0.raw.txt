---
deliverable_id: i205-sboxfs
phase: B.1
role: adversarial
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# B.1 GLM Adversarial Review (Round 8)

## Attack Surface

I read the spec and the manifest, the only two files in my allowance. My attack concentrated on the two load-bearing corrections and the nine standing bounds. For correction one I hunted for any surface a raw-derived byte, root spelling, path, excerpt, diagnostic, or pre-sanitization hash could still reach after the bounded local-class decision — result fields, receipts, wrapper logs, supervisor diagnostics, route-attestation evidence, the optional host-policy probe, and the F36 promotion path. For correction two I checked whether the enumeration of intentionally-changing F36 surfaces is complete and whether any other surface still promises an invariance the sanitization breaks. For the standing bounds I cross-checked the two defined states, the pipe-EOF asymmetry, the cross-process descriptor residual honesty, both spool creation modes, the temporal rules and best-effort cleanup, the marker split with no age discriminator, the outside-the-boundary carve-out, and the fixture cardinality between the spec and the manifest.

## Issues Found

No blocking defects. The two corrections hold under fresh attack.

For the bounded local-class decision, the promise is closed. The raw passes run only before the sanitizer, choose a fixed enum member, and persist only that value. Every other capture-derived surface — including supervisor diagnostics, logs, route-attestation evidence, and F36's input — is required to consume the sanitized snapshot. The frozen implementation does feed F36 raw stdout, but the contract states this plainly and assigns the fix to Phase C; that is an honestly-declared product gap, not a persisted leak in the promised contract. The optional host-policy probe reports host posture, not capture content. I found no path by which raw-derived content reaches a persisted surface once the F36 correction is built.

For the F36 promotion correction, the enumeration of intentionally-changing surfaces is thorough — raw-output bytes and hash, the transcript hash, promoted bytes and hash, the final artifact hash, the receipt output hash, the live-probe artifact and sidecar hashes, and possibly gate outcomes. The "mechanics unchanged" framing is coherent because the algorithms are preserved while the input switches to the sanitized snapshot. The acceptance criteria explicitly outlaws any unqualified "no F36 behavior change" or "F36 unchanged" claim, and the historical-compat fixture item says the same.

Two non-blocking wording observations, both reconciled elsewhere. The artifact-integrity section lists the artifact hash and the live-probe hash as "byte-for-byte and unchanged" in a context aimed at the model-written worker path; a reader who skips the F36-qualifying clause three items later could misread that as an invariant for root-bearing F36 captures, which the F36 bound then corrects to "final accepted sanitized F36 bytes." Symmetrically, the "all existing gates remain unchanged and still apply" clause refers to gate logic, but the F36 bound concedes that feeding sanitized bytes through those unchanged gates can flip outcomes for root-bearing captures. Both are reconciled by the F36 bound and the acceptance criteria; neither breaks the contract.

The standing bounds all hold. The two defined states make no tree-wide termination claim. The pipe-EOF asymmetry is load-bearing in one direction and honestly residual in the other. The cross-process descriptor residual is stated as defense in depth, not a boundary, with the overclaim explicitly withdrawn; no surviving surface implies the spool is protected. Both spool creation modes and the close-on-exec, non-inheritable, unchanged-stdin claims are exact. The temporal table is sound, cleanup is best-effort with residue permitted, and the marker split carries no age discriminator. Only the model-written worker path sits outside the sanitizer; no new sanitizer or rejection predicate is added. The fixture cardinality is seventeen isolation, ten supervisor, six local-class, and four historical-compat, and the manifest agrees.

## Verdict

Approve
