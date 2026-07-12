---
id: i205-sboxfs-B.1-codex-peer-r6
deliverable_id: i205-sboxfs
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 6)

## Scope Checked

- Ran `git status --short --branch`, `git rev-parse`, `git branch --show-current`, and `git diff --name-only main`.
- The worktree HEAD was later than the frozen target, so all cited review evidence came directly from commit `3d753a5f` using `git show` and commit-scoped `git grep`; later lifecycle edits were not used.
- Read the frozen spec, kickoff charter, manifest, tracker, and living B.3 canonical verdict in full.
- Inspected the frozen OpenCode dispatch arm, classifier, F38 promotion and hashing paths, route-attestation writer, verifier artifact checks, and `OPENCODE_FAILURE_CLASSES`.
- `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml` exited 0. Direct validation of the frozen manifest also exited 0.
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main` exited 0. A read-only target-specific scope reproduction found 88 changed paths and zero violations.
- Frozen copies of both dispatch scripts passed `bash -n`.
- A direct parser found 17 stated, 17 consecutively numbered, and 17 distinct `PASS xdg-isolation:` items. Kickoff also states 17 and the manifest requires `eq:17`.
- A synthetic verdict containing a generated-root-shaped literal produced zero findings from the unchanged route-redaction secret scanner, confirming that such model-written artifact content is not independently scrubbed by the existing artifact path.

## Issues Found

1. The absolute sanitized-snapshot and hash promise conflicts with preserved model-written artifact semantics.

   The active spec at lines 168–191 says all persisted bytes, hashes, diagnostics, and route evidence derive only from the sanitized post-capture snapshot, and that no hash is computed over pre-sanitization bytes. The fixture contract repeats that promise at lines 398–406, and the kickoff repeats it at lines 135–158.

   The same active contract excludes arbitrary model-created files from scrubbing and preserves `worker_file`, F36, and F38 semantics unchanged at spec lines 276–299 and kickoff lines 172–178.

   The frozen implementation baseline demonstrates the contradiction:

   - `scripts/dispatch-family-review.sh` lines 3938–3948 copies an F38 candidate’s exact model-written bytes and hashes them.
   - Lines 4007–4015 hash the final artifact.
   - Lines 4384–4415 persist that artifact digest in route-attestation evidence.
   - `scripts/verify-family-dispatch.sh` lines 3211–3220 and 3951–3957 require those hashes to equal the exact on-disk artifact bytes.

   A valid model-written verdict can therefore contain its generated XDG root, close its pipes, and reach `capture-stable`. The artifact remains outside the declared sanitizer boundary while its artifact, promotion, and route-evidence hashes derive from unsanitized, non-snapshot bytes. Sanitizing the artifact would instead alter the expressly preserved exact-byte promotion behavior.

   The minimal correction is to qualify the snapshot and hash guarantees to capture-derived surfaces within the enumerated sanitizer boundary and explicitly preserve hashes over model-written artifact bytes. If artifact sanitization is intended instead, the worker-file and F38 contract must change explicitly.

No additional blocker was found in the state definitions, pipe-retention asymmetry, same-UID residuals, spool modes and inheritance, `/dev/null` stdin behavior, temporal interruption semantics, best-effort cleanup, marker boundary, XDG scope, fixture cardinality, or excluded-scope list.

## Verdict

Request changes

The sanitizer/hash claim must be reconciled with preserved model-written artifact and F38 hashing semantics before Phase C opens.
