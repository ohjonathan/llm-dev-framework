---
id: log_20260727_pr260-row25-second-seat-grant-shellcheck-install
type: log
status: active
event_type: decision
source: wave-1-meta-orchestrator
branch: main
created: '2026-07-27'
---

# 2026-07-27 — Maintainer decisions: PR #260 row-25 second seat grant; shellcheck install

Two maintainer decisions taken 2026-07-27, recorded here because downstream artifacts cite them.

## Decision 1 — a SECOND authorized terminal re-review for D.6 row 25 (PR #260, issue #214)

### Why a second grant was needed

The first authorized seat (`wave-1-evidence-rfc-r25-codex-verifier`, target `02c3540`) returned
**`Request changes`**. It ruled the original A12 fast-forward blocker **superseded** — the §4.6 retraction
complete, internally consistent, and soundly reasoned after searching for an overlooked in-repo witness —
but raised **two new P1 blockers**. Under that grant's own sentence (*"A new blocker or `Request changes`
leaves row 25 failed"*), row 25 stayed **FAILED**.

That grant authorized **one** seat, was consumed, and stated *"no further round is automatically
authorized."* The corrections at `3cb660a` therefore could not move row 25 without a new maintainer
decision. The meta-orchestrator did not infer one; it presented three options (authorize another seat /
record row 25 as waived-FAILED / leave #260 unmerged) and the maintainer chose to authorize another seat.

The maintainer was explicitly told, before deciding, that **three consecutive rounds have each found a
real defect in the previous round's fix and the last two were defects in reasoning rather than code**, so
a third seat plausibly finds a third defect and row 25 stays FAILED again. The grant was made with that
risk on the record.

### The grant

> One further authorized seat, reviewing **only** the two new P1 blockers raised by the first terminal
> re-review, and the corrections made to them.

Bounds, carried verbatim into `R25B-dispatch-intent.yaml`:

| Bound | Value |
|---|---|
| `seats_authorized` | 1 |
| `standing` | advisory |
| `certifying` | false |
| `is_round_4` | false |
| `strict_p3_hold` | unchanged (HELD) |
| `issue_214_state` | open |
| `further_round_authorized` | false |
| `row_9_effect` | none |

**Pinned immutable target:** `3cb660abe32d6b20f8d51f1bbe39f4ad36e51995`.
**Scope boundary:** the original A12 blocker is **out of scope and may not be relitigated as a blocker**.
**Outcome rule:** if either P1 remains open, row 25 stays FAILED.

### What the seat was told, that a prior pass got wrong

The seat prompt records that the **meta-orchestrator's own earlier row-30 "confirmation" was unsound** —
it used a fragment-presence grep, structurally the same defect as the row it was checking, and a
follow-up extraction returned the **empty-string digest for both revisions** and proved nothing. That
confirmation is recorded as unsound in `final-approval.md`, is **cited as corroboration nowhere**, and the
seat is instructed not to treat it as evidence or repeat its method.

The seat is also specifically directed to check whether row 32's byte-identity claim became true **only
because its base was moved** from `9bd52d8` to `d2739e5`, past the commit that changed the bytes. If so
the row is a tautology, and that is a P1.

## Decision 2 — install shellcheck

The standing #259 requirement was that `verify-shellcheck.sh` and the full suite must **both exit 0**.
That requirement rested on a **false premise**, which is corrected here:

- `scripts/verify-shellcheck.sh:9,22,29-31` documents exit **2** as a deliberate soft-skip when the
  binary is absent.
- `scripts/verify-all.sh:106-108` treats exit 2 as **`skipped`**, not `failed`.

So the suite could already exit 0 with `verify-shellcheck.sh` listed under `skipped`, and the standalone
script could never exit 0 while the binary was absent — by design, not by defect. No code change in #259
could have satisfied the requirement as written.

The maintainer chose to **install the binary** rather than drop the requirement, so the check is
substantive rather than skipped. This matters because #259 adds substantial new shell code that had never
actually been shellchecked.

**Result:** `shellcheck 0.11.0` at `/opt/homebrew/bin/shellcheck`. `bash scripts/verify-shellcheck.sh` on
`main` now exits **0** with `OK (99 scripts clean at severity=warning)` — genuinely linting, not skipping.

**Consequence for #259:** its new shell surfaces (`scripts/verify-dispatch-wave.sh`,
`scripts/verify-circuit-breaker.sh`, the `dispatch-family-review.sh` deltas) are now subject to a real
lint gate for the first time, and must pass it at `severity=warning` rather than benefit from a skip.

## Standing posture — unchanged by either decision

strict-P3 remains **HELD**; `verify-lifecycle --mode strict-p3` still exits 1 with `manifest_valid`.
The ≥3-family quorum remains structurally infeasible: gemini/AGY is 1.0.8, below the 1.1.1 certifying
gate, under the standing 2026-07-17 no-upgrade ruling. #214 remains **open**. Row 9 remains **FAILED**
and is unaffected by either decision; it requires a published exit-0 `verify-all` at the exact final head.
Merge authority remains maintainer-deferred, and #260 — if ever merged — must be **squash-merged with a
hand-edited message** carrying `Refs #214` and no closing keyword, because commit messages `3daa350` and
`1f17cb9` carry live keywords that a merge commit would fire.

---

## Decision 3 — merge authorization for #259 and #260, and the row-25 waiver (2026-07-27, later)

The two sections above were written while merge authority was still deferred; they are left as they
stood. This section records what changed after them.

### The authorization

The maintainer authorized merging **both** PRs by number in-session. Before acting, the
meta-orchestrator searched `docs/`, `CLAUDE.md`, `AGENTS.md`, `scripts/`, `templates/` and `manifest/`
for a required literal merge-authority phrase and **found none documented**. The only located rule is
`docs/meta-orchestrator-role-spec-v1.0.md:211-214` §5 *Merge-authority hygiene*, which requires
"explicit current-task user authorization" without specifying wording. That standard was met by an
explicit authorization naming both PR numbers; the earlier menu selection alone was **not** treated as
sufficient for an irreversible action.

### Row 25 — waived, not cured

D.6 row 25 was **waived FAILED**, not fixed. Both authorized terminal re-reviews returned
`Request changes`; the second found both of the first's new P1 blockers still open. Those P1s were then
corrected (§12.1.1 ten conjuncts → thirteen, adding **AD11** corpus set-equality + blob-oid match
against the removal commit's parent tree, **AD12** per-condition `{condition, result, proof}` records
recomputed rather than trusted, **AD13** gate-re-derived proofs; and structural fence-aware Markdown
parsing replacing the substring greps behind rows 32/34). **Those corrections were never externally
reviewed.** The second grant authorized one seat and was consumed; there was no round 4 and none was
authorized.

The residual gap is **not a missing mechanism**. In a design-only lane there is no mechanical test for
"this prose is not semantically weaker" — an insertion can weaken an invariant without deleting a byte.
What remains is human semantic judgment, which is the structural reason a fifth round would have
produced another judgment rather than a proof.

Row 25's own history — four consecutive rounds each finding a real defect in the previous round's fix,
every round introducing all-new blocker IDs so nothing ever overlapped — is a live instance of the
**#228 treadmill defect that #259 fixes**.

**No commit implemented the waiver.** Committing it would have advanced #260's head past `62b4cf7`,
the exact commit the row-9 exit-0 `verify-all` evidence is pinned to. The tree therefore still records
row 25 as FAILED, which is true. The waiver is recorded in PR comment
`issuecomment-5087819340` and here.

### Outcome

| PR | Method | Merge commit | Head merged | Issue effect |
|---|---|---|---|---|
| #259 | squash | `a507cbb` | `a2036d4` | **#228 CLOSED** (intended); #246 left OPEN |
| #260 | squash, hand-edited message | `1304b6a` | `62b4cf7` | **no issue closed**; #214 left OPEN |

Verified after merge: `#126`, `#214`, `#246` all still **OPEN**; the only issue closed by these two
merges is `#228`. `#217`/`#198` had been closed the previous day by #258. The squash commit `1304b6a`
contains **zero** closing keywords; `a507cbb` contains keywords naming `#228` only.

The keyword hazard predicted in the section above **materialized and was caught**: while drafting
#260's squash body, a pattern scan of the meta-orchestrator's own prose found a sentence that paired a
closing keyword with `#214` while *describing* the hazard, which would itself have shut the issue. It was
reworded before posting. Both merge messages and the waiver comment were scanned for
`keyword → #number` pairs before use.

> **Reworded 2026-07-27 by the closeout pass, and disclosed rather than done silently.** The paragraph
> above previously *quoted* the offending sentence verbatim, so the file carried a live
> `keyword → #214` pair — retro lesson 20 (a warning that quotes its own trigger is a second trigger)
> committed a third time. File contents do not close issues; commit messages and PR bodies do. The
> quotation is therefore replaced by a description of it, so that no future commit message or PR body
> can reproduce the pair by quoting this record. The account of what happened is unchanged.

Squash-merging both PRs made `#259`'s tree and `#260`'s tree land as one history for the first time.
The `a507cbb` tree is **byte-identical** to `a2036d4` (tree `271759f0`), so the exit-0 `verify-all`
recorded for #259 applies to merged main verbatim.

The **Lane B ∪ Lane D union had never been covered by any rehearsal** — the serial integration
rehearsal was A→B→C only, and Lane D was carried as independent design. The two PRs share **zero
changed files**, so no textual conflict was possible, but the semantic union was unverified. It was
therefore re-verified directly at the merged head:

| Check | Result at `1304b6a` |
|---|---|
| `bash scripts/verify-all.sh` | **exit 0** — `PASSED (skipped: model-routing-neuralwatt-opencode-live-probe.py)` |
| `bash scripts/verify-frontmatter.sh` | **exit 0** — `frontmatter ⇔ body for all templates` |
| `verify-shellcheck.sh` (inside the suite) | **ran, did not soft-skip** — `OK (102 scripts clean at severity=warning)`, shellcheck 0.11.0 |
| Environment | `LLM_DEV_VERIFY_LIVE_PROBES` unset, `LLM_DEV_CCR_LIVE_PROBE` unset |
| Transcript | 5379 lines, sha256 `f2853f042e80801d8d8ab20777fb0c840aa3005601a1e4029a0fd291d5c14167` |

The one skip is the env-gated OpenCode live probe, which is a deliberate operator-owned gate, not a
masked failure. No other check was skipped.

The lane branches `codex/wave-1-dispatch-controls` and `codex/wave-1-evidence-rfc` were
**deliberately not deleted** — evidence in both PRs pins `a2036d4` and `62b4cf7` by SHA.

### Unchanged by Decision 3

strict-P3 remains **HELD**; no strict-P3 claim is made or may be inferred from either merge.
`verify-lifecycle --mode strict-p3` still exits 1 with `manifest_valid`. Certification, evidence
relocation, migration, and #126 are all untouched. Issue closure for #214, #246 and #126 remains
maintainer-deferred.

---

## Amendment — what actually happened to row 25 (added by the Wave-1 closeout pass, 2026-07-27)

Everything above is left as it stood. Sections 1–3 record the **plan** — a second authorized seat, and
the standing expectation that an exceptional external re-review was the route that could move D.6 row 25.
This amendment records the **outcome**, and it supersedes forward only. Nothing above is rewritten to
suggest a reviewer cured the row, because no reviewer did.

### 1. The exceptional external seat was NOT run

Two maintainer-granted advisory seats ran, and **both returned `Request changes`**:

| Seat | Grant | Pinned target | Verdict | Effect on row 25 |
|---|---|---|---|---|
| `R25-codex-verifier` | first, 2026-07-26 | `02c3540` | `Request changes` — A12 superseded, **two new P1s** | stays FAILED |
| `R25B-codex-verifier` | second, 2026-07-27 | `3cb660a` | `Request changes` — **both P1s still open**, with executed counterexamples | stays FAILED |

Both P1s were then corrected at `62b4cf7`. **No seat reviewed those corrections.** The second grant
authorized one seat and was consumed; `further_round_authorized: false`; there is no round 4 and none is
authorized. The exceptional external re-review that Sections 1–3 treat as the route to closure therefore
**never happened**, and the row was never closed on review.

### 2. Row 25 was WAIVED by maintainer authority — not cured

The disposition of record is `maintainer_waiver`. It is bound to the actual artifact, read rather than
recalled:

| Field | Value |
|---|---|
| Authority record | `https://github.com/ohjonathan/llm-dev-framework/pull/260#issuecomment-5087819340` |
| Comment id | `5087819340` |
| Author | `ohjonathan` (maintainer) |
| Recorded at | `2026-07-27T06:03:20Z` |
| Reviewed / waived head | `62b4cf74647a794026eb09ad4040efb0b6c61784` |
| Resulting merge commit | `1304b6a89a2cd24a7554a2b42de8e0a3e7058989` (squash, hand-edited message, `Refs #214`) |
| Merged at | `2026-07-27T06:06:38Z` |
| `closingIssuesReferences` on #260 | `[]` — empty, verified before and after merge |
| D.6 state at merge | `verify-d6-gate.sh` exit **1**, `failed_rows: ["9","25"]`, across 35 rows |

The waiver's own words are that row 25 is "**Waived by the maintainer.** Not cured." No commit
implemented it, deliberately: committing it would have advanced the head past `62b4cf7`, the exact
commit the row-9 out-of-band exit-0 `verify-all` evidence is pinned to. The tree therefore still records
row 25 as **FAILED**, which is true, and this closeout does **not** change that.

### 3. What the waiver did and did not do

- It **permitted integration** of a design-only lane whose gate was failing, with the failure disclosed
  in the squash message rather than hidden.
- It did **not** establish external correctness of anything. `externally_reviewed: false`.
- It did **not** close the blocker, and it is **not** one of the two `routes_to_closure` recorded in
  `review-board/wave-1-evidence-rfc/route-readiness.yaml` (a fresh external review; or an explicit
  maintainer override of the gate semantics). It is a **merge-authority act**, in a third category, and
  it is recorded here rather than inside the D.6 artifact because
  `templates/07-final-approval-gate.md` sanctions **no waiver representation for a FAILED row** — its
  only non-passing shapes are `status: gated` / `status: withheld`, which require omitting every
  `PASSED` row and do not describe this gate.
- It did **not** certify strict-P3, authorize evidence relocation or migration, authorize any
  implementation, or close any issue.

### 4. What remains unreviewed

Neither of the following has been read by any external seat:

1. **The thirteen-conjunct RFC §12.1.1 correction.** §12.1.1 grew from ten conjuncts to thirteen —
   **AD11** (the gate enumerates the corpus for `deliverable_id` from the removal commit's parent tree
   and requires set equality with `receipt_source[]` plus a blob-oid match), **AD12** (one
   `{condition, result, proof}` record per A1–A12, with `accepted` / `errors[]` recomputed rather than
   trusted), **AD13** (each result carries a proof the gate re-derives).
2. **The fence-aware structural Markdown parsing** that replaced the substring greps behind
   final-approval rows 32 and 34 — comment-stripped, fence-aware section-tree parsing instead of
   fragment presence.

Both were demonstrated **mechanically non-vacuous locally** (the AD13 harness flips 6 of 6 and passes
8 of 8 cases, both legitimate artifacts still admitted, mutants MUT-E through MUT-J all refused). Local
non-vacuity is not external review, and the second seat established the reason it cannot be: **in a
design-only lane there is no mechanical test for "this prose is not semantically weaker" — an insertion
can weaken an invariant without deleting a byte.** The residual gap is human semantic judgment.

That makes the review **judgment-bearing**. It does **not** make it impossible, and it is precisely why
the maintainer waiver did not substitute for it.

### 5. Posture — unchanged, and not claimed

strict-P3 remains **HELD**. `verify-lifecycle.sh manifests/wave-1-evidence-rfc.yaml --mode strict-p3`
still exits **1** with `status=manifest_valid`. **No `strict_p3_review_complete` claim exists anywhere**
in the repository for this deliverable, and none may be inferred from the merge. The ≥3-distinct-non-author-family
quorum remains structurally infeasible while gemini/AGY is 1.0.8, below the 1.1.1 certifying gate, under
the standing 2026-07-17 no-upgrade ruling. `#126`, `#214` and `#246` all remain **OPEN**.

### 6. Consequence — a blocking prerequisite for #214 implementation

The unreviewed correction is now a **blocking prerequisite for any #214 implementation work**, recorded
mechanically as
`manifests/wave-1-evidence-rfc.yaml` → `re_adjudication_queue[ra-i214-implementation-blocked-on-external-readjudication]`
(`priority: blocking`, `status: pending`) and in
`docs/v2/handoffs/2026-07-27_wave-1-closeout-report.md` § "Blocking re-adjudication for #214
implementation". Implementation may not begin on the strength of the design merge or of this waiver.
