---
id: log_20260726_wave-1-evidence-rfc-closeout
type: log
status: active
event_type: decision
source: cli
branch: codex/wave-1-evidence-rfc
created: '2026-07-26'
---

# wave-1-evidence-rfc-closeout

## Context

Wave 1 Lane D — the **design-only** RFC for issue #214 (relocating the lifecycle
evidence corpus out of the product tree), `docs/v2/i214-evidence-location-rfc.md`.

The external board was already **COMPLETE** when this closeout began. No provider was
dispatched and no review was re-run. Three rounds ran against a hard ceiling of three
on three immutable targets:

| Round | Reviewed SHA | codex | glm |
|---|---|---|---|
| B.1 | `bcf3bbe` | Request changes (3×P1, 2×P2) | Request changes (P1 laundering) |
| D.2 | `eee01b3` | Request changes (2×P1) | **Concur** |
| D.5 | `0e8146d` | **Request changes (1 remaining P1)** | **Concur** |

The board therefore **closed with one P1 open** — codex's D.5 finding that §4.6 /
A12's claimed *pre-publication* origin anchor has no temporal or snapshot binding.
`gemini`/AGY was version-gated at 1.0.8 below the 1.1.1 certifying gate in every
round under the standing maintainer no-upgrade ruling of 2026-07-17, so only two
distinct non-author families could ever hold seats and the strict-P3 ≥3-family quorum
was **structurally infeasible**.

Two jobs: dispose of the open A12 finding with evidence, and complete the local
lifecycle so the canonical provider-limited verifier exits zero, plus D.6 and Phase E.

## Decision

**1. A12 is classified (A) — an in-scope design blocker — and is CONCEDED, by
RETRACTION of the overclaim rather than by adding a mechanism.**

codex is right. A12 as specified verifies only that `origin.commit` is reachable from
a declared product ref **at verification time**, while §4.6 claimed the bound object
"already existed in committed history before publication," that forging costs "a
history rewrite plus a force-push," and that the anchor is "publisher-unforgeable."
An actor that can publish evidence *and* land an ordinary **fast-forward** commit at
the receipt's own recorded path defeats all three — no receipt rewrite, no history
rewrite, no force-push. It bites hardest exactly where A12 is load-bearing: for the
**1059 of 1743** citations with no receipt sha256 the receipt constrains only the
*path*, and the path is the one the attacker writes to.

A **frozen pre-publication cutoff** — the finding's other offered disposition — was
evaluated first and rejected as unspecifiable at this rung.

**2. RFC revision 4 is a POST-BOARD correction. The D.5 verdicts are preserved.**
`codex: Request changes` / `glm: Concur` stand exactly as filed against `0e8146d`.
**No Round 4** was run, dispatched, or requested. Revision 4 has been reviewed by
**no** external seat and carries **no** re-approval.

**3. Six seats ran and all six are receipt-attested — after a correction.** Initially
only three receipts existed, because the three glm dispatch-**result** files were absent
from the canonical board, and the gap was DISCLOSED rather than filled: hand-authoring
them would have made `verify-lifecycle.sh` green and would have been precisely the
receipt→artifact laundering this RFC exists to describe. That refusal was right. The
absence, however, was a meta-orchestrator NORMALIZATION DEFECT, not an evidence gap —
per-seat isolation gives every seat its own `<phase>-dispatch-result.yaml`, and the
normalization step copied with an `if not tgt.exists()` guard, so codex won each filename
and glm's files were silently skipped. The real results were in the seat worktrees all
along. They were merged (results and, symmetrically, intents — otherwise every merged
result became an `orphan-result`), the inventory went 3 → 6, and every merged glm value
was cross-checked against wrapper-owned evidence committed at `3daa350` BEFORE the merge.
No receipt and no dispatch result was hand-authored at any point.

**4. Recommendation for the PR body: `Closes #214`**, on the design-only acceptance
contract, with the counter-argument stated fairly in the retro. Closure itself
remains maintainer-deferred.

> **SUPERSEDED — see `## Amendment 1` at the end of this log.** The disposition of record
> is **`Refs #214`**; #214 stays **OPEN**. D.6 is **FAILED**.

## Rationale

**Why retraction beats a cutoff.** Every candidate witness of "before publication" is
written by the same actor: ref tips recorded in the publication descriptor or
`_index/MANIFEST.jcs` are publisher-authored (advance the ref first, record the
advanced tip); a fast-forward-only "cutoff" ref is updated by the publishing
authority and fast-forward is the attack's own motion; reflogs are local, never
fetched and not tamper-evident; committer and author dates are attacker-chosen
strings. An unforgeable ordering requires a signed, independently timestamped
attestation over ref state — the **#66** rung, fenced out of this RFC by §1, N3 and
I4. A design-only RFC *can* write a cutoff down; it cannot write a **sound** one
here, and writing an unsound one would repeat the exact error the finding names.

**Why the finding is in scope and not deferrable.** It is a claim/mechanism mismatch,
not an implementation detail: no implementation of H8 could repair a property absent
from A12's specification. #214's acceptance contract is design-complete review of
this RFC's stated properties, and this lane's whole board history — §7.1's
crash-safety retraction, G6's retraction, the self-reported 1059/1743 — is the
enforcement of the rule that the document does not claim what it cannot verify.

**Why glm's `Concur` did not reach it.** glm leaned on §8.1's true statement that
"neither A11 nor A12 restores G6" and on the RFC's honest disclosure of A11/A12's
ineffectiveness against the byte-identical publisher. Both hold. But **G6 was a
different claim** (production provenance); pre-publication existence and
publisher-unforgeability were a *separate* claim about A12 that the G6 disclosure did
not discharge. glm also wrote that "once the path is fixed, `origin.blob` is fixed by
history" — true only if history is frozen, and history grows forward. Revision 3's
own counter-argument ("the rewrite would have to rewrite the receipt") holds only for
the 684 A11-evaluable rows, which is precisely where A11 already pins the bytes.

**Precedent.** This is the third retraction in the RFC's history and the same move
each time — §7.1 (revision 2), G6 (revision 3), A12's scope (revision 4). The D.5
verifier had already accepted the pattern in the same review: *"P1a's honest
retraction is an acceptable disposition."* An honest bounded claim beats an
unachievable strong one.

## Consequences

**RFC revision 4 (`revision: 3` → `4`).** §4.6 retitled, with an explicit RETRACTED
block quoting all three withdrawn claims, a new `R4-A12-SCOPE` paragraph restating
A12 as a **verification-time history-existence check**, the attack written out, the
cutoff-rejection analysis, and residual force restated **conditionally** on publish
authority being separated from product-ref write authority. Corrected to match: §8.1,
§12.2, §13.1, §13.2, §3 (G6′), §4.4.1, §1, §0.2, Appendix C.1. New: §0.3 (revision-4
record), **N12** (no temporal and no unforgeability claim), **H9** (publish-authority
separation preflight), bounded **H8**, §17 (D.5 outcome; plus retraction of a stale
"transmission not authorized" sentence that had been factually wrong for three
rounds), and **Appendix D** (full finding disposition). Revision 3's reviewed wording
is retained wherever it is a historical record and marked corrected rather than
silently edited.

**Falsification, not assertion.** A four-signature prose-tolerant predicate over the
RFC exits **0** at revision 4 and exits **1** against `0e8146d` — the exact blob the
D.5 board reviewed — on all four signatures. Recorded at
`review-board/wave-1-evidence-rfc/post-board-evidence/a12-scope-retraction-falsification.txt`
and gated as D.6 row 6.

**Lifecycle artifacts created.** `manifests/wave-1-evidence-rfc.yaml`;
`review-board/wave-1-evidence-rfc/lifecycle-receipts.yaml` (3 codex receipts, schema
v2, all `provider_limited_fallback: true`); `route-readiness.yaml` (all six seats);
`A12-post-board-disposition.md`; `blockage-evidence/*.txt` (2, hash-bound);
`post-board-evidence/*.txt`; `final-approval.md` (D.6, 24 rows, all PASSED);
`docs/retros/wave-1-evidence-rfc-retro.md` (Phase E).
> **Counts in this paragraph are the state at `3daa350` and are now stale.** The inventory
> carries **6** receipts (see Consequences → Posture), and D.6 carries **30** rows of which
> **two** are **FAILED** — row 25 (`## Amendment 1`) and row 9 (`## Amendment 2`).

**Validation (honest exit codes; `LLM_DEV_VERIFY_LIVE_PROBES` unset).**

| Command | Exit |
|---|---|
| `verify-frontmatter.sh` | 0 |
| `verify-schema.sh --manifest manifests/wave-1-evidence-rfc.yaml` | 0 |
| `verify-lifecycle.sh … --mode provider-limited-fallback` | **0** — `status=provider_limited_fallback_complete` |
| `verify-lifecycle.sh … --mode strict-p3` | 1 — `status=manifest_valid` (certification mechanically refused) |
| `verify-d6-gate.sh … final-approval.md` (no `--strict-p3`) | 0 — 24 rows — **SUPERSEDED TWICE: now 1, on TWO rows — 25 (Amendment 1) and 9 (Amendment 2). 29 of 31 rows pass.** |
| `git diff --check` | 0 — **SUPERSEDED: vacuous on a clean checkout. The committed-range form exits 2 on one archival file; see Amendment 1 and D.6 rows 24 / 28.** |
| `verify-all.sh` run 1 (pre-commit, load 13.4) | **1** — `dispatch-timeout-fixture.sh` case A only |
| `verify-all.sh` run 2 (pre-commit, load ~6.9) | **0** — PASSED (2 disclosed skips) |
| `verify-all.sh` run 3 (at `132aa73`, load 25.8) | **1** — same fixture, cases A + E |
| `verify-all.sh` run 4 (at `132aa73`, load ~10.8) | **0** — PASSED (2 disclosed skips) |
| `verify-all.sh` run 5 (at `3d6d9be`, load ~7.8) | **0** — PASSED (2 disclosed skips); fixture passed first attempt |

All five runs are disclosed in D.6 and the retro. Every failure was in exactly one
fixture and in no other. That fixture passed standalone (12/12) on the pre-commit tree
and again at `132aa73`; its one standalone failure, at load average 40.13, named the
cause outright — `PermissionError: [Errno 1] Operation not permitted` from `os.killpg`
in `scripts/_lib/process_timeout.py:86`, a host process-signalling condition under
extreme contention. This delta touches nothing under `scripts/`, so it cannot affect
that fixture.

**Posture.** `provider_limited_fallback_complete` with **six** receipts across six seats;
**strict P3 NOT certified**; maintainer release actions deferred. Certification is
**HELD** — six receipts across TWO families is not the three distinct non-author families
the quorum requires. Two `blocking` re-adjudication items pending:
`ra-gemini-agy-version-gate` and `ra-a12-rev4-unreviewed`. The
`hrg-glm-dispatch-result-not-normalized` gap disposition is **RETIRED**: there was no gap,
only a normalization filename collision, and it is corrected with independent verification
against pre-merge committed evidence.

**Concurrency.** All three rounds ran their two seats concurrently — overlaps of 98 s
(B.1), 96 s (D.2) and 108 s (D.5), computed from wrapper-owned timestamps. No
`dispatch_batch_id` was recorded, so `verify-lifecycle` emits three advisory `F37-info`
lines and the mechanical attestation is absent. Reported as a measurement, not claimed as
an attestation.

**Preserved.** `bcf3bbe`, `eee01b3` and `0e8146d` are all still ancestors of HEAD;
nothing was amended, rebased or force-updated. Closeout commit `3daa350` is additive.

**Not done, deliberately.** No push, PR, merge, tag, release, GitHub write, issue
closure, provider dispatch, or `--no-verify`. Shared trackers were **not** edited —
the reconciliation content for both #214 surfaces is delivered in the retro's
`## Tracker reconciliation` section for the integration layer to apply, because
editing a cross-lane tracker from one of four concurrent lane branches is the
collision the isolation protocol exists to prevent. Two untracked
`examples/.model-routing-opencode-*` fixture-residue directories are neither staged
nor committed; a cleanup `rm` was denied locally and the denial was not worked
around.

## Amendment 1 — maintainer falsification review of PR #260 (2026-07-26)

A **maintainer falsification review** of PR #260 (head `58412e3`) returned **`Request
changes`**: four P1s and one P2. This amendment records the corrections. It is **not a
Round 4**: no provider was dispatched, no review seat was occupied, and RFC revision 4
remains **externally unreviewed**. The D.5 verdicts of record are unchanged. All five
findings were **conceded**; none was rebutted.

**The headline correction: D.6 is now FAILED, and the earlier PASSED is withdrawn.**
`final-approval.md` had declared PASSED while stating, in the same document, that the
terminal P1 was open, that no reviewer had closed it, that revision 4 was externally
unreviewed and that its queue item was `blocking` — reaching PASSED by redefining the
`blocker-closure` gate category to mean "dispositioned on the record".
`templates/07-final-approval-gate.md` defines it as "no open / preserved blocker lines
remain in any canonical verdict", and `framework.md` P5 makes a single evidence-carrying
blocker override two approvals. The redefinition is withdrawn; the canonical predicate is
now gate row **25**, marked **FAILED**, and `verify-d6-gate.sh` exits **1** by design.
Closure requires either a **fresh external review** on a freshly pinned target
(`ra-a12-rev4-unreviewed`, `blocking`) or an **explicit maintainer override of the gate
semantics on the record**. Neither is available to the orchestrator.

**The other four:**

- **RFC §8.1 (P1-B).** The tier-1 predicate demanded recorded sha256 **and size**. No
  receipt records a size on any row (**0 of 1743** citations), and **1059 of 1743**
  citations carry no sha256 — so as written it rejected the whole corpus the RFC exists to
  migrate. A4 is removed from the tier-1 predicate; A3-legacy is mandatory where a hash
  exists and `unevaluated` where none does; both row classes and what each fails to prove
  are tabulated; the A11-subsumption claim is narrowed to "only where A3-legacy is
  evaluable"; a recorded **hash/size backfill** procedure is specified as the route to
  byte-verifiability, and §12.2 now forbids counting any row byte-verified on a hash it
  does not have. A3/A4 stay unconditional at tiers 2–3.
- **RFC §12.1 (P1-C).** Migration verified "every row resolves under A1–A12" *before*
  deleting the legacy copies, while §8.1's resolution order prefers that still-present
  path — so preflight could pass entirely through tier 1 and the first relocated-tier
  failure would surface only *after* deletion. New **§12.1.1 `relocated-only`
  verification mode** disables tier 1 outright, types tier-1-only resolvability as
  `E_RELOCATED_UNRESOLVED`, and fails any `unevaluated` condition; a new **step-5 removal
  gate** admits the deletion commit only against a recorded relocated-only result covering
  100% of rows and slots with zero failures.
- **Per-seat evidence (P1-D).** The merge was **under-bound**: only `prompt_sha256`,
  `artifact_sha256` and `ended_at`/`captured_at` were bound to pre-merge attestations,
  leaving `status`, `started_at`, `exit_code`, CLI/model and the raw/stderr hashes
  unbound. All six **original** per-seat `<phase>-dispatch-result.yaml` files are now
  committed **byte-for-byte** as `<phase>-dispatch-result.<seat>.yaml`, hash-recorded in
  `per-seat-normalization.yaml` → `original_per_seat_dispatch_results[]`, and gate-checked
  for **deep equality of every field of every record** against the canonical merged
  results (rows 26–27; 7 records across 3 phases). Receipt count that survives: **6**,
  across **two** families — unchanged.
- **P2, both parts reproduced.** `route-readiness.yaml` cited
  `docs/v2/handoffs/2026-07-25_per-seat-worktree-isolation-protocol.md`, which does not
  exist at HEAD (an untracked control-plane file); the protocol is now committed verbatim
  in-lane and the reference redirected (row 29). Row 24's bare `git diff --check` was
  vacuous on a clean checkout; it now inspects `base..HEAD` with exactly one explicitly
  named exemption — the archival `.diff.txt` capture — whose blob oid is gate-proven
  unchanged since `3daa350` (row 28). **Archival bytes were not rewritten.**

**Validation after the corrections (honest exit codes; `LLM_DEV_VERIFY_LIVE_PROBES`
unset)** — see `final-approval.md` and the retro for the full table. The two changed
outcomes are `verify-d6-gate.sh … final-approval.md` → **1** (was 0; correct, by design)
and the bare `git diff --check 4e3330c..HEAD` → **2**, entirely from the one archival
capture, which row 24 exempts by name and row 28 proves unrewritten. Everything else is
unchanged and not regressed: frontmatter 0, schema 0, provider-limited-fallback lifecycle
0 (`status=provider_limited_fallback_complete`), strict-p3 1 (`status=manifest_valid`),
all three `verify-family-dispatch --require-complete` bundles 0, historical-receipt-gaps
0, re-adjudication 0, merge-authority 0, gate-categories 0.

**`verify-all.sh` — four more runs, all disclosed (runs 6–9 of nine total).**
Run **6** was **aborted by the orchestrator's own 10-minute tool timeout at load 17.59**
— not by the suite; it is recorded as having **no verdict**, neither a pass nor a failure.
Run **7** at `d3fa910` exited **1** on the documented load-sensitive
`dispatch-timeout-fixture.sh`, case **E** only (`rc=143 (want 143) survivor=YES
marker=no`), with every other check in the suite passing. Run **8** at `d3fa910` exited
**0** — `dispatch-timeout-fixture: PASS`, zero `FAIL` lines, the two standing skips
(`shellcheck` absent; NeuralWatt live probe opt-in and off). Run 8 is D.6 row 9's
evidence. Two standalone fixture reproductions are also disclosed: one failed case E with
`PermissionError: [Errno 1] Operation not permitted` from `os.killpg`; the next failed
case **A** while case E **passed** — the failing case moved between back-to-back runs of
identical code, which is contention, not a regression.

Run **9**, at the second correction commit `64c8bc6`, exited **1** on the same fixture at
load **46.65** (peak 52.27), printing the cause: `os.killpg` →
`PermissionError: [Errno 1] Operation not permitted`. So **there is no exit-0 run at the
literal terminal commit.** D.6 row 9 was reworded rather than rounded: it now claims only
what is checkable — the suite exits 0 at `d3fa910`, the commit carrying every substantive
change, **and** `64c8bc6` adds nothing but four markdown files, proven by
`test -z "$(git diff --name-only d3fa910 64c8bc6 -- . ':(exclude)*.md')" && test -z "$(git
diff --name-only d3fa910 64c8bc6 -- scripts/)"` (exit 0). It was not marked FAILED,
because that would assert the suite fails on this delta, which run 8 disproves. A reader
who declines the second conjunct should treat row 9 as unproven at HEAD — which changes
nothing, since the gate is already FAILED on row 25.

**Preserved.** `bcf3bbe`, `eee01b3`, `0e8146d` and the whole closeout chain through
`58412e3` all remain ancestors of HEAD. The corrections are **additive commits**; nothing
was amended, rebased or force-updated, and `--no-verify` was never used.

**Posture unchanged where it should be.** Certification stays **HELD**; strict-P3 remains
mechanically refused; both `blocking` re-adjudication items stay pending; **#214 stays
OPEN** — `Refs #214`, never a closing keyword.

> **The row-9 handling recorded above is SUPERSEDED by `## Amendment 2`.** The rewording
> described in the last paragraph is withdrawn; row 9 is now **FAILED**.

## Amendment 2 — ROUND-2 maintainer falsification re-review of PR #260 (2026-07-26)

**A second maintainer falsification review**, of the same PR at the later head `9bd52d8`,
returned **`Request changes — do not merge`** with **two P1s**, both internal-consistency
blockers. Still **not a Round 4**: no provider dispatched, no seat occupied, revision 4
still externally unreviewed, certification still **HELD**, **#214 still OPEN** (`Refs
#214`). Both **conceded**.

**Round-2 P1-A — D.6 substituted a weaker test prerequisite than the manifest declares, so
row 9 is now FAILED.** The gate preamble said the manifest carries **eight**
`gate_prerequisites`; it declares **nine** (`grep -c '^  - id: G-'` → `9`). The ninth,
`G-test-1`, requires an exit-0 `bash scripts/verify-all.sh` **at the terminal head**. Row 9
had been reworded to the conjunction "exit-0 at `d3fa910`" + "the later delta is
markdown-only" and marked **PASSED** — a different, weaker prerequisite, however honestly
its own scope was described. Conceded without rebuttal. Now: gate rows **1–9** are the
manifest's nine prerequisites with its own ids and commands, rows **10–30** are the D.6-side
additions, and **row 9 is FAILED**. The reason is structural, and it is stated in the
artifact rather than discovered again later: **recording a run requires a commit, and that
commit becomes the new terminal head**, so the newest recorded run is permanently one commit
behind HEAD. No author can discharge this row for any deliverable. `verify-d6-gate.sh` now
fails on **two** rows — **9 and 25** — and `failed_rows: ["9", "25"]`.

**What that does NOT say:** it does not say the suite regresses on this delta. Run 8 at
`d3fa910` — the commit carrying every substantive change — exits **0** with zero `FAIL`
lines, nothing under `scripts/` changed anywhere in this lane, and the post-`d3fa910` delta
is markdown only. Those facts are preserved as evidence; they are simply no longer counted
as the row's pass. Row 9 closes when the **maintainer** runs the suite at the published head
and records the exit code — one command, unavailable to the orchestrator only because the
orchestrator cannot produce a record postdating its own last commit. This is carried to the
Phase E retro as a **framework gap** (lesson 18), together with the observation that commit
`58412e3` ("record verify-all run 5 at the terminal commit") did the same thing, which is
why it read as precedent rather than as a bug.

**Round-2 P1-B — the RFC's own backfill violated its own no-restamping invariant.** RFC
§8.1's hash/size backfill, the **only** route the document offered to make the **1059**
unhashed tier-1 citations byte-verifiable, told the implementer to write hash, size, commit
and timestamp **into each historical receipt row** — contradicting **I5**, **§10.2**, the
**§12.3** guarantee and **N5** in the same document, and re-creating the capability the B.1
board had already forced out of handle **H2** for that exact reason. Conceded. **Option 1
taken:** the backfill now appends to a separate **hash-backfill sidecar**
(`manifests/evidence-backfill/<deliverable_id>.<UTC>.jcs`, schema
`evidence-hash-backfill/1`), keyed by the §4.2 occurrence key `(run_id, slot)`, referencing
the receipt by blob/commit oid only, with the receipt's blob oid provably unchanged. That is
the shape **I5 already mandates**, so **no invariant is re-scoped** and no fresh review debt
is created — option 2 (re-scope I5 and every dependent guarantee) was rejected for exactly
that reason. New D.6 row **30** proves both halves mechanically: the sidecar text is absent
at `9bd52d8`, and I5 / §10.2 / §12.3 / N5 are **byte-identical** to `9bd52d8`. Recorded in
RFC **§0.5**. Honest residual unchanged: the backfilled binding is weaker than a
capture-time hash, the capture→`C` interval stays unbound for those 1059 citations, and only
**#66** reaches capture-time binding.

**`verify-all` run 10 — solo, clean tree, deferred to a quiet host, and still exit 1.**
Disclosed in full. At commit `d8b0280`, the run waited through **31 load polls** (host
between 19 and 72, driven by another workload on the same machine) until the 1-minute
average fell to **9.54**, then ran alone against a clean tree (`TREE_DIRTY=0`). Duration
20:45:45Z→21:02:24Z (**16m 39s**). Exit **1**, with exactly **3 `FAIL` lines**, all in
`dispatch-timeout-fixture.sh`: cases **A** (`grandchild survived`,
`result/diagnostic assertions`) and **E** (`helper-signal: rc=1 (want 143) survivor=YES
marker=no`), the latter again printing `os.killpg(pgid, signal.SIGKILL)` →
`PermissionError: [Errno 1] Operation not permitted`. Load had reached **45.18** by the end.
Every other check passed. So there is **still no exit-0 run at the terminal head**, and D.6
row 9 remains **FAILED** — run 10 does not change the gate outcome, it removes the last
reason to think an exit-0 terminal-head run was one quiet host away. Contention is still the
best explanation (the failing case migrated again, and load climbed fourfold during the
run), but this is the first failure that cannot be attributed to a visibly loaded host at
*start*, and it is escalated in the retro as lesson 19 rather than disclosed a fifth time.
Running total: **10** runs — 4 clean, 5 failed, 1 aborted with no verdict.

**Also added in this pass: gate row 31**, a mechanical reconciliation of the manifest's nine
`gate_prerequisites` against gate-table rows 1–9 by id *and* declared command. Round-2 P1-A
was possible because a prose preamble claimed "eight … verbatim" over a table whose ninth
row stated something else; prose cannot catch that and a list diff can.

## Closing-keyword hazard found in commit 3daa350 (not part of either review)

While verifying that no commit message on this branch carries a closing keyword for #214, I
found one. **`3daa350`** — a preserved, published ancestor — contains: "Recommendation for
the PR body is `` `Closes #214` `` on the design-only acceptance contract…". Written as a
recommendation *about* the PR body, in backticks; still the literal keyword, in a commit
message, on a branch destined for a PR.

GitHub's docs on linking a pull request to an issue state that closing keywords **in a
commit message** close the issue when the commit is merged into the default branch, and say
nothing about backticks exempting them — a commit message is plain text, so the backticks
are literal and do not break the word boundary before `Closes`. **Treat as capable of
auto-closing #214 on merge**, which contradicts the maintainer's confirmed `Refs #214`
disposition.

**Then I reproduced it while documenting it.** `1f17cb9`, the commit that added the hazard
record, quoted `3daa350`'s offending sentence verbatim in its own message — so there are now
**two** affected commits, and I authored the second. Not amended: amend/rebase/force-update
are forbidden here without exception, push state irrelevant. Disclosed additively instead.
The recommended recovery is unchanged and unaffected by the count, which is the practical
reason it is the right recovery. The generalisable point is in retro lesson 20: a warning that
quotes its own trigger is a second trigger, and the one-line pre-commit grep that finally
caught this belonged before the commit, not after.

**Not fixable from inside this lane:** repair means rewriting a published ancestor's message
(amend/rebase/force-push — all forbidden, and `3daa350` must remain an ancestor, which D.6
row 2 gates), and no additive commit can retract a keyword in an earlier commit message
because GitHub evaluates each commit independently. **Recommended recovery: squash-merge with
a hand-edited message that omits the keyword** — only the curated squash commit reaches the
default branch. Merge-commit and rebase-merge both carry `3daa350`'s message across and leave
the hazard live. Recorded in `route-readiness.yaml` → `closing_keyword_hazard`, in D.6's
`## Closing-keyword hazard in commit 3daa350`, and as retro lesson 20.

**Preserved.** All twelve prior commits — `bcf3bbe`, `eee01b3`, `0e8146d`, `3daa350`,
`132aa73`, `56a32b2`, `869d001`, `3d6d9be`, `58412e3`, `d3fa910`, `64c8bc6`, `9bd52d8` —
remain ancestors of HEAD. Additive commits only; nothing amended, rebased or force-updated;
`--no-verify` never used; no evidence file moved; no product code, resolver or ref tooling
touched.

## Amendment 3 — final pre-review pass: `origin/main` merged, three self-found RFC closures, and the maintainer's exceptional row-25 re-review authority (2026-07-26)

**Not a round, and not a dispatch.** No provider was contacted in this pass; dispatch of the
authorized seat belongs to the meta-orchestrator. This pass exists because the target is about
to be pinned for review, so anything the reviewed design should contain had to land now.

### 1. `origin/main` merged at `35c2320` (PR #262)

`git merge origin/main` — a **merge**, never a rebase. **No conflict:** this lane touches none
of the files that merge carries (`.gitattributes`, Lane A's route-reliability board,
`examples/` fixtures, `scripts/_lib/`, `scripts/dispatch-family-review.sh`,
`scripts/verify-dispatch-shape.sh`), so unlike the sibling lane there was nothing to resolve.
Merge commit: `eab95d1`.

PR #262 fixes the `killpg` EPERM crash in the timeout reaper and makes the dispatch-timeout
survivor sentinel provable, so `examples/dispatch-timeout-fixture.sh` — the single fixture
behind every failed `verify-all` run in this lane's run table — is deterministic again. **That
removes the CAUSE of those failures and changes NOTHING about D.6 row 9**, which declares a
*published exit-0 run at the final head*. A more reliable fixture makes the maintainer's one
run more likely to succeed; it does not constitute that run. **Row 9 stays FAILED.**

**One gate row had to be re-based to stay true, and it is disclosed rather than quietly
edited.** D.6 row 1 (`G-scope-1`) measured the lane's delta from the **wave** base
`4e3330cc`. Post-merge that range contains **63 files belonging to other lanes**, so the row
would have FAILED while attributing Lane A's work to this lane. Re-pinned to the integration
commit `35c2320`, in the manifest and in rows 1 and 24 together (row 31 requires row 1 to carry
the manifest command verbatim). **The excluded-path set is unchanged** — the row is neither
weaker nor narrower. The wave base is preserved unedited as `route-readiness.yaml` → `base_sha`,
which every board prompt cites; the new value is recorded as `integration_base_sha`. Retro
lesson 22.

### 2. The maintainer authority decision for D.6 row 25, recorded verbatim

> One Codex verifier re-review is authorized against a freshly pinned PR #260 target. It must
> review the original A12 blocker and the complete post-D.5 RFC delta. It is advisory and
> non-certifying: strict-P3 remains held, #214 remains open, and no further round is
> automatically authorized. A clean verdict may supersede the original Codex blocker for D.6
> row 25. A new blocker or `Request changes` leaves row 25 failed.

**Precedent:** **#122 / PR #235** — the maintainer-authorized exceptional re-review beyond the
Round-3 ceiling. The recognized shape is an authorized **single** seat against a **freshly
pinned** target, never a fourth round of a board closed at its ceiling. The maintainer's own
decision record is archived **outside this branch**, in the maintainer's checkout, as
`docs/logs/2026-07-26_review-pr259-r4-pr262-merge-grant-pr260-row25-auth.md`; it is referenced
**by name only** and its contents are not reproduced, summarized or inferred anywhere.

**One** seat · **advisory** · **non-certifying** · **not a Round 4** (the closed D.5 board is
not reopened and the seat reviews a newly pinned target, so `round_4_run: false` stays
accurate) · strict-P3 stays **HELD** · **#214 stays OPEN** · **no follow-on seat authorized**
(a new finding routes to a maintainer decision).

**Row 25 is STILL FAILED.** A clean verdict *may* supersede the original codex blocker for the
row; `Request changes`, or any new blocker, leaves it FAILED. Until that verdict is on the
record the row is FAILED, and pre-marking it on the strength of the *authorization* would be
the disposition-as-closure defect of Amendment 1 a third time — permission to be reviewed is
not review.

Recorded in `review-board/wave-1-evidence-rfc/A12-post-board-disposition.md` §10,
`review-board/wave-1-evidence-rfc/route-readiness.yaml` →
`d6_gate.row_25_terminal_re_review_authority`, RFC §0.6.1, and the Phase-E retro. **Sections
1–9 of the disposition record are left unedited**: every earlier statement that no Round 4 had
run was true when written. The new record supersedes **forward only** and says so.

### 3. Three internal RFC defects closed — none reviewer-found (RFC §0.6)

The §0.4 and §0.5 passes each repaired a reviewer-found defect and each left a smaller one in
the text it added. This pass audited exactly those two additions:

1. **A phantom `A4-legacy`** — §8.1's backfill step 5 promoted "A3-legacy and A4-legacy" to
   mandatory, and **no `A4-legacy` exists**: the §0.4 pass had removed A4 from the tier-1
   predicate because no receipt records a size. Closed by naming the condition backfill really
   creates — **A3-sidecar**, defined with the predicate, explicitly weaker than A3-legacy, with
   an explicit statement that backfill does **not** reinstate A4 at tier 1.
2. **`unevaluated` was load-bearing in §8.1, §12.1.1 and §12.2 and typed in none.**
   **`E_CONDITION_UNEVALUATED`** added to §8.2 with its disposition stated **per context**,
   because it is honestly not the same outcome at tier 1, in `relocated-only` mode, and in the
   eligibility gate.
3. **A destructive gate depended on an unnamed artifact** — §12.1 step 5 admits the *removal*
   commit only against a recorded `relocated-only` verification result that had no path, schema
   or owning handle. Closed:
   `manifests/evidence-relocated-only/<deliverable_id>.<UTC>.jcs`, schema
   `evidence-relocated-only-verification/1`, owned by **H1**.

**Second-order find:** row 31 — added in Amendment 2's pass specifically to make
table↔manifest drift non-recurrable — **could not see past its own reproduction cell** (it
split the table on bare `## Gate table` / `## Category coverage` strings that occur inside that
cell), and pinned no row **total**, so `route-readiness.yaml` → `rows_total`/`rows_passed` had
already drifted to `30`/`28` against a 31-row table. Both fixed and disclosed in row 31. Retro
lesson 23.

**Two new gate rows, so this pass is checkable on the same terms as the ones before it:**
**row 32** pins the three closures as present-now / absent-at-`d2739e5` and re-proves the four
invariants across this pass; **row 33** asserts all fourteen preserved ancestors. Gate table is
now **33 rows, 31 passing, rows 9 and 25 FAILED**.

### 4. No invariant moved

**I5** (§3), **§10.2**, the **§12.3** guarantee row and **N5** are byte-identical to
`9bd52d8`. Row 30 still proves it at this head (exit 0), and row 32 re-proves it across
`d2739e5`..HEAD. No goal restored, no non-claim withdrawn, no condition weakened,
`revision: 4` deliberately not bumped.

### 5. Validation, with observed exit codes

| Command | Exit |
|---|---|
| `bash scripts/verify-frontmatter.sh` | **0** |
| `bash scripts/verify-schema.sh --manifest manifests/wave-1-evidence-rfc.yaml` | **0** |
| `bash scripts/verify-lifecycle.sh manifests/wave-1-evidence-rfc.yaml --mode provider-limited-fallback` | **0** (`status=provider_limited_fallback_complete`) |
| `bash scripts/verify-lifecycle.sh manifests/wave-1-evidence-rfc.yaml --mode strict-p3` | **1** — expected (`status=manifest_valid`) |
| `bash scripts/verify-d6-gate.sh review-board/wave-1-evidence-rfc/final-approval.md` | **1** — expected, naming rows **9** and **25** and no others |
| `bash scripts/verify-re-adjudication.sh manifests/wave-1-evidence-rfc.yaml` | **0** (2 blocking items, still pending) |
| `git diff --check origin/main..HEAD` | **2** — 63 diagnostics, all inside `review-board/wave-1-evidence-rfc/.diff.txt` and no other file |

**`bash scripts/verify-all.sh` was deliberately NOT run.** Per the maintainer's sequence the
suite runs at the **final published head** after the review concludes; running it here would
burn 15+ minutes on a head about to move, and recording the result would create another commit
that moves it again — the exact in-band impossibility row 9 documents. The ten runs already in
the record are unchanged and are not re-credited.

**Preserved.** All thirteen prior commits — `bcf3bbe`, `eee01b3`, `0e8146d`, `3daa350`,
`132aa73`, `56a32b2`, `869d001`, `3d6d9be`, `58412e3`, `d3fa910`, `64c8bc6`, `9bd52d8`,
`d2739e5` — plus `35c2320` remain ancestors of HEAD (D.6 row 33). Additive commits only;
nothing amended, rebased or force-updated; `--no-verify` never used; `core.hooksPath` never
overridden; no evidence file moved; no product code, resolver or ref tooling touched; no
provider dispatched; **no commit message added in this pass contains a closing keyword for
#214** (checked with the detector before each commit).

## Amendment 4 — PR #260 merged with row 25 WAIVED, not cured (2026-07-27, Wave-1 closeout pass)

Amendments 1–3 are left unedited. Every statement in them was true when written, and Amendment 3 §2's
"**Row 25 is STILL FAILED**" is **still true at merged `main`**. This amendment supersedes forward only,
and exists so that a reader of this log has a path to the merge authority record rather than having to
find it in a GitHub comment.

**What happened after Amendment 3.** A second maintainer grant authorized one further advisory seat.
`R25B-codex-verifier` ran against `3cb660a` and returned **`Request changes`**, finding **both** of the
first seat's new P1s still open with executed counterexamples. Both were then corrected at `62b4cf7`
(§12.1.1 ten conjuncts → thirteen; fence-aware structural parsing replacing the row-32/34 greps).
**No seat reviewed those corrections.** The grant was consumed and no third grant exists.

**PR #260 then merged with D.6 FAILED.** Squash commit `1304b6a`, head `62b4cf7`, hand-edited message
carrying `Refs #214`, `closingIssuesReferences` = `[]`. `verify-d6-gate.sh` exits **1** at that tree,
`failed_rows: ["9","25"]`, across 35 rows.

**Row 25 disposition: `maintainer_waiver` — waived, NOT cured.** Recorded by the maintainer in PR #260
comment [`5087819340`](https://github.com/ohjonathan/llm-dev-framework/pull/260#issuecomment-5087819340)
(author `ohjonathan`, `2026-07-27T06:03:20Z`) before merge. It is **not** reviewer closure, **not** gate
closure, and **not** either of the two `routes_to_closure` in `route-readiness.yaml` — it is a
merge-authority act, so it is recorded outside the D.6 artifact, which the template gives no waiver row.
No commit implemented it, deliberately: that would have advanced the head past `62b4cf7`, the commit the
row-9 out-of-band exit-0 `verify-all` evidence is pinned to.

**Unchanged.** `final-approval.md` and `route-readiness.yaml` are **not edited by the closeout** — row 25
stays FAILED and the gate still exits 1. Certification stays **HELD**; `--mode strict-p3` still exits 1
with `manifest_valid`; `externally_reviewed: false`; **#214, #246 and #126 all stay OPEN**.

**New obligation.** The unreviewed corrections are now a blocking prerequisite for any #214
*implementation*, recorded as `manifests/wave-1-evidence-rfc.yaml` →
`re_adjudication_queue[ra-i214-implementation-blocked-on-external-readjudication]`. Full authority record
and the six-point review scope: `docs/logs/2026-07-27_pr260-row25-second-seat-grant-shellcheck-install.md`
§ "Amendment" and `docs/v2/handoffs/2026-07-27_wave-1-closeout-report.md` §§4–5.
