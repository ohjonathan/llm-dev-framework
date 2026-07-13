---
id: i205-sboxfs-D.2-codex-adversarial-r6
deliverable_id: i205-sboxfs
phase: D.2
role: adversarial
family: codex
evidence_labels_used: []
status: completed
---

# Adversarial Review — i205-sboxfs / D.2 Round 6 / codex

## 1. Input boundary attestation

I reviewed target `2d7442b5` against control base `02436f56`.

Commit existence and base ancestry passed. The base-to-target name-status diff contained exactly the seven authorized product paths: six modifications and the addition of `scripts/_lib/opencode_capture.py`. Target-to-HEAD and target-to-working-tree comparisons were quiet over those seven paths before product execution.

Files actually read, commit-scoped at the target:

- `CHANGELOG.md`
- `examples/model-routing-neuralwatt-opencode-live-probe.py`
- `examples/model-routing-opencode-fixture.py`
- `scripts/_lib/opencode_capture.py`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `templates/02-phase-dispatch-handoff.md`
- `docs/specs/i205-sboxfs-spec.md`
- `manifests/i205-sboxfs.yaml`
- `docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md`
- `docs/reviews/i205-sboxfs-B.3-canonical-verdict.md`

No repository discovery command was used.

Commands actually run:

- `git cat-file -e <target>^{commit}`
- `git cat-file -e <base>^{commit}`
- `git merge-base --is-ancestor <base> <target>`
- `git diff --name-status <base> <target> -- <seven paths>`
- `git diff --quiet <target> HEAD -- <seven paths>`
- `git diff --quiet <target> -- <seven paths>`
- Commit-scoped `git show`, with single-file `sed`, `grep`, `nl`, and `wc` filters, on the named files
- `bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh`
- `python3 examples/model-routing-opencode-fixture.py` twice
- `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml`
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`
- `bash scripts/verify-family-dispatch.sh --require-complete --manifest manifests/i205-sboxfs.yaml --intent review-board/i205-sboxfs/B.1.r8-dispatch-intent.yaml --result review-board/i205-sboxfs/B.1.r8-dispatch-result.yaml --adopter-root "$PWD"`
- `git diff --check`

The fixture invocations did not yield a completed exit result in this execution session. Their interruption left fixture-created working-tree state, after which the changed-path-scope check failed on that state. Consequently, this seat cannot honestly claim completed repository-execution coverage.

## 2. Invariant re-derivation

| Attack surface | Derived invariant | Attack applied | Result |
|---|---|---|---|
| Empty/null/falsy guards | Missing stability, nonce, marker, inventory, or class state must fail closed | Traced supervisor status parsing and verifier marker/inventory predicates | Structurally fail-closed |
| Vacuous negative controls | Rejection cases must exercise production paths and assert non-acceptance | Inspected fixture grouping and wrapper/verifier entrypoints | Static structure present; active completion unavailable |
| Boundary inputs | Grammar must reject suffixes, envelopes, prose, cross-line forms, and malformed labels/trailers | Compared fixed grammar and fixture cases | No static mismatch found |
| Ordering/normalization | Raw local decisions precede one sanitation; generic classes consume sanitized content; F36 uses sanitized stdout | Traced supervisor persistence into wrapper classification and F36 | Ordering appears consistent |
| Capture lifecycle | Stability requires EOF, reap, nonce match, and original process-group drain | Traced `capture_stable_from` and wrapper acknowledgement checks | Conjunctive and non-vacuous |
| Persistence wall | Raw influence may persist only as a closed enum; capture-derived content and hashes use sanitized files | Traced status JSON, sanitized writes, hashing, and F36 | No raw-byte persistence path found |
| Artifact boundary | F36 consumes sanitized stdout; worker-file/F38 retains accepted exact bytes | Traced F36 and F38 branches | Boundary preserved |
| Marker parity | Result and receipt markers are paired, exact-valued, and historical neither-marker rows remain compatible | Inspected producer/verifier logic | No static defect found |
| Scope compatibility | Only seven paths change; no schema or unrelated verifier behavior drifts | Bound diff and inspected manifest | Seven-path target diff confirmed |

## 3. Assumption attack

The implementation does not assume that child exit implies capture stability. It separately requires pipe EOF, direct-child reap, nonce acknowledgement, and original process-group disappearance.

It does not assume a generated root is a security boundary against the same user. The helper and documentation bound claims to process-group supervision and best-effort cleanup.

It does not treat empty local-class state as success. Generic classification runs only when no local class was bound, and the resulting value is closed back into the fixed enum.

It does not infer marker validity from presence alone. The verifier checks both-or-neither and exact redacted values.

The remaining unsupported assumption is procedural: that the checked-in fixture completes successfully in this seat. That was not established.

## 4. Failure mode analysis

The classifier uses strong Bun/SQLite markers before the capture-bound filesystem-denial grammar, then generic provider/output classes only when no local class exists. Per-attempt local classification suppresses fallback acceptance and later attempts.

Supervisor failure modes are bounded: timeout or signal prevents persistence; an undrained group prevents stability; cleanup is identity-checked and may honestly leave residue. Detached descendants and same-user descriptor access are not overstated as solved.

F36 reads the supervisor-produced sanitized stdout file. F38 validates and copies the model-written sibling artifact without applying the capture-root sanitizer, preserving the intended byte-boundary distinction.

The active fixture execution, however, remained incomplete. Its interruption also made the subsequent scope check unsuitable as target evidence because the failure concerned fixture-created working state rather than the frozen seven-path diff.

## 5. Diagram completeness attack

The implementation’s effective state sequence is:

`root-created → child-spawned → pipes-EOF → child-reaped → nonce-matched → group-drained → capture-stable → raw local decision → single sanitation → persistence → wrapper classification/promotion → best-effort cleanup`

The code represents every load-bearing transition. It also distinguishes `capture-stable` from `managed-group-drained` and avoids claiming tree-wide descendant termination.

## 6. Edge case inventory

Statically covered or represented:

- Empty stdout and stderr
- Bare and labeled `FileSystem.open(path)` forms
- Five permitted trailers
- Unknown labels and malformed colon placement
- Suffixed, enveloped, prose, and cross-line near-matches
- Strong-local precedence over filesystem and provider classes
- Local class on primary and fallback attempts
- Exit-zero local failures
- Missing, partial, and mismatched markers
- Declared but unreadable or malformed receipt inventory
- Historical neither-marker rows
- Root-bearing F36 output
- Exact-byte worker-file/F38 artifacts
- Pipe retention, timeout, signal, group drain, cleanup ambiguity, and repopulation

Active confirmation of the claimed 17 isolation, 10 supervisor, 6 local-class, and 4 historical-compat groups was not obtained because the fixture did not complete.

## 7. Security surface

The helper creates private data/state homes, unlinks spool paths before spawn, marks descriptors close-on-exec and non-inheritable, launches a new session, closes child stdin, and limits termination to the recorded process group.

Raw captured content is confined to the supervisor until stability. The status channel exposes state flags, sanitized diagnostics, and the closed local-class enum, not raw excerpts or generated paths.

Residual risks are stated honestly: same-user inspection, detached descendants, and cleanup residue remain possible. No privilege, process-tree, or containment guarantee is invented.

## 8. Issues found

### Blocking

None established against the frozen implementation. No authorized check returned a product-attributable failure, and static inspection found no unconditional reachable contract defect.

### Should-fix

None.

### Minor

#### M1 — Fixture completion evidence unavailable in this seat

The unchanged fixture was launched twice, but neither invocation produced a completed exit result before the execution facility ended it. The subsequent scope verifier failed on fixture-created working state, so that failure cannot be attributed to the frozen target.

Authorized reproduction command:

`python3 examples/model-routing-opencode-fixture.py`

This is an evidence-completeness issue for this seat, not a demonstrated implementation defect. No bespoke reproduction is authorized or needed.

## Verdict

Reject

## Notes

Syntax validation, schema validation, frozen B.1 R8 bundle verification, and `git diff --check` passed. Commit binding and seven-path equality passed before execution.

The verdict is non-approving solely because the required active fixture coverage was not successfully completed and therefore the strongest execution label is not earned. Static inspection found no blocking product defect, but static reasoning cannot substitute for the missing authorized fixture result.
