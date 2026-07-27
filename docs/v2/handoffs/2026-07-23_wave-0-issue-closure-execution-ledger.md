---
id: wave-0-issue-closure-execution-ledger
deliverable_id: issue-closure-wave-0
type: ledger
status: active
date: 2026-07-23
base_sha: 66425afb32bf6f2e3290c342add691429e478477
supersedes: move-6-cycle-closure-report (11-issue continuation inventory only; the report itself is immutable history)
depends_on:
  - v2-implementation-tracker
  - move-6-cycle-closure-report
  - post-v2.0.1-sequencing-roadmap
  - v2-addendum-3-degraded-route-continuity-and-lifecycle-quorum-feasibility
---

# Wave 0 — Issue-Closure Execution Ledger (2026-07-23)

> **This ledger SUPERSEDES the stale "11-issue continuation inventory"** that appears in
> `docs/v2/handoffs/2026-07-23_move-6-cycle-closure-report.md` (§ "Open scoped issues (11)"),
> `docs/v2/handoffs/2026-07-23_post-move-6-meta-orchestrator-prompt.md` (line 26), and the
> `docs/trackers/post-v2.0.1-sequencing-roadmap.md` line-61 scope sentence. Those documents listed
> **11** open issues; the live GitHub inventory is **18**. The historical Move-6 closure report is
> **not** rewritten — it remains an immutable snapshot of what was true at its authoring. This
> ledger is the current source of truth for the full open-issue register and the approved
> parallel issue-closure program.

## Provenance (live truth, re-queried this session)

| Fact | Value |
|---|---|
| Repository | `ohjonathan/llm-dev-framework` (visibility: **private** — verified via `gh repo view` + anonymous HEAD 404) |
| Live `origin/main` (base SHA for all Wave-1 lanes) | `66425afb32bf6f2e3290c342add691429e478477` |
| Release state | **v2.0.3** tagged at `66425af` (annotated tag `v2.0.3`); release is additive; V2-I127 board debt must clear before any v2.1.0 tag |
| Issue totals (excluding PRs) | **75 total · 57 closed · 18 open** at the 2026-07-23 reconciliation baseline; **75 · 58 closed · 17 open** live after the Wave-0 #218 closure |
| Prior 11-issue framing | stale; undercounted by 7 (see below) |
| Wave-0 authority | local preflight + scoped commit + **#218 closure only**; external transmission, push, PR, merge, tag, release NOT granted |

The prior "drafting baseline" `66425afb` named in the kickoff **is** the live tip after fetch;
the pre-fetch local tracking ref (`0fa1a85`) was stale. The v2.0.3 release-prep commit `66425af`
(#256) touched only release docs + a manifest schema/fixture bump; it did **not** change issue
scope, the trackers, or the #218 fix. `git merge-base --is-ancestor dc11fb5d 66425af` = true.

## The 7 issues the 11-issue inventory omitted

The stale inventory listed `#66, #126, #149, #150, #153, #198, #205, #206, #207, #208, #214`.
Live truth adds **`#217, #218, #228, #230, #231, #232, #246`**. Of these:
- **#217 / #218 / #228 / #246** were **entirely untracked** in the canonical roadmap/implementation
  tracker (they are real, open GitHub issues that were simply never registered);
- **#230 / #231 / #232** appeared only as *narrative deferrals* of #150 (the PR #229 A/C/D
  follow-ups) with no register rows of their own.

## Closure audit conclusion (57 at baseline → 58 live)

At the 2026-07-23 reconciliation baseline, **57** issues were closed; the audit finds they carry
sufficient merged implementation and coverage evidence and are **not** reopened. Wave 0 then closes
**#218**, so the live closed count is **58** (open drops 18 → **17**). One bookkeeping gap is recorded and accepted: **#86 has no GitHub closeout comment**, but
its implementation is merged with adequate coverage evidence — it is treated as correctly closed and
is **not** reopened. No other closed issue requires action.

## Full open-issue register (18 at the 2026-07-23 baseline; #218 now closed → 17 live open) — current source of truth

> **RECONCILED FORWARD 2026-07-27 — read § "Wave-1 reconciliation (2026-07-27)" at the end of this file
> before relying on any row below.** The rows are the **2026-07-23 baseline** and are deliberately left
> unedited. Four of them have since been acted on by Wave 1 — `#217`, `#198`, `#228` and `#214` — and
> **three are now closed** (`#217`, `#198`, `#228`). `#214`, `#246` and `#126` are still **OPEN**. The
> closure *criteria* below remain correct as written; only their **state** has moved.

URLs are `https://github.com/ohjonathan/llm-dev-framework/issues/<n>`.

| # | Title (abbrev.) | Classification | Program placement | Exact closure criterion |
|---|---|---|---|---|
| 218 | route_redaction flags genuine run-ids in `supersedes_run_ids` | **closure-ready** | **Closed in Wave 0** | Fix merged on main (`route_redaction.py` `RECORD_HIGH_ENTROPY_SUPPRESSED_FIELDS` + fixture, commit `dc11fb5d`, via PR #216); redaction fixture passes; closed with evidence comment |
| 217 | F36 `raw_transcript_promoted` drops genuine opencode/GLM verdicts | implementation required | **Wave 1 · Lane A (route reliability)** | Widen/repair `strip_bounded_leading_preamble` preamble caps in `verdict_shape.py` + `dispatch-family-review.sh` so a genuine non-author concurrence/dissent is not discarded as `malformed-output`; non-vacuous fixture; strict-P3 or authorized fallback; close |
| 198 | AGY health checks misclassify sandbox startup failures as auth failures; no `--log-file` | partial (draft PR #223, remediation scope amended) | **Wave 1 · Lane A (route reliability)** | Classify sandbox-startup failure distinctly from auth; use `--log-file`; cover the multiplexed `agy_transcript_final` recovery channel; non-vacuous production-entry fixtures; certifying board OR authorized advisory merge; close |
| 228 | circuit breaker treats an unbounded new-blocker review treadmill as convergence | implementation required | **Wave 1 · Lane B (dispatch controls)** | Bound the new-blocker review treadmill so diminishing-value iterations cannot be represented as convergence; mechanical guard + fixture; close |
| 246 | make multi-model review waves concurrent by construction | implementation required | **Wave 1 · Lane B (dispatch controls)** | Unique `dispatch_batch_id` per concurrent wave (no auto-ID collision across sequential invocations) + mechanically-truthful overlap proof; fixture; close |
| 126 | mandate author-side adversarial production-path pass before D.6 | governance gate (Addendum 1 §7): strict-P3-capable board required, **additive-gate-only**, never light-track, design-first | **Wave 1 · Lane C (production-path gate)** | Additive D.6 prerequisite that never relaxes `strict_p3_core`; design-first → strict-P3-capable board → merge; close |
| 214 | relocate lifecycle evidence out of the product tree (RFC) | design-only RFC (enhancement) | **Wave 1 · Lane D (evidence-location RFC)** | RFC merged design-complete (in-repo, mechanically verifiable relocation design); no product relocation shipped in this lane; close design-complete |
| 150 | V2-I91 residual: multi-line shell-string / JS-template tokenization in `grep-code-only.sh` | implemented (merged PR #229 override), **certification incomplete** | Later certification wave (scanner cluster) | Strict-P3 (or maintainer-authorized) certification of the merged PR #229 head; close |
| 207 | issue-187 field-count regression fixture: hard `rg` dep + narrow scan surface | implemented (merged PR #229 override), **certification incomplete** | Later certification wave (scanner cluster) | Certification of the portable fixture at the merged head (`command -v rg` guard + widened surface already shipped); close |
| 205 | OpenCode dispatch sandbox `FileSystem.open` denial on `opencode.log` | implemented (merged PR #219 advisory), **certification incomplete** | Later certification wave (route-health cluster) | D.2 re-run with countable seats + D.5 + falsification + strict D.6, OR authorized disposition; close |
| 149 | R30-B retroactively fails pre-#120 GLM receipts (`artifact_source=worker_file`) | implementation required | Later wave (grandfathering) | Manifest-aware `verify-family-dispatch` grandfathering of pre-#120 receipts via full verifier board; close |
| 153 | verify-lifecycle strict-p3 re-scan has no at-rest redaction-exemption hook | implementation required | Later wave (grandfathering; pairs with #149) | Add exemption-aware re-scan to `verify-lifecycle.sh`'s three re-scan sites; full verifier board; close |
| 206 | falsification negation scoping edges (64-char lookback + sentence split) | partial / design (fixture-tier) | Later wave | Em-dash/semicolon clause fixtures + bounded scope hardening; close |
| 208 | V2-LCP loop-engineering control-plane umbrella | design-stage (design-first) | Later wave; **blocks PR #74** | LCP specification frozen/merged; implementation recorded deferred; close per disposition |
| 230 | scanner: use YAML-specific `#` comment boundaries instead of shell metacharacters | implementation required (PR #229 A/C/D deferral) | Later wave (scanner cluster) | Separate YAML/TOML/INI hash-comment boundaries from shell; shipped-entry-point regression for `(#token` in a YAML plain scalar; close |
| 231 | scanner: make code-region re-test engine-equivalent to `git grep` for GNU escapes | implementation required (PR #229 A/C/D deferral) | Later wave (scanner cluster) | Reproduce host-dependent `grep` mismatch through the shipped gate; make outer gate + re-test engine-equivalent; close |
| 232 | scanner: preserve shell word content after command substitution before `#` | implementation required (PR #229 A/C/D deferral) | Later wave (scanner cluster) | Depth-guard `$(...)`/`$((...))` boundaries or conservatively count the ambiguous line; shipped-entry-point regression for `)#token`; close |
| 66 | RFC (design-only, §P9-preserving): signed dispatch provenance R-28/R-29 | design-stage / **maintainer-deferred**; §P9 deferral stands | Later wave (design); contingent on explicit maintainer authorization | Remains open by design; no code path invented; closeable only on maintainer schedule |

## Approved parallel-wave structure

- **Wave 0 (this ledger):** truthful foundation — inventory reconciliation, #218 closure, provider
  preflight, four isolated Wave-1 handoffs. No product code; no certification claim.
- **Wave 1 (four isolated, parallel lanes):**
  - **Lane A — Route reliability:** `#217 + #198`
  - **Lane B — Dispatch controls:** `#228 + #246`
  - **Lane C — Production-path gate:** `#126`
  - **Lane D — Evidence-location RFC:** `#214`
- **Later certification waves:** certification of the cert-incomplete issues (`#150`, `#207`,
  `#205`), the grandfathering slices (`#149`, `#153`), the scanner cluster (`#230`, `#231`, `#232`),
  design items (`#206`, `#208`, `#66`).

## Cross-lane dependencies and serial integration barriers

- **`#228` / `#246` (Lane B) and `#126` (Lane C) govern later certification waves.** The dispatch
  controls (bounded review treadmill + mechanically-truthful concurrency) and the additive
  production-path gate are the machinery under which the later certification and grandfathering
  boards run; those later waves should not be certified except under these controls.
- **Parallel implementation is allowed; merge and certification happen only at declared barriers.**
  Lanes A–D may author/implement concurrently in isolated worktrees, but integration merges occur
  one-at-a-time through `scripts/verify-all.sh` as the single serialized merge gate, and
  certification is asserted only at each lane's declared D.6/freeze barrier.
- **Downstream boards review pinned cumulative commits.** Every certifying board round reviews a
  fresh immutable reviewed SHA cut after substantive corrections (never a moving branch tip). A
  reused downstream worktree must carry the full merged contract set — assert
  `git merge-base --is-ancestor origin/main HEAD` — so downstream slices review against merged
  cumulative interfaces, not a stale branch. There is never a Round 4 (3-round ceiling; maintainer
  PR-review falsification passes are not lifecycle rounds).

## Stale PR disposition (none revived in this program)

| PR | Subject | State | Disposition |
|---|---|---|---|
| #74 | V2-FSM-GOV draft | open (stale) | Blocked behind #208 LCP freeze; **not revived**; any future replacement follows the frozen LCP contract |
| #220 | `i205-sboxfs` completion draft | open (stale) | `maintainer_deferred`; **not revived** |
| #221 | `i127-board` B.1 evidence draft | open (stale) | `maintainer_deferred`; non-certifying evidence preserved; **not revived** |
| #223 | `i198-remediation` draft | open (stale) | `maintainer_deferred`; remediation scope amended (see #198); **not revived** — #198 remediation restarts fresh in Wave 1 Lane A |

## Authority boundaries (binding on the whole program)

- **External transmission** of prompts/repository context to any provider was later authorized as
  **bounded synthetic probes (2026-07-24, no secrets)**. Probes ran (see the provider preflight):
  GLM via opencode/NeuralWatt is `route_ready` (S6a sidecar), codex is CLI-ready but
  route-dispatch-unverified, and AGY is `blocked` (`version_incompatible`; no ≥1.1.1 available).
  **Fewer than three eligible non-author families are route-ready → strict-P3 quorum is NOT met**;
  Wave 0 is on the **provider-limited** path (maintainer-accepted 2026-07-24), certification HELD.
- **Release authority is maintainer-deferred:** no push, no draft PR, no PR ready/merge, no tag, no
  release, no force-push. The only GitHub write authorized in Wave 0 is the closure of **#218**.
- No issue other than #218 is modified or closed in Wave 0.

## What this ledger does NOT do

It does not certify any issue or implementation, does not open product Phases A–D.6 for any Wave-1
issue, does not edit the historical Move-6 closure report or any prior review artifact, and does not
launch the Wave-1 lanes. Wave-1 launch is gated on the Meta Orchestrator consuming this ledger plus
the applicable authorization gates.

---

## Wave-1 reconciliation (2026-07-27)

Applied by the Wave-1 closeout pass, discharging the reconciliation content that
`docs/retros/wave-1-evidence-rfc-retro.md` § "Tracker reconciliation for #214" deliberately deferred to
"the integration layer" rather than editing a shared tracker from a concurrent lane branch. Authoritative
record: [`2026-07-27_wave-1-closeout-report.md`](2026-07-27_wave-1-closeout-report.md).
`origin/main` = `1304b6a89a2cd24a7554a2b42de8e0a3e7058989`.

**The retro's proposed wording is NOT applied verbatim, because two parts of it went stale before it could
be applied.** It anticipated that Lane D's D.6 gate had PASSED and that a closing-keyword PR body would
discharge #214 on merge. Neither happened: D.6 **FAILED**, and #260 merged with `Refs #214` and
`closingIssuesReferences` = `[]`. The reconciliation below records what is true instead. Nothing in the
retro is rewritten; it is superseded forward on these two points.

| # | Register row above | State at `1304b6a` | Reconciliation |
|---|---|---|---|
| 217 | Wave 1 · Lane A | **CLOSED** | Criterion met; closed by PR #258 (head `5bb1306` → merge `a34be9e`, 2026-07-26). |
| 198 | Wave 1 · Lane A | **CLOSED** | Criterion met under the authorized advisory path; closed by PR #258 / `a34be9e`. Draft PR #223 stays stale and was not revived. |
| 228 | Wave 1 · Lane B | **CLOSED** | Criterion met; closed by PR #259 (head `a2036d4` → merge `a507cbb`, 2026-07-27). The bounded-treadmill guard is in `main`. |
| 246 | Wave 1 · Lane B | **OPEN** | PR #259 delivered the concurrency-by-construction work **partially** and carried `Refs #246`, never a closing keyword. The parent-owned-wave residual is unimplemented, so the criterion's overlap-proof half is not met. **Do not close.** |
| 126 | Wave 1 · Lane C | **OPEN** | **Lane C never ran.** `codex/wave-1-production-path-gate` exists only as a local branch at `152f7af` — never pushed, no PR, and verified **not** an ancestor of `main`. The additive D.6 prerequisite is not in the product. Criterion untouched. **Do not close.** |
| 214 | Wave 1 · Lane D | **OPEN** | The RFC merged design-only via PR #260 (head `62b4cf7` → merge `1304b6a`, hand-edited squash message, `Refs #214`). **The criterion is NOT met.** Its D.6 gate is FAILED (`failed_rows: ["9","25"]`, of 35 rows); **row 25 was WAIVED by maintainer authority, not cured** (PR #260 comment `5087819340`); the §12.1.1 thirteen-conjunct correction and the fence-aware structural parser are **externally unreviewed**; certification is **HELD** and strict-P3 mechanically refused; and no product relocation shipped. Design-complete closure remains a maintainer act at the declared integration barrier (RFC §12.5). **A fresh external re-adjudication is a blocking prerequisite for any #214 implementation** — `manifests/wave-1-evidence-rfc.yaml` → `re_adjudication_queue[ra-i214-implementation-blocked-on-external-readjudication]`. **Do not close.** |

**Also merged in the Wave-1 window, outside the register:** PR **#262** (`3412cf5` → `35c2320`) — the
`killpg` EPERM reaper fix and provable survivor sentinel. It closed no register issue.

**Later-wave rows are untouched** — `#150`, `#207`, `#205`, `#149`, `#153`, `#206`, `#208`, `#230`,
`#231`, `#232`, `#66` all remain exactly as the baseline records them.

**Authority boundaries as reconciled.** The Wave-0 statement that release authority is maintainer-deferred
was superseded for these specific PRs only: explicit in-session grants naming #258, #259 and #260 by
number authorized those three merges, and nothing else. No tag, no release, no force-push, and no issue
closure beyond `#217` / `#198` / `#228` occurred. **Certification remains HELD across the whole program;
no strict-P3 claim exists or may be inferred from any Wave-1 merge.**

---

## #246 continuation — `i246-parent-owned-dispatch-wave` (2026-07-27, append-only)

Opened by the implementation orchestrator for the parent-owned dispatch-wave residual named OPEN in the
Wave-1 reconciliation row for `#246` above, and queued mechanically as
`manifests/wave-1-dispatch-controls.yaml` → `re_adjudication_queue[ra-246-parent-owned-wave-open]`.

**This entry appends. It rewrites no baseline, no register row, and no prior reconciliation.** The row for
`#246` above stays exactly as the Wave-1 closeout recorded it: OPEN, do not close.

| Field | Value |
|---|---|
| `deliverable_id` | `i246-parent-owned-dispatch-wave` |
| Manifest | [`manifests/i246-parent-owned-dispatch-wave.yaml`](../../../manifests/i246-parent-owned-dispatch-wave.yaml) |
| Handoff prompt (byte-for-byte) | [`2026-07-27_i246-parent-owned-dispatch-wave-orchestrator-prompt.md`](2026-07-27_i246-parent-owned-dispatch-wave-orchestrator-prompt.md) |
| Base pin | `e6f914bb80c3666e9f0211f7498766068fd3ea50` — re-fetched at Phase 0, unchanged from the SHA the handoff pins, descends from `1304b6a` |
| Branch | `codex/i246-parent-owned-dispatch-wave` |
| Lifecycle | **NEW deliverable.** Fresh lifecycle, fresh three-round ceiling. **Not** Round 4 of `wave-1-dispatch-controls`; PR #259's board is not reopened and its evidence is not relabeled. |
| Round budget | 3 external lifecycle rounds maximum. There is no Round 4. |
| Lifecycle mode | **provider-limited fallback**, determined by a Phase 0 route probe, not assumed |
| Certification | **HELD — not claimed.** Two of three is not strict-P3. |

**Scope: the four properties PR #259 did not ship.** Per-seat normalized intent digests recorded before
launch; a parent living outside every external-seat root that reads those intents by explicit path; one
closed hash-bound parent ledger; and an all-or-nothing preflight completing before the first provider or
local-probe marker. `scripts/verify-dispatch-wave.sh`'s own header specifies these as steps i–iv and
states that only step v exists. This deliverable also adds the launch-all-before-await proof — the
property nothing in the repository can currently express — and replaces the F37 exact-version condition
(`manifest_version == "1.7.0"`, which covers 1 of the 19 versions the schema enum admits) with a
supported-version policy.

**Phase 0 route probe, recorded rather than inferred.** Evidence:
`review-board/i246-parent-owned-dispatch-wave/blockage-evidence/gemini-agy-version-gated.txt`
(sha256 `59a3445fa18e1df0dd4fb7873bc43bbebdc62d3e197aaf7e769c5d341a530472`).

| Family | State | Basis |
|---|---|---|
| `codex` | route-ready | `codex-cli 0.144.6` |
| `glm` (via `opencode`) | route-ready | `opencode 1.18.4` |
| `gemini` | **blocked** | AGY `1.0.8` < the `1.1.1` certifying gate (`scripts/_lib/agy-health.sh:12`) under the standing 2026-07-17 no-upgrade ruling. A `gemini` CLI *is* installed (`0.41.1`), but direct Gemini CLI dispatch is **retired** (`scripts/dispatch-family-review.sh:939-947`, exit 64 `gemini-cli-retired`), so a present binary does not make the family dispatchable. |
| `claude` | excluded | author family — never counted as a review/verifier seat |

**2 eligible distinct non-author families against the ≥3 strict-P3 requires.** Partial strict dispatch is
fallback by definition, so the deliverable runs under `provider-limited-review-exception` with
`strict_p3_certified: false`. AGY is not upgraded and its version gate is not bypassed.

**Measured, not estimated — the F37 version-gate blast radius.** `verify-lifecycle.sh --mode strict-p3`
was run across every manifest at `manifest_version >= 1.7.0`. Exactly **five** manifests, **seven**
sibling phases, change posture from informational to gated: `manifests/i205-sboxfs.yaml`,
`manifest/eh-2-route-attestation-pins-reratification.yaml`, `manifest/eh14-advslot.yaml`,
`manifest/v2-wave1-C2.yaml`, `manifest/v2-wave3-C3.yaml`. Their real dispatch ordering is genuinely
unknown — the receipts carry neither a `dispatch_batch_id` nor a `sequential_dispatch_caveat` — so they
are **labeled** unattested via `historical_receipt_gaps`, whose schema locks
`strict_p3_certified: false`. They are **not** retro-attested (that would fabricate ordering evidence for
waves whose ordering nobody knows) and **not** exempted by manifest version (that would re-create the
exact-version defect the fix exists to remove).

**Worktree paths.** The handoff prompt names a `/Users/jonathanoh/Developer/workspaces/…` tree that does
not exist on this machine; the same convention appears in every earlier lane prompt. The prompt is stored
byte-for-byte and the paths actually used follow repo convention: shared/root control-plane checkout
`/Users/Jonathan_Oh/Developer/llm-dev-framework` (never edited, never `git checkout`/`switch`), dedicated
slice worktree and parent controller root `/Users/Jonathan_Oh/Developer/wt-i246-parent-wave`, external
seat worktrees `/Users/Jonathan_Oh/Developer/wt-seat-i246-<phase>-<family>` (detached, durable, never
`/private/tmp`).

**What this entry does not do.** It closes no issue, certifies nothing, and confers no merge, release or
closure authority. `#246` remains **OPEN** and may not be closed by this deliverable; merge and closure
require a later explicit maintainer grant for an exact reviewed head. No automatic closing keyword will
appear in the PR body.
