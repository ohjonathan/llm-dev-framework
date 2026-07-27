---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "i246-parent-owned-dispatch-wave"
status: "completed"
---
# Adversarial Implementation Review — i246-parent-owned-dispatch-wave

Reviewed immutable target `8415f820ac6af17cf25710bee3aa03828fe70342` against
`e6f914bb80c3666e9f0211f7498766068fd3ea50`. The supplied 17-file diff has the
declared SHA-256 `37c154b14316bc599a5ce7ab62ac7b79df380e3d9d65d4d064613d20c9cc6c26`.

## Findings

### codex-D2-P1-1 — P1 — the barrier record is still parent testimony, not a proof

`scripts/verify-dispatch-wave.sh` accepts `launch_barrier.enforced: true` and
`children_blocked_before_release == N` directly from the parent-authored ledger. Neither value is
bound into a child receipt. In `scripts/dispatch-wave.sh`, each child writes the literal marker
`blocked` before it tests the release token; the parent samples those mutable files, copies the
count into `prefinalization.yaml`, and finalize copies it into the ledger. The same principal that
chooses when to fork, await, and release therefore authors both operands the verifier calls proof.

A nonconforming parent can write N `child.*.barrier_state` markers (or the final count), declare
`enforced: true`, release/re-create the token, and supply receipt-backed overlapping child windows.
The verifier has no independent observation capable of distinguishing that construction from the
shipped launcher. The production launcher’s own control flow is well ordered, and its fixture
correctly deadlocks the provided early-await seam, but that demonstrates this implementation,
not the provenance of an arbitrary ledger accepted as “CONCURRENT proven (parent-owned).”

This is materially equivalent to the timestamp evidence it replaced: harder for the supplied
launcher to get wrong accidentally, but no harder for the ledger author to assert falsely. The
headline false-concurrency claim therefore remains possible.

### codex-D2-P2-1 — P2 — the declared wave deadline is not enforced

`wave_deadline_seconds` is sealed and copied into the ledger, but no launch or wait path reads it.
The only monotonic deadline in `dispatch-wave.sh` bounds mutex acquisition using
`LLM_DEV_WAVE_BARRIER_TIMEOUT`. A sealed `dispatch_command` that hangs, spawns a descendant that
retains descriptors, or simply exceeds the declared wave deadline leaves the parent waiting
without a wave-level bound. Killing the parent can release its own descriptors, but does not make
the declared deadline true or guarantee termination of descendants.

### codex-D2-P2-2 — P2 — failure loses to retry/sequential labels

Finalize selects `one-seat-retry` when `retry_of` is present and `authorized-sequential` when
authorization is present before it tests `any_missing or any_failed`. Consequently a child with
nonzero or absent `exit_status` is not finalized `partial` in either shape. The verifier’s
`one-seat-retry` and `authorized-sequential` branches likewise do not require successful child
exit. `parent-interrupted` correctly has highest precedence, but completed failed work can be
reported as a truthful retry or authorized sequential wave.

### codex-D2-P2-3 — P2 — the legacy pins bind editable identity labels, not receipt content

The manifest’s `historical_receipt_gaps` field has zero gate effect, and a new deliverable cannot
add a table key without changing verifier code. However, `_f37_receipt_identity_hash` hashes only
`run_id|role|family|round`, all read from caller-supplied receipt objects. A re-dispatch initially
triggers `f37-legacy-pin-stale`, but editing the new receipts back to the old four identity labels
revives the pin regardless of changes to the rest of each receipt. The table is closed by key, but
the claim that it is bound to the exact historical evidence is too strong.

## Verification Notes

- `bash examples/parent-owned-dispatch-wave-fixture.sh`: exit 0, 42 passes.
- `bash examples/dispatch-wave-fixture.sh`: exit 0, 34 passes.
- Non-vacuity mutation: changed the verifier’s `launch_barrier.enforced` refusal to an unreachable
  condition, reran the new corpus, and observed the matching assertion fail with
  `unenforced barrier was certified concurrent`; restored the verifier byte-for-byte afterward.
- No assertion in the 42-assertion corpus was found structurally incapable of failing. The two
  formerly vacuous ledger-existence checks now require readable state.
- Raw-byte `intent_sha256` correctly detects mutation, substitution, deletion, symlink replacement,
  prompt-path changes, newline changes, and CRLF changes. Those byte changes now intentionally
  require resealing. Capture-id prompt copies remain bindable through the sealed intent’s
  `prompt_path` and `prompt_sha256`.
- Sealing `dispatch_command` prevents post-seal substitution at finalize, but `bash -c` still
  intentionally interprets shell metacharacters. That is authority already granted to the plan
  author, not a new injection across a lower-trust data boundary. Flattening embedded newlines may
  change legitimate multiline shell syntax, but is bounded input-compatibility risk.
- `_f37_gate_applies` yields false for `1.6.2`, true for `1.7.0` and `2.1.0`. For malformed
  values it yields false for `banana` and `1..7`, but true for `1.7rc1` (parsed as `1.71.0`) and
  `v2.1.0`; that permissive digit stripping is surprising, but supported manifests are
  schema-constrained before this policy is relevant.
- The reviewed 17 paths are inside `scope.allowed_paths`; no forbidden path is touched.
  `scripts/_lib/adopter_root.py` is untouched. No strict-P3 invariant, trust promotion, or
  countable-family addition was found.

## Verdict

Request changes
