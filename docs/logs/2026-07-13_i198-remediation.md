---
id: 2026-07-13-i198-remediation-log
type: log
status: in_progress
deliverable_id: i198-remediation
depends_on:
  - i198-remediation-tracker
  - i198-remediation-spec
---

# 2026-07-13 — i198-remediation implementation session

One fresh Claude-family implementation-orchestrator session, in the dedicated
worktree `/Users/jonathanoh/Developer/workspaces/wt-i198-remediation` on branch
`codex/i198-remediation`. Authorized lane: Phase 0, Phase A, Phase C, focused
validation, an in-progress tracker/log, and one draft PR. Under the initial
substrate ruling every certifying board phase was withheld; the strict-path
resumption later in this log supersedes that hold without retroactively creating
board evidence.

## Session facts

- Routed base / changed-path base: `5bdace4daf36ddb510cca20c65209dafc80f41fd`.
- Kickoff-only route commit: `89b98067b0302a14b65c6d29737a5dbd19083e38`.
- Ontos activation: `usable_with_warnings` (continued with direct reads of the
  task-critical documents, as the kickoff directs). `.ontos.toml`, `AGENTS.md`,
  and `Ontos_Context_Map.md` are local session infrastructure and were not staged.
- Authoritative tracker read from the shared control checkout at
  `/Users/jonathanoh/Developer/workspaces/llm-dev-framework/docs/trackers/post-v2.0.1-sequencing-roadmap.md`.
  Nothing was implemented, dispatched, rebased, or pushed there.
- Commits: `9f3bfec0` (Phase 0), `1de04ba1` (Phase A), `f21cd4ce` (Phase C).

## Strict-path resumption and pre-B.1 parity prerequisite

Later on 2026-07-13 the maintainer explicitly selected option 2, the held
strict-provider path. Fresh readiness was proved before any packet or receipt was
created:

- Codex CLI returned the exact bounded readiness response and left the worktree
  clean.
- AGY completed an external read-only readiness dispatch with the exact bounded
  response; its status-command absence remains the documented
  `UNOBSERVABLE_NO_STATUS_COMMAND`, not an auth failure.
- The literal `glm-5.2` NeuralWatt/OpenCode live probe passed under the shared
  mutex with a fresh wrapper-owned XDG root and same-capture S6a sidecar.
- The deterministic strict-P3 attestation fixture passed.

Two read-only packet audits then found that the merged receipt schema did not
yet admit the wrapper's truthful `agy_transcript_final` and
`opencode_written_file_promoted` provenance values. There is no supported flag
to force AGY onto `raw_stdout`; relabeling a transcript-final sidecar would be
false provenance and verifier-invalid. The maintainer therefore authorized the
previously defined correction from
`6a96fdee19dd6d47d62bfc315e40d99a03669af1`, limited to exactly those two
closed-enum values, deterministic positive/negative fixtures, and sequential
`verify-all.sh` registration. No other runtime/schema expansion or historical
receipt edit is authorized.

## What was implemented

### 1. AGY completed-response input provenance

Root cause, reproduced at the routed base:
`scripts/_lib/agy-health.sh:168-169` fed a completed dispatch's stdout into
startup-auth classification. For an AGY review dispatch, stdout is the
transported review, so a valid review discussing `auth unavailable` /
`auth-unavailable` classified *itself* as
`agy_dispatch_fatal_class: auth-unavailable`.

The fix changes which inputs are admitted, not the vocabulary:

- `agy_classify_streams` takes a fourth `stdout_provenance` argument. Only the
  exact literal `completed-response` withdraws stdout's auth eligibility; the
  default and any unknown value preserve the historical fail-closed behavior, so
  the AGY preflight and `scripts/cli-probe.sh` (3-argument callers) are unchanged.
- `dispatch-family-review.sh:agy_stdout_provenance` derives that value from two
  facts the wrapper owns: the attempt's exit code is 0, and the captured stdout
  passes the pre-existing F35 verdict-shape boundary (`is_substantive_raw_output`).
  No model claim of completeness is trusted, and there is no environment bypass.
- The legacy generic auth matcher honors the same provenance for stdout, so a
  cleared completed response cannot be re-classified `auth-or-sandbox-or-interactive`.

Auth patterns, the listener > sandbox > auth precedence, the ordered
keyring→silent-auth log-recovery rule, timeout/rate-limit classification, and the
preflight `agy auth login` remediation are untouched.

### 2. Forward review-target integrity guard

`scripts/verify-family-dispatch.sh` now validates any present intent-level
`review_target_commit`: exact full 40-hex, resolved as a commit in the detected
adopter repository, equality-checked against the resolved id. A bare
`git rev-parse <unknown-40-hex>` exits 0 and echoes the value back unchanged —
that silent acceptance is precisely how the i198-readj Round-1 citation
`75a37e3fa5c3e73168758bc3a9e0901c82df6d84` (whose only real part is its 8-char
prefix) reached every board seat. Omission remains valid for legacy intents, and
no historical byte was edited or restamped.

## Falsification of the new fixtures

Both new fixtures were checked against the unfixed production code, so neither is
a no-op control:

- With `scripts/_lib/agy-health.sh` and `scripts/dispatch-family-review.sh`
  reverted to the routed base, `completed_review_prose_auth_terms` fails
  (`wrapper exit: expected zero, got 1`) — the shipped false positive reproduces
  — while `auth_startup_stdout_only` still passes, confirming it pins a true
  positive rather than the bug.
- With `scripts/verify-family-dispatch.sh` reverted, the target-commit fixture
  fails with `verifier accepted the nonexistent lookalike`.

### Correction — AC-3 did not isolate stdout (fixed in this session)

Meta adjudication found the first `auth_startup_stdout_only` stub wrote an
**unrecovered auth line into the wrapper-owned AGY log** before emitting the
stdout error. Log classification alone could therefore have produced
`auth-unavailable`, so the case did not actually isolate stdout eligibility and
did not prove AC-3. The finding is accepted.

The stub's log line is now clean of auth vocabulary (`agy fixture log: dispatch
started`), stderr stays empty, and the case is a dedicated function that asserts
those provenance facts explicitly: stdout carries the auth vocabulary, stderr is
empty, and the wrapper-owned log is non-empty but auth-free (checked with the
shipped `agy_text_matches_auth_unavailable`, not a local copy).

It then runs the **production** `agy_classify_streams` over the very same
captures as a mutation check: `auth-unavailable` with stdout eligible, and **no
class at all** with stdout eligibility withdrawn — so nothing but stdout is
carrying the signal.

Confirmed against the real product: mutating `agy-health.sh` to drop stdout auth
eligibility unconditionally makes the corrected case **fail**
(`expected auth-unavailable, got 'auth-or-sandbox-or-interactive'`); it passes
against the shipped code. The same mutation also breaks the pre-existing
`auth-stdout-unauth` preflight case, which independently confirms stdout
eligibility is load-bearing outside this slice. No product behavior changed for
this correction — the fixture was wrong, not the fix.

## Validation (first-hand, dedicated worktree)

| Command | Exit |
|---|---|
| `bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-13_i198-remediation-kickoff.md` | 0 (Worktree Isolation + 10/10 fields) |
| `bash -n scripts/_lib/agy-health.sh` | 0 |
| `bash -n scripts/dispatch-family-review.sh` | 0 |
| `bash -n scripts/verify-family-dispatch.sh` | 0 |
| `python3 -m py_compile examples/v1_10_0-agy-substrate-fixture.py` | 0 |
| `python3 examples/v1_10_0-agy-substrate-fixture.py` | 0 |
| `python3 examples/i198-remediation-target-commit-fixture.py` | 0 |
| `python3 examples/lifecycle-receipt-artifact-source-fixture.py` | 0 (both authorized values accepted; unknown and case-variant values rejected at the enum) |
| `git diff --check 5bdace4daf36ddb510cca20c65209dafc80f41fd..HEAD` | 0 |
| `bash scripts/verify-changed-path-scope.sh --manifest manifests/i198-remediation.yaml --base 5bdace4daf36ddb510cca20c65209dafc80f41fd` | 0 (17 changed paths in scope before the B.1 packet) |
| `bash scripts/verify-schema.sh --manifest manifests/i198-remediation.yaml` | 0 |
| `bash scripts/verify-p3.sh --manifest manifests/i198-remediation.yaml` | 0 |
| `scripts/llm-dev review-seats --check manifests/i198-remediation.yaml` | 0 |
| `bash scripts/verify-all.sh` | 0 — rerun outside the filesystem sandbox so deterministic fixtures could create their own temporary directories; every non-opt-in verifier passed, with only the normal live Neuralwatt/OpenCode opt-in skip |

A pre-change baseline `bash scripts/verify-all.sh` was also run on the routed
base and exited 0, so the post-fix suite result is compared against a known-green
starting point.

## Lifecycle status

B.1 was originally recorded as `held_by_maintainer_substrate_ruling`; no partial
wave or manufactured quota-failure receipt was created. The maintainer has now
selected the strict path and all three readiness lanes are green. The authorized
parity and control corrections are being committed before the exact B.1 target
is frozen. No counted B.1 evidence exists yet, no provider-limited fallback,
substitution, merge, or issue action is authorized, strict P3 is not certified,
and #198 remains open. Phase E is not complete.

`IN_PROGRESS: strict-path-selected — three-family readiness green; authorized receipt-source parity and strict-board control corrections in progress; no counted B.1 evidence yet; strict P3 not certified; #198 remains open`

## B.1 target freeze and packet

The corrected target is frozen at
`4fdca00411f35fea1c1a2f801fefdf8b9e05076c`. It contains the completed Phase-C
implementation, the exact authorized receipt-source parity prerequisite, and
the corrected strict-board manifest/control declarations. The B.1 packet is a
child commit and is not part of the reviewed target. It defines one shared
three-row intent/result bundle, one fresh dispatch id and prompt per counted
family, one empty receipt inventory, one shared wave id to be supplied at
dispatch, no fallback models, and no prior findings or expected verdicts.

## B.1 coordinated wave outcome

The one authorized fresh wave used shared batch id
`i198-remediation-b1-r1-wave1` against frozen target
`4fdca00411f35fea1c1a2f801fefdf8b9e05076c`. Its terminal facts are:

- Codex completed a direct-run peer review, produced a mechanically shaped
  artifact and receipt, and returned `Request changes`.
- Gemini/AGY completed a static-inspection alignment review, produced a
  mechanically shaped artifact and receipt, and returned `Approve`.
- GLM's OpenCode attempt exited 0 without a verdict-shaped artifact. The
  wrapper truthfully recorded the row as `failed` with
  `opencode_dispatch_failure_class: rate-limit-429`; it produced no review
  artifact, receipt, promoted-written-file source, or same-capture S6a
  sidecar. The wrapper exited 1.
- The shared inventory therefore contains exactly two receipts. Running the
  exact `verify-family-dispatch --require-complete` check exited 1 on the
  failed GLM row after verifying the two completed rows. No retry,
  substitution, or provider-limited fallback was performed.

The Codex review reported four candidate findings for canonical B.3
adjudication:

1. The multiplexed AGY transcript-final recovery path may still classify
   completed review prose as auth-unavailable before recovered terminal prose
   is assigned completed-response provenance.
2. The target guard may accept an explicitly null `review_target_commit`
   because omission and null share the same lookup result, and may accept
   quoted surrounding whitespace because the value is stripped before the
   raw-shape test.
3. The completed-review regression does not use a phrase that hits only the
   generic auth matcher, leaving that suppression path insufficiently
   mutation-sensitive.
4. The kickoff retains stale exact-path/byte-identity wording that does not
   name the later-authorized parity paths.

These are reviewer findings, not Meta-authored conclusions. The external
Claude B.3 consolidator must adjudicate them and the incomplete GLM seat; it
cannot certify B.1 or open D.2.

During the Codex subprocess, two packet-control documents were temporarily
restored and staged to their frozen-target versions despite the read-only
prompt. Meta detected the side effect before evidence preservation and restored
both `docs/logs/2026-07-13_i198-remediation.md` and
`docs/trackers/i198-remediation.md` to the packet commit. No product file,
result, receipt, raw capture, or review artifact was altered by that recovery.

## B.1 evidence-preservation checks

- The receipt inventory validates against
  `manifest/lifecycle-receipt-inventory.schema.yaml` and a separate structural
  assertion confirms three result rows, exactly two receipts, one shared batch,
  no fallback, completed Codex/Gemini rows, and the failed GLM row.
- Structured route-redaction validation passes all three result rows. The
  conservative raw-text entropy scan reports only non-alphanumeric
  path/prose/identifier shapes; its sole specific key-literal report is the
  exact fake `agy auth:` line from the committed AGY regression fixture. No
  bearer, API-key, OAuth, JWT, credential URL, or alphanumeric-only entropy
  shape was detected. The wrapper-owned evidence remains byte-unchanged.
- `verify-watch-item.sh` passes both completed artifacts. The exact
  `verify-family-dispatch --require-complete` command exits 1 only because the
  GLM result status is failed, while independently passing the Codex and Gemini
  artifacts.
- `verify-changed-path-scope.sh` reports all 35 current changed paths in scope,
  and the staged diff check excluding immutable `.raw/` captures exits 0. The
  full staged `git diff --check` truthfully exits nonzero on 594 trailing-space
  diagnostics confined to two wrapper-owned raw stderr captures. Those bytes
  remain unchanged because normalizing them would invalidate their recorded
  hashes; no product, control, prompt, result, receipt, or review-artifact path
  has a whitespace diagnostic.

`HALTED: review-blocked — i198-remediation B.1 wave preserved with two completed seats, one failed GLM seat, and a Codex Request changes verdict; require-complete failed; B.3 adjudication pending; no retry/fallback authorized; strict P3 not certified; #198 remains open`

## B.3 adjudication packet

The immutable B.1 wave was committed at
`6204200eaf1c682c70758e6d8f6d584fcf7f5a69` before preparing a separate
non-counted B.3 bundle. The bundle routes one external Claude
meta-consolidator, consumes only the two real verdict artifacts plus the failed
GLM result as a failed-dispatch input, appends no lifecycle receipt, and stages
its artifact under `review-board/i198-remediation/` for later byte-identical
promotion to the canonical `docs/reviews/` path. Its contract uses
`status: completed` for the completed adjudication task while requiring a
non-approving bare verdict, `strict_p3_certified: false`, D.2 withheld, and #198
open. It cannot launder the missing GLM seat or emit a successful lifecycle
status.

## B.3 terminal outcome

The first local wrapper start was blocked before provider invocation because the
filesystem sandbox could not create the wrapper-owned prompt snapshot. It left
no capture, result row, artifact, or receipt. The same audited packet then ran
with the required worktree write access; this was an infrastructure permission
correction, not a provider retry.

The external Claude task completed with a wrapper-generated result and a
verdict-shaped staging artifact. It returned bare `Request changes`, kept GLM
explicitly absent, kept D.2 withheld and #198 open, and independently reproduced
the Codex multiplexed transcript-final blocker: recovered terminal review prose
containing auth vocabulary can be classified before transcript recovery and
rewrite exit 0 to 1, preventing the recovery path from running. It adjudicated
the target null/whitespace behavior and generic-matcher fixture gap as
should-fix, and the stale kickoff scope wording as documentation-only.

The artifact lint passes and `verify-watch-item.sh` passes three artifacts, but
the exact B.3 `verify-family-dispatch --require-complete` command exits 1 on one
F34 violation: Claude overlaps `deliverable_author_families: [claude]`, while
the verdict omitted `self_review: true` and the manifest has no matching B.3
entry in `self_review_caveats[]`. That is a Meta packet-authoring defect. The
wrapper-owned artifact and result remain byte-unchanged; they are preserved as
diagnostic evidence but are not promoted to the canonical `docs/reviews/` path.
No B.3 retry, B.1 retry, fallback, substitution, or later lifecycle dispatch was
performed. Structured and text route-redaction checks pass all four B.3 evidence
files.

`HALTED: review-blocked — B.1 preserved noncertifying with two completed seats, one failed GLM seat, and a Codex Request changes verdict; external Claude B.3 also returned Request changes but failed F34 self-review verification; no retry/fallback authorized; D.2 withheld; strict P3 not certified; #198 remains open`
