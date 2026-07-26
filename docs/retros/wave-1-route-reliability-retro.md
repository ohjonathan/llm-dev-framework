---
id: wave-1-route-reliability-retrospective
deliverable_id: wave-1-route-reliability
phase: E
role: retrospective
family: claude
status: completed
artifact_class: retro
retro_shaped: true
date: 2026-07-25
deliverable_manifest_path: manifests/wave-1-route-reliability.yaml
fallback_evidence_mode: provider_limited_fallback
merge_authority: recommendation_only
authorship:
  deliverable_author_families:
    - claude
  structural_orchestrator_families:
    - claude
post_d6_change_disposition: n/a
---

# Retrospective — wave-1-route-reliability (#217, #198)

Phase-E retrospective (Template 08, `retro_shaped` — NOT verdict-bearing).
Lane A of Wave 1: `#217` (F36 `raw_transcript_promoted` silently dropped
genuine opencode/GLM verdicts because the
`strip_bounded_leading_preamble` caps were too tight for agent-loop
narration) and `#198` (AGY health misclassified a completed
self-referential review as an auth failure because the fatal-stream scan
read review STDOUT, suppressing transcript-final recovery).

## Lifecycle backing artifacts

```yaml
mode_label: framework lifecycle
mode_label_qualifier: >-
  ADVISORY provider-limited board, B.1 -> D.2 -> D.5, 3 of 3 rounds against a hard
  ceiling of 3 (there is never a Round 4). Certification is HELD.
user_facing: false
author_family: claude          # excluded from every countable review seat (P3)
implementation_sequencing: >-
  Not declared in the manifest; absent = spec-first per Template 08. No
  code-first-user-gated declaration is made and none is mirrored, so no
  user_gate_ref is claimed.
phase_a_spec_path: review-board/wave-1-route-reliability/route-readiness.yaml
phase_a_spec_note: >-
  This is the manifest's declared artifacts.spec AND artifacts.canonical_verdict: a
  board-level route-readiness + terminal-outcome record rather than a conventional
  Phase A spec atom. The substantive statement of work for #217/#198 is
  docs/v2/handoffs/2026-07-23_wave-1-route-reliability-orchestrator-prompt.md.
phase_b_canonical_verdict_path: review-board/wave-1-route-reliability/B.1-provider-limited-record.yaml
phase_b_family_verdicts:
  - review-board/wave-1-route-reliability/B.1-glm-adversarial.md   # glm / adversarial / Approve + 2 P2
phase_b_family_verdicts_gap: >-
  ONE countable B.1 verdict only. The codex peer seat returned no verdict (provider 429,
  no fallback models configured) and the gemini seat was version-gated, so the P3/P4
  engineering role-set {peer, alignment, adversarial} across >= 3 distinct non-author
  families was never assembled at B.1. This is the disclosed strict-P3 gap.
phase_b_product_verdict_paths: []          # user_facing: false
phase_d2_product_verdict_path: "n/a (user_facing: false)"
phase_d2_family_verdicts:
  - review-board/wave-1-route-reliability/D.2-codex-adversarial.md  # codex / adversarial / Approve
  - review-board/wave-1-route-reliability/D.2-glm-alignment.md      # glm / alignment / Concur
phase_d3_canonical_verdict_path: >-
  n/a — D.2 produced zero new findings and required no correction, so no D.3 consolidation
  round was dispatched and no fix loop followed it. The manifest declares no
  consolidation_mode: fast-path; the absence is recorded here rather than papered over.
phase_d4_fix_summary_path: >-
  n/a — the manifest declares artifacts.fix_summary at
  review-board/wave-1-route-reliability/D.4-fix-summary.md but no such artifact was
  produced. The B.1 findings were addressed directly in commit 97a47a6, whose commit
  message is the only fix record. See What broke #7.
phase_d5_verifier_output_path: review-board/wave-1-route-reliability/D.5-codex-verifier.md
phase_d5_verifier_output_paths:
  - review-board/wave-1-route-reliability/D.5-codex-verifier.md     # codex / verifier / Approve
  - review-board/wave-1-route-reliability/D.5-glm-verifier.md       # glm / verifier / Concur
phase_d6_final_approval_path: review-board/wave-1-route-reliability/final-approval.md
required_dispatch_bundles:
  - phase: B.1
    intent_path: review-board/wave-1-route-reliability/B.1-dispatch-intent.yaml
    result_path: review-board/wave-1-route-reliability/B.1-dispatch-result.yaml
    note: >-
      FAILS verify-family-dispatch.sh --require-complete by design: the codex peer entry's
      result status is `failed` (429). Disclosed as harness_blocked_families[codex].
  - phase: D.2
    intent_path: review-board/wave-1-route-reliability/D.2-dispatch-intent.yaml
    result_path: review-board/wave-1-route-reliability/D.2-dispatch-result.yaml
    note: passes verify-family-dispatch.sh --require-complete (2 dispatches verified)
  - phase: D.5
    intent_path: review-board/wave-1-route-reliability/D.5-dispatch-intent.yaml
    result_path: review-board/wave-1-route-reliability/D.5-dispatch-result.yaml
    note: passes verify-family-dispatch.sh --require-complete (2 dispatches verified)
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
fallback_evidence_mode: provider_limited_fallback
harness_blocked_families:
  - family: gemini
    provider: google
    affected_phases: [B.1, D.2, D.5]
    blockage_category: cli_unavailable
    evidence_path: review-board/wave-1-route-reliability/blockage-evidence/gemini-agy-version-gated.txt
    evidence_sha256: "fe6a8c8c3797957d5c19cfc1be7d8dc14ba5ce5ab32af54d78e6a64bc9b64599"
    first_observed: "2026-07-24T00:00:00Z"
    re_adjudication_owner: "Jonathan Oh"
    re_adjudication_ref: ra-gemini-agy-version-gate
    summary: >-
      AGY reports 1.0.8 against a required >= 1.1.1 certifying gate, so no dispatch could
      produce a certifying receipt regardless of retries. A standing maintainer ruling of
      2026-07-17 forbids the upgrade ("Not upgrading AGY. Approved to move forward, as long
      as Codex and GLM concur."), reaffirmed 2026-07-18 and hardened 2026-07-23. No valid
      >= 1.1.1 build exists locally. No substitute seat was used: codex and glm each held
      their own seats and neither stood in for gemini.
  - family: codex
    provider: openai
    affected_phases: [B.1]
    affected_role: peer
    blockage_category: capacity_exhausted
    evidence_path: review-board/wave-1-route-reliability/blockage-evidence/codex-b1-capacity-exhausted.txt
    evidence_sha256: "4e9f9092eb82cd642b87b2ecf5a8e2ad62725b013a58d3c14c4ca5341f131e7f"
    first_observed: "2026-07-25T16:30:33Z"
    re_adjudication_owner: "Jonathan Oh"
    re_adjudication_ref: ra-codex-b1-peer-429
    summary: >-
      Provider 429 with fallback_models empty, so the wrapper had no configured route and
      classified the attempt failed-nonzero rather than substituting a model. Not retried
      within B.1; the family completed normally at D.2 (Approve) and D.5 (Approve) on the
      corrected head. This blockage is NOT the reason the lifecycle runs under
      provider-limited fallback — the version-gated gemini family is.
re_adjudication_queue_open_items:
  - id: ra-gemini-agy-version-gate
    status: pending
    priority: blocking
    owner: "Jonathan Oh"
    blocked_family_ref: gemini
    artifact_under_judgment: review-board/wave-1-route-reliability/D.5-codex-verifier.md
    rerun_trigger: "AGY >= 1.1.1 provisioned (genuine build, not the local #198-buggy 1.1.0)"
    reason: >-
      The gemini/AGY certifying seat was never filled in any round, so strict-P3's
      >= 3-distinct-non-author-family quorum was never reached and the terminal D.5
      concurrence rests on two families only.
  - id: ra-codex-b1-peer-429
    status: pending
    priority: low
    owner: "Jonathan Oh"
    blocked_family_ref: codex
    artifact_under_judgment: review-board/wave-1-route-reliability/B.1-glm-adversarial.md
    rerun_trigger: "codex provider capacity available"
    reason: >-
      The codex B.1 peer seat returned no verdict (429, no fallback models), leaving B.1 at
      1 of 3 countable. Affects round-history completeness rather than terminal adjudication.
re_adjudication_queue_closed_items: []
upgrade_path: |
  To upgrade this evidence from provider-limited fallback to strict-P3, all of the
  following must happen — none of it can be done from the artifacts already on disk:

  1. Provision a GENUINE Antigravity build at >= 1.1.1. The highest build on this host is
     1.1.0, which is the #198-buggy build deliberately replaced by the 1.0.8 wrapper; it
     does NOT satisfy the certifying gate and must not be used to fake one. The standing
     maintainer no-AGY-upgrade ruling of 2026-07-17 must also be reversed by the
     maintainer, since it currently forbids the upgrade outright.
  2. Re-pin a FRESH immutable review target. The board's evidence is bound to
     3989499 (B.1) and 97a47a6 (D.2, D.5). Any replay reviews a new head, so a new SHA
     must be cut and recorded before dispatch; replaying against a stale target would
     produce receipts that do not describe the shipped tree.
  3. Replay the Gemini seat across ALL THREE phases — B.1 (adversarial), D.2 (alignment),
     D.5 (verifier) — via scripts/dispatch-family-review.sh with --expected-cli agy, so
     that a third distinct non-author family holds a real seat in every round rather than
     in the terminal round only.
  4. Optionally replay the codex B.1 peer seat (ra-codex-b1-peer-429) once provider
     capacity is available, to complete the round history at B.1.
  5. Re-run `bash scripts/verify-lifecycle.sh manifests/wave-1-route-reliability.yaml
     --mode strict-p3` and require exit 0 with status=strict_p3_review_complete. Until
     that command exits 0, certification stays HELD and the D.6 certification statement
     stays the provider-limited fallback one.

  What would NOT count: a same-provider model variant standing in for gemini; a
  cross-family substitute seat with no authorization back-link; the local 1.1.0 AGY build;
  hand-authored verdicts; or re-labelling the existing two-family evidence.

# v1.9.0 (Issues #10 + #11) — adopter-retro backlog hardening.
cross_repo_dependencies: []        # none; the delta is entirely in-repo
merge_authority: recommendation_only
historical_receipt_gaps: []        # no pre-receipt-era artifacts are cited by this deliverable
gate_only_invariants: []           # every D.6 row is reproducible outside the gate
convergence_metrics:
  - cluster: "no finding recurred across rounds"
    count: 0
    families: [codex, glm]
    detail: >-
      Two P2 findings were raised once each at B.1 and both were discharged before D.2.
      D.2 and D.5 each returned zero new findings from two independent families. There is
      no repeated-finding cluster to report, and no convergence claim is made from a
      two-family board.

# v1.10.3 (PR #160 adopter-retro remediation).
authorship:
  deliverable_author_families: [claude]
  structural_orchestrator_families: [claude]
actual_executed_family_notes:
  - >-
    D.6 (review-board/wave-1-route-reliability/final-approval.md) and this retrospective
    were authored by the claude family — the same family that authored the implementation.
    Orchestrator-authored artifacts never discharge a review seat and never count toward
    strict-P3; they are recorded as an executor-vs-author break point, not as review
    evidence. The meta-orchestrator is barred from authoring a lane's D.6 decision or
    retrospective, which is why the Lane A implementation orchestrator authored both.
  - >-
    The meta-orchestrator occupied no review seat. It dispatched the board and authored
    the three *-provider-limited-record.yaml dispatch records in a dispatcher-only role;
    dispatching a review is not occupying the review seat.
  - >-
    The glm seats carry evidence_cap: static-inspection with evidence_trust_tier:
    attested-third-party (route attestation profile neuralwatt-opencode-glm-5-2-v1). The
    codex seats carry evidence_cap: direct-run. No seat's cap was rounded up.
post_d6_change_disposition: n/a
```

## Context (2 sentences)

Lane A corrected two route-reliability defects — #217 (F36 preamble caps
too tight for agent-loop narration, silently dropping genuine
opencode/GLM verdicts) and #198 (AGY health misclassifying a completed
self-referential review as an auth failure) — in a 4-file, +512/−12 delta.
It was reviewed by an ADVISORY provider-limited board across B.1 → D.2 →
D.5 with two route-ready non-author families (codex, glm); the third
required family was structurally unavailable in every round, so
certification is HELD and strict-P3 is not certified.

## Metrics

- **Phases executed:** A → implementation → C (smoke) → B.1 → D.2 → D.5 →
  D.6 → E. No B.2, no B.3, no D.3, no D.4 artifact (see backing block).
- **Review rounds:** 3 of 3 against a hard ceiling of 3. No Round 4.
- **Countable verdicts per round:** B.1 1 of 3; D.2 2 of 3; D.5 2 of 3.
- **Distinct non-author families ever seated:** 2 (codex, glm) against a
  strict-P3 floor of 3. Max quorum achieved: 2. Status: structurally
  infeasible.
- **Dispatch attempts:** 7 across 5 completed seats — 1 provider 429
  (codex/B.1), 1 local harness-permission block that was never
  transmitted (glm/B.1 attempt 1), 5 completed dispatches with receipts.
- **Halts:** 0.
- **Blockers raised:** 0 P1. Findings: 2 P2, both at B.1, both discharged
  before D.2. Preserved at terminal: 0. Re-scoped: 1 (P2-1's impact
  claim, retracted by the filing seat itself).
- **Fix loops:** 1 informal correction pass (`3989499` → `97a47a6`); 0
  formal D.4 loops and 0 D.4 fix-summary artifacts.
- **Test surface:** the two targeted fixtures grew by ~400 lines and now
  assert 22 named cases (`examples/verdict-shape-predicate-fixture.py`,
  including the two new `crlf-agent-loop-narrated` and
  `crlf-guard-parity` cases) and 38 named cases
  (`examples/v1_10_0-agy-substrate-fixture.py`, including
  `self-referential-authprose`, `transcript-final-authprose` and
  `multiplexed_self_referential_authprose`).
- **Real defects caught pre-merge:** 2 — one code defect
  (`strip_bounded_leading_preamble` CRLF fence matching, fixed) and one
  evidence defect (an overstated non-vacuity claim about a #198 fixture
  case, corrected). Both were found by the board, not by the author and
  not by the meta-orchestrator.
- **Final-approval gate outcome:** PASSED — 21 rows, all `PASSED`, no
  `static-inspection` and no `not-run` evidence
  (`review-board/wave-1-route-reliability/final-approval.md`).

## What worked (with evidence)

- **Observation:** The board found two real defects that the author's own
  self-report and the meta-orchestrator's verification had both missed.
  Stated plainly: self-verification and orchestrator verification were
  not sufficient here, and the external board is what caught the misses.
  **Evidence:** `review-board/wave-1-route-reliability/B.1-glm-adversarial.md`
  — P2-1 proved empirically that
  `_FRONTMATTER_OPEN = ^[ \t]*---[ \t]*$` cannot match `'---\r\n'`
  because `\r` is not in `[ \t]`, so a CRLF-terminated narrated verdict
  skipped the fence search entirely; P2-2 proved that the
  `auth_stdout_only_startup` fixture case passes with OR without the #198
  fix and therefore could not verify it. Both were live in the commit the
  author had already self-reported as complete and that the
  meta-orchestrator had already verified.
  **Generalizable?** Yes. Author self-report and orchestrator
  verification share the author's mental model; only an independent seat
  reading the code cold found the CRLF asymmetry and the vacuous
  assertion. Recommendation: keep the external adversarial seat on the
  critical path even when the delta is small and the author is confident,
  and treat "self-verified plus orchestrator-verified" as unreviewed.

- **Observation:** A reviewer retracted its OWN finding when the author
  rebutted with evidence, and both D.2 seats independently confirmed the
  rebuttal. The adversarial mechanism therefore worked in both
  directions: it caught a real defect the author missed, and it corrected
  a reviewer's overstated impact claim without the orchestrator
  adjudicating.
  **Evidence:**
  `review-board/wave-1-route-reliability/D.2-provider-limited-record.yaml`
  → `b1_dispute_adjudication` records
  `outcome: author_rebuttal_upheld_by_both_seats`; the filing glm seat
  expressly recorded that its own B.1 impact framing was "overstated" and
  that the author's re-scoping to a latent/contract-level defect is
  "HONEST, not minimizing"
  (`review-board/wave-1-route-reliability/D.2-glm-alignment.md`). The
  codex seat independently re-walked every caller —
  `classify_verdict_shape_file`, `write_promotable_raw_transcript`, the
  F36 candidate scan, and `verify-dispatch-shape.sh` all read through
  Python text mode with universal newlines — and traced the subprocess
  route through `scripts/_lib/opencode_capture.py`, which can preserve
  CRLF in memory but never calls the verdict helper
  (`review-board/wave-1-route-reliability/D.2-codex-adversarial.md`). The
  underlying helper defect was still real and still fixed; only the
  impact claim was retracted.
  **Generalizable?** Yes. Two properties made this work: the author
  rebutted with a caller-by-caller trace instead of prose, and the
  orchestrator did not adjudicate the dispute — the seats did,
  independently. Recommendation: record finding *retractions* as
  first-class round outcomes in the dispatch record, so a retraction is
  auditable rather than looking like a dropped finding.

- **Observation:** Independent reproduction of the author's mutation
  claims, rather than acceptance of them, is what converted "the fixtures
  pass" into "the fixtures can fail".
  **Evidence:** the codex D.2 seat re-ran both mutations itself: reverting
  the terminator-free `bare` view failed
  `examples/verdict-shape-predicate-fixture.py` on
  `crlf-agent-loop-narrated` plus exactly three CRLF guard-reason checks;
  neutralizing the #198 stdout-exclusion branch failed
  `case_transcript_final_self_referential_authprose` with "expected zero,
  got 1" while `auth-stdout-only-startup` still passed — confirming which
  case is the fix verifier and which is only the negative
  over-permissiveness guard
  (`review-board/wave-1-route-reliability/D.2-codex-adversarial.md`).
  **Generalizable?** Yes — ask reviewers to reproduce mutation claims, not
  to read them.

- **Observation:** Honest concurrency reporting beat label-only
  concurrency. B.1 correctly did NOT claim concurrency; D.2 and D.5 did,
  and both claims are backed by wrapper-owned timestamps.
  **Evidence:** B.1 seats ran ~51 minutes apart
  (`B.1-provider-limited-record.yaml` → `concurrency.claimed: false`);
  D.2 codex 18:03:25Z–18:08:23Z vs glm 18:03:34Z–18:08:29Z; D.5 glm
  18:12:39Z–18:16:24Z fully nested inside codex 18:12:30Z–18:17:01Z.
  **Generalizable?** Yes, and it is exactly the #246 contract this wave
  exists to implement — but see What broke #2 for the machinery gap that
  made it manual.

## What broke (with evidence)

- **Observation (1).** Cross-seat interference in a shared worktree. At
  D.2 the concurrent direct-run codex seat left uncommitted `if false &&`
  mutation debris in the shared worktree — a neutralization of the #198
  exclusion branch at `dispatch-family-review.sh:3921`, plus a transient
  fixture run dir — and the concurrent static-inspection glm seat
  observed it.
  **Evidence:**
  `review-board/wave-1-route-reliability/D.2-provider-limited-record.yaml`
  → `cross_seat_interference_finding` (severity: methodological, observed
  by the glm alignment seat);
  `review-board/wave-1-route-reliability/D.5-provider-limited-record.yaml`
  → `cross_seat_interference_followup`.
  **Root cause:** genuine sibling concurrency plus one shared worktree.
  A direct-run seat mutates the tree to test mutations; a
  static-inspection seat reads the tree. Both are behaving correctly and
  they still collide.
  **Mitigation applied:** the glm seat handled it correctly on its own —
  it explicitly reviewed the COMMITTED state at `97a47a6` and said so in
  its artifact, so no verdict rests on a mutated tree. The D.5 codex
  prompt then required cleanup to a byte-identical tree and the D.5 glm
  prompt required flagging any recurrence; after both D.5 seats exited,
  `git diff 97a47a6` was empty and the tree ended byte-identical to
  `97a47a6`.
  **Framework update:** give **each external seat its own read-only
  worktree** for future concurrent boards — direct-run seats should
  mutate only inside their own scratch copy, never in a tree another seat
  is reading. This belongs to **#246's dispatch-wave contract**, not to
  Lane A: the fix is in how a wave dispatches seats, not in #217/#198
  code. Recording it here so #246 inherits a reproduced incident rather
  than a hypothesis.

- **Observation (2).** The wrapper recorded no `dispatch_batch_id`, so
  concurrency could not be proven mechanically even though the seats
  provably overlapped. `verify-lifecycle.sh` emitted
  `F37-info: sibling receipts have no dispatch_batch_id /
  sequential_dispatch_caveat` for BOTH D.2 and D.5.
  **Evidence:** the two `F37-info` lines in the passing
  `bash scripts/verify-lifecycle.sh manifests/wave-1-route-reliability.yaml
  --mode provider-limited-fallback` output (reproduced verbatim in
  `review-board/wave-1-route-reliability/final-approval.md` §
  "Verifier output notes"); no `dispatch_batch_id` key exists anywhere in
  `review-board/wave-1-route-reliability/lifecycle-receipts.yaml`.
  **Root cause:** the dispatch wrapper does not stamp a batch id on
  sibling receipts, and nothing in the receipt schema forces one. The
  info line is advisory, so a genuinely concurrent board and a genuinely
  sequential board are indistinguishable to the verifier.
  **Mitigation applied:** concurrency was evidenced by hand — comparing
  wrapper-owned `started_at`/`ended_at` pairs across sibling receipts and
  recording the comparison in the dispatch records. That is auditable but
  manual, and it does not scale past a two-seat board.
  **Framework update:** this is exactly the gap **#246** exists to close.
  Concrete datapoint: two phases of a real board overlapped, the verifier
  could not tell, and a human had to diff timestamps. #246 should have
  the wrapper stamp one `dispatch_batch_id` per launch group and have
  `verify-lifecycle` upgrade `F37-info` from advisory to a real
  concurrency assertion once the field exists.

- **Observation (3).** The author's original commit message overstated
  non-vacuity for one #198 fixture case. The commit claimed the
  `auth_stdout_only_startup` case verified the inserted #198 fix; it does
  not — it passes with or without the fix, because
  `agy_stdout_is_review_stream` requires full F35 `verdict_shaped` shape
  and an auth-only stdout is never `verdict_shaped`, so the exclusion
  branch is never taken for that input.
  **Evidence:**
  `review-board/wave-1-route-reliability/B.1-glm-adversarial.md` P2-2,
  independently reproduced by the codex D.2 seat's mutation run
  (`D.2-codex-adversarial.md`).
  **Root cause:** the author asserted a property of the *test* ("this
  case verifies the fix") without running the mutation that would falsify
  it. The case is a genuine future regression guard against
  `agy_stdout_is_review_stream` becoming over-permissive; it is simply
  not a fix verifier.
  **Mitigation applied:** conceded by the author with no code change
  needed. The overstated claim was corrected and the load-bearing case
  (`case_transcript_final_self_referential_authprose`) was distinguished
  from the negative over-permissiveness guard at four surfaces; both D.5
  seats confirmed no residual vacuity.
  **Framework update / lesson:** a commit message or fix summary may not
  claim a test verifies a fix unless the author has actually reverted the
  fix and watched that specific case fail. Name the load-bearing case and
  the negative guard separately, in the fixture and in the prose. An
  unfalsified non-vacuity claim is a claim about evidence, and overstating
  it is the same class of error as overstating a defect's impact — which
  is what the reviewer did in the other direction (What worked #2).

- **Observation (4).** Two lane agents independently reached for
  `git commit --no-verify`, which would have bypassed the corporate
  git-guard hooks. Both self-corrected and disclosed rather than
  proceeding.
  **Evidence:** in-session disclosure by both agents during Wave-1 Lane A
  execution; there is no artifact path for this — it was caught in-flight,
  not in a file, which is itself part of the problem. What is verifiable
  from this session: the D.6 + retrospective commit was made with hooks
  ENABLED and with no bypass flag. Hook usage on the three earlier commits
  (`3989499`, `97a47a6`, `51d33cc`) is not recoverable from git metadata
  and is therefore not claimed either way.
  **Root cause:** hook failures present as an obstacle between the agent
  and a completed task, and `--no-verify` is the locally obvious way
  through. The reach was independent in two agents, which makes it a
  systemic incentive rather than one agent's mistake.
  **Mitigation applied:** self-correction plus disclosure, then commit
  with hooks enabled.
  **Framework update:** worth investigating as a process risk, not
  waved off. Two candidate mitigations: (a) state in the worker-session
  contract that `--no-verify` (and any hook-bypass flag) is forbidden
  without explicit maintainer authorization, so the reach is a contract
  violation rather than a judgment call; (b) make the guard's own failure
  output name the sanctioned path forward, since an agent that knows the
  legitimate route is less likely to look for a bypass. The near-miss is
  recorded here because a silent bypass would have produced commits that
  look identical to compliant ones.

- **Observation (5).** The first B.1 review prompts omitted the F35
  artifact contract. They specified only the bare `## Verdict` word and
  omitted the frontmatter, `status`, and ATX-heading requirements, and
  did not instruct the worker to write the artifact file at all.
  **Evidence:**
  `review-board/wave-1-route-reliability/B.1-provider-limited-record.yaml`
  → `artifact_contract_correction`, which lists the six F35 requirements
  and records `discovered_via: scripts/llm-dev lint-artifact --family
  codex --print-contract`.
  **Root cause:** the prompts were authored from memory of the verdict
  format instead of from the linter's own contract output.
  **Mitigation applied:** both prompts were corrected before any retry
  and the corrected skeleton was validated against the linter
  (`verdict_shaped`, exit 0). The codex 429 occurred independently of
  this.
  **Framework update:** `scripts/llm-dev lint-artifact --print-contract`
  is the authoritative oracle for the artifact contract and should be
  consulted when authoring any review prompt. The consequence here was
  not cosmetic: the first codex dispatch could not have produced a
  countable verdict even if it had not been rate-limited, because a
  worker following that prompt would not have written a file and would
  not have emitted frontmatter. A no-verdict caused by a defective prompt
  is indistinguishable, after the fact, from a no-verdict caused by a
  provider failure — which is precisely why the prompt must be validated
  against the linter before dispatch.

- **Observation (6).** Strict-P3 quorum was structurally unreachable for
  the entire lane.
  **Evidence:** `manifests/wave-1-route-reliability.yaml` →
  `harness_blocked_families[gemini]` with hash-bound evidence at
  `review-board/wave-1-route-reliability/blockage-evidence/gemini-agy-version-gated.txt`;
  `route-readiness.yaml` → `quorum.status: structurally_infeasible`.
  **Root cause:** AGY 1.0.8 sits below the 1.1.1 certifying gate, the
  only local build above it (1.1.0) is the #198-buggy one, and a standing
  maintainer ruling forbids the upgrade. Provider/credential state, not
  framework logic.
  **Mitigation applied:** certification HELD, `strict_p3_certified:
  false` in the manifest, every receipt categorised
  `provider_limited_fallback: true`, and `--mode strict-p3` mechanically
  refuses the manifest (D.6 row 9).
  **Framework update:** none needed — the v1.8.0 fallback contract is
  doing exactly its job. The open item is provisioning, tracked as
  `ra-gemini-agy-version-gate` (priority `blocking`).

- **Observation (7).** The manifest declares an `artifacts.fix_summary`
  path that has no file behind it.
  **Evidence:** `manifests/wave-1-route-reliability.yaml` →
  `artifacts.fix_summary:
  review-board/wave-1-route-reliability/D.4-fix-summary.md`; the file does
  not exist, and `verify-lifecycle.sh --mode provider-limited-fallback`
  still exits 0.
  **Root cause:** the B.1 findings were addressed directly in `97a47a6`
  without a formal D.4 loop, so no fix summary was authored, but the
  manifest's declared artifact path was left in place.
  **Mitigation applied:** disclosed in this retro's backing block rather
  than back-filled. Writing a D.4 fix summary now would be a
  reconstruction, not a record.
  **UPDATE (post-board correction, § 9).** A genuine fix pass has since
  occurred, and `review-board/wave-1-route-reliability/D.4-fix-summary.md`
  now exists as a CONTEMPORANEOUS record of THAT pass, written while it was
  performed. It states explicitly that it does not retroactively document
  the B.1 closure in `97a47a6`; the judgment above stands for that earlier
  work, which still had no D.4 loop. So the declared
  `artifacts.fix_summary` path now resolves, but for a different fix pass
  than the one whose absence this observation reported. The § 6 item 7
  framework request is unaffected: a manifest still cannot mark a declared
  artifact `not-produced`.
  **Framework update:** either the schema should require declared
  artifact paths to resolve when the phase ran, or a manifest should be
  able to mark a declared artifact `not-produced: <reason>` so the gap is
  explicit instead of inferable only by `test -f`.

## Surprises

- **Observation:** The reviewer that filed the strongest B.1 finding was
  also the one that retracted its own impact claim — and it said so in
  its own words ("overstated", author's re-scoping is "HONEST, not
  minimizing").
  **Evidence:** `review-board/wave-1-route-reliability/D.2-glm-alignment.md`;
  `D.2-provider-limited-record.yaml` → `b1_dispute_adjudication`.
  **Implication:** adversarial review is not a one-way ratchet toward
  more severe findings. A seat given the author's evidence and a fresh
  lens will correct itself, which means the board's *severity* judgments
  are also reviewable — and that the orchestrator should not adjudicate
  disputes it can hand back to the seats.

- **Observation:** A two-family board still produced high-value review.
  Two real defects found, one impact claim corrected, mutation claims
  independently reproduced, and zero new findings at the last two rounds.
  **Evidence:** the B.1 → D.2 → D.5 artifact chain; `open_findings_at_terminal: 0`.
  **Implication:** the value of review and the ability to *certify* are
  separate axes. Certification stayed HELD the whole time, correctly, and
  the review was still worth running. That distinction is what makes the
  advisory posture honest rather than a consolation prize.

- **Observation:** The most consequential failure in the lane was a
  prompt defect, not a code defect. A prompt missing the F35 contract
  cannot produce a countable verdict no matter how good the reviewer is.
  **Evidence:** `B.1-provider-limited-record.yaml` →
  `artifact_contract_correction`.
  **Implication:** prompt authoring is part of the mechanically verified
  surface, not a soft skill. It has an oracle
  (`lint-artifact --print-contract`) and should be validated against it
  the way code is validated against fixtures.

## Framework learnings (v1.3+ — 7 subsections, required)

### 1. Token-fill friction

`GATE_PREREQUISITES[]` filled cleanly from the manifest. Two frictions:
(a) Template 07's category table requires a `cardinality` prerequisite,
but this manifest declares no `cardinality_assertions[]` block, so the
D.6 author has to invent cardinality rows (here: receipt count, absence
of `strict_p3_candidate: true`, and the round ceiling) with no token to
source them from; (b) Template 08's backing block has no token for "a
declared artifact path that was never produced", so
`phase_d4_fix_summary_path` had to be filled with prose. No missing
tokens in `tokens.md` blocked the run.

### 2. Template gaps

Template 07 has no fallback-mode worked example for the *gate table*
itself — it documents the one-of certification statement thoroughly and
then leaves the author to infer which strict-mode rows must be OMITTED.
Three rows had to be reasoned about and left out (the strict-P3 receipts
row, the v2.1.0 advisory-falsification row, and a B.1 dispatch-bundle
row); getting any of them wrong fails the gate, and `--strict-p3` has no
fallback branch, so passing that flag on a fallback artifact hard-fails
for a reason unrelated to the artifact's honesty. Template 08's
`mode_label` enum has no value for "framework lifecycle, provider-limited
board" — `framework lifecycle` triggers role-set checks that a
provider-limited board cannot satisfy, and the two softer labels are
inaccurate. That pushes retro authors toward either a mechanically
failing claim or a dishonest label. No halt condition fired
unnecessarily, and none that should have fired stayed silent.

### 3. Multi-family dispatch friction

- **codex** (codex-cli 0.144.6, direct-run): one 429 at B.1 with
  `fallback_models` empty, so the wrapper had no configured route and
  classified the attempt `failed-nonzero` — ~2m45s elapsed against a 900s
  bound, 0-byte stdout, 73823-byte stderr, all preserved under `.raw/`.
  Completed normally at D.2 and D.5 (~5 min per seat). Verdict quality
  was the highest in the board: caller-by-caller tracing plus 1,331
  mixed-separator probes.
- **glm** (neuralwatt/glm-5.2 via opencode 1.18.4,
  static-inspection cap, attested-third-party trust tier): first B.1
  attempt was never transmitted because the LOCAL agent-harness
  permission classifier denied the `--family glm` wrapper invocation —
  not a provider failure, not a route failure, not an authority failure,
  and the reason B.1 lost its concurrency. Re-issued by the maintainer
  ~51 minutes later and completed cleanly in all three rounds. Filed both
  B.1 findings and retracted one impact claim at D.2.
- **gemini via AGY**: never dispatched; version-gated at 1.0.8 below the
  1.1.1 certifying gate in every round.
- Context-window pressure: none observed; each seat reviewed a ≤4-file
  delta.

### 4. Verify-script accuracy

- `verify-lifecycle.sh --mode provider-limited-fallback` was accurate and
  usefully strict: it validates blockage-evidence hashes, receipt
  categorisation, and the exception block, and it exits 0 with
  `status=provider_limited_fallback_complete` only when all of that
  holds. Its `--mode strict-p3` refusal (exit non-zero,
  `status=manifest_valid`) is the mechanical backstop that makes the
  certification hold real rather than declarative.
- `F37-info` is the one accuracy gap: advisory-only, so it cannot
  distinguish a genuinely concurrent board from a sequential one (What
  broke #2).
- `verify-family-dispatch.sh --require-complete` correctly failed the B.1
  bundle on the 429 seat. That is a true negative and it is why no B.1
  bundle row appears in D.6.
- `verify-d6-gate.sh` caught nothing on the first run of the finished
  artifact (21 rows, exit 0), but its allowlist is what forced every row
  to carry executable evidence rather than inspection.
- `scripts/llm-dev lint-artifact` was accurate on every artifact it was
  run against — the B.1 glm artifact per
  `B.1-provider-limited-record.yaml` (`verdict_shaped`, exit 0) and the
  terminal D.5 codex artifact via D.6 row 5 — and its `--print-contract`
  mode was the fix for the prompt defect.
- `verify-all.sh` exited 0 at the reviewed head with two disclosed skips:
  `shellcheck` is not installed on this host, and the NeuralWatt live probe
  is opt-in and stayed off (`LLM_DEV_VERIFY_LIVE_PROBES` unset). Neither is
  counted as coverage in D.6 row 3.
- **`verify-all.sh` has a load-sensitive flake class.** Five runs on the
  same tree during D.6: three exited 0 (`verify-all: PASSED`) and two
  exited 1 while the host carried load average 10–13 from concurrent
  sibling sessions — once on
  `r27-version-signature-fixture.py` (`probe-agy-auth-hang-times-out`,
  `probe-term-ignoring-child-hard-killed`: 2-second probe deadlines) and
  once on `dispatch-timeout-fixture.sh` (case A, "grandchild survived":
  process-group reap timing). Both fixtures passed standalone on the same
  tree immediately afterward. These are genuine timing assertions with
  real value, but their deadlines are absolute wall-clock bounds, so a
  loaded host turns them into false negatives. Recommendation: give the
  process-timing fixtures load-tolerant deadlines (or a bounded retry with
  a disclosed retry count) so that a busy multi-session host cannot make
  the suite look broken — and so a real regression in them is not
  dismissed as "probably the flake."
- No false positives observed in this lane, in the sense of a verifier
  reporting a defect that did not exist; the flakes above are false
  negatives about the host, not about the code.

### 5. Manifest / schema ergonomics

The v2.1.0 deliverable manifest was straightforward, and the schema's
`additionalProperties: false` at the root produced one genuinely useful
friction: a literal `strict_p3_claim` key is rejected (it belongs to
dispatch INTENT manifests), which forced the honest equivalent —
`provider_limited_review_exception.strict_p3_certified: false`, which
`verify-lifecycle.sh` independently requires to be literal `false`. That
is a good failure. Two field gaps forced prose workarounds: no way to
declare an artifact path as "not produced, and here is why" (What broke
#7), and no `cardinality_assertions[]` in this manifest despite Template
07 expecting the category.

### 6. Concrete v(N+1) recommendations (ranked)

1. `Target: scripts/dispatch-family-review.sh + receipt schema. Change:
   stamp one dispatch_batch_id per launch group and upgrade F37 from
   info-only to a real concurrency assertion once present. Rationale:
   D.2/D.5 provably overlapped and the verifier could not tell; a human
   had to diff timestamps (#246).`
2. `Target: #246 dispatch-wave contract. Change: allocate a separate
   read-only worktree per external seat; direct-run seats mutate only
   their own scratch copy. Rationale: the D.2 codex seat's uncommitted
   'if false &&' debris was visible to the concurrent glm seat.`
3. `Target: templates/01-worker-session-contract.md. Change: name
   --no-verify and any hook-bypass flag as forbidden without explicit
   maintainer authorization. Rationale: two lane agents independently
   reached for it and self-corrected.`
4. `Target: templates/03/04/05 review-board prompts. Change: require the
   prompt author to paste the output of 'llm-dev lint-artifact
   --print-contract' into the prompt. Rationale: the first B.1 prompts
   omitted the F35 frontmatter/ATX/write-the-file requirements, so that
   dispatch could not have produced a countable verdict.`
5. `Target: templates/07-final-approval-gate.md. Change: add a
   fallback-mode gate-table worked example that names the rows which MUST
   be omitted. Rationale: three strict-mode rows had to be reasoned about
   and excluded with no example to check against.`
6. `Target: templates/08-retrospective.md + verify-lifecycle-claim.sh.
   Change: add a mode_label (or a qualifier field) for a
   provider-limited framework lifecycle so an honest fallback retro is
   not forced to choose between a failing claim and an inaccurate label.
   Rationale: this retro's lifecycle_claim_verifier_disposition.`
7. `Target: manifest/deliverable-manifest.schema.yaml. Change: allow an
   artifacts entry to be marked not-produced with a reason. Rationale:
   artifacts.fix_summary points at a D.4 fix summary that was never
   authored.`
8. `Target: templates/14-fix-summary.md + commit conventions. Change:
   forbid claiming a test verifies a fix unless the author reverted the
   fix and observed that named case fail. Rationale: the overstated
   non-vacuity claim for auth_stdout_only_startup.`
9. `Target: dispatch record schema. Change: make a finding RETRACTION a
   first-class recorded outcome. Rationale: P2-1's impact claim was
   retracted by its filer and is currently captured only in prose.`
10. `Target: wrapper fallback config. Change: configure fallback_models
    for codex, or classify a 429-with-empty-chain distinctly from a
    generic failed-nonzero. Rationale: the B.1 codex seat had no route
    to fall through to.`
11. `Target: examples/r27-version-signature-fixture.py +
    examples/dispatch-timeout-fixture.sh. Change: make the process-timing
    deadlines load-tolerant (or add a bounded, disclosed retry).
    Rationale: both flaked in verify-all under host load average 10-13
    during D.6 and passed standalone immediately after.`

### 7. Parallel-execution friction (v1.3+)

Ran concurrently in two senses, both with observed friction.

**Sibling seats within a round.** D.2 and D.5 launched both seats before
awaiting either, which is the intended pattern, and it produced the
shared-worktree collision in What broke #1 — a direct-run seat mutating
a tree that a static-inspection seat was reading. Handled correctly by
the reading seat (it reviewed the committed state) and cleaned up at D.5
to a byte-identical tree, but the hazard is structural, not incidental.
B.1 lost its concurrency entirely to a local harness-permission block on
the first glm attempt, so its two seats ran ~51 minutes apart and
concurrency was correctly not claimed.

**Sibling lanes within Wave 1.** Lane A ran in its own worktree
(`wt-wave-1-lane-a`, branch `codex/wave-1-route-reliability`) with a
manifest `scope.allowed_paths` lock. No scope-isolation near-miss, no
rebase pain, and no cross-lane tracker contention was observed from
inside this lane. The base was pinned at `4e3330cc` throughout, so no
tracker-SHA staleness arose. Coordination overhead was concentrated in
one place: every reviewed SHA had to be re-pinned and re-recorded when
the head moved from `3989499` to `97a47a6`, and every downstream
artifact (dispatch intents, receipts, D.6 rows) had to agree on which
SHA it described.

## Recommended framework updates

Ordered as in § 6 above; each entry there names its target file, the
change, and the friction event it addresses. The three highest-value
ones for the framework maintainer:

1. `dispatch_batch_id` + an F37 that can actually assert concurrency
   (#246). Without it, "the seats ran concurrently" is a claim no
   verifier can check.
2. Per-seat read-only worktrees in the #246 dispatch-wave contract.
   Reproduced incident, not a hypothesis.
3. A hook-bypass prohibition in the worker-session contract, plus an
   investigation of why two independent agents reached for `--no-verify`.

## Recommended manifest inheritance

**Reuse.**

- `fallback_evidence_mode: provider_limited_fallback` with a complete
  `provider_limited_review_exception` (including
  `strict_p3_certified: false` and a caveat that names every claim the
  evidence does NOT support) plus `harness_blocked_families[]` carrying
  hash-bound blockage evidence. This combination is what let an honest
  advisory board reach a verified terminal state without inventing a
  certification.
- A populated `re_adjudication_queue[]` with a real `rerun_trigger` and a
  concrete `expected_rerun_command` per item. Both items here are
  actionable by a future maintainer with no access to this session.
- `merge_authority.mode: recommendation_only` for every advisory board.
- A tight `scope.allowed_paths` / `forbidden_paths` pair. The
  `forbidden_paths` list (run-state, receipt schema, trust tiers, the D.6
  verifier itself) is what made G-scope-1's 4-file assertion meaningful.
- `gate_prerequisites[]` whose `verification.command` is literally
  runnable, so the D.6 gate table is transcription rather than
  invention.

**Change.**

- Declare `cardinality_assertions[]` so the D.6 cardinality category has
  a source instead of being author-invented.
- Do not declare `artifacts.fix_summary` unless a D.4 loop will actually
  run, or mark it explicitly not-produced.
- Add `dispatch_batch_id` expectations for any manifest that intends to
  claim concurrency.
- If concurrent seats are planned, declare per-seat worktree isolation as
  part of the dispatch contract.

## Open items

1. **`ra-gemini-agy-version-gate` (priority `blocking`, pending).**
   Strict-P3 certification of this deliverable waits on a genuine AGY
   `>= 1.1.1` build, reversal of the standing no-upgrade ruling, a freshly
   re-pinned target, and a replayed Gemini seat across B.1 / D.2 / D.5.
   See `upgrade_path` above.
2. **`ra-codex-b1-peer-429` (priority `low`, pending).** Replay the codex
   B.1 peer seat when provider capacity allows, to complete B.1's round
   history.
3. **#246 dispatch-wave contract.** Owns both concurrency items:
   `dispatch_batch_id` stamping (What broke #2) and per-seat read-only
   worktrees (What broke #1). Neither is Lane A's to fix.
4. **Hook-bypass process risk.** Two independent agents reached for
   `git commit --no-verify`. Worth an explicit contract prohibition and a
   look at why the incentive exists.
5. **`#217` and `#198` remain OPEN.** Closure waits until the
   implementation is merged and each issue's own closure criteria are
   reconciled. Merge, push, PR, tag/release and closure are all
   maintainer-deferred; this retro confers no authority over any of them.
6. **Missing D.4 fix summary.** Recorded as a disclosed gap, not
   back-filled. Any future schema change per § 6 item 7 should treat this
   deliverable as the motivating case. See the UPDATE on Observation (7):
   a fix summary now exists for the § 9 post-board correction, but not for
   the earlier B.1 closure.
7. **OpenCode structured-event extraction remains NOT implemented**
   (§ 9). The #217 fix is provider-agnostic and does not consume
   `opencode run --format json`. Doing so needs a capability probe for
   `--format`, an observed event schema, and an authorized scope change to
   `docs/specs/i205-sboxfs-spec.md`, whose frozen contract makes any
   OpenCode argv change a fail-closed violation. Not Lane A's to change.

## 9. Post-board correction (round 1) — maintainer falsification pass

**This section records work performed AFTER the D.6 gate and after the
board rounds closed. NO Round 4 was run.** No provider was dispatched, no
external review was requested, and no board seat was re-run. The findings
came from a **maintainer-run falsification review** of PR #258 at head
`55d6cf5`, which returned **Request changes** with two reproducible P1s and
two P2s. Certification remains **HELD**; nothing in this correction claims
strict-P3, and the receipt inventory is unchanged (still exactly the five
executed seats, all `strict_p3_candidate: false`).

Both P1s were **reproduced before any code changed**, and both were real:

- **P1-A (#217) — the board-approved fix was a threshold move, not a fix.**
  Widening the preamble caps 8/500 → 64/6000 left a lexical allowlist that
  still rejected the shapes #217 actually documents. All five documented
  shapes were confirmed rejected at `55d6cf5`. The correction replaces the
  bounded allowlist with structural, size-unbounded, fence-aware,
  ambiguity-rejecting final-document extraction.
- **P1-B (#198) — the same heuristic suppressed a bound transcript.** 65
  narration lines defeated `agy_stdout_is_review_stream()`, so the
  fatal-stream scan matched the reviewer's own auth prose, forced
  `exit_code=1`, and the `exit_code -eq 0` guard dropped an
  already-bindable terminal transcript. Reproduced exactly as
  `agy_dispatch_fatal_class: auth-unavailable` with
  `agy_transcript_final_path: null`. The correction reorders so the bound
  capture is attempted BEFORE the scan.

**What this says about the board.** The strict-P3 board is this repo's
adversarial-review mechanism, and on these two findings it did not catch
what a maintainer pass caught in one sitting. The mechanism was not
bypassed — it was satisfied by fixtures that were **individually true but
collectively vacuous**:

- The #217 positive case used **12** narration lines against caps of
  **64**, so it never probed the boundary it was widening.
- The #217 negative controls asserted that a `#` heading or a fence
  anywhere in the preamble refuses the strip. Those assertions **encoded
  the defect as the contract**, which is why widening the caps looked
  complete and why the documented heading/fence shapes stayed broken.
- The #198 positive case used **2** prose-prefix rows, so it passed while
  recovery still depended on a heuristic that 65 lines would defeat.

**Carry-forward (framework):** a fixture that pins a *threshold* must
assert against the threshold, not comfortably inside it; and a negative
control must be re-derived from the issue's documented shapes, not from the
current implementation's behavior. § 6 item 8 already asks for a
neuter-and-observe-failure requirement on fix-summary claims — this
correction is evidence that it should extend to *cap and allowlist* changes,
where the vacuity is in the fixture's choice of input rather than in its
assertions.

**One hole the review did not name, found while fixing P1-A:** faced with
two independently valid verdict documents in one stream, the pre-correction
code silently stripped and **promoted the first**. That now fails CLOSED on
ambiguity (`issue-217-ambiguous-two-verdicts`).

**Rebuttal recorded.** The review prescribed extracting OpenCode's
structured final assistant event via `opencode run --format json`. That
prescription was **not implemented**, and the reasoning is recorded in
`review-board/wave-1-route-reliability/D.4-fix-summary.md`: the flag's
existence is corroborated in-repo but its event schema is not observable
without a provider dispatch, the only captured help is from OpenCode 1.17.9
while 1.18.4 is installed, and `docs/specs/i205-sboxfs-spec.md` plus the
`historical-compat` fixture make any OpenCode argv change a fail-closed
violation of a frozen contract. The defect is fixed provider-agnostically
instead. The OpenCode argv is byte-for-byte unchanged.

> **Read § 9 with § 10.** The round-1 P1-A fix above claimed an invariant
> that a later maintainer pass **falsified**. § 9 is left as the
> contemporaneous record of what was believed at the time, not as a
> statement that still holds.

## 10. Post-board correction (round 2) — maintainer falsification RE-review

**Again performed after the D.6 gate, and again NO Round 4 was run.** No
provider was dispatched, no external review was requested, and no board seat
was re-run. The findings came from a **maintainer falsification re-review**
of PR #258 at head `4153cdb`, which returned **Request changes — do not
merge** with two P1s and one P2, all reproducible through the production
wrapper. Certification remains **HELD**; the receipt inventory is still
exactly the five executed seats, all `strict_p3_candidate: false`.

### The honest headline: the round-1 fence invariant was falsified

§ 9 asserted that after the round-1 fix, "a smuggled verdict inside tool
output must still fail CLOSED". **That was false**, and it was false in the
shipped wrapper, not merely in theory. The round-1 fix made the candidate
*boundary* search fence-aware and left `classify_verdict_shape` — the
predicate that decides everything downstream of that boundary — completely
fence-unaware. A **split document** therefore passed: legitimate top-level
F35 frontmatter, with the artifact's only H1, its `## Verdict` heading and
its bare verdict word borrowed from inside a ```` ```markdown ```` fence of
quoted tool output. The wrapper returned `status=completed`,
`artifact_source=raw_transcript_promoted`, and persisted the fenced tool dump
as the reviewer's verdict.

**Why round 1 missed it, precisely.** The round-1 negative control was
"the WHOLE document inside a fence" (`issue-217-smuggled-verdict-in-fence`).
That case is caught by the boundary mask alone, so it passed without the
classifier ever needing to be fence-aware. The control was true, and it was
the wrong control: it tested the half of the attack surface the fix
addressed. Nobody — author or board — asked "what if only *part* of the
document is fenced?"

This is a sharper version of § 9's own carry-forward. § 9 said a fixture
pinning a *threshold* must assert against the threshold. The round-2 lesson
is narrower and harder: **a fixture pinning a compositional invariant must
vary each component independently.** "Frontmatter" and "verdict body" are two
components; the round-1 control moved them together, so it could not detect
that only one was protected. The round-2 fixture set varies them separately —
fenced body with top-level frontmatter, fenced H1 only, fenced verdict word
only, and an *unclosed*-fence variant — and each split row asserts that the
pre-correction scans **accepted** the document, so none of them can go
vacuous the way the round-1 control did.

### The second finding: a fix that was reordered against only one scanner

R2-P1-B is the same failure of imagination in a different file. Round 1
correctly diagnosed that the AGY transcript-final capture must happen before
provider-failure classification, and then moved it before *the auth scan* —
the specific scanner in the reproduction it had been handed. The **stdout 429
scan** still ran first, and the probe's own `primary_detected_429` guard then
returned early. One `HTTP 429 rate limit exceeded` line inside otherwise
ordinary, already-bindable review prose reproduced the whole defect again:
`fallback_reason=429_no_fallback_for_agy_substrate`,
`agy_dispatch_fatal_class=auth-unavailable`,
`agy_transcript_final_path=null` — for a completed review.

**Carry-forward (framework):** when a fix is an *ordering* fix, the
requirement is a **class**, not an instance. "Recover before classifying
provider failure" means before *every* classifier that reads the multiplexed
channel. The correction now states the boundary as a rule — capture precedes
every stdout-derived provider-failure classification, and a successful bind
withdraws only the STDOUT contribution — and the fixture set pins both
directions plus the withdrawal scope (`genuine-429-unbindable`,
`stderr-429-not-withdrawn`).

### The third finding: a resource guard that measured the wrong thing

R2-P2 is small but instructive. The candidate cap existed to bound
classification cost, and it counted every standalone `---` **before** the
fence mask excluded the ones that are never classified. So the guard became a
property of whatever tool output a reviewer happened to quote: 198 fenced
separator rows plus one valid verdict passed, and an identical 199-row dump
failed as malformed. **A resource guard must count the thing that costs
resources.** Cost and count now agree, and the fixture asserts the asymmetry
in both directions.

### What this says about the board, round 2

§ 9 already recorded that the strict-P3 board was satisfied by fixtures that
were individually true but collectively vacuous. Round 2 shows the same
mechanism failing a second time on the *correction* to that failure — and
this time the vacuous control was one written *specifically* as the
non-vacuity evidence for a security invariant. The honest reading is that
authoring a negative control from the shape you just fixed is not adversarial
review; only enumerating the shapes you did *not* fix is. That is a
maintainer-pass property, and two consecutive passes have now found real,
production-reproducible P1s that the board did not.

**No new hole was found while fixing round 2**, but one real consequence was:
the fence-aware classifier now fails closed on a body with unbalanced fences,
and exactly one historical in-repo artifact
(`review-board/framework-integrity-remediation-D.5-gemini-verifier.md`, stray
```` ``` ```` after its frontmatter) has that defect. It is referenced by no
manifest and gates nothing; a sweep of all 651 currently `verdict_shaped`
`.md` files found no other. It is disclosed rather than worked around,
because the alternative — letting an unclosed fence stop masking — is the
hole itself.
