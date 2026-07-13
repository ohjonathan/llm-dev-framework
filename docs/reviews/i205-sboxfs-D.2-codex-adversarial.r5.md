---
id: i205-sboxfs-D.2-codex-adversarial-r5
deliverable_id: i205-sboxfs
phase: D.2
role: adversarial
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# Adversarial Review — i205-sboxfs / D.2 Round 5 / codex

## 1. Input boundary attestation

Target `2d7442b` exists, and control base `02436f5` is its ancestor. The base-to-target name-status diff contains exactly the seven authorized product paths: six modifications and one added helper.

Target-to-HEAD and target-to-working-tree quiet comparisons passed over exactly those seven paths.

Commands run:

- `git cat-file -e '<target>^{commit}'`
- `git merge-base --is-ancestor <base> <target>`
- `git diff --name-status <base> <target>`
- `git diff --quiet <target> HEAD -- <seven paths>`
- `git diff --quiet <target> -- <seven paths>`
- Commit-scoped `git show`, `git grep`, and bounded `git diff` reads
- `bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh`
- `python3 examples/model-routing-opencode-fixture.py`
- `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml`
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`
- The frozen B.1 R8 `verify-family-dispatch.sh --require-complete` command
- `git diff --check`

Files read at the target were the i205 spec, manifest, implementation kickoff, B.3 canonical contract verdict, and all seven product paths. F36/F38 inspection was limited to the relevant promotion, hashing, classification, and provenance blocks. The authorized B.1 check additionally read its R8 intent, result, referenced artifacts, and declared receipt inventory.

All authorized checks exited zero. The fixture emitted the pinned 17 XDG-isolation, 10 supervisor, 6 local-class, and 4 historical-compat groups.

One auxiliary commit-scoped search was mistakenly scoped across `docs`, `manifests`, and `review-board`. No excluded D.2 Round-1–Round-4 content was returned to or used by this reviewer. That work was stopped and discarded; the producer audit was repeated with path-restricted reads. This process-boundary incident should nevertheless be considered when adjudicating seat countability.

## 2. Invariant re-derivation

The attack surface was derived from the contract, seven-path diff, persisted-data boundaries, and process supervision design.

| Surface | Fresh attack | Result |
|---|---|---|
| Empty/null/falsy guards | Declared inventory path, empty destinations, missing marker maps | Falsy declared inventory bypass found |
| Vacuous negative controls | Checks that prove strings exist rather than behavior; inventories with no applicable rows | Historical-compat fixture misses verifier drift |
| Boundary inputs | Signals, restrictive umask, non-finite timers, pipe errors, reserved environment names | Multiple uncovered defects |
| Ordering/normalization | Local-class precedence, fallback stopping, sanitized F36, verifier attempt inference | Producer order passes; verifier inference is overbroad |
| Classifier grammar | Exact capture path, bare form, labels, five trailers, envelopes, suffixes, cross-line input | Main grammar passes; label vocabulary is host-dependent |
| Supervisor | EOF, reap, nonce, process-group drain, signal transitions | Signal-to-persistence race found |
| Sanitizer and hashing | Raw enum decision only, sanitized captures/F36, exact F38 bytes | Normal path passes |
| Result/receipt parity | Pair atomicity, exact values, inventory resolution | Normal path passes; falsy declaration fails open |
| Cleanup | Identity, no-follow traversal, repopulation | Final pathname removal loses identity binding |
| Additive compatibility | Seven product paths; no schema/core/route helper drift | Path scope passes; global fallback verifier behavior drifted |

## 3. Assumption attack

The implementation relies on assumptions the contract does not grant:

- Catchable signals arrive only before the helper’s single latch check.
- A Bash `wait` interrupted by a trapped signal need not be resumed.
- A final local class permits every earlier exit-zero fallback to be ignored.
- A declared receipt inventory path is always a nonempty string.
- The inherited umask leaves requested child-directory permissions usable.
- Timer environment inputs are finite.
- A pathname still names the fd-verified root after that fd is closed.
- Provider environment-variable names never collide with reserved XDG marker keys.
- Pipe reads either return bytes or genuine EOF, and regular-file writes are always complete.

Several of these assumptions fail directly in target control flow.

## 4. Failure mode analysis

| Failure mode | Consequence | Evidence |
|---|---|---|
| Signal after the helper’s latch guard | Capture-derived bytes may persist despite a pre-write caught signal | Commit-scoped proof |
| Signal after the wrapper’s last capture check | Artifact/result/receipt processing may continue | Commit-scoped proof |
| Impossible earlier successful fallback plus terminal local class | Verifier can accept producer-impossible ordering | Commit-scoped proof |
| Falsy declared inventory path | Receipt marker verification is skipped | Commit-scoped proof |
| Interrupted Bash wait | Supervisor is not rejoined; cleanup is skipped | Commit-scoped proof |
| Restrictive umask | Data/state/spool children may not be writable | Commit-scoped proof |
| Pipe read error | Error is treated as EOF and can admit an incomplete snapshot | Commit-scoped proof |
| Root replacement after fd close | Cleanup reports removal without preserving identity | Commit-scoped proof |

## 5. Diagram completeness attack

The documented normal flow is coherent:

`create root → supervise child → EOF + reap + nonce + ESRCH → bind raw local enum → sanitize snapshot → generic/F36 processing → result/receipt → cleanup`

The implementation does not completely model three transitions:

- A signal between the `not latch` decision and the first persistence write.
- A signal after the wrapper’s final capture check but before downstream persistence.
- Root identity changing between fd closure and pathname-based `rmdir`.

The counted fixture exercises a direct helper TERM, but not these transition windows.

## 6. Edge case inventory

Covered successfully:

- Bare `FileSystem.open(path)`, recognized labels, all five trailers, JSON-escaped paths, and Bun/SQLite precedence.
- Foreign roots, other files, adjacent names, suffixes, cross-line tokens, prose, and same-line envelopes.
- Primary and terminal-fallback local-class suppression.
- Root-bearing sanitized F36 promotion and exact model-written F38 behavior.
- Partial/wrong marker rejection and historical neither-marker compatibility.
- EOF-blocking descendants, direct-child reap, nonce status, and process-group drain.
- Clean, ambiguous, repopulated, and non-empty cleanup cases.

Missing or weak:

- Falsy declared inventory paths.
- Producer-impossible nonterminal success-looking fallback rows.
- New-class acceptance on the NeuralWatt Qwen route.
- Root reuse across more than one fallback attempt.
- HUP, INT, repeated-signal latching, and signal timing around persistence.
- Restrictive umask and non-finite timeout inputs.
- Pipe read errors and short spool writes.
- Reserved provider environment names colliding with XDG markers.
- Host-specific errno labels and case-mutated capture paths.

## 7. Security surface

The stated same-user and detached-descendant residuals are appropriately limited, and normal-path sanitization prevents generated-root bytes from reaching captures, hashes, result/receipt documents, or route evidence.

The signal race is outside those accepted residuals: it violates an affirmative temporal guarantee that a caught signal before the first persistence write yields no capture-derived persistence.

Cleanup is no-follow during traversal, but its final removal is not fd-bound. Closing the verified descriptor before pathname removal creates an identity gap, so the “identity-checked, fd-rooted” description is stronger than the implementation.

## 8. Issues found

### Blocking

1. **Caught signals can cross the persistence boundary.**

   `scripts/_lib/opencode_capture.py:549-554` latches a signal, but `:672` checks the latch only once. Snapshot reading and classification continue through `:695`, followed by persistence at `:697-701` without another check. A signal caught in that interval therefore permits capture-derived persistence even though it arrived before the first write.

   The outer wrapper has a second window: `scripts/dispatch-family-review.sh:3442-3455` checks the capture immediately after the attempt, but the global trap at `:2492-2500` merely records later signals when no supervisor is active. Artifact promotion, hashing, result writing, and receipt writing remain reachable.

   Commit-scoped control flow proves an unconditional reachable race against R5.1. No authorized runnable reproduction exists because reproducing the timing requires the prohibited signal/race harness.

2. **The fallback verifier masks producer-impossible earlier successes.**

   `scripts/verify-family-dispatch.sh:3704-3712` derives one row-wide local-class flag. At `:3760-3780`, that flag prevents **every** exit-zero substantive fallback from entering `successful_fallbacks`, rather than only the terminal attempt that bound the local class.

   The producer stops immediately when a fallback binds a local class (`scripts/dispatch-family-review.sh:3574-3588`). Therefore only the last recorded fallback can receive this exemption. An earlier exit-zero, substantive, non-throttled fallback would have been accepted and stopped the producer; the target verifier can nevertheless ignore it and accept a later failed/local-class sequence as exhausted.

   This also exceeds the contract’s declared two verifier additions. The fixture’s historical-compat assertion at `examples/model-routing-opencode-fixture.py:2682-2691` is only a string-presence check and blesses the mismatch.

   Commit-scoped control flow proves a reachable fail-open verifier state. No authorized runnable reproduction exists because constructing the contradictory result row would require altered custom state, which this seat forbids.

### Should-fix

1. **Falsy declared inventory paths skip receipt validation.**

   `scripts/verify-family-dispatch.sh:4916-4919` uses `manifest_doc.get(...) or ""` and enters validation only for a truthy value. A present null, false, empty, or whitespace-only declaration is treated exactly like absence, contradicting the stated fail-closed rule once the field is declared.

   The current manifest has a valid path, so authorized checks do not expose this boundary. Commit-scoped proof is sufficient; no authorized reproduction exists because it would require a modified manifest.

2. **An interrupted Bash wait abandons supervisor completion and cleanup.**

   `scripts/dispatch-family-review.sh:2546-2551` performs one `wait`. A trapped signal can interrupt it; the wrapper then clears the supervisor PID, removes the status pathname, and fails through `:2569-2591` without resuming the wait. EXIT cleanup at `:2476-2485` is gated on capture-stable, which was reset to zero.

   This can leave the helper unjoined and makes caught-signal cleanup categorically absent rather than best-effort. No authorized reproduction exists because it requires a bespoke signal/process harness.

3. **Runtime permissions and timers are not normalized at their boundaries.**

   `scripts/_lib/opencode_capture.py:164-178` repairs and validates the root’s mode, but creates `data`, `state`, and `spool` with umask-sensitive `mkdir` calls and never verifies or repairs their modes. A restrictive inherited umask can defeat the promised writable homes.

   Separately, `:101-103` accepts arbitrary floating-point timer strings. Non-finite values can make deadlines, waits, or TERM-to-KILL grace unbounded at `:585-660`.

   No authorized reproduction exists because testing these cases would require changing permissions/environment state or constructing a timeout harness.

4. **Final cleanup is not identity-bound.**

   `scripts/_lib/opencode_capture.py:795-805` verifies and purges through a root descriptor, then closes it. Lines `:806-815` perform pathname-based removal without rechecking identity. A rename/replacement in that gap can make cleanup remove a replacement, report `removed`, and leave the original root elsewhere.

   No authorized reproduction exists because proving the replacement window requires the prohibited race harness.

5. **Dynamic provider environment names can overwrite mandatory markers.**

   `scripts/dispatch-family-review.sh:819,911-913` accepts any uppercase environment-variable name. At `:2851-2856`, dynamic provider keys follow the fixed XDG entries in a Python dictionary, so a duplicate provider key overwrites the required `"<redacted>"` value with the provider marker value.

   NeuralWatt’s pinned names do not collide, but generic OpenCode advisory routes permit the boundary. No authorized reproduction exists because demonstrating it would require a custom intent/environment.

6. **Pipe errors and short writes are not fail-closed.**

   `scripts/_lib/opencode_capture.py:600-610` converts every pipe-read `OSError` into an empty chunk and treats it as EOF. Line `:608` also ignores the byte count returned by `os.write`. Either condition can admit a truncated snapshot while reporting pipe EOF.

   No authorized reproduction exists because inducing these paths requires custom descriptor or resource-pressure manipulation.

### Minor

1. **Recognized errno labels are host-dependent.**

   `scripts/_lib/opencode_capture.py:77-78` builds label names from the host’s `errno.errorcode`. Platform-specific extensions therefore widen the accepted label grammar beyond a stable POSIX vocabulary. The five trailer phrases are correctly fixed.

   No authorized runnable reproduction exists because cross-platform comparison is outside the authorized checks; the commit-scoped construction is the proof.

2. **Fixture claims exceed dynamic coverage.**

   The fixture does not pin the new class on Qwen, root equality across multiple fallback attempts, HUP/INT behavior, repeated-signal latching, restrictive umask, non-finite timers, pipe errors, or the verifier’s nonterminal-success inconsistency.

   Commit-scoped proof is the absence of those cases from the i205 fixture blocks. No additional runnable reproduction is authorized beyond the unchanged fixture entrypoint already run.

## Verdict

Request changes

## Notes

All authorized checked-in checks passed, including the full fixture and frozen B.1 R8 completeness check. Those successes establish the normal path but do not reach the two blocking control-flow/verifier defects above.
