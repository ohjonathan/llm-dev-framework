---
id: i205-sboxfs-B.1-codex-peer-r3
deliverable_id: i205-sboxfs
phase: B.1
role: peer
family: codex
evidence_labels_used: [static-inspection]
status: completed
---

# B.1 Codex Peer Review (Round 3)

## Scope Checked

The shell could not start because the configured code-mode host executable was unavailable. This review therefore uses static inspection of the supplied rev 10.2 contract. The requested Git status, diff, schema verification, changed-path verification, frozen HEAD confirmation, and exact repository text were not independently inspected or run.

The scope reset is consistent with the stated Move-1 charter. The classifier, local precedence, per-capture XDG root, capture-derived sanitization, narrowly required lifecycle supervision, fixtures, live probe, documentation, changelog, and declared helper seam form a coherent slice.

CX-1 is legitimately closed by withdrawing the adopter-file guarantee. Issue #205 does not thereby acquire responsibility for scanning, rewriting, quarantining, or deleting arbitrary model-created files, `worker_file` outputs, F36/F38 artifacts, or other adopter-tree side effects. The stated boundary is honest provided every sanitization and non-survival claim remains explicitly limited to the generated runtime root, wrapper-owned captures, and metadata derived from those captures.

No charter requirement appears missing from the supplied contract. The rejected read-only policy, configuration preflights, artifact-source rules, and transaction changes remain outside this slice.

## Issues Found

1. **CX-2 remains open for descendants that leave the original process group.**

The proposed triple proves three narrower facts. The nonce-bound pipe authenticates the expected supervisor acknowledgement, direct-child reap proves that the launched child exited, and an errno-specific `ESRCH` proves that the original process group is empty at that observation.

It does not prove descendant quiescence. A descendant may create another process group with `setpgid()` while remaining in the fresh session, or create a new session with `setsid()`. Such a process can retain the generated paths or open directory descriptors after the original PGID disappears. OpenCode is intentionally not constrained to read-only operation and may execute tool or shell subprocesses, so this possibility cannot be excluded by the current contract.

The supervisor does close the three ordinary signal windows for processes remaining in the managed group. Early signals can be latched pending group publication, background supervision lets Bash run traps during the wait, and the post-leader `ESRCH` check catches surviving same-group members. It does not close the out-of-group or out-of-session case. Fd-rooted, no-follow deletion prevents symlink traversal, but it does not make concurrent deletion quiescent.

The design must either provide a defensible tree-wide containment or quiescence mechanism, or fail closed without deleting or persisting whenever full capture-tree quiescence cannot be established. Merely renaming original-PGID exhaustion as complete quiescence is insufficient.

2. **The SIGKILL and residue guarantees require temporal qualification.**

A process cannot react to `SIGKILL`. The zero-persistence guarantee can therefore apply only when termination occurs before the persistence commit point. An unconditional guarantee covering interruption during or after multi-surface persistence would require transactional changes that rev 10.2 expressly excludes.

Likewise, `0700` is a creation-time property, not an invariant after an unconstrained same-UID child receives the root path. Such a child can change permissions or rename the directory before the wrapper is killed. The honest bound is that the wrapper creates a private root and may leave best-effort residue; it cannot promise that all SIGKILL residue still has its original mode.

3. **Two compatibility boundaries need exact wording.**

The XDG rebinding is an intentional environment change. If either generated binding is `XDG_CONFIG_HOME`, global configuration discovery necessarily changes and cannot simultaneously be described as unchanged. This should be documented as the chartered exception without reviving rejected configuration projections.

Without a durable new-row discriminator, the verifier can enforce optional-pair atomicity—neither marker, or both markers with the exact redacted value—but cannot independently distinguish a defective new row containing neither marker from a historical row. Presence on newly produced captures must therefore be enforced by producer tests or an already-existing discriminator.

The classifier itself is sound. Comparing the untouched captured path against only the lexical and realpath spellings rejects foreign roots, case changes, prefixes, suffixes, sibling paths, and the other stated near misses while accepting a genuine capture-bound denial. Scoped case-insensitivity for diagnostic words preserves path sensitivity. Bun/SQLite precedence followed by the sandbox signature, binding before sanitization, and suppression of fallback by either local class is implementable and consistent.

The sanitization categories are complete at the stated boundary provided version-probe and supervisor diagnostics are included, persisted hashes are computed from sanitized bytes, and route evidence is sanitized before persistence. Fd-rooted, no-follow cleanup is otherwise appropriate after actual quiescence. No stated change is required to argv, prompts, model-fallback logic, adopter artifacts, F36/F38 behavior, locks, or transaction structure.

## Verdict

Request changes

Phase C should remain gated until the supervisor contract stops treating exhaustion of one PGID as proof of complete descendant quiescence, and the SIGKILL, residue, XDG compatibility, and new-row marker claims are narrowed to guarantees the implementation can actually enforce. CX-1, classifier precedence, sanitization scope, and the broader rev 10.2 scope reset are otherwise acceptable.
