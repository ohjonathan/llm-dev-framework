---
id: i205-sboxfs-D.2-codex-adversarial-r4
deliverable_id: i205-sboxfs
phase: D.2
role: adversarial
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# Adversarial Review — i205-sboxfs / D.2 Round 4 / codex

## 1. Input boundary attestation

Target `2d7442b5` exists, and control base `02436f56` is its ancestor. Before executing product code, I ran, with hashes shortened here:

- `git cat-file -e 2d7442b5^{commit}`
- `git merge-base --is-ancestor 02436f56 2d7442b5`
- `git diff --name-status 02436f56 2d7442b5`
- `git diff --exit-code 2d7442b5 HEAD -- <the seven product paths>`
- `git diff --exit-code 2d7442b5 -- <the seven product paths>`

All exited 0. The base-to-target name-status diff was exactly:

| Status | Path |
|---|---|
| M | `CHANGELOG.md` |
| M | `examples/model-routing-neuralwatt-opencode-live-probe.py` |
| M | `examples/model-routing-opencode-fixture.py` |
| A | `scripts/_lib/opencode_capture.py` |
| M | `scripts/dispatch-family-review.sh` |
| M | `scripts/verify-family-dispatch.sh` |
| M | `templates/02-phase-dispatch-handoff.md` |

Commit-scoped content reads used `git show 2d7442b5:<path>` with bounded `sed`/`nl` ranges, base-to-target `git diff`, and target-scoped `git grep`. Files inspected:

- `docs/specs/i205-sboxfs-spec.md`
- `manifests/i205-sboxfs.yaml`
- `docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md`
- `docs/reviews/i205-sboxfs-B.3-canonical-verdict.md`
- all seven product paths above
- bounded F36/F38 promotion, hashing, and attestation regions in `scripts/dispatch-family-review.sh`

I also used `git ls-tree`, `git diff --stat`, `git diff --numstat`, and commit-scoped line-count/identifier searches to locate and bound those reads.

I did not read or use any D.2 Round-1, Round-2, or Round-3 artifact, capture, prompt snapshot, result, receipt, adjudication, host-pin record, or reviewer output. I did not inspect the Codex installation or the operator-owned route precondition.

## 2. Invariant re-derivation

The implementation substantially realizes the central design: capture-bound path comparison, local-before-generic ordering, one runtime root per wrapper capture, anonymous spools, sanitized F36 input, exact-byte F38 behavior, paired markers, and bounded inventory verification.

Fresh attack-surface derivation:

| Surface | Trust boundary | Re-derived invariant | Adversarial focus |
|---|---|---|---|
| Child stdout/stderr | External CLI → supervisor | Raw bytes influence only a closed local enum before sanitation | Empty streams, collisions, envelopes, line splitting, case/path normalization |
| Supervisor control | Shell → helper → child group | EOF, reap, nonce, and group drain must all hold before persistence | Pre-launch signals, handler-install races, interrupted waits, escaped descendants |
| Runtime root/spools | Wrapper → child filesystem | One root per capture; no spool pathname or descriptor reaches the child | Identity, inheritance, boundary replacement, residue |
| Sanitized capture | Raw snapshot → persisted evidence | Root spellings are removed once; capture-derived hashes bind sanitized bytes | Sentinel escape, double reads, invalid/boundary bytes, F36 ordering |
| Model artifact | External CLI → F38/worker file | Exact accepted model-written bytes remain outside capture sanitation | F35, containment, symlinks, freshness, hash parity |
| Result/receipt inventory | Producer → verifier | Marker pair is atomic and exact; declared inventory fails closed | Null mappings, malformed inventory, historical neither-marker rows, bundle scope |
| Fallback audit fields | Attempt state → persisted result | Suppression, attempt counts, reasons, and candidate inventory remain mutually truthful | Local-class/429 collision, exit-0 fallback, later-attempt suppression |
| Compatibility scope | Base → target | Only seven product paths change; unrelated algorithms remain stable | Schema, attestation, locks, argv/config, F38 and fallback-reason drift |

The generic attack classes produced these results:

- Empty/null/falsy guards generally fail closed: empty local classification returns no class; missing or malformed declared receipt inventory fails; unknown failure classes collapse or fail verification.
- Negative classifier controls are non-vacuous and execute through the production wrapper. Foreign roots, suffixes, other files, cross-line tokens, stdout prose, and same-line envelopes retain generic classes.
- Boundary attacks exposed a signal-window defect and a platform-dependent errno-label grammar.
- Ordering attacks confirmed Bun/SQLite precedence, sanitized generic classification, and F36 sanitation, but exposed false fallback-reason normalization.

## 3. Assumption attack

Three assumptions do not hold:

1. “No fallback attempt ran” is treated as equivalent to “no fallback models were declared.” Those are different facts. A bound local class suppresses a non-empty declared chain, yet the producer records `429_no_fallback_models`.
2. A catchable signal is assumed to arrive only while `opencode_supervisor_pid` is populated. The installed shell traps also cover intervals before the helper is launched and after an interrupted `wait`.
3. The host’s `errno.errorcode` namespace is assumed to be the contract’s POSIX errno-label vocabulary. That admits platform-specific labels and makes the accepted grammar host-dependent.

Assumptions that survived attack:

- Lexical and resolved capture-log paths remain case-sensitive even though diagnostic words are case-insensitive.
- Bare `FileSystem.open(<capture path>)` is accepted; bare `FileSystem.open` without a path is rejected.
- Bun/SQLite markers outrank the sandbox signature.
- F36 operates on sanitized stdout, while model-written worker-file/F38 bytes retain exact-byte behavior.
- Marker pair validation reaches both result and receipt rows, and historical rows with neither marker remain compatible.

## 4. Failure mode analysis

Normal supervised flow is coherent:

`root created → helper launched → EOF + reap + nonce + group ESRCH → raw local decision → sanitation → generic classification if needed → persistence → best-effort cleanup`

Two defective transitions exist:

- `primary 429 + bound local class + non-empty declared fallback chain → no fallback attempts → fallback_reason=429_no_fallback_models`
- `caught signal while supervisor PID is empty → signal only latched → helper may still launch and persist → shell later rejects the capture`

The authorized fixture successfully exercised normal signal forwarding after the child announced readiness, escaped-pipe EOF refusal, fallback-attempt suppression, root sanitation, F36, cleanup, inventory failures, and marker parity. It does not exercise either shell pre-launch signal interval or the helper’s spawn-before-handler interval.

Cleanup claims are otherwise appropriately bounded: detached descendants and same-user interference remain explicit residuals, and cleanup does not claim tree-wide quiescence or rollback.

## 5. Diagram completeness attack

The implemented state diagram covers the main child-group lifecycle and the four `capture-stable` conjuncts. It is incomplete at two edges:

| Missing edge | Current behavior | Required terminal behavior |
|---|---|---|
| Signal arrives after shell traps are installed but before helper PID publication | Latch only; subsequent helper launch is not prevented | Stop before any capture-derived write |
| Helper receives a signal after `Popen` but before Python handlers are installed | Default signal action can terminate the helper without group forwarding | Latch signal and guarantee bounded TERM/KILL forwarding |

The fallback diagram also lacks a truthful terminal label for “models declared but intentionally suppressed by a bound local class.” Reusing the “no models” reason makes the persisted diagram contradict its own candidate-chain field.

## 6. Edge case inventory

| Edge case | Result |
|---|---|
| Empty local input | No local class; generic path retained |
| Bare `FileSystem.open(<exact path>)` | Accepted |
| Bare `FileSystem.open` without path | Rejected |
| Lexical/resolved and JSON-slash forms | Accepted |
| Foreign, suffixed, adjacent, other-file paths | Rejected |
| Unknown/error/fatal or errno label without colon | Rejected |
| Fixed five trailers with whitespace or colon | Accepted |
| Concatenated, prose, HTTP, JSON, or extra-word trailers | Rejected |
| Bun/SQLite plus sandbox signature | `local-cli-error` wins |
| Root-bearing F36 stdout | Sanitized bytes and hashes promoted |
| F38 model-written candidate | Exact accepted bytes retained |
| Partial/wrong marker pair | Verifier rejects |
| Historical neither-marker row | Verifier accepts |
| Missing/malformed declared inventory | Verifier rejects |
| Local class on fallback attempt with exit 0 | Not accepted; later attempts suppressed |
| Local class on primary with declared fallback models | Suppressed, but reason falsely says no models |
| Signal after helper child readiness | Fixture passes |
| Signal before helper publication/handler installation | Not covered; code has an unsafe transition |
| Platform-specific errno label | Host-dependent acceptance |

## 7. Security surface

The runtime root and spool design is defense in depth, not an OS isolation boundary, and the documentation is honest about same-user descriptor access, detached descendants, and mutable residue. The child receives no spool pathname; spool descriptors are unlinked, non-inheritable, close-on-exec, and absent from the executed child’s descriptor inventory.

The capture sanitizer is correctly upstream of F36 and capture-derived hashing. F38 and worker-file integrity bindings remain on final model-written bytes. Route-attestation sidecars derive from the accepted final artifact and do not inline capture content.

The signal windows weaken the containment claim: a caught signal can miss group forwarding or allow a post-signal helper launch, leaving a managed child or runtime residue beyond the intended bounded shutdown path. No credential or endpoint value was emitted during this review.

## 8. Issues found

### Blocking

1. The producer and verifier persist a provably false fallback reason, and the fixture explicitly blesses it.

   Commit-scoped proof at `2d7442b5`:

   - `scripts/dispatch-family-review.sh:3529` requires a non-empty fallback list but suppresses the chain when a local class is bound.
   - `scripts/dispatch-family-review.sh:3618` then records `429_no_fallback_models` for every non-AGY primary/no-attempt case, without checking whether models were declared.
   - `scripts/verify-family-dispatch.sh:3799` checks only that recorded attempts do not exceed the declared list; `scripts/verify-family-dispatch.sh:3804`–`3834` never requires the declared list to be empty when this reason is used.
   - `examples/model-routing-opencode-fixture.py:2518` declares two fallback models, while `examples/model-routing-opencode-fixture.py:2532`–`2534` requires both that non-empty candidate chain and `fallback_reason == "429_no_fallback_models"`.
   - The same fixture then expects verification success at `examples/model-routing-opencode-fixture.py:2633`.

   The authorized command `python3 examples/model-routing-opencode-fixture.py` exited 0 and emitted the pinned local-class PASS, confirming that production, fixture, and verifier agree on the contradictory record. This is not a speculative concern: the checked-in production path is reachable whenever a primary capture contains both a 429 marker and a bound local class with declared fallback candidates.

   Required correction: keep the fallback-reason vocabulary closed, but record a truthful existing value for local suppression and narrowly update the verifier’s primary-429 rule. Independently require `429_no_fallback_models` to imply an empty declared candidate list. The fixture must assert that relationship instead of blessing its inverse.

### Should-fix

1. Catchable-signal handling has unguarded pre-launch and handler-installation windows.

   Commit-scoped proof:

   - `scripts/dispatch-family-review.sh:2492`–`2500` only forwards when `opencode_supervisor_pid` is non-empty.
   - `scripts/dispatch-family-review.sh:2526`–`2548` does not check an already-latched signal before launching the helper.
   - The helper may persist successfully, after which `scripts/dispatch-family-review.sh:2569`–`2577` merely marks the capture failed and clears `capture_stable`; the caller exits before normal destination removal or root cleanup.
   - Inside the helper, `scripts/_lib/opencode_capture.py:556`–`566` spawns the child before signal handlers are installed at lines 577–582.
   - The fixture sends SIGTERM only after a child pidfile appears (`examples/model-routing-opencode-fixture.py:1893`–`1897`), and its shell-level assertion partly checks source strings (`examples/model-routing-opencode-fixture.py:2383`–`2404`). It does not cover either race.

   No authorized runnable reproduction exists: demonstrating these intervals requires a bespoke timing/signal harness, which this review was expressly forbidden to construct. The commit-scoped control flow is sufficient to show the reachable defect.

   Fix by refusing new helper launches once the shell latch is set, removing any precreated capture destinations on that path, re-waiting an interrupted supervisor, and closing the Python spawn/handler window by blocking or installing handlers before `Popen` with immediate post-spawn forwarding of an already-latched signal.

### Minor

1. Optional errno labels are host-dependent rather than strictly POSIX-bounded.

   `scripts/_lib/opencode_capture.py:77` derives accepted labels from the host’s `errno.errorcode.values()`, while lines 81–90 emphasize portable fixed grammar only for trailers. Hosts can therefore accept non-POSIX local errno labels or differ in recognized aliases. Exact capture-path binding limits the consequence to diagnostic classification of an already-failed dispatch.

   No authorized runnable reproduction exists because comparing host namespaces would require an altered runtime or bespoke probe. The commit-scoped derivation is direct. Use a frozen POSIX label set or explicitly document platform errno labels.

## Verdict

Request changes

## Notes

Authorized checked-in checks actually run:

- `bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh` — exit 0
- `python3 examples/model-routing-opencode-fixture.py` — exit 0; exact pinned groups observed: 17 XDG-isolation, 10 supervisor, 6 local-class, and 4 historical-compat
- `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml` — exit 0
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main` — exit 0
- frozen B.1 Round-8 `verify-family-dispatch.sh --require-complete` command — exit 0, three completed rows
- `git diff --check` — exit 0

No live probe, provider call, nested dispatch, compilation command, custom reproduction, repository edit, or artifact write was performed.
