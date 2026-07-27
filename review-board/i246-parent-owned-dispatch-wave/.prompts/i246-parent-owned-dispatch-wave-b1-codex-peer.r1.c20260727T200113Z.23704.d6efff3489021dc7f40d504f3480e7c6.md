# B.1 peer review — `i246-parent-owned-dispatch-wave` (design, pre-implementation)

You are the **peer** seat on an advisory provider-limited review board. Family: `codex`.
Reviewed target: **`081e2b3a24b93b79ff5eb68845679afbf39edb72`** (immutable). Base:
`e6f914bb80c3666e9f0211f7498766068fd3ea50`.

You are reviewing a **specification**, not an implementation. `scripts/dispatch-wave.sh` does not
exist yet and is not supposed to. Your job is to falsify the *design* before Phase C spends effort
building it.

## What to read

1. `docs/specs/i246-parent-owned-dispatch-wave-spec.md` — the artifact under review.
2. `review-board/i246-parent-owned-dispatch-wave/reviewed-input-081e2b3.diff` — the full delta
   (sha256 `61ac22424df715f61f0a4fcc32ec82fd0236cea87b0b2837739830933090872b`).
3. `scripts/verify-dispatch-wave.sh` — PR #259's verifier. Its header specifies steps i–v and
   records that i–iv are unimplemented. The spec claims to implement i–iv plus a new property.
4. `examples/dispatch-wave-fixture.sh` — the 34-assertion corpus that must keep passing unchanged.
5. `docs/v2/handoffs/2026-07-25_per-seat-worktree-isolation-protocol.md` — especially
   "Hard constraint discovered" and "Direct input to Lane B".
6. `scripts/_lib/adopter_root.py` and the wrapper's containment checks
   (`scripts/dispatch-family-review.sh:1385`, realpath escape at `:2121-2122`).
7. `manifests/i246-parent-owned-dispatch-wave.yaml` — scope, gates, `historical_receipt_gaps`.

## Falsify these, in priority order

**1. The containment argument (spec §1.1) is the load-bearing claim. Attack it directly.**
The spec asserts that no path-boundary exemption is needed because "the parent is not a seat" —
it owns the worktrees, runs outside all of them, and therefore reading N seat directories by
explicit path crosses no containment boundary. Is that sound, or is it a rhetorical move that
smuggles in exactly the escape the isolation protocol refused?
Specifically: does anything in the design require a *seat's wrapper invocation* to address a path
outside its own adopter root? If yes, the spec is wrong and `adopter_root.py` would have to change
— which the manifest forbids. If no, say so explicitly, because that is the pivot the whole
deliverable rests on. **A wrong answer here is P1.**

**2. Does the preflight actually land before the first provider call?**
Spec §4.2 claims all-or-nothing refusal before *both* the provider marker and the local-probe
marker. #228's board proved a gate landing after the local `--version`/`--help` capability probe
has already executed the binary. Is the specified ordering achievable given how
`dispatch-family-review.sh` sequences its own gates, or does the spec assume an ordering the
wrapper cannot provide? Is exit 64 (§11) reachable before any child process is spawned at all?

**3. Is the launch-all-before-await proof real, or is it `launched_at` on trust?**
Spec §6.2 conjoins five conditions. §13.3 concedes `launched_at` is parent-authored. Ask whether
the conjunction actually excludes the case it targets — a parent that runs
`start; wait; start; wait` but records all `launched_at` values before `await_started_at`. Does
`launched_at ≤ started_at` against receipt-backed child starts genuinely bound that, or can a
serialized wave satisfy every clause? Fixture 15 claims to cover it; is the fixture's shape
sufficient to detect it, or does it only test the obvious violation?

**4. Two-phase binding and `wave_seal` — is drift really impossible?**
§3.1 excludes `dispatch_batch_id` from the seat digest to avoid circularity. §5.2 makes
`wave_seal` the anti-drift anchor and claims one mechanism catches mutation, substitution,
deletion and symlink replacement. Test each: is there a mutation the seal does *not* catch? What
about a change to an intent field that is not in the digested set (§3.1 table)? What about two
seats swapping intents? What about a child whose intent is fine but whose `result_path` is
re-pointed after preflight?

**5. `seat_root_id` (§3.2) — is the identity actually stable and actually discriminating?**
The spec claims `(git_common_dir_relative_worktree_name, HEAD_sha)` collapses all path spellings
to one id. Does it? Consider `/var` vs `/private/var` on macOS, symlinked parents, a worktree
moved with `git worktree move`, two worktrees at the same SHA, and a worktree whose `.git` file
was hand-edited. Is there a spelling that yields a *different* id for the same worktree (false
negative) or the *same* id for two different worktrees (false positive)?

**6. The mutex placement rule (§6.3).**
The spec insists the lock is acquired inside the child, after launch, and calls parent-side
acquisition a break of property 5. Is that right? Then attack the bound: what happens when a
child holds the lock and is killed? When the timeout fires mid-provider-call? Is a
denial-of-budget attack available — can a constrained child burn the whole wave's provider budget
while holding a lock, so unrelated seats start but cannot finish? Is `partial` (§7) the honest
outcome there, or does the design let that read as `concurrent`?

**7. Seven states (§7) — can any be coerced into another?**
Try to construct: a `partial` wave that presents as `concurrent`; a `parent-interrupted` wave that
presents as `partial`; a `one-seat-retry` that relabels its round; an `authorized-sequential` wave
that satisfies a concurrent-wave requirement. Also check the converse — is any state *unreachable*,
which would make it decorative?

**8. The version-gate change (§8.2/8.3) and its blast radius.**
The spec replaces `manifest_version == "1.7.0"` with `>= 1.7.0` and labels 5 measured manifests via
`historical_receipt_gaps`. Verify the measurement yourself if you can. Then judge: is reusing
`historical_receipt_gaps` honest, or is it an exemption wearing a disclosure's clothes? Its
`strict_p3_certified` enum admits only `false` — does that actually prevent the labeled waves from
counting toward anything? Could a deliverable use this to opt out of the gate it should be failing?

**9. Non-vacuity and scope.**
Do the §9 fixtures include real positive controls (13, 16), or is the corpus all refusals? A
verifier that refuses everything is not a fix. Separately: is the §10 allowlist actually sufficient
to build what §§3–8 describe, or will Phase C inevitably need a path that is not listed — in which
case the freeze is fiction and B.1 should say so now.

**10. Strict-P3 invariants (§2).** Confirm nothing in the design changes family cardinality, author
exclusion, trust promotion, or D.5/D.6 authority. Flag any place where the parent ledger could
become a trust-promotion vector.

## Constraints

- **Do NOT run `scripts/verify-all.sh`.** It is slow and not what this review needs.
- You hold `evidence_cap: direct-run`. You may run the existing
  `bash examples/dispatch-wave-fixture.sh` and inspect any file. If you mutate anything, **restore
  the worktree so `git diff 081e2b3a24b93b79ff5eb68845679afbf39edb72` is empty before your verdict
  is accepted.**
- Judge the design as specified. "This would be better as X" is useful only if X is a defect in the
  current design, not a preference.
- Distinguish P1 (would ship a false concurrency claim, break containment, or weaken strict-P3)
  from P2 (real but bounded) from P3 (nit). Severity discipline matters more than volume.

## Output

Write the F35 artifact to
`review-board/i246-parent-owned-dispatch-wave/B.1-codex-peer.md`.

Self-check with `scripts/llm-dev lint-artifact --family codex` until it exits 0.

End with a bare `## Verdict` line containing exactly one canonical word
(`Approve` / `Request changes` / `Concur` / `Reject`).
