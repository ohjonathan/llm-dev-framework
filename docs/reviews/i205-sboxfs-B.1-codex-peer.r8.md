---
id: i205-sboxfs-B.1-codex-peer-r8
deliverable_id: i205-sboxfs
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 8)

The implementation is **not written**; this reviews the **contract** only.

## Scope Checked

I reviewed the frozen tree at commit `c94e883731fd3683374d0952618c118da037825d`, not the later packet/current worktree. `git rev-parse` confirmed that the target and current HEAD have different tree hashes.

Commands actually run included:

- `git status --short`
- `git show --stat --oneline` on the target
- `git ls-tree -r --name-only` on the target
- commit-scoped `git grep` for R4.7/R4.8, lifecycle states, fixture prefixes, F36/F38 fields, hashes, failure classes, and prohibited scope concepts
- `git show <target>:<path>` with bounded `sed` ranges
- `bash -n` over target-commit blobs for both dispatch scripts
- PyYAML parsing of the target manifest
- a direct parser over the target spec’s numbered fixture sections
- `git rev-parse <target>^{tree}` and `git rev-parse HEAD^{tree}`

Files read in full:

- `docs/specs/i205-sboxfs-spec.md`
- `docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md`
- `manifests/i205-sboxfs.yaml`
- `docs/reviews/i205-sboxfs-B.3-canonical-verdict.md`
- `scripts/_lib/route_attestation.py`

Relevant producer, promotion, hashing, result/receipt-writing, classifier, and verifier portions were read from:

- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`

The direct count check found consecutive, distinct enumerations of exactly 17 `xdg-isolation`, 10 `supervisor`, 6 `local-class`, and 4 `historical-compat` items. The manifest pins the same four counts, and the kickoff states the same contract.

## Issues Found

No blocking issue found.

R4.7 is bounded coherently. Raw inspection is limited to the two ordered local passes after `capture-stable`; its data result is a member of the closed failure-class enum. The contract separately permits that enum to drive the already-declared fallback suppression, while forbidding raw bytes, paths, excerpts, diagnostics, generated-root spellings, and pre-sanitization hashes from persisted surfaces. All subsequent content processing is bound to the sanitized single snapshot.

R4.8 now honestly requires Phase-C implementation. It distinguishes unchanged algorithms from intentionally variable bytes, hashes, integrity bindings, and gate outcomes. The broader sanitizer boundary also covers normalized/raw sidecars, stderr material, diagnostics, result/receipt metadata, and route evidence, so no inspected capture-derived surface retains an incompatible invariance promise.

The F36 rule does not collide with the `worker_file`/F38 carve-out: F36 consumes capture stdout and must use sanitized bytes, while only validated model-written `worker_file`/F38 bytes remain outside the capture sanitizer. Existing artifact gates remain applicable to both paths.

The contract consistently avoids treating `capture-stable` or `managed-group-drained` as tree-wide termination, preserves the pipe-retention fail-closed asymmetry, records detached XDG-path holders and same-UID descriptor/process tampering as residuals, and keeps cleanup and interruption guarantees appropriately bounded.

No projection, lease, quarantine, transaction, discriminator, cgroup, process-tree enumeration, or read-only policy has re-entered the active contract.

## Verdict

Approve

The rev11.5.1 contract is internally consistent, implementable within the stated Phase-C scope, and sufficiently explicit for the two load-bearing corrections.
