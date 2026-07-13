---
id: i205-sboxfs-D.2-codex-adversarial-r3
deliverable_id: i205-sboxfs
phase: D.2
role: adversarial
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# Adversarial Review — i205-sboxfs / D.2 Round 3 / codex

## 1. Input boundary attestation

Target `2d7442b` and base `02436f5` both exist, and the base is an ancestor of the target.

The base-to-target name-status diff contains exactly seven product paths:

- Modified: `CHANGELOG.md`
- Modified: `examples/model-routing-neuralwatt-opencode-live-probe.py`
- Modified: `examples/model-routing-opencode-fixture.py`
- Added: `scripts/_lib/opencode_capture.py`
- Modified: `scripts/dispatch-family-review.sh`
- Modified: `scripts/verify-family-dispatch.sh`
- Modified: `templates/02-phase-dispatch-handoff.md`

Before execution, both target-to-HEAD and target-to-working-tree comparisons were quiet over those seven paths. The same comparisons remained quiet after execution.

Commands actually run, with commit pins shortened here:

- `git cat-file -e '<pin>^{commit}'`
- `git merge-base --is-ancestor 02436f5 2d7442b`
- `git diff --name-status 02436f5..2d7442b`
- `git diff --quiet 2d7442b..HEAD -- <seven paths>`
- `git diff --quiet 2d7442b -- <seven paths>`
- `git ls-tree -r --name-only 2d7442b | rg ...` to locate governing inputs; only tree names were inspected.
- Commit-scoped `git show`, `git grep`, and `git diff` commands, including numbered and bounded `sed` views.
- The six authorized checked-in checks listed below.

Files actually read:

- `docs/specs/i205-sboxfs-spec.md`
- `manifests/i205-sboxfs.yaml`
- `docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md`
- `docs/reviews/i205-sboxfs-B.3-canonical-verdict.md`
- All seven product paths above, including bounded F36/F38 promotion, hashing, and verification blocks.

No D.2 Round-1/Round-2 artifact, capture, prompt snapshot, result, receipt adjudication, host record, or board-review output content was read or used.

Repository-execution results:

| Check | Outcome |
|---|---|
| `bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh` | Exit 0 |
| `python3 examples/model-routing-opencode-fixture.py` | Exit 0; required 17/10/6/4 groups and classifier cases printed |
| `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml` | Exit 0 |
| `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main` | Final exit 0 |
| Frozen B.1 R8 `verify-family-dispatch.sh --require-complete` command | Exit 0; 3 completed |
| `git diff --check` | Exit 0 |

The fixture entrypoint was invoked twice: once in a parallel check batch and once alone to obtain its completed output. The first concurrent scope check observed fixture-owned transient paths under `examples/` and exited 1; after the fixture completed and removed its state, the unchanged scope command exited 0. This was reviewer-induced check overlap, not a persistent target-tree failure.

## 2. Invariant re-derivation

Fresh attack surface:

| Attack class or surface | Re-derived invariant | Attack applied |
|---|---|---|
| Empty/null/falsy guards | A state or declared inventory cannot become “absent” merely through truthiness coercion | Nonce, manifest loading, inventory declaration, marker mappings |
| Vacuous negative controls | A test must falsify the claimed condition, not only assert a Boolean conjunction | Nonce acknowledgement and signal timing fixtures |
| Boundary inputs | Reserved environment names, partial markers, malformed histories, and late signals must fail closed | Helper CLI, result verifier, fallback records, supervisor |
| Ordering/normalization | Raw-local classification, sanitation, generic classification, promotion, acknowledgement, and persistence must remain ordered | Per-attempt flow, F36/F38, signal/nonce gates |
| Classifier grammar | Whole-line capture-bound path; bounded labels/trailers; foreign, suffixed, enveloped, prose, and cross-line inputs rejected | Source inspection plus fixture positives/negatives |
| Supervisor | One root per capture; EOF, reap, nonce match, and group drain all precede persistence | Static control-flow attack and checked fixture |
| Sanitizer and hashes | Raw influence stops at the closed enum; capture-derived content and F36 use sanitized bytes; F38 remains exact-byte | Promotion/hash blocks and root-bearing fixture |
| Result/receipt markers | Either key implies both exact markers; declared inventory resolution fails closed; historical neither remains compatible | Result and receipt verifier branches |
| Compatibility and scope | Only seven product paths; no schema, route-attestation, lock, argv/config, or strict-P3-core redesign | Base diff and changed-scope check |

The classifier’s path literal is case-sensitive and capture-specific. The fixture exercises the bare form, colon-delimited labels, five trailers, Bun/SQLite precedence, nine named near misses, foreign roots, envelopes, and suffixes.

The intended per-attempt order is raw Bun/SQLite, raw capture-bound denial, bind a closed enum, sanitize once, then generic classification only without a local class. F36 consumes the sanitized stdout file; model-written worker-file/F38 bytes remain outside that sanitizer.

## 3. Assumption attack

The following implementation assumptions do not survive attack:

- A nonempty nonce is not equivalent to a matched acknowledgement. The helper persists before the shell performs the match.
- One signal-latch check is not sufficient when spool reading, classification, and two writes follow it.
- A final result-level local class does not identify which fallback attempt bound that class.
- “Marker validation whenever either key is present” cannot be implemented only inside the OpenCode-result branch.
- A manifest or inventory declaration cannot be treated as absent merely because loading failed or its value is falsy.
- An fd-verified directory remains identity-bound only while final removal also uses that binding.

## 4. Failure mode analysis

| Failure mode | Target behavior | Contract consequence |
|---|---|---|
| Nonce status is missing, stale, or mismatched | Capture files are already written before the shell rejects the status | Persistence occurred before all four `capture-stable` limbs held |
| Signal arrives after the sole latch check but before the first write | Handler latches it, but capture files are still written | Violates caught-signal no-persistence rule |
| Earlier fallback is successful and a later row claims a local class | Result-level suppression hides every successful fallback | Impossible attempt history may verify |
| Non-OpenCode result presents one or a wrong XDG marker | Marker helper is never called | Result/receipt parity is incomplete |
| Manifest load fails or declared inventory value is falsy | Inventory scan is skipped | Fail-closed declaration can become vacuous |
| Root pathname is replaced after fd verification | Final pathname removal targets the replacement | Cleanup is no longer identity-bound |

## 5. Diagram completeness attack

The implemented sequence is:

`EOF/reap/drain → nonce_matched = bool(nonce) → one signal check → spool read/classify → persist → emit acknowledgement → shell compares acknowledgement`

The required sequence is:

`EOF/reap/drain + matched acknowledgement + no caught signal before first write → persist`

The implementation therefore crosses the persistence boundary before the external nonce comparison and without a final signal-latch check. The fixture’s diagram-level assertions cover the Boolean conjunction and an early signal, but not either ordering gap.

## 6. Edge case inventory

Covered successfully by the checked fixture:

- Capture-bound positives and all named near misses.
- Bun/SQLite precedence.
- Fixed trailer grammar and limited normalization.
- Pipe-retaining descendant failure.
- Early caught signal.
- F36 sanitized-byte behavior and F38 exact-byte behavior.
- Partial/wrong OpenCode markers and historical neither-marker compatibility.
- Missing, unreadable, malformed-root, and receipts-less inventories.
- Required 17 isolation, 10 supervisor, 6 local-class, and 4 compatibility groups.

Not covered:

- A nonce that is never independently acknowledged before persistence.
- A caught signal after `capture-stable` is evaluated but before the first write.
- Reserved XDG names supplied through helper `--env`.
- Partial markers on a non-OpenCode result.
- Falsy inventory declarations or manifest-load failure.
- An earlier successful fallback followed by a later locally classified attempt.
- Root identity replacement between fd closure and pathname removal.

## 7. Security surface

The implementation correctly avoids claiming an OS sandbox or same-UID isolation. Spools are unlinked before spawn, non-inheritable, close-on-exec, and not exposed by pathname. Raw capture influence normally stops at the fixed failure enum, and the inspected F36/F38 boundary is consistent with the active contract.

The blocking issues concern state integrity and temporal fail-closed behavior rather than a demonstrated raw-secret leak. The cleanup identity race remains within the contract’s hostile-same-UID residual, which limits its severity but does not make the “identity-checked cleanup” description exact.

## 8. Issues found

### Blocking

1. **`capture-stable` persists before nonce acknowledgement is matched.**

   Commit-scoped proof: `scripts/_lib/opencode_capture.py:667` sets `nonce_matched` to `bool(nonce)`. Production always supplies a generated nonempty nonce, so this limb cannot fail inside the helper. Lines 672–701 then classify and persist capture files. Only after the helper returns does `scripts/dispatch-family-review.sh:2553-2579` compute and compare the expected and actual acknowledgements.

   Thus a later acknowledgement mismatch is reported as unstable only after capture-derived persistence has occurred. This directly contradicts `docs/specs/i205-sboxfs-spec.md:395-400` and the only-after-`capture-stable` rule. The fixture child at `examples/model-routing-opencode-fixture.py:1508-1542` supplies no independent acknowledgement, while lines 2412–2430 accept the truthy flag and conjunction.

   No authorized runnable negative reproduction exists: inducing a mismatched status channel would require bespoke state or a custom child outside the authorized fixture. The unconditional production control flow is commit-scoped proof.

2. **A caught signal in the post-check/pre-write window still permits persistence.**

   Commit-scoped proof: the handler latches signals at `scripts/_lib/opencode_capture.py:549-554`. Lines 672–673 check the latch once. Lines 674–701 then read both spools, decode, close, classify, write stdout and stderr, and set `persisted=True` without rechecking it. A signal caught during that reachable interval therefore precedes the first persistence write but does not prevent it.

   This violates `docs/specs/i205-sboxfs-spec.md:423-424`. The fixture sends its signal while a child is still active at `examples/model-routing-opencode-fixture.py:1857-1909`; its broad temporal assertion at lines 2460–2471 does not exercise the later interval.

   No authorized runnable reproduction exists because precise timing would require the bespoke signal/race harness expressly forbidden by this review. The target’s control flow directly proves the reachable defect.

### Should-fix

1. **Fallback verification suppresses evidence of every successful attempt based on one final local class.**

   Commit-scoped proof: `scripts/verify-family-dispatch.sh:3704-3712` derives one result-level Boolean. Lines 3760–3778 then omit every exit-zero substantive fallback from `successful_fallbacks`. A forged history containing an earlier successful fallback, a later attempt, failed status, and a local final class can evade the later success/order checks.

   The producer stops at either a successful fallback or the first local-class fallback (`scripts/dispatch-family-review.sh:3574-3607`), so such a history is unreachable under the producer. No authorized reproduction exists because it requires a bespoke result bundle.

2. **Result marker validation is route-gated rather than key-gated.**

   Commit-scoped proof: the result helper call at `scripts/verify-family-dispatch.sh:3441-3452` is nested under the OpenCode branch beginning at line 3289. A non-OpenCode result presenting one marker or a wrong value is not checked, while receipt handling correctly checks OpenCode rows or any row presenting a key at lines 4980–4989.

   This contradicts the active “whenever either key is present” result/receipt rule. No authorized reproduction exists because it requires custom result state.

3. **Manifest/inventory truthiness can silently disable the fail-closed receipt scan.**

   Commit-scoped proof: manifest load errors at `scripts/verify-family-dispatch.sh:194-207` leave `manifest_doc` empty and continue. Lines 4916–4919 coalesce a declared null, false, zero, empty collection, empty string, or whitespace inventory value to absence, then skip validation.

   Separate schema validation rejects some such values, so this is not Blocking, but the family verifier’s own fail-closed declaration is incomplete. No authorized reproduction exists because custom manifest/result state is forbidden.

4. **Supervisor signal handlers are installed after spawning the child.**

   Commit-scoped proof: `subprocess.Popen` occurs at `scripts/_lib/opencode_capture.py:557-566`; handlers are installed at lines 577–582. A signal delivered in between takes the helper’s default action and need not trigger TERM/KILL for the newly created child group.

   No authorized reproduction exists because demonstrating this race requires the forbidden timing harness.

### Minor

1. **Final runtime-root removal loses the fd identity binding.**

   Commit-scoped proof: `scripts/_lib/opencode_capture.py:787-803` verifies and purges through the root descriptor, closes it at lines 804–805, then calls pathname-based `os.rmdir` at line 811. Rename-and-replace during that interval can remove a replacement empty directory rather than aborting identity ambiguity.

   This is Minor because hostile same-UID replacement is already an explicit residual. No authorized reproduction exists because it requires a bespoke race harness.

2. **The helper accepts reserved XDG names through unrestricted environment overrides.**

   Commit-scoped proof: `scripts/_lib/opencode_capture.py:536-543` installs the owned XDG bindings and then applies arbitrary overrides; its CLI accepts repeated `--env` entries at lines 831–846 and 873. The current dispatch caller supplies only its existing configuration variable, so no production bypass was established.

   No authorized reproduction exists because a bespoke helper invocation is outside the authorized execution boundary.

## Verdict

Request changes

## Notes

The authorized checks are green when run without reviewer-induced overlap, but they do not falsify the two blocking state-order defects. Approval requires moving persistence behind a real nonce match, closing both signal windows, and extending the fixture with non-vacuous negative controls for those states.
