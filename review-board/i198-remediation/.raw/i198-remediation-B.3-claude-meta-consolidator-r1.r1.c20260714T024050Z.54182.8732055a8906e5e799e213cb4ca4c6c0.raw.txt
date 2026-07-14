---
id: i198-remediation-B.3-canonical-verdict
deliverable_id: i198-remediation
phase: B.3
role: meta-consolidator
family: claude
expected_families: [codex, gemini, glm]
families_consulted: [codex, gemini]
verdicts_consulted:
  - review-board/i198-remediation/B.1-codex-peer.md
  - review-board/i198-remediation/B.1-gemini-alignment.md
failed_dispatch_inputs:
  - review-board/i198-remediation/B.1-dispatch-result.yaml
strict_p3_certified: false
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# i198-remediation — B.3 Canonical Verdict

## Inputs and mechanical status

This is a non-counted terminal adjudication of an incomplete B.1 wave. It is not
a review seat, supplies no third verdict, and cannot certify strict P3.

Review target: `4fdca00411f35fea1c1a2f801fefdf8b9e05076c`. Before running
anything I proved the current worktree bytes of every implementation and fixture
path match the frozen target by comparing `git hash-object <path>` against
`git rev-parse 4fdca004…:<path>`: `scripts/_lib/agy-health.sh`,
`scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`,
`examples/v1_10_0-agy-substrate-fixture.py`,
`examples/i198-remediation-target-commit-fixture.py`, and
`examples/lifecycle-receipt-artifact-source-fixture.py` all match, and
`git diff 4fdca004… HEAD` over those paths plus the receipt schema and the
kickoff is empty. Reproductions that required mutating bytes were run against a
scratch tree outside the repository, materialized with
`git archive 4fdca004… | tar -x -C /tmp/i198fz`; the repository itself was not
written to.

Wave status, verified first-hand rather than restated:

- Codex peer — `status: completed`, `evidence_cap: direct-run`, artifact
  `B.1-codex-peer.md`, verdict `Request changes`.
- Gemini/AGY alignment — `status: completed`, `evidence_cap:
  static-inspection`, artifact `B.1-gemini-alignment.md`, verdict `Approve`.
- GLM adversarial — `status: failed`,
  `opencode_dispatch_failure_class: rate-limit-429`,
  `artifact_sha256: sha256:missing`. There is no GLM verdict artifact, no GLM
  receipt, and no same-capture S6a sidecar. Its raw stdout is not a verdict and
  is not consulted as one.
- `review-board/i198-remediation/lifecycle-receipts.yaml` holds exactly two
  receipts (gemini, codex), both in the single shared batch
  `i198-remediation-b1-r1-wave1`, both `provider_limited_fallback: false`. There
  is no fallback and no third receipt.
- `bash scripts/verify-family-dispatch.sh --intent
  review-board/i198-remediation/B.1-dispatch-intent.yaml --result
  review-board/i198-remediation/B.1-dispatch-result.yaml --require-complete`
  exits 1: `FAIL result-status: i198-remediation-B.1-glm-adversarial-r1 —
  result.status=failed` (`2 completed, 1 pending`). The two completed rows pass;
  the wave is mechanically incomplete.

The board therefore has two of three expected families. A three-family strict-P3
roster cannot be reconstructed from readiness evidence, raw GLM output, an
earlier lifecycle, or either completed seat, and none of those is treated as a
verdict here.

## Finding adjudication

**1. Multiplexed AGY transcript-final recovery still loses a completed review
whose prose carries auth vocabulary — BLOCKING (confirmed, reproduced).**

The repair binds `completed-response` provenance only to raw stdout that is
already F35-shaped: `agy_stdout_provenance`
(`scripts/dispatch-family-review.sh:2943`) requires exit 0 *and*
`is_substantive_raw_output`. A supported multiplexed AGY stream is by
construction not F35-shaped — planner prose precedes the terminal response, which
is exactly the precondition of the transcript-final recovery block at
`scripts/dispatch-family-review.sh:3796-3802` (`! is_substantive_raw_output
"$raw_stdout"`). So such a stream is labelled `startup-diagnostic`, its stdout
stays auth-eligible in `agy_classify_streams`
(`scripts/_lib/agy-health.sh:194-196`), the fatal-class elevation at
`scripts/dispatch-family-review.sh:3520-3529` rewrites exit 0 to 1, and the
recovery block — gated on `$exit_code -eq 0` — can never fire.

I reproduced this end to end in the scratch tree. Starting from an unmutated
frozen copy the AGY substrate fixture passes. I then changed one thing: a single
sentence containing the shipped phrase *auth unavailable* added to the body of
the multiplexed **terminal review** (`multiplexed_*` scenario terminal content),
leaving stderr, the wrapper log, and every classifier byte untouched. The
transcript-final case then fails:

```
FAIL transcript-final wrapper exit: expected zero, got 1
  dispatch-family-review: expected artifact shape — F35 verdict …
  dispatch-family-review: FAILED — agy-substrate-fixture-peer
      ↳ CLI exit_code=1
```

A completed review is destroyed because it discusses auth vocabulary. That is
the #198 defect, unrepaired, on a channel the slice itself treats as first-class:
this very lifecycle amends the receipt schema to admit `agy_transcript_final` as
an authorized `artifact_source`. The provenance fix must be computed against the
recovered terminal response — or classification must be deferred until after
transcript recovery — and a transcript-final + auth-prose case must exist in
`examples/v1_10_0-agy-substrate-fixture.py`. Codex's blocker stands, and P15
gives no basis to demote it.

**2. Target guard accepts explicit YAML null and quoted surrounding whitespace —
SHOULD-FIX (supported, narrowed from blocking; explicit reasoning below).**

Both mechanisms are real. `intent.get("review_target_commit")`
(`scripts/verify-family-dispatch.sh:1680-1681`) returns `None` for an omitted key
and for a present `review_target_commit: null` alike, and `:1682-1689` validates
`review_target_commit_raw.strip()` rather than the raw string. Driving the
production verifier over wrapper-attested intent/result pairs in the scratch tree:

```
explicit-null       review_target_commit: null                     rc=0  ACCEPTED
whitespace-padded   review_target_commit: '  <real-40-hex>  '      rc=0  ACCEPTED
real-canonical      review_target_commit: <real-40-hex>            rc=0  ACCEPTED
lookalike           review_target_commit: '<prefix>000…0'          rc=1  REJECTED
```

I narrow this to should-fix rather than confirm it as blocking, on evidence, not
by preference. The guard's stated contract (spec §AC-7..AC-11) is that a *cited*
target must be a real, exact, full commit and that omission stays compatible.
Neither accepted shape defeats that: the whitespace-padded value still resolves
through `rev-parse --verify --quiet <sha>^{commit}` and still passes the
`rt_resolved != review_target_commit` equality check against the *same real*
commit, so no nonexistent lookalike, prefix, abbreviation, or divergent commit
can bind; and a present null cites nothing, which is behaviourally identical to
the omission AC-10 explicitly authorizes. I also confirmed no other consumer
reads the field (`grep -rn review_target_commit scripts manifests manifest
examples` finds only the verifier, the manifest prose, the fixture, and a
`verify-all.sh` comment), so nothing downstream can be deceived into believing a
board is target-bound when it is not. The laxity is a contract-fidelity defect
worth fixing — distinguish key absence from a present value, match the raw
string, and add null and whitespace negatives — but it does not admit a false
target. A maintainer is free to re-elevate it; that changes nothing about this
wave, which is non-certifying regardless.

**3. The completed-review regression is not mutation-sensitive for the generic
auth matcher — SHOULD-FIX / test gap (confirmed, mutation-proved).**

The completed-response case uses only `auth unavailable`, `auth-unavailable`, and
"auth failure"; none of the three matches `AGY_AUTH_PATTERN`
(`scripts/dispatch-family-review.sh:2925`), which requires
`auth…(expired|required|failed)`, `login required`, and similar. So the generic
matcher's suppression (`auth_matcher_stdout_p=""`,
`scripts/dispatch-family-review.sh:2961-2966`) is never exercised. I deleted
those three lines in the scratch copy and ran the fixture: it exits 0 with all
38 cases passing. The mutant survives, which is a direct proof that the branch is
untested. Add a generic-only phrase such as `login required` to the
completed-response prose and a counterfactual bound to production.

**4. Kickoff exact-path / byte-identity wording is stale — DOCUMENTATION-ONLY
(confirmed; not a mechanical scope violation).**

`docs/v2/handoffs/2026-07-13_i198-remediation-kickoff.md:238` still describes
itself as "frozen Meta input; byte-identical to the routed kickoff commit", yet
the kickoff blob at the routed commit `89b98067` is
`d8fb141aabd961325185710840fe8c9eb4bb70e3` and at the frozen target it is
`ed7992cec2a75fa3f7715ace6b62dc72dc812897` — the file was amended after routing,
so the byte-identity clause is false on its face. The "Exact governed
implementation surface" list (`:220-226`) also omits
`manifest/lifecycle-receipt-inventory.schema.yaml`,
`examples/lifecycle-receipt-artifact-source-fixture.py`, and its fixtures
directory, all of which the target changes and the manifest allows, while the
amendment at `:41-56` supersedes only the stale quota hold and the blanket
artifact-source/schema exclusion and declares every other boundary binding. The
contradiction is textual, not mechanical: `bash
scripts/verify-changed-path-scope.sh --manifest manifests/i198-remediation.yaml
--base 5bdace4d…` exits 0 ("OK (41 changed path(s) within scope)"). Correct the
exact-surface list and remove or qualify the byte-identity rule; no code change
is implied.

## Watch-item re-attestation

> Fix input provenance, not vocabulary: auth patterns, class precedence, ordered log recovery, auth-login guidance, and genuine startup-auth true positives remain unchanged. Preserve the exact full-commit review-target guard and the narrowly authorized closed-enum receipt parity for only agy_transcript_final and opencode_written_file_promoted. No fallback, substitution, reduced roster, historical receipt edit, or further runtime/schema expansion is authorized; #198 stays open until strict certification or an explicit maintainer disposition.

- **Codex — BREACHED.**
- **Gemini — CLEAN.**
- **GLM — UNATTESTED — failed dispatch/no artifact.** No GLM re-attestation
  exists and none is inferred.

**Aggregate: BREACHED.** I reach this independently, not by counting seats. The
watch item's governing instruction is to fix *input provenance*, and finding 1 —
which I reproduced against the frozen target — shows the provenance repair does
not reach the supported multiplexed transcript-final channel, where a completed
review whose prose contains auth vocabulary is still classified as a startup auth
failure and destroyed. The parts of the item that hold are real: auth patterns,
class precedence, ordered log recovery, preflight auth-login guidance, and
genuine startup-auth true positives are unchanged (the frozen fixture passes
unmutated, including the stdout-only true-positive case); the receipt enum is
extended to exactly `agy_transcript_final` and `opencode_written_file_promoted`;
no fallback, substitution, reduced roster, or historical receipt edit occurred.
Those clean elements cannot cure the breach, and Gemini's CLEAN static
attestation cannot override it — Gemini's `static-inspection` cap means it did
not execute the classifier and so could not observe the exit-code interlock that
the reproduction exposes. A supported Codex breach is not outweighed by an
uncontested approval and an absent third family.

## Lifecycle disposition

- **B.1 is non-certifying.** Two of three expected families produced verdicts;
  the GLM seat failed with `rate-limit-429` and left no artifact and no receipt.
  `--require-complete` exits 1 on the wave.
- **Strict P3 is not certified.** `strict_p3_certified: false` stands. This B.3
  adjudication is non-counted and supplies no seat; my `status: completed`
  describes this task only.
- **D.2 is withheld.** The gate is closed and remains closed. No retry,
  substitution, provider-limited fallback, reduced roster, merge, issue closure,
  tag, or release is authorized or performed by this artifact.
- **#198 remains open**, pending strict certification or an explicit maintainer
  disposition.
- Carried into any future authorized wave: finding 1 as a blocker; findings 2
  and 3 as should-fix; finding 4 as documentation-only.

## Verdict

Request changes

The implemented target does not close #198 on the supported multiplexed
transcript-final channel: a completed AGY review that merely discusses auth
vocabulary is still classified as a startup auth failure, fails the dispatch, and
is denied transcript recovery because the fatal-class elevation rewrites the exit
code that recovery requires. Independently of that, the B.1 wave is incomplete
and non-certifying, D.2 is withheld, strict P3 is not certified, and #198 stays
open.
