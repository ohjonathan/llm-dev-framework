---
id: wave-1-dispatch-controls-retrospective
deliverable_id: wave-1-dispatch-controls
phase: E
role: retrospective
family: claude
status: completed
artifact_class: retro
retro_shaped: true
date: 2026-07-26
deliverable_manifest_path: manifests/wave-1-dispatch-controls.yaml
fallback_evidence_mode: provider_limited_fallback
merge_authority: recommendation_only
authorship:
  deliverable_author_families:
    - claude
  structural_orchestrator_families:
    - claude
post_d6_change_disposition: n/a
---

# Retrospective — wave-1-dispatch-controls (#228, #246)

Phase-E retrospective (Template 08, `retro_shaped` — NOT verdict-bearing).
Lane B of Wave 1: `#228` (the review circuit breaker was unbounded — an
all-new-blocker treadmill could iterate forever, the budget was not on the
provider dispatch path at all, and the single human override was renewable,
uncapped and unattributable) and `#246` (dispatch-wave concurrency was a
self-declared label rather than a proof).

## Lifecycle backing artifacts

```yaml
mode_label: framework lifecycle
mode_label_qualifier: >-
  ADVISORY provider-limited board, B.1 -> D.2 -> D.5, 3 of 3 rounds against a hard
  ceiling of 3 (there is never a Round 4). Certification is HELD. Every seat ran in
  its OWN detached worktree under the 2026-07-25 per-seat isolation directive.
user_facing: false
author_family: claude          # excluded from every countable review seat (P3)
implementation_sequencing: >-
  Not declared in the manifest; absent = spec-first per Template 08. No
  code-first-user-gated declaration is made and none is mirrored, so no user_gate_ref
  is claimed.
phase_a_spec_path: review-board/wave-1-dispatch-controls/route-readiness.yaml
phase_a_spec_note: >-
  This is the manifest's declared artifacts.spec: a board-level route-readiness +
  terminal-outcome record rather than a conventional Phase A spec atom. The substantive
  statement of work for #228/#246 is the Lane B orchestrator prompt plus
  manifests/wave-1-dispatch-controls-review-packet.yaml, which is the immutable review
  packet the board actually read.
phase_b_canonical_verdict_path: review-board/wave-1-dispatch-controls/B.1-provider-limited-record.yaml
phase_b_family_verdicts:
  - review-board/wave-1-dispatch-controls/B.1-codex-peer.md         # codex / peer / Request changes (3 P1 + 2 P2)
  - review-board/wave-1-dispatch-controls/B.1-glm-adversarial.md    # glm / adversarial / Request changes (2 P1 + 5 P2 + 3 P3)
phase_b_family_verdicts_gap: >-
  TWO countable B.1 verdicts, not three. The gemini seat was version-gated, so the P3/P4
  engineering role-set {peer, alignment, adversarial} across >= 3 distinct non-author
  families was never assembled at B.1 (peer + adversarial only). This is the disclosed
  strict-P3 gap and it holds identically at D.2 and D.5.
phase_b_product_verdict_paths: []          # user_facing: false
phase_d2_product_verdict_path: "n/a (user_facing: false)"
phase_d2_family_verdicts:
  - review-board/wave-1-dispatch-controls/D.2-codex-adversarial.md  # codex / adversarial / Request changes (1 P1)
  - review-board/wave-1-dispatch-controls/D.2-glm-alignment.md      # glm / alignment / Concur (0 findings)
phase_d3_canonical_verdict_path: >-
  n/a — no separate D.3 consolidation round was dispatched. D.2 produced exactly one
  finding and the two seats DISAGREED on its severity, so consolidation was performed by
  the meta-orchestrator as an explicit adjudication recorded in
  review-board/wave-1-dispatch-controls/D.2-provider-limited-record.yaml
  (severity_split), not as a dispatched D.3 artifact. The manifest declares no
  consolidation_mode: fast-path; the absence is recorded here rather than papered over.
phase_d4_fix_summary_path: review-board/wave-1-dispatch-controls/D.4-fix-summary.md
phase_d4_fix_summary_note: >-
  TWO D.4 fix passes, not one: b1aa367 closed the 15 B.1 findings, and 68b41d5 closed the
  single D.2 P1. The summary reconciles every finding from every seat in every round to
  exactly one disposition. It deliberately carries NO "Regression Coverage (EH-15-A)"
  section — see "What broke" #4.
phase_d5_verifier_output_path: review-board/wave-1-dispatch-controls/D.5-codex-verifier.md
phase_d5_verifier_output_paths:
  - review-board/wave-1-dispatch-controls/D.5-codex-verifier.md     # codex / verifier / Approve
  - review-board/wave-1-dispatch-controls/D.5-glm-verifier.md       # glm / verifier / Concur
phase_d6_final_approval_path: review-board/wave-1-dispatch-controls/final-approval.md
required_dispatch_bundles:
  # SIX bundles for three rounds, because per-seat worktree isolation gave every seat its
  # own single-entry intent + sibling result file. This is itself a #246 datapoint.
  - phase: B.1
    seat: codex/peer
    intent_path: review-board/wave-1-dispatch-controls/B.1-dispatch-intent.yaml
    result_path: review-board/wave-1-dispatch-controls/B.1-dispatch-result.yaml
    note: passes verify-family-dispatch.sh --require-complete
  - phase: B.1
    seat: glm/adversarial
    intent_path: review-board/wave-1-dispatch-controls/B.1-glm-dispatch-intent.yaml
    result_path: review-board/wave-1-dispatch-controls/B.1-glm-dispatch-result.yaml
    note: >-
      FAILS verify-family-dispatch.sh --require-complete on a SECRET-SCANNER FALSE
      POSITIVE, not on a provenance defect: a 40-character hyphenated fixture filename
      quoted in the reviewer's own prose trips HIGH_ENTROPY_TOKEN_RE. Disclosed in
      review-board/wave-1-dispatch-controls/post-board-falsification-adjudication.md as
      b1-glm-bundle-redaction-false-positive. It does not affect the lifecycle verifier,
      which routes provider_limited_fallback receipts through the in-process
      fallback-provenance check instead.
  - phase: D.2
    seat: codex/adversarial
    intent_path: review-board/wave-1-dispatch-controls/D.2-dispatch-intent.yaml
    result_path: review-board/wave-1-dispatch-controls/D.2-dispatch-result.yaml
    note: passes verify-family-dispatch.sh --require-complete
  - phase: D.2
    seat: glm/alignment
    intent_path: review-board/wave-1-dispatch-controls/D.2-glm-dispatch-intent.yaml
    result_path: review-board/wave-1-dispatch-controls/D.2-glm-dispatch-result.yaml
    note: passes verify-family-dispatch.sh --require-complete
  - phase: D.5
    seat: codex/verifier
    intent_path: review-board/wave-1-dispatch-controls/D.5-dispatch-intent.yaml
    result_path: review-board/wave-1-dispatch-controls/D.5-dispatch-result.yaml
    note: passes verify-family-dispatch.sh --require-complete
  - phase: D.5
    seat: glm/verifier
    intent_path: review-board/wave-1-dispatch-controls/D.5-glm-dispatch-intent.yaml
    result_path: review-board/wave-1-dispatch-controls/D.5-glm-dispatch-result.yaml
    note: passes verify-family-dispatch.sh --require-complete
p3_exception: null
p3_exception_note: >-
  The v1.5.1 warning-only p3_exception form is NOT used. This deliverable uses the v1.8.0
  form: manifest.provider_limited_review_exception with strict_p3_certified: false, plus
  harness_blocked_families[] with hash-bound blockage evidence.
lifecycle_claim_verifier_disposition: >-
  scripts/verify-lifecycle-claim.sh --retro is NOT claimed to pass on this retro and was
  not run as a gate. mode_label 'framework lifecycle' triggers the P3/P4 engineering
  role-set + >= 3-distinct-non-author-family checks, and that role-set was structurally
  unreachable here (see phase_b_family_verdicts_gap). Declaring a softer mode_label to
  make a verifier green would be dishonest; the gap is disclosed instead.

# v1.8.0 (Issue #10) — provider-limited fallback lifecycle disclosure.
# MANDATORY because manifest.fallback_evidence_mode != strict_p3.
# NOTE the field-name difference from the manifest: here the keys are `evidence_path` /
# `evidence_sha256`, NOT the manifest's `blockage_evidence_path` /
# `blockage_evidence_sha256`. Same file, same hash, different declared key names.
fallback_evidence_mode: provider_limited_fallback
harness_blocked_families:
  - family: gemini
    provider: google
    affected_phases: [B.1, D.2, D.5]
    blockage_category: cli_unavailable
    evidence_path: review-board/wave-1-dispatch-controls/blockage-evidence/gemini-agy-version-gated.txt
    evidence_sha256: "508b89ebadd6c8b22034ef8f23f36b60791458e3dd0546a22930e8e70915b438"
    first_observed: "2026-07-24T00:00:00Z"
    re_adjudication_owner: "Jonathan Oh"
    re_adjudication_ref: ra-gemini-agy-version-gate
    summary: >-
      AGY reports 1.0.8 against a required >= 1.1.1 certifying gate
      (scripts/_lib/agy-health.sh:12), so no dispatch could produce a certifying receipt
      regardless of retries. A standing maintainer ruling of 2026-07-17 forbids the upgrade
      ("Not upgrading AGY. Approved to move forward, as long as Codex and GLM concur."),
      reaffirmed 2026-07-18 and hardened 2026-07-23. No valid >= 1.1.1 build exists locally.
      No substitute seat was used: codex and glm each held their own seats in all three
      rounds and neither stood in for gemini. This is the SOLE reason the lifecycle runs
      under provider-limited fallback; no other family was blocked in any round.
re_adjudication_queue_open_items:
  - id: ra-gemini-agy-version-gate
    status: pending
    priority: blocking
    owner: "Jonathan Oh"
    blocked_family_ref: gemini
    artifact_under_judgment: review-board/wave-1-dispatch-controls/D.5-codex-verifier.md
    rerun_trigger: "AGY >= 1.1.1 provisioned (genuine build, not the local #198-buggy 1.1.0)"
    reason: >-
      The gemini/AGY certifying seat was never filled in any round, so strict-P3's
      >= 3-distinct-non-author-family quorum was never reached and the terminal D.5
      concurrence rests on two families only. It matters more than usual here: this
      deliverable ships the controls that govern LATER certification waves, and BOTH
      terminal seats explicitly conditioned their acceptance of the residual trust
      boundaries on this lane not being a certifying one.
  - id: ra-246-parent-owned-wave-open
    status: pending
    priority: high
    owner: "Jonathan Oh"
    blocked_family_ref: gemini
    artifact_under_judgment: review-board/wave-1-dispatch-controls/D.4-fix-summary.md
    rerun_trigger: >-
      "#246 steps i-iv implemented (parent-owned dispatcher + cross-worktree ledger
      transport + pre-flight before the first provider call), OR a maintainer ruling that
      per-seat isolation is relaxed"
    reason: >-
      #246's parent-owned dispatch-wave construction is UNIMPLEMENTED and this deliverable
      does not close it. This lane's OWN board is a live instance of the gap: all three
      rounds provably overlapped, but no dispatch_batch_id was recorded and no parent
      ledger exists, so the overlap had to be established by hand-comparing wrapper
      timestamps rather than by verify-dispatch-wave.sh — the primitive this lane ships.
re_adjudication_queue_closed_items: []
upgrade_path: |
  To upgrade this evidence from provider-limited fallback to strict-P3, all of the
  following must happen — none of it can be done from the artifacts already on disk.
  Items 1-3 are the same shape as any provider-limited lane; items 4-6 are specific to
  THIS deliverable and are non-negotiable because both terminal seats named them.

  1. Provision a GENUINE Antigravity build at >= 1.1.1. The highest build on this host is
     1.1.0, the #198-buggy build deliberately replaced by the 1.0.8 wrapper; it does NOT
     satisfy the certifying gate and must not be used to fake one. The standing maintainer
     no-AGY-upgrade ruling of 2026-07-17 must also be reversed by the maintainer, since it
     currently forbids the upgrade outright.
  2. Re-pin a FRESH immutable review target. The board's evidence is bound to 31a5417
     (B.1), 45acba3 (D.2) and 39b68a0 (D.5). Any replay reviews a new head, so a new SHA
     must be cut and recorded before dispatch.
  3. Replay the Gemini seat across ALL THREE phases — B.1, D.2, D.5 — so a third distinct
     non-author family holds a real seat in every round rather than in the terminal round
     only. Note the reflexive constraint: because of this lane's own fix, each of those
     dispatches must now name a governing breaker manifest or the wrapper refuses.
  4. Close `no-tamper-evidence-over-review_rounds`. A signature or hash chain over
     review_rounds is required. The post-board falsification pass REPRODUCED the surviving
     defeat: setting one round's `preserved_blocker_ids` to `[]` flips
     verify-circuit-breaker.sh from exit 3 to exit 0 with "treadmill clear". Both D.2 seats
     predicted exactly this and both D.5 seats called it a blocker under a certifying gate.
  5. Close the `manifest-integrity-boundary`. The gate must bind the named governing
     manifest to THIS deliverable and its durable review history, strongly enough to reject
     an empty, substituted, truncated or fabricated history. codex's terminal words: "The
     current fix closes silent omission; it does not establish trustworthy history."
  6. Close `no-signed-or-anchored-time-source` and `unsigned-free-form-override-attribution`,
     and register `examples/circuit-breaker-bound-fixture.sh` and
     `examples/dispatch-wave-fixture.sh` in the `eh15a_regression_fixtures` array in
     scripts/verify-all.sh so the D.4 fix summary can carry a real EH-15-A section (see
     "What broke" #4).
  7. Re-run `bash scripts/verify-lifecycle.sh manifests/wave-1-dispatch-controls.yaml
     --mode strict-p3` and require exit 0 with status=strict_p3_review_complete. Until that
     command exits 0, certification stays HELD and the D.6 certification statement stays the
     provider-limited fallback one.

  What would NOT count: a same-provider model variant standing in for gemini; a
  cross-family substitute seat with no authorization back-link; the local 1.1.0 AGY build;
  the orchestrator's own post-board falsification pass counted as a third family;
  hand-authored verdicts; or re-labelling the existing two-family evidence.

# v1.9.0 (Issues #10 + #11) — adopter-retro backlog hardening.
cross_repo_dependencies: []        # none; the delta is entirely in-repo
merge_authority: recommendation_only
historical_receipt_gaps: []        # no pre-receipt-era artifacts are cited by this deliverable
gate_only_invariants: []           # every D.6 row is reproducible outside the gate
convergence_metrics:
  - cluster: "the #228 pre-spend bound, raised at B.1 and again at D.2"
    count: 2
    families: [codex, glm]
    detail: >-
      The ONLY finding cluster that recurred across rounds. At B.1 both families
      independently said the budget was not on the provider dispatch path at all. The
      author integrated a gate; at D.2 codex found the gate was OPTIONAL and reproduced a
      bypass, so the same underlying requirement — "the bound must actually bind" — was
      filed twice against two different implementations of it. It converged at D.5 with
      zero findings. No convergence claim is made from a two-family board.
  - cluster: "#246 parent-owned wave, raised at B.1 by both families and never discharged"
    count: 1
    families: [codex, glm]
    detail: >-
      Raised once by each family at B.1, re-affirmed as OPEN at D.2 by both, and confirmed
      unclosed at D.5 by both. It is not a recurrence — it is a single finding the lane
      deliberately did not close.

# v1.10.3 (PR #160 adopter-retro remediation).
authorship:
  deliverable_author_families: [claude]
  structural_orchestrator_families: [claude]
actual_executed_family_notes:
  - >-
    D.6 (review-board/wave-1-dispatch-controls/final-approval.md), the D.4 fix summary,
    the three *-provider-limited-record.yaml dispatch records, the post-board falsification
    request/adjudication pair and this retrospective were all authored by the claude family
    — the same family that authored the implementation. Orchestrator-authored artifacts
    never discharge a review seat and never count toward strict-P3; they are recorded as an
    executor-vs-author break point, not as review evidence.
  - >-
    The meta-orchestrator occupied no review seat. It dispatched the board and adjudicated
    the D.2 severity split in a dispatcher/consolidator role; dispatching a review is not
    occupying the review seat, and the adjudication chose between two SEATS' calls rather
    than substituting a verdict of its own.
  - >-
    The glm seats carry evidence_cap: static-inspection with evidence_trust_tier:
    attested-third-party (route attestation profile neuralwatt-opencode-glm-5-2-v1). The
    codex seats carry evidence_cap: direct-run. No seat's cap was rounded up. Note that the
    static-inspection glm seats nonetheless EXECUTED verifiers and fixtures in their own
    worktrees at D.2 and D.5; the cap describes the evidence class the wrapper attests, not
    the reviewer's effort.
  - >-
    The post-board advisory falsification pass was run by the ORCHESTRATOR ITSELF with no
    provider dispatch and no external family. It adds a third set of hands, not a third
    family, and is explicitly not counted toward quorum.
post_d6_change_disposition: n/a
```

## Context (2 sentences)

Lane B bounded the review circuit breaker (#228) and tried to make
dispatch-wave concurrency provable rather than merely declared (#246), in a
48-file, +3730/−61 cumulative delta across three lane commits. It was
reviewed by an ADVISORY provider-limited board across B.1 → D.2 → D.5 with
two route-ready non-author families (codex, glm) in per-seat isolated
worktrees; the third required family was structurally unavailable in every
round, so certification is HELD, strict-P3 is not certified, #228 is closable
after merge and #246 remains OPEN.

## Metrics

- **Phases executed:** A → implementation → C (smoke) → B.1 → D.4 → D.2 →
  D.4 → D.5 → D.6 → E. No B.2, no B.3; no dispatched D.3 (the D.2
  consolidation was an explicit orchestrator adjudication of a severity
  split — see the backing block).
- **Review rounds:** 3 of 3 against a hard ceiling of 3. No Round 4.
- **Countable verdicts per round:** B.1 2 of 3; D.2 2 of 3; D.5 2 of 3.
- **Distinct non-author families ever seated:** 2 (codex, glm) against a
  strict-P3 floor of 3. Max quorum achieved: 2. Status: structurally
  infeasible.
- **Dispatch attempts:** 6 across 6 completed seats, all exit 0, all with
  receipts. Zero 429s, zero harness blocks, zero retries. Every seat ran in
  its own detached worktree, which is why there are 6 dispatch bundles for
  3 rounds.
- **Halts:** 0.
- **Findings raised:** 16 total — 5 P1 + 5 P2 + 3 P3 at B.1 (across two
  seats, 15 in total), 1 P1 at D.2, 0 at D.5. Preserved at terminal: 0.
  Deliberately left OPEN: 1 (#246 parent-owned wave). Retracted by their own
  filer: 2 (codex's "any per-tuple reset is illegitimate" framing; glm's
  "override accumulates on every run" framing).
- **Verdict flow:** B.1 `Request changes` / `Request changes` → D.2 `Request
  changes` / `Concur` → D.5 `Approve` / `Concur`.
- **Severity disagreements between seats:** 1, at D.2, resolved against the
  concurring seat and later conceded by it on the record.
- **Fix loops:** 2 formal D.4 passes (`b1aa367`, `68b41d5`), 1 D.4 fix-summary
  artifact reconciling all 16 findings.
- **Test surface:** two new fixture drivers — 31 named assertions in
  `examples/circuit-breaker-bound-fixture.sh` (16 fixture manifests) and 22 in
  `examples/dispatch-wave-fixture.sh` (16 fixture ledgers) — plus 13 existing
  fixture dispatch sites migrated onto a live governing breaker manifest.
- **Real defects caught pre-merge:** 3, none by the author — (1) the #228
  budget was not on the dispatch path at all, (2) the gate was optional once
  it was on the path, (3) the concurrency proof trusted the timestamps it was
  meant to verify. All three were found by the board.
- **Post-board falsification pass:** 12 local probes, 0 new blockers, 2
  findings (1 confirming a disclosed residual is real, 1 new secret-scanner
  false positive).
- **Final-approval gate outcome:** PASSED — 28 rows, all `PASSED`, no
  `static-inspection` and no `not-run` evidence.

## What worked (with evidence)

1. **The board found the defect the author could not see, twice, and the
   second time it was the author's own fix.** At B.1 both families
   independently reported that #228's budget had zero integration with the
   provider dispatch path. The author integrated a gate. At D.2 codex found
   that the gate was *optional* — and reproduced the bypass **through Lane
   B's own #246 fixture**, whose `run_auto_dispatch` passed `--phase B.1
   --round 1` with no manifest flag, executed the provider, and wrote
   receipts. A control that its own test suite routinely bypassed is the
   cleanest possible demonstration that "integrated" is not "enforced".

2. **A severity split was resolved by argument and then conceded on the
   record.** glm rated the ungated default P2 ("the real dispatch path
   supplies `--manifest`"); codex rated it P1 with a runnable bypass; the
   meta-orchestrator sided with codex; and at D.5 glm wrote *"my D.2 call was
   too lenient… P1 was the correct severity and the meta-orchestrator was
   right to require the fix."* This is the single most valuable artifact the
   board produced, because it is a reviewer overruling its own prior
   position with a stated reason — evidence that the seats were reasoning
   rather than rubber-stamping. It is preserved verbatim in
   `D.2-provider-limited-record.yaml`, `D.5-provider-limited-record.yaml`,
   `route-readiness.yaml` and the D.4 fix summary.

3. **The fix immediately constrained its own author.** Once a governing
   breaker manifest became mandatory for any dispatch declaring `--phase`,
   the D.5 board round could only be dispatched by supplying
   `--circuit-breaker-manifest`. The first thing the new control governed was
   the orchestrator that shipped it. That is the strongest available signal
   that the control is on the real path rather than a side path.

4. **Per-seat worktree isolation eliminated a hazard Lane A actually hit.**
   Lane A recorded that at D.2 its concurrent direct-run seat left `if false
   &&` mutation debris in the shared worktree, which its concurrent
   static-inspection seat then observed. Here each seat owned a private
   detached worktree pinned to the reviewed target, so the direct-run codex
   seat's scratch mutations were structurally invisible to the concurrent glm
   seat. Cross-seat interference was not mitigated; it was made impossible.

5. **Both filers retracted an overstated claim of their own.** codex
   withdrew "any per-tuple reset is illegitimate" after seeing that a
   converged phase boundary is legitimately a different review; glm withdrew
   "the override accumulates on every run" after restoring the
   pre-correction verifier and observing a stateless fixed `+2` grant on two
   consecutive runs. Both retractions narrowed the finding to the part that
   was real, and both are recorded as retractions rather than quietly
   absorbed into the fix.

6. **The provider-limited fallback lifecycle verifier passed on the first
   run**, exit 0 with `status=provider_limited_fallback_complete`, because
   Lane A had already paid for the schema lessons (family-vendor-class
   `provider:`, `strict_p3_certified` instead of a root `strict_p3_claim`,
   the seven-key exception block, the caveat-text regex pair). Reusing a
   verified-passing sibling manifest as the template converted a
   multi-iteration correction loop into a single run.

7. **The post-board falsification pass earned its keep in an unexpected
   way.** Ten tamper probes against this deliverable's own closeout evidence
   all failed closed (flipped certification boolean, corrupted artifact hash,
   wrong or missing blockage evidence, deleted seat, double-category
   receipt), and `--mode strict-p3` mechanically refuses the manifest. It
   also produced one genuinely new finding no seat had raised: the B.1 glm
   dispatch bundle fails `verify-family-dispatch.sh` on a secret-scanner
   false positive over a benign hyphenated fixture filename.

## What broke (with evidence)

1. **This lane could not prove the concurrency of its own board — using the
   verifier it shipped.** All three rounds provably overlapped (B.1 4m49s,
   D.2 4m19s, D.5 3m36s with glm nested inside codex), but every overlap was
   established by hand-comparing wrapper-owned timestamps, exactly the
   "label-only" method `verify-dispatch-wave.sh` exists to replace. No
   receipt carries a `dispatch_batch_id`; no parent-authored ledger exists;
   `verify-lifecycle.sh` emitted `F37-info` for all three phases. The cause
   is structural and is the same thing #246 leaves open: under per-seat
   isolation each receipt lives inside its own seat's adopter root, and the
   cross-worktree transport a parent would need is step ii of the
   unimplemented mechanism. **The lane's own board is the best available
   evidence that #246 is not closed.**

2. **Per-seat isolation and the wrapper's intent-sibling rule fragmented the
   evidence, and normalization had to invent names.** Six seats produced six
   same-basename `<phase>-dispatch-{intent,result}.yaml` pairs in six
   worktrees. The normalization pass that ran before this closeout copied
   only the codex bundles under the canonical names and left the glm bundles
   behind; this closeout had to retrieve them and name them
   `<phase>-glm-dispatch-*.yaml` so six receipts could each cite a real,
   hash-matching result entry. That is a naming convention created under
   pressure at closeout time, not a designed one — and the receipt inventory
   would have been unverifiable without it, because
   `verify-lifecycle.sh` requires every fallback receipt to hash-match an
   entry in the result file it names.

3. **The closeout brief contradicted the wrapper evidence, and the wrapper
   evidence won.** The brief for this closeout stated that B.1's seats did
   not overlap and that concurrency was not claimed at B.1. The wrapper-owned
   timestamps show B.1 overlapped like every other round; the "~51 minutes
   apart" fact belongs to Lane A's B.1. Recorded as
   `correction_to_orchestrator_brief` in `B.1-provider-limited-record.yaml`
   and `route-readiness.yaml`. Cross-lane prompt reuse is efficient and it
   silently imports the other lane's facts.

4. **The D.4 fix summary cannot carry an EH-15-A regression section, and the
   reason is a registry coupling.** Every fix is covered by a runnable
   fixture, and both drivers are wired into `scripts/verify-all.sh`'s general
   fixture surface — but not into the `eh15a_regression_fixtures` array that
   `verify-fix-summary-regressions.sh` consults. Registering them means
   editing a script that is itself part of this lane's reviewed delta, after
   the terminal round, with no review of that edit. The non-code escape hatch
   is unavailable because the D.4 commits touch code. So the section is
   omitted and the omission is disclosed: the no-argument content-first scan
   skips this summary, and `verify-d6-gate.sh` requires an EH-15-A row only
   under `--strict-p3`, which this deliverable cannot run. A lane whose own
   delta includes `verify-all.sh` is structurally unable to complete its own
   regression-coverage registration without an unreviewed post-terminal edit.

5. **A falsification probe silently did nothing and would have reported the
   opposite of the truth.** The first attempt to flip
   `provider_limited_review_exception.strict_p3_certified` to `true` used a
   `sed` pattern assuming four-space indentation where the manifest uses two.
   The mutation did not apply, the verifier exited 0 on an unmodified file,
   and the honest-looking conclusion would have been "the guard is not
   load-bearing." It was caught only by diffing the mutated copy against the
   original before quoting the exit code. Recorded as
   `falsification-probe-vacuity-self-catch`. This is the same class of defect
   the board spent three rounds attacking — a check that cannot fail is
   worthless — appearing inside the verification of the verification.

6. **The boundary scanner on falsification artifacts rejects a filename that
   exists in the repo.** `verify-falsification-loop.sh` refuses any
   authority vocabulary in its artifacts, and one of the dispatch-wave
   fixture filenames contains a banned token. The adjudication that reports a
   secret-scanner substring false positive was itself blocked by an
   authority-scanner substring false positive, and had to describe the
   filename instead of naming it. Two independent over-broad substring
   matchers, one of them triggered while documenting the other.

7. **Three residuals are conceded rather than fixed, and both terminal seats
   said they are blockers under a certifying gate.** No tamper-evidence over
   `review_rounds` (the post-board pass reproduced the one-field defeat: exit
   3 → exit 0), no signed or anchored time source, unsigned free-form
   override attribution, plus the manifest-integrity boundary and a parent
   window wider than reality. The repo has no signing substrate, so these
   cannot be closed inside this lane. They are now the explicit price of any
   future strict-P3 wave governed by these controls.

## Surprises

- **The most useful artifact the board produced was a reviewer changing its
  mind.** The severity split was not noise to be averaged away; it was the
  mechanism. A 2-family board with a disagreement produced a stronger
  outcome than a 2-family board with unanimous concurrence would have, and
  the value came from the losing seat writing down *why* it had been wrong.
- **A control's credibility test was whether it inconvenienced its author.**
  The moment the mandatory-manifest gate started refusing the
  orchestrator's own D.5 dispatch was more convincing than any fixture.
- **The lane documenting a gap became an instance of it.** #246's whole
  subject is that a wave cannot prove its own concurrency without a parent;
  this board could not prove its own concurrency, for precisely the reason
  the issue names.
- **Making seats safer made the evidence harder to assemble.** Per-seat
  isolation removed cross-seat interference and simultaneously destroyed the
  single-intent, single-result shape every downstream verifier expects.
  Safety and verifiability traded against each other, and nothing in the
  framework flagged the trade.

## Framework learnings (v1.3+ — 7 subsections, required)

### 1. Token-fill friction

`GATE_PREREQUISITES[]` filled cleanly from the manifest. Two frictions
repeat Lane A's: Template 07's category table requires a `cardinality`
prerequisite while the manifest declares no `cardinality_assertions[]`
block, so the D.6 author invents cardinality rows with no token to source
them from; and Template 08's backing block still has no token for
per-seat-fragmented dispatch bundles — `required_dispatch_bundles[]` assumes
one bundle per phase, so a six-bundle three-round board has to add a `seat:`
key the token does not define. No missing token in `tokens.md` blocked the
run.

### 2. Template gaps

Template 07 still has no fallback-mode worked example for the gate table
itself, so the author must infer which strict-mode rows to OMIT (here: the
strict-P3 receipts row, the v2.1.0 advisory-falsification row as a
*strict-P3* row, and any B.1-glm dispatch-bundle row). Getting any of them
wrong fails the gate, and `--strict-p3` has no fallback branch. Template 14
assumes ONE D.4 pass; a board that spends all three rounds has two or more
fix passes and the template offers no structure for "which pass closed which
finding" — that table had to be invented. Template 08's `mode_label` enum
still has no value for "framework lifecycle, provider-limited board".

### 3. Multi-family dispatch friction

- **codex** (codex-cli 0.144.6, resolved model `gpt-5.6-sol`, direct-run):
  three seats, three clean exits, 4m29s–4m58s elapsed against a 900s bound.
  No 429s, unlike Lane A. Direct-run seats executed real verifiers and
  mutation tests in their own worktrees.
- **glm** (opencode 1.18.4 → neuralwatt `glm-5.2`, static-inspection,
  `evidence_trust_tier: attested-third-party`): three seats, three clean
  exits, 3m36s–5m58s, each with a route-attestation live probe recorded. The
  `static-inspection` cap understates what these seats did — at D.2 the glm
  seat restored the pre-correction verifier and ran four defeat vectors — but
  the cap is the wrapper's attestation class and was not rounded up.
- **gemini** (agy 1.0.8): not dispatched in any round; version-gated below
  1.1.1 under a standing maintainer no-upgrade ruling. Hash-bound blockage
  evidence recorded.
- **Per-seat isolation friction:** six worktrees had to be created, pinned,
  and later reconciled, and the wrapper's repo-boundary containment means no
  seat can read another's evidence. That is the correct security property and
  it is also the thing that makes a parent-owned wave undeliverable today.

### 4. Verify-script accuracy

- `verify-lifecycle.sh --mode provider-limited-fallback` was accurate and
  first-run green, and its `F37-info` lines were honest rather than
  cosmetic — they named exactly the attestation gap this lane leaves open.
- `verify-lifecycle.sh --mode strict-p3` correctly refuses this manifest
  (exit 1, `status=manifest_valid`), so the hold on certification is
  mechanical, not merely asserted in prose.
- Its hash bindings are genuinely load-bearing: seven independent tamper
  probes each produced a specific named diagnostic
  (`hash-mismatch`, `dispatch-artifact-hash-mismatch`,
  `fallback-disclosure-hash-mismatch`, `blocked-family-evidence-missing`,
  `missing-receipt`, `multi-category`, and the literal-false guard on
  `strict_p3_certified`).
- `verify-family-dispatch.sh` produced one false positive (the
  hyphenated-filename entropy match) and it is the only place in the whole
  closeout where a verifier is wrong rather than inconvenient.
- `verify-falsification-loop.sh` is correct in intent and over-broad in
  matching: it rejected a repo filename as an authority claim.

### 5. Manifest / schema ergonomics

The root-level `strict_p3_claim` rejection and the
`provider_limited_review_exception.strict_p3_certified` substitution are
still unintuitive and still need a manifest comment to explain. The
manifest-vs-retro field-name split for the same blockage evidence
(`blockage_evidence_path`/`blockage_evidence_sha256` vs
`evidence_path`/`evidence_sha256`) is a pure transcription trap with no
semantic content. `re_adjudication_queue[]` requires a
`blocked_family_ref`, which forced the #246 evidence-debt item to point at
`gemini` — the honest link (the missing third family is why this evidence
stays advisory) but a strained one for an item that is really about
unimplemented code.

### 6. Concrete v(N+1) recommendations (ranked)

1. **Target: `verify-lifecycle.sh` + the receipt schema. Change:** allow a
   receipt to declare a `seat_dispatch_bundle` rather than assuming one
   intent/result pair per phase, so per-seat-isolated boards do not need an
   ad-hoc filename convention invented at closeout.
2. **Target: `scripts/_lib/route_redaction.py`. Change:** exempt tokens that
   resolve to an existing repo path from `HIGH_ENTROPY_TOKEN_RE`, or plumb
   `allowed_high_entropy_tokens` through the board-artifact scan. Closes the
   `b1-glm-bundle-redaction-false-positive` class.
3. **Target: `scripts/_lib/falsification_authority.py`. Change:** exempt
   backticked code spans and tokens that resolve to repo paths, so an
   adjudication can name a fixture file.
4. **Target: `scripts/verify-all.sh` + `verify-fix-summary-regressions.sh`.
   Change:** let a manifest's `smoke_checks[]` fixtures count as registered
   EH-15-A coverage, so a lane whose delta includes `verify-all.sh` is not
   forced into an unreviewed post-terminal edit to complete its own
   regression registration.
5. **Target: Template 07. Change:** add a fallback-mode gate-table worked
   example naming the rows that MUST be omitted. Third consecutive lane to
   ask for this.
6. **Target: Template 14. Change:** add a multi-pass D.4 structure (per-pass
   fix table + a per-finding disposition vocabulary including RETRACTED BY
   THE FILER, which occurred twice here).
7. **Target: Template 08 `mode_label` enum. Change:** add
   `framework lifecycle (provider-limited)` so an honest fallback retro is
   not forced to choose between a failing claim and a dishonest label.
8. **Target: the orchestrator kickoff convention. Change:** require that
   cross-lane prompt reuse re-derive per-round facts from the wrapper
   evidence rather than inheriting them, since this closeout's brief imported
   Lane A's B.1 concurrency fact.

### 7. Parallel-execution friction (v1.3+)

Every round ran its two seats concurrently and every round's overlap is
recomputable from wrapper timestamps — and none of it is *attested*, because
no parent allocated a shared `dispatch_batch_id` and no parent ledger exists.
The framework's own F37 attestation contract (share one
`dispatch_batch_id`, or carry `sequential_dispatch_caveat`) is unsatisfiable
under per-seat isolation without the #246 parent, so the informational
`F37-info` line is the correct output and there is nothing honest to do about
it inside this lane. Separately, `verify-all.sh` is timing-flaky on this host
under load; see the D.6 gate's row-3 flake disclosure.

## Recommended framework updates

Items 1–4 in the ranked list above are defect fixes in shared libraries and
verifiers, and each has a reproduced failure or false positive attached.
Items 5–8 are documentation and convention changes. None of them are made in
this lane: the delta is frozen at `68b41d5`, the board has spent its three
rounds, and every one of these paths is either outside
`scope.allowed_paths` or inside the reviewed delta.

## Recommended manifest inheritance

A future provider-limited lane should inherit from
`manifests/wave-1-dispatch-controls.yaml`:

- `fallback_evidence_mode: provider_limited_fallback` with a complete
  seven-key `provider_limited_review_exception` and a `caveat_text` that
  names the blocked family, the version gate, and the non-portability of the
  terminal verdicts to a certifying context.
- `harness_blocked_families[]` with hash-bound evidence, and a
  `re_adjudication_queue[]` that carries **evidence debt as well as
  provider blockage** — the `ra-246-parent-owned-wave-open` item is the new
  pattern here.
- `advisory_falsification.post_board` pointing at a request/adjudication
  pair whose provenance section states plainly whether an external round was
  run. A self-run pass is worth recording and must never be counted as a
  family.
- `merge_authority.mode: recommendation_only`.

## Post-board corrections (maintainer falsification pass, 2026-07-26) — NOT a Round 4

This is the most consequential entry in this retro, and it is a **negative**
result about the board this retro retrospects.

After the board closed at head `6b9dceb`, a **maintainer-run falsification
review** of PR #259 returned *Request changes* with two reproducible P1s and two
P2s. **No Round 4 was run**: no provider was dispatched, no seat was occupied,
no review round was opened; `round_4_run: false` and the round ceiling of 3 both
still hold. The implementation orchestrator discharged the findings directly.
Certification remains **HELD** and strict-P3 is still not claimed. Full record:
`review-board/wave-1-dispatch-controls/D.4-fix-summary.md` §9, and D.6 rows
30–34.

- **P1-A — the #228 governing manifest was not identity-bound.** Any readable
  `--circuit-breaker-manifest` was accepted: its identity was never compared to
  the dispatched deliverable and its `review_rounds` were never reconciled
  against durable history. The maintainer reproduced spend authorized by an
  *unrelated but entirely truthful* manifest while the deliverable's own history
  was exhausted. Now bound on manifest `id` ↔ intent `deliverable_id` ↔ receipt
  inventory, with `review_rounds` reconciled against the append-only receipt
  history — four must-fire fixtures, each with dual-marker proof of no provider
  call and no local execution of the binary.
- **P1-B — one receipt could certify two seats** in #246's own verifier, via
  set-membership reconciliation plus a silently-overwriting `by_cap[cap] = c`.
  Now an exact one-to-one match including role, family and both timestamps.
- **P2-A — the governed budget report did not exist.** The successful verifier
  output was captured and then discarded; only `CB-GATE=passed` was printed. Now
  a mandatory `CB-BUDGET` + `CB-REPORT` pair carrying used/limit counters,
  blocker count, target SHA and next action.
- **P2-B — D.6 branch hygiene was vacuous** (a bare `git diff --check`, which
  passes on any clean checkout). Now ranged over the committed base-to-head span,
  with the hash-bound archival captures exempted rather than rewritten.

**The learning, stated bluntly.** Three rounds of a two-family board, four
seats and a D.6 gate all passed over P1-A and P1-B, and the D.4 summary recorded
#228 as closable on the strength of "both terminal seats probed for a bypass and
found none." A maintainer found one in a single pass. Two lessons, both about
*how* the board reasoned rather than how hard it worked:

1. **An accepted residual was never re-tested as an attack.** The board accepted
   `manifest-integrity-boundary` on the argument that a history-less manifest is
   "a visible, attributable lie", and that a deliverable-to-manifest binding was
   architecturally unavailable and would block legitimate first dispatches. Both
   halves were wrong and neither was tested: the binding was buildable in one
   pass, and first dispatches are not blocked by it (round 1 against an empty
   history is explicitly permitted). When a residual's justification is an
   architectural-impossibility claim, that claim is itself falsifiable and should
   be attacked, not minuted.
2. **Both P1s lived in reconciliation code that no fixture attacked
   adversarially.** Every fixture asserted that honest inputs pass and that the
   *headline* dishonest input fires. Neither corpus contained a **duplicate**, a
   **wrong-identity**, or an **under-reporting** input — the three shapes
   laundering actually takes. A must-fire corpus containing only the failure mode
   named in the issue title will miss the failure mode sharing its plumbing.

Two process notes worth carrying forward: the corpora *were* strong enough to
prove the fixes non-vacuously once the right cases existed (every new guard was
neutered, watched to fail, and restored), and the cooperating-branch trap this
lane already hit once recurred exactly as predicted — neutering the
`manifest-identity-absent` branch alone left exit 3 intact with the *wrong*
token, which only the per-case token assertions caught.

## Round-2 post-board corrections (maintainer falsification RE-REVIEW, 2026-07-26) — STILL NOT a Round 4

The maintainer re-ran the falsification review against `d1cc7bd` — the head that
carried the corrections in the previous section — and returned **Request changes
/ do not merge** with **three P1s still open**, each reproduced with the
provider-free fake CLI. `Closes #228` was withdrawn a second time. No provider
was dispatched, no seat occupied, no round opened; the ceiling of 3 holds and
`round_4_run: false` is unchanged. Certification stays **HELD**.

**The lesson, stated without softening.** The first post-board pass fixed the
*identity* of the governing manifest and stopped there. It left two things the
maintainer went straight to:

1. **A bound that reads caller-chosen evidence is not a bound.** The gate
   reconciled the receipt inventory named by the current `--append-receipt`. The
   attack needed no forgery, no manifest edit and no privilege: name a fresh file
   and the same round replays forever. This is the *third* variant of one mistake
   in this lane — D.2 found a bound a caller could decline by omitting a flag,
   round-1 P1-A found a bound that accepted any file, and round 2 found a bound
   whose *history* the caller supplies. The generalisation now recorded for later
   waves: **for every input a guard reads, ask who chooses it.** Identity, path
   and content are three separate questions and fixing one does not fix the
   others. The fix anchors on a path derived from artifacts already identity-bound
   (the intent directory plus the proved deliverable id), so there is nothing left
   for a flag to choose.
2. **Success-only evidence cannot bound failure.** The attempt budget was
   computed from receipts, which exist only when a dispatch SUCCEEDS. Three
   failed dispatches therefore cost nothing, which is the exact case #228 names
   ("failed, aborted and no-verdict attempts"). The fix inverts the ordering: the
   attempt is claimed BEFORE the provider is called, so it is durable regardless
   of what happens next, and a claim with no completion counts as consumed. Where
   a guard's evidence is written matters as much as what it says.

A third finding was the same failure mode inside #246's verifier: the
one-to-one receipt reconciliation added in the previous pass compared
`role`/`family`/`started_at`/`ended_at` **only when both sides were present**, so
a receipt reduced to its capture id agreed with everything and certified a seat
and its overlap window. Writing "exact" in a comment does not make a comparison
exact; **absence is not agreement** and the fix requires the fields to be present
and parseable before comparing them.

**What the corpus taught about corpus design.** The reviewer required each of the
four omitted fields to have its OWN must-refuse fixture rather than one
four-field stub, and that requirement immediately paid for itself: dropping only
`role` from the completeness tuple fails exactly one case, which a
four-fields-at-once corpus would have passed. A single fixture for a
conjunctive guard tests the conjunction, not the terms.

**Non-vacuity discipline held.** Every round-2 guard was neutered, watched to
fail on its own token, and restored — 10 assertions for the round floor, 3 for
the durable-attempt bound, 7 for receipt completeness. Token-level assertions
again earned their keep.

**One out-of-scope item became load-bearing and was fixed truthfully.** The
deliverable manifest declared no `review_rounds` while its own receipt inventory
held six receipts. Harmless before; after binding the manifest-declared canonical
inventory, all six seats would have tripped the under-report guard. The rounds
the board actually ran were recorded rather than the guard relaxed — which is the
same call the previous pass made when `history-divergence` found a real defect in
`model-routing-strict-p3-attestation-fixture.py`.

**What is still not fixed, and is not claimed to be.** Deleting the canonical
spend ledger and the committed inventory from the working tree still lowers the
bound; it is visible, attributable evidence destruction rather than a silent
path-choice, and the manifest's own `review_rounds` survive it. A kill between
the provider returning and the outcome stamp leaves the row counted as an attempt
but not as a completed round. `review_rounds` remain unsigned.

## Round-3 post-board corrections (maintainer instruction, 2026-07-26) — STILL NOT a Round 4

The maintainer reviewed head `58fb0a2` — the head carrying the round-2
corrections — and gave explicit, prescriptive instructions rather than opening a
board round: **do not merge, two P1 defects remain.** No provider was dispatched,
no seat occupied, no round opened. Ceiling 3 and `round_4_run: false` unchanged.
Certification stays **HELD**, `strict_p3_core` untouched,
`reviewer_overrule_record` and `board_outcome: HELD` intact, #228 still the only
closing issue and #246 still referenced-not-closed.

**STEP 0 — integrate before correcting.** Lane A (PR #258) merged, so
`origin/main` advanced to `a34be9e`. Lane B was brought forward with **`git merge`
and never a rebase**, so all seven prior lane SHAs remain ancestors. The single
conflict was `.gitattributes`, where both lanes had independently added the same
`reviewed-input-*.diff` whitespace exemption. It was resolved by **preserving both
sides**: the two lanes had written identical pattern lines and differed only in
rationale, so the union of required patterns is exactly those lines and both
rationale blocks are kept, labelled by lane. The lesson generalizes — when two
lanes converge on the same fix, the merge resolution is the union of the
*requirements*, and each lane's rationale is separately load-bearing because each
names a different receipt field and board row.

**The two defects, and why the round-2 fix looked sound and was not.**

1. **The "canonical" ledger was anchored on a caller-selected path.** Round 2
   derived it from `dirname(--intent-file)` and defended that in its own commit
   message as un-partitionable because "relocating it means relocating the whole
   dispatch bundle." That sentence was the defect. Relocating the bundle is one
   `cp`; the copy is still a valid intent, B1/B2 still pass because they compare
   ids and not paths, and the original bundle stays in place so nothing looks
   moved. **The general lesson: "derived, not argued" is not a property of a path
   until you can name every input it derives FROM.** The fix reduced the inputs to
   two — the adopter root and the bound deliverable id — and the function
   signature is now the proof, because there is no parameter an evidence path
   could arrive through.
2. **A lock acquired after the decision is not a lock.** Round 2 took the ledger
   lock at write time, ~2300 lines after the budget had been evaluated, and read
   as safe because a lock was visibly present. Two concurrent same-seat callers
   both cleared `attempt_budget: 1`. **The general lesson: the unit that needs the
   lock is the read-decide-write triple, not the write.** The gate now takes the
   lock before it reads any authoritative history and still holds it when the
   pre-spend claim is durably written; the same lock was added to outcome
   finalization, which had been losing one of two concurrent stamps outright.

**Determinism in concurrency fixtures had to be designed, not hoped for.** The
race case parks both invocations on a READY/GO barrier so they enter the gate
together, and it runs the race three times over fresh repos. That third point is
the one worth keeping: under the neutered build, iterations 1 and 3 double-spent
but iteration 2 happened to serialize and would have passed on its own. A single
iteration of a concurrency test is not a test. The finalization case makes its
window deterministic a different way — it pads the ledger with 200 filler rows so
the read-modify-write is long enough that an unlocked writer reliably loses a
stamp.

**Non-vacuity discipline held, and restoration was proved by hash.** Each of the
three guards was neutered, watched to fail on its own token and observable
side-effect, and restored — and this round the restoration was verified by sha256
byte-identity against the pre-neuter file rather than by inspection, because three
separate neuter/restore cycles across two files is exactly where an eyeballed
revert goes wrong.

**Making the ledger repository-anchored exposed three fixtures relying on the
defect.** Their per-case isolation had been free: the ledger followed the per-case
intent directory, so every case started clean. That *was* the partitioning bug.
They now clear their own scratch ledger explicitly through
`_fixture_lib.reset_fixture_cb_ledger`, verified by running each twice in a row.
Two calls worth stating: the reset lives in the harness and behind no production
flag or environment variable, so the gate has no opt-out; and
`.llm-dev/circuit-breaker/` is deliberately **not** gitignored, because a real
deliverable's ledger is committable durable evidence and gitignoring it would
reset every budget on a fresh clone — the original defect wearing a different hat.

**A consequence was accepted rather than hidden.** Closing the transaction above
the local capability probe means the pre-spend claim now precedes every later
usage check, so a dispatch that dies on (say) a `--result-file` naming refusal
still consumes attempt budget. That is the fail-closed direction and the same rule
round 2 already adopted for failed attempts; the alternative is the non-atomic
ordering this round removed. It is documented at the claim site and observed
directly in fixture case 19d.

**What is still not fixed, and is not claimed to be.** Deleting
`<repo_root>/.llm-dev/circuit-breaker/<deliverable_id>.yaml` still lowers the
bound; it is visible, attributable evidence destruction inside a tracked tree
rather than a silent path-choice. A kill between the provider returning and the
outcome stamp still leaves the row counted as an attempt but not as a completed
round. The lock's stale-owner reaper trusts `os.kill(pid, 0)`, so a recycled pid
fails closed on a 20-second timeout rather than permitting a double-spend.
`review_rounds` remain unsigned.

## Round-4 post-board corrections (maintainer instruction, 2026-07-26) — STILL NOT a Round 4 review round

The maintainer reviewed head `cedf47a` — the head carrying the round-3
corrections — and returned **Request changes** with three defects and explicit,
prescriptive instructions rather than opening a board round. **No provider was
dispatched, no seat occupied, no round opened.** Ceiling 3 and `round_4_run: false`
unchanged. Certification stays **HELD**, `strict_p3_core` untouched,
`reviewer_overrule_record` and `board_outcome: HELD` intact, #228 still the only
closing issue and #246 still referenced-not-closed.

**STEP 0 — integrate before correcting, again.** PR #262 merged, so `origin/main`
advanced to `35c2320`. Lane B was brought forward with **`git merge` and never a
rebase**, so all ten prior lane SHAs remain ancestors. Clean merge, two files
auto-merged.

### The lesson that cost the most: my own tests said no

The round-3 defect was not found by an argument the maintainer had to construct.
**The fixtures submitted with round 3 already contained the refutation.** The
maintainer forced the stale-replacement interleaving and both contenders returned
successfully from `acquire()`; one then unlinked the other live lock; the focused
circuit-breaker fixture went to **exit 1** with four concurrency/finalization
failures, the full `verify-all` went to **exit 1**, cases 20/2 and 20/3 entered
`write_durable` concurrently and collided on `.tmp`, and one focused run lost a
finalization outcome. Those suites were run, seen green once, and shipped.

Two generalizable rules come out of that:

* **A concurrency suite that has ever been red is red until you know why.** Round 3
  even *documented* an iteration passing by luck, in its own neutering notes, and
  still treated one green run as evidence. Round 4 runs cases 20 and 21 **12
  times** and reports the tally — 12/12 green, 36 independent barrier-synchronized
  races, 12 concurrent finalizations — because that is the only shape of evidence a
  concurrency claim can have.
* **`.tmp` collisions and lost stamps are not flakes; they are the defect
  speaking.** Round 3 saw both and read them as noise adjacent to the fix. They
  were the fix failing. A shared temp filename inside a critical section is
  diagnostic of two writers, not of an unlucky scheduler.

### Fixing a lock means changing the primitive, not the heuristic

Round 3's lock was a pathname plus a forgeable token: create `O_EXCL`, write the
PID afterwards, reap when the recorded PID looks dead, release by `unlink`. All
three thefts are *consequences of that shape* — an empty file in the creation
window, a read-then-unlink pair with an interleaving in between, and a release that
deletes a pathname it no longer owns. Each is individually patchable and the next
one is always still there.

**The general lesson: when a mutual-exclusion bug has three instances, stop
patching instances and ask what the lock IS.** The replacement is a kernel
`fcntl.flock` on an open descriptor, and its properties are not code that has to be
kept correct: the kernel refuses a second `LOCK_EX`, the kernel releases on process
death including SIGKILL, and **no code path unlinks the rendezvous file at all**, so
the three thefts are not mitigated — they are unreachable. Staleness stopped being a
heuristic and became a property. The PID is still written, purely so a human
debugging a timeout can see who holds the lock; nothing reads it to decide anything.

The interesting design constraint was that the lock must span bash — read →
decision → `verify-circuit-breaker.sh` → durable claim — while a flock dies with
its last descriptor. **The answer was to make the shell the supervisor**:
`exec 9>>"$lockfile"` in bash, then a short-lived python child inherits fd 9 and
flocks it. Because a flock attaches to the *open file description* shared by parent
and child, it survives the child exiting and is released by `exec 9>&-` or by the
shell dying. A pleasant second-order effect: there is no lockfile to remove, so
**there is no EXIT trap** — which also removed a latent collision, since the
round-3 trap would have clobbered the pre-existing `opencode_runtime_cleanup` EXIT
trap once the transaction moved lower in the script.

### "Canonical" is relative to a scope you have to name

Round 3 anchored the ledger at the **adopter root** and called it canonical. It was
canonical *within one worktree* — and this repo's mandatory per-seat isolation
protocol guarantees every worktree is its own adopter root, so two detached
worktrees at the same SHA reported one attempt and zero. The bound reset itself
every time a seat got a fresh worktree, which is the normal case here.

**The general lesson: two requirements that both sound like "canonical" are usually
different requirements.** Enforcement state must be *shared by everything that
could spend*; review evidence must be *committable and diffable*. Round 3 collapsed
them into one file and got a file that was good at neither. Round 4 separates them:
enforcement under the **git common directory** (identical in every worktree of one
repository, and accepted only when the adopter root is provably a worktree top of
it), evidence in-tree as before, and the budget read as the **union** so neither
surface being empty can lower a count. Union is what makes the separation safe
rather than merely tidy — a fresh clone has only the mirror, a fresh worktree has
only the enforcement rows, and no caller gets to pick the emptier one.

### Fail-closed is a direction, not a licence

Round 3 disclosed that a refusal which never reached a provider would consume
attempt budget, and defended it as the fail-closed direction. The maintainer named
it correctly: a **denial-of-budget** surface. Three malformed invocations could
exhaust a budget of three with no provider round-trip at all.

**The general lesson: fail-closed applies to work that happened, not to work that
was refused.** Charging for a refusal is not conservative; it is a different bug
pointing the other way. The transaction did not have to become less atomic to fix
it — it only had to start later. Every side-effect-free validation and every
executable-resolution check now runs first, and the gate-and-claim runs immediately
before the first provider binary execution. That included noticing that the AGY
`--help` / `auth status` preflight *is* a provider binary execution and had to move
down with the transaction rather than sit above it.

### Non-vacuity by construction beats non-vacuity by neutering

Rounds 2 and 3 proved guards non-vacuous by neutering the production code, watching
the fixture fail, and restoring it (round 3 verified restoration by sha256, which
was the right instinct). Round 4 did something cheaper and stronger for the lock:
the fixture **embeds a faithful transcription of the round-3 algorithm** and asserts
that each of the three arranged scenarios *fools it*, immediately before asserting
that the production primitive refuses the same arranged state. Nothing has to be
neutered and nothing has to be restored, so there is no restoration to get wrong —
and the fixture now carries a permanent, executable record of what the old protocol
did. It also asserts the lock is still *releasable*, so "refuses" cannot be
satisfied by a lock nobody can take.

### A tooling footgun worth writing down

bash 3.2 — the system bash on macOS — scans for the closing paren of `$( ... )`
**without honouring `#` comments**. An apostrophe in a python comment, inside a
heredoc, inside a command substitution, opens a quote in that parser and can hide
the matching paren; `bash -n` catches it but points at an unrelated line, so it
costs a full diagnosis each time. This bit twice in one session. Both sites are now
guarded: the `#228` identity-binding heredoc carries an explicit editor note and
keeps apostrophes out of its comments, and the new theft-barrier driver is written
to a file and executed rather than piped through a heredoc inside a substitution.

### What is still not fixed, and is not claimed to be

Deleting **both** ledger surfaces still lowers the bound — deleting only the
in-tree mirror no longer does, since the enforcement copy is a union member and
lives outside the working tree. The enforcement surface is not committable, so a
fresh clone rebuilds enforcement state from committed evidence only; that is
exactly why the union includes the mirror. A kill between the provider returning
and the outcome stamp still leaves the row counted as an attempt but not as a
completed round. The repo-wide enforcement lock serializes gate transactions for
*different* deliverables in one repository — a bounded critical section that
excludes every provider round-trip. `review_rounds` remain unsigned. And
And a genuinely useful outcome rather than a residual: `verify-shellcheck.sh` had
soft-skipped at exit 2 for three rounds because shellcheck was not installed, so the
"must exit 0" requirement rested on a premise no code change could satisfy —
`verify-all.sh` counts exit 2 as *skipped*, not *failed*. With shellcheck 0.11.0
installed it exits **0** here (`102 scripts clean at severity=warning`), and it exits
**1** at head `cedf47a` with exactly three warning-level findings: SC2034 for the
unused `here`, and SC2128 + SC2178 for the `gov` array/scalar collision. **The two
items filed as "mechanical" were the entire lint delta.** The lesson is that a linter
held in a permanent soft-skip is not a gate, and a soft-skip that nobody re-tests is
indistinguishable from a pass in every summary that quotes it — which is exactly how
two real warnings survived three review rounds.

## Carry-forward (open items)

1. **#228 — closable after merge, on the post-board corrections of ALL FOUR
   passes.** The board's own basis for this conclusion did not hold four times
   over: both terminal seats probed for a bypass and found none, the maintainer's
   first falsification pass found one (P1-A), the round-2 re-review found two more
   in the fix itself (a budget resettable by partitioning receipt history, and an
   attempt budget that failed attempts never touched) plus one in #246's verifier,
   the round-3 instruction found two more in *that* fix (a ledger identity that
   still depended on a caller-selected directory, and a gate whose decision and
   claim were not one transaction), and the round-4 instruction found three more in
   *that* fix — a PID-file lock that could admit two owners (falsified by round 3's
   own fixtures), a "canonical" history that fragmented across worktrees, and
   zero-provider refusals consuming attempt budget. It is closable now because all
   of them are closed and proved closed by must-fire fixtures with dual-marker
   no-provider-call proof: case 17 replaying the maintainer's own three-dispatch
   reset, case 18 exhausting the attempt budget on failed attempts alone before the
   provider is reached, six per-field receipt-completeness refusals, case 19
   refusing a byte-identical relocated intent with no second ledger created, case
   20 holding to one claim and one provider marker across a barrier-synchronized
   race (now run 12 times over, 36 races, 0 failures), case 21 preserving both
   outcome stamps under concurrent finalization, case 22 refusing all three lock
   thefts deterministically while a transcription of the round-3 algorithm is
   fooled by each, case 23 admitting exactly ONE provider call across two real
   detached worktrees at one SHA, and case 24 proving nine zero-provider refusals
   write no ledger at all before one valid dispatch consumes exactly one attempt.
   It was not closable at the board's terminal head, nor at `d1cc7bd`, nor at
   `58fb0a2`, nor at `cedf47a`. Closure is maintainer-deferred.

   **On the round-4 conditional.** The maintainer's R4-P1-2 instruction said that
   if a repository-wide enforcement bound could only be delivered by #246, then
   #228 could not close from this PR. **It did not require #246.** The shared
   identity is `git rev-parse --git-common-dir`, which is a property of the
   repository and is already identical in every worktree, so no parent coordinator
   and no cross-process protocol was needed — and no caller flag or environment
   override was introduced. #228 therefore remains closable from this PR, and #246
   remains referenced-not-closed for the reasons in item 2, which are unchanged.
2. **#246 — OPEN, and must stay open.** Parent-owned dispatch-wave
   construction is unimplemented because the repo-boundary /
   per-seat-isolation constraint prevents this lane from truthfully
   satisfying it. Steps i–iv remain UNIMPLEMENTED; only step v exists. No
   artifact of this deliverable carries a GitHub closing keyword bound to
   issue 246.
3. **Certification stays HELD.** Two families, never three. See
   `upgrade_path` above; note that items 4–6 there are *this deliverable's*
   own residuals, not generic provider-limitation boilerplate.
4. **Both `re_adjudication_queue[]` items stay pending** —
   `ra-gemini-agy-version-gate` (blocking) and
   `ra-246-parent-owned-wave-open` (high).
5. **Four library/verifier defects are filed here and owned by nobody yet:**
   the route-redaction entropy false positive, the falsification-authority
   substring false positive, the EH-15-A registry coupling, and the
   receipt-schema assumption of one dispatch bundle per phase.
6. **Merge, push, PR, tag and release are all maintainer-deferred.** This
   retro and the D.6 gate confer no authority.
