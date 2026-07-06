---
id: eh14-advslot-D.2-claude-adversarial
deliverable_id: eh14-advslot
phase: D.2
role: adversarial
family: claude
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# Adversarial Review — eh14-advslot / D.2 / claude

## 1. Input boundary attestation

The dispatched prompt exposed only operational preflight, diff/artifact bytes,
and spec/reference bytes. I re-scanned the operational-preflight block: it
carries identity/location (deliverable_id, branch, base_ref, author_family,
output/no-touch paths), process hygiene (`adversarial_evidence_cap: direct-run`,
artifact_root), and command **syntax** (`command_syntax_for_review`) with the
explicit closing line "No command result summaries, prior-reviewer summaries, or
correctness conclusions are provided." No suite outcome, prior approval, guard
discharge, coverage-sufficiency, or "matches spec" claim was prefilled.
`author_family: codex` is operational identity, not an outcome claim.

Attestation: **PASS** — no blocker against prompt assembly. The one tracker
phrase "implemented — board pending" lives inside the artifact under review
(`docs/trackers/engineering-health.md`), not in the preflight, so it is review
input, not prefilled assurance.

Provider check: adversarial family `claude` ≠ author provider `codex`. No
same-provider halt. Manifest is `manifest_version: 1.14.0` (v1.2+), so the
diversity invariant is satisfied, not merely advisory.

## 2. Invariant re-derivation

Re-derived from the spec (`v2-eh14-adversarial-slot-asymmetry-spec.md`) and diff:

- **I1 (asymmetry).** Template 05 must expose operational-preflight + `{diff}` +
  `{spec}` and NO substantive-facts slot; must drop `AUTHOR_RISK_LEVEL` and the
  "orchestrator identifies highest-risk surfaces" language (spec §4.2).
- **I2 (fixed stance).** The exact 5-line falsification stance and the four
  generic hunt-list classes must be present, deliverable-agnostic (spec §4.5).
- **I3 (repro-required).** Every finding at every severity carries a repro or an
  explicit no-repro reason; blocker ⇒ repro (spec §4.6).
- **I4 (no new machinery).** No new evidence label, receipt field, trust tier,
  or `strict_p3_core` change; dispatch wrapper + Templates 03/04/06 byte-
  unchanged; substantive intake retained for 03/04 (spec §4.3, §9).
- **I5 (forward-only).** No historical restamping (spec §4.8).
- **I6 (fail-closed gates).** The manifest verdict-presence and blocker-closure
  gates must block (not silently pass) on missing/empty canonical verdict and on
  an open preserved blocker.

## 3. Assumption attack

| Assumption | Why it might be wrong | Impact if wrong | Reproduction / proof |
|------------|------------------------|-----------------|----------------------|
| "The fixture proves the asymmetry is enforced." | The classifier (`render_adversarial_operational_preflight`) and its negative control are **fixture-local reimplementations**; no production render path or gate strips substantive phrases. | A real Template-05 dispatch could still carry "the suite passed" in its operational block and no gate would catch it. | direct-run: `python3 examples/eh14-adversarial-slot-asymmetry-fixture.py` — the only real gate on prompt bytes it invokes is `verify-blind-review … --max-residual-bytes 0`, which checks byte-provenance, not phrase content. See §4 F-1. |
| "G-blocker-closure detects any preserved blocker." | Detection is a fixed regex over 3 formats (`- **ID:**`, `- ID:`, pipe-table). | A preserved blocker in another shape would fail open. | Template 06 (no-touch) emits `- **ID:**` (grep `templates/06-meta-consolidator.md`), which IS matched — sound today; the coupling is latent. See §4 F-2. |
| "G-verdict-presence proves three real verdicts exist." | Gate is `test -f … \| wc -l` (existence only). | Three correctly-named empty files satisfy `gte:3`. | direct-run: fixture writes empty files and the gate returns 3. Content is validated by lint-artifact / G-blocker-closure, so acceptable. See §4 F-3. |
| "The board reviews a committed, stable tree." | `HEAD == origin/main`; all EH-14 work is uncommitted (unstaged edits + untracked fixture/manifest/artifacts). | A strict-P3 board certifies a mutable working tree (cf. F-052 in this very template). | direct-run: `git rev-parse HEAD` == `git rev-parse origin/main` (both `bffbbbcc…`); `git ls-files manifest/eh14-advslot.yaml` returns empty. See §4 F-4. |

## 4. Failure mode analysis

| Failure | How it happens | Would we notice? | Reproduction / proof |
|---------|----------------|------------------|----------------------|
| F-1 Substantive-fact leak into a real adversarial prompt | Orchestrator declares an operational-preflight `review_input` that contains an outcome phrase; blind-review passes because the block is declared + fully covered. | No automated catch — only reviewer discipline. **By spec design** (§4.4/§9 forbid a wrapper/verifier classifier). | Construct a prompt whose declared operational input contains "the suite passed", hash it, run `verify-blind-review --max-residual-bytes 0` → passes. Fixture docstring L15-18 concedes "not production enforcement or a semantic classifier". |
| F-2 Open preserved blocker passes G-blocker-closure | Consolidator writes a preserved blocker in a non-canonical shape (e.g. `- X-1 — fix`). | No — gate exits nonzero (= "clean") because the regex misses it. | Write `## Preserved blockers` then `- X-1 — fix` into a temp `…-D.2-verdict.md`, run the manifest `G-blocker-closure` command → exits nonzero (passes). Mitigated: real Template 06 uses `- **ID:**`. |
| F-3 Empty verdict files satisfy presence gate | Three roster-named empty files created. | Partially — downstream lint-artifact/blocker-closure reject empties. | Fixture `assert_verdict_presence_counts_only_roster_artifacts` writes empty files and gets count 3. Acceptable layering. |
| F-4 Working-tree drift mid-board | Concurrent session / subprocess inheritance alters the uncommitted tree during the D.2 board. | Only if a reviewer re-attests via git. | `HEAD == origin/main`; untracked artifacts (`git status`). Scope-lock `git diff origin/main -- <forbidden>` is also blind to untracked additions to those paths until staged. |

## 5. Diagram completeness attack

No architecture/state diagram is introduced by the implementation slice (the
diagrams live in the frozen spec §10, out of this diff). G-blocker-closure's
multi-branch control flow (missing-file → missing-heading → row-scan) is the only
new "pipeline"; each branch is **terminal** on failure via `exit 0`, so no prose
error path is unmodeled. No blocking diagram mismatch.

## 6. Edge case inventory

- **Empty preserved-blocker section** (`None.`): gate correctly passes (fixture L215-222, re-run direct). ✓
- **Missing canonical verdict / missing heading**: gate fail-closed (exits 0 ⇒ does not meet `exit-nonzero` ⇒ blocks). ✓ direct-run.
- **Non-roster D.2 `.md` files**: ignored by verdict-presence (exact-name loop). ✓
- **Table vs bullet blocker row**: both matched. ✓ Prose/dash-delimited row: **not** matched (F-2).
- **`AUTHOR_RISK_LEVEL` removal**: `verify-frontmatter.sh` passes (exit 0) — frontmatter↔body still synchronized after token removal. ✓ direct-run.
- **`## Verdict` heading**: changed from numbered `## 9. Verdict` to bare `## Verdict`; this now **matches** `verify-family-dispatch.sh:1261` regex `^##\s+Verdict\b` (the old numbered form would not have). Improvement, not a regression. ✓
- **manifest_version 1.14.0**: accepted by `verify-p3.sh` (exit 0). ✓ direct-run.

## 7. Security surface

No authN/authZ, injection, deserialization, or secret surface is added — this is
a prompt-template + test-fixture + verify-all registration slice. The gate
command strings are static (no interpolation of untrusted input into `shell=True`
beyond fixed literals). `verify-portability.sh` passes (no host-project strings).
The only trust-boundary concern is the human/orchestrator-discipline dependency
in F-1, which the spec deliberately places outside machine enforcement.

### Fresh attack-surface derivation

| Attack surface | In scope? | Evidence attempted | Result |
| --- | --- | --- | --- |
| Template 05 asymmetry contract (I1/I2) | Yes | Ran fixture; grep for removed `highest-risk`/`AUTHOR_RISK_LEVEL`/`substantive_facts` | PASS — removed; stance + 4 classes present |
| Role-asymmetry enforcement at dispatch | Yes | Traced blind-review vs. fixture-local classifier | GAP (F-1) — illustrative only, spec-mandated |
| G-blocker-closure fail-open | Yes | Ran manifest command over crafted verdicts | Sound for canonical T06 format; latent coupling (F-2) |
| G-verdict-presence content check | Yes | Ran gate over empty files | Existence-only by design (F-3) |
| Scope lock / forbidden-path drift | Yes | `git diff --name-only origin/main -- <forbidden>` = 0 | PASS (but untracked-blind, F-4) |
| Board tree integrity | Yes | `git rev-parse HEAD` vs `origin/main`; `git ls-files` | Uncommitted tree (F-4) |
| `strict_p3_core` / evidence-label additions | Yes | grep diff + verify-p3 | PASS — none added; `forbidden_symbols: strict_p3_core` present |
| Tier-fallthrough soundness (Probe T-FT) | Yes | See Notes | PASS — each G-blocker-closure tier terminal |
| Templates 03/04/06 + dispatcher bytes | Out (no-touch) | scope-lock gate = 0 | Verified unchanged |

## 8. Issues found

### Blocking (Critical)

None. Every failure hypothesis either (a) is spec-mandated behavior with no
constructible spec violation, or (b) is not reproducible against the canonical
downstream format. Per the evidence rule, hypotheses without a violating repro
are not blockers.

### Should-fix (Major)

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| X-1 | Board is being certified against an **uncommitted** tree: `HEAD == origin/main`, EH-14 edits unstaged and fixture/manifest/artifacts untracked. Strict-P3 certification of a mutable tree risks the exact working-tree-drift class (F-052) the template itself guards against; scope-lock `git diff origin/main` is also blind to untracked additions to forbidden paths until staged. | repo state | direct-run | `test "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)"` → true; `git ls-files manifest/eh14-advslot.yaml` → empty | Certifying committed diff vs. uncommitted working tree | Commit the slice (or stage-and-attest) before the D.2 board finalizes, so verdicts pin a fixed tree-ish and scope-lock sees the full change set. |
| X-2 | Reachability gap — EH-14's substantive/operational boundary has **no dispatch-time machine gate**; the only prompt-byte gate (`verify-blind-review --max-residual-bytes 0`) enforces provenance/coverage, not phrase content. The fixture's `render_adversarial_operational_preflight` + negative control are fixture-local and self-labeled non-enforcement. | `examples/eh14-adversarial-slot-asymmetry-fixture.py:86-99,328-343` | static-inspection | Declared operational `review_input` containing "the suite passed" passes blind-review (declared+covered). | Spec §6 acceptance-test intent ("proves Template 05 output omits it") is demonstrated only against a fixture-local renderer | None required for merge — spec §4.4/§9 forbid a wrapper/verifier classifier, so this is intended. Keep manifest/fixture wording explicitly "inside fixture assertions" (already done) so the illustrative scope is never read as enforcement. |

### Minor

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| X-3 | G-blocker-closure preserved-blocker regex is format-coupled to `- **ID:**` / `- ID:` / pipe-table; a preserved blocker in another shape fails open. | `manifest/eh14-advslot.yaml:168` | direct-run | Temp verdict with `## Preserved blockers` then `- X-1 — fix`; run gate → exits nonzero (passes despite open blocker). | Any open preserved blocker blocks vs. only canonical shapes block | Sound today (Template 06 emits `- **ID:**`). If T06 output shape ever changes, re-pin this regex. |
| X-4 | G-verdict-presence is existence-only; three empty roster-named files satisfy `gte:3`. | `manifest/eh14-advslot.yaml:150-160` | direct-run | Fixture creates empty files → count 3. | Presence of verdicts vs. presence of files | Acceptable (content gated by lint-artifact + G-blocker-closure); no change needed. |

## Verdict
Approve

The EH-14 implementation slice faithfully encodes the frozen spec: Template 05
drops the substantive-facts slot, `AUTHOR_RISK_LEVEL`, and the highest-risk-
surface language; bakes the exact falsification stance, the four generic hunt-
list classes, and repro-required-per-finding; and preserves the same-provider
halt, evidence labels, and Templates 03/04/06 byte-for-byte (scope-lock = 0). All
runnable pre-board gates pass under direct-run in my environment: the EH-14
fixture (exit 0), `verify-frontmatter`, `verify-p3`, `verify-portability`, and
the manifest verdict-presence / blocker-closure gate command strings
(fail-closed on missing/empty/open-blocker inputs). I found no reproducible
invariant violation, hence no blocker. The should-fix items are a certification-
hygiene concern (commit before finalizing — X-1) and honest documentation of the
spec-mandated absence of dispatch-time enforcement (X-2); the minors are latent
format couplings that are sound against the current canonical downstream output.

## Notes

Evidence is `direct-run` where I executed the fixture, the four verifiers, and
the manifest gate command strings against constructed inputs; `static-inspection`
for the enforcement-gap reasoning in X-2. Cap is `direct-run`, so no downgrade
applies.

Probe T-FT (tier-fallthrough soundness) applied to G-blocker-closure's
missing-file → missing-heading → row-scan branches: each branch is terminal
(`exit 0` on structural failure), so no looser tier silently backs a rejected
upper tier — probe PASSES. The dispatcher's exact→prefix→family/role lookup is in
the no-touch `dispatch-family-review.sh` and out of scope for this diff.
