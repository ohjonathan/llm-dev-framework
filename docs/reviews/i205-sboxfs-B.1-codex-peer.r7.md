---
id: i205-sboxfs-B.1-codex-peer-r7
deliverable_id: i205-sboxfs
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 7)

The implementation is **not written**; this reviews the **contract** only.

## Scope Checked

I reviewed commit `01b483b104679d329c21eec062dc62c9f70ecd9f`, not the later packet/evidence HEAD.

Commands actually run included:

- `git rev-parse`, `git ls-tree`, `git diff`, commit-scoped `git grep`, and repeated `git show <target>:<file> | nl -ba | sed ...`.
- `bash -n` over both frozen shell-script blobs; both passed.
- `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml`; it passed after confirming the script, manifest, and schema worktree blobs exactly matched the target commit.
- A target-only scope check using `git diff --name-only main <target>` and the target manifest rules; 149 changed paths produced zero violations. I did not run the stock scope command against the dirty later packet/evidence worktree.
- A commit-blob parser that found 17 distinct numbered `xdg-isolation` items, 10 `supervisor`, 6 `local-class`, and 4 `historical-compat`, each numbered consecutively.
- A synthetic capture-bound matcher probe confirming that the raw generated-root line matches while the sanitized snapshot no longer matches the capture’s original literal.
- A synthetic root-shaped verdict passed the frozen existing secret scanner with zero findings, confirming that such a literal is not inherently rejected.

Files inspected directly included:

- `docs/specs/i205-sboxfs-spec.md`
- `docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md`
- `manifests/i205-sboxfs.yaml`
- `docs/reviews/i205-sboxfs-B.3-canonical-verdict.md`
- Relevant classifier, F36/F38, hashing, result, receipt, and route-attestation regions of `scripts/dispatch-family-review.sh`
- Relevant enum, F38, artifact-rehash, and redaction regions of `scripts/verify-family-dispatch.sh`
- Receipt rehashing in `scripts/verify-lifecycle.sh`
- `scripts/_lib/route_attestation.py` and `scripts/_lib/route_redaction.py`

No files were written.

## Issues Found

1. **R4.6 still contradicts the mandatory raw local-class decision.**

   R3 requires the Bun/SQLite and capture-bound checks to consume raw captures and bind the local class before sanitization (`docs/specs/i205-sboxfs-spec.md:103-118`). However, R4.2 and R4.6 say every persisted capture-derived metadata field and diagnostic derives only from the sanitized snapshot, and that capture-derived inputs are sanitized before any downstream use (`:182-185`, `:248-250`, `:278-279`). The kickoff repeats both sides at lines 96-98, 135-146, and 158-171.

   The persisted `opencode_dispatch_failure_class` is capture-derived metadata whose value depends on the pre-sanitization generated-root literal. It cannot be derived only from the sanitized snapshot. The frozen data flow confirms the dependency: classification consumes raw stdout/stderr at `scripts/dispatch-family-review.sh:4599-4655`, sanitization follows at `:4662-4668`, and the class is serialized at `:5064-5065`.

   R4.6 must explicitly exempt the bounded R3 raw local-class decision from snapshot-only derivation, while still requiring that no raw root bytes enter serialized fields, excerpts, captures, or hashes.

2. **The claim that F36 has “no product behavior changes” is too broad.**

   R4.6 correctly classifies F36 as capture-derived and requires sanitization before downstream use, but then claims no F36 product behavior changes (`docs/specs/i205-sboxfs-spec.md:274-276`; also kickoff lines 139-146 and 164-171, and manifest line 200).

   Frozen F36 hashes stdout at `scripts/dispatch-family-review.sh:3712`, writes accepted raw/normalized stdout bytes at `:3721-3728`, and hashes the promoted artifact at `:3730`. Sanitizing a root-bearing stdout capture before F36 necessarily changes the promoted bytes and hashes and may affect later existing-gate outcomes.

   The defensible promise is that F36’s selection, shape-validation, normalization, and promotion algorithm remains unchanged while consuming the sanitized snapshot. Byte and hash behavior for root-bearing captures intentionally changes.

The four named integrity bindings are otherwise sound. F38 hashes the same validated buffer it writes; its hash must equal `artifact_sha256`; the verifier rehashes the final artifact; lifecycle verification rehashes and cross-checks the receipt output hash; and route-attestation validation binds the `live_probe` artifact hash transitively to that same rehashed artifact.

I found no additional blocker in the artifact-gate carve-out, marker pair semantics, process-state definitions, escape asymmetry, same-UID residuals, XDG scope, temporal bounds, best-effort cleanup, fixture cardinalities, or scope discipline. Old absolute claims in the living canonical verdict are clearly historical and superseded by its current rev11.4 appendix; no active generic promise that model-written artifacts are never rejected remains.

## Verdict

Request changes

R4.6 needs an explicit raw-local-decision exception, and the F36 compatibility promise must distinguish unchanged promotion mechanics from intentionally changed sanitized bytes and hashes.
