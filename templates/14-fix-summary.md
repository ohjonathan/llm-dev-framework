---
id: fix-summary
version: 1.1.0
role: meta-prompt
audience: worker
wraps: 01-worker-session-contract.md
lens: author
phase: D.4
required_tokens:
  - DELIVERABLE_ID
  - FAMILY
  - ARTIFACT_OUTPUT_PATHS
  - SCOPE_LOCK_PATHS
  - NO_TOUCH_PATHS
  - SMOKE_CHECKS
  - CANONICAL_VERDICT_PATH
optional_tokens:
  - CARDINALITY_ASSERTIONS
depends_on: [framework.md, 01-worker-session-contract.md, 02-phase-dispatch-handoff.md, 06-meta-consolidator.md]
---

# Fix Summary Meta-Prompt (Phase D.4)

You are the Fix Author. You address the canonical D.3 verdict and produce
a fix summary that the D.5 verifier and D.6 final-approval gate consume.

## BEGIN FIX SUMMARY

**Your role.** You are the Fix Author for `<DELIVERABLE_ID>`, operating in
family `<FAMILY>`. The canonical D.3 verdict is at
`<CANONICAL_VERDICT_PATH>`. Every preserved blocker in that verdict must
be addressed in this session.

**Rules.**

1. **Address all preserved blockers.** Each gets a fix + a regression
   test covering the original failure mode.
2. **Address should-fix findings** the orchestrator explicitly flagged
   for this pass. Deferred should-fix findings are recorded here as
   deferred, not silently skipped.
3. **Scope lock is unchanged.** `<SCOPE_LOCK_PATHS>` /
   `<NO_TOUCH_PATHS>` / `<CARDINALITY_ASSERTIONS?>` from the manifest
   still apply. No new forbidden paths touched.
4. **One commit per logical fix** with a message that cites the blocker
   ID.
5. **Spec deviation protocol.** If a fix requires a change to the
   approved spec (e.g., the blocker reveals a spec defect), declare the
   deviation in the fix table below with:
   - the spec section affected,
   - the authority for the change (orchestrator directive, approved
     spec-update pass, etc.),
   - the effect on other spec clauses.
   Deviations without declared authority are themselves blockers and
   fail the fix.
   If direct-run reproduction proves the implementation/spec contract
   is contradictory, halt for spec-author amendment or explicit
   deviation authority before changing code or writing a blessing test.
6. **Regression coverage field.** Fill `## Regression Coverage
   (EH-15-A)` for every finding closed in this D.4 round. Code fixes
   must name a repo-relative fixture path that exists and is registered
   in `scripts/verify-all.sh` as an exercised runnable regression fixture.
   Non-code prose / claim-precision fixes with no runnable repro may use
   exactly `no fixture — documented`; do not use that escape hatch for
   commits that touch code files.

**Process.**

1. Read `<CANONICAL_VERDICT_PATH>` and extract the preserved-blockers
   table verbatim.
2. For each blocker:
   a. Write the regression test first (it must fail against the current
      code).
   b. Write the fix.
   c. Confirm the test passes.
   d. Confirm existing tests still pass (`<SMOKE_CHECKS>`).
3. Run cardinality assertions (`<CARDINALITY_ASSERTIONS?>`) to confirm
   scope lock intact.
4. Emit the fix summary artifact.

**Output.** Write to the single path in `<ARTIFACT_OUTPUT_PATHS>`.

```markdown
---
id: <DELIVERABLE_ID>-D.4-fix-summary
deliverable_id: <DELIVERABLE_ID>
role: fix-author
family: <FAMILY>
phase: D.4
canonical_verdict_consumed: <CANONICAL_VERDICT_PATH>
template_version: 1.1.0
status: completed | halted
---

# Fix Summary — <DELIVERABLE_ID> / D.4

## Canonical 5-section structure (v1.4+ S4 freeze)

The fix-summary artifact carries FIVE canonical reporting
sections, frozen at v1.4 per aggregate retro §6 S4 + Phase 2
D10/D11/D12 D.4-report structural convergence. Existing v1.3
sections remain (backward-compat); the freeze declares which
sections satisfy the canonical S4 contract:

1. **Per-ID closure table** (§ Per-blocker fix table below).
   Every preserved blocker ID closed via this D.4 round, with
   fix summary + regression-test citation + file:line + evidence
   label.
2. **Test-anchor additions** (§ Test-anchor additions below).
   New tests added during this D.4 round, explicitly tied to
   the blockers they close + the spec §18 anchors they satisfy.
   This is the D8-FL-C-under-tested back-fill visibility (retro
   §5 M7 Phase C anchors discipline + S4 structural reporting).
3. **Watch-item re-attestation** (§ Watch-item re-attestation
   below — REQUIRED only when the manifest declares
   `watch_item:` per M3 / framework.md §P15). Per-lens
   CLEAN/BREACHED re-attestation at D.4 close, same shape as
   Template 06.
4. **Scope attestation** (§ Scope-lock proof below). Forbidden-
   paths / cardinality-assertions / forbidden-symbols evidence.
5. **Regression count** (§ Regression count below). Explicit
   delta: blockers closed + tests added + lines changed +
   commits in this D.4 round.

The fix-summary also carries **Regression Coverage (EH-15-A)**.
That section is required for v2.0.0+ fix rounds and is consumed
by the D.6 gate before strict-P3 lifecycle closure. The D.6 Gate
table must include a `D.4 regression coverage verified` row with
`command-exit-0` evidence that invokes
`scripts/verify-fix-summary-regressions.sh` for the same manifest
or fix-summary. It is not a sixth S4 canonical section; it is an
additive review-memory gate.

Sections beyond the canonical 5 (Regression Coverage, Should-fix
disposition, Spec deviations declared, Smoke checks after fix,
Smoke-check re-baseline, Commits) are v1.3/v2 carry-forward
content that remains in the template — they supplement the
canonical 5 but are not part of the S4 freeze.

## Per-blocker fix table
| Blocker ID | Fix | Regression test | File:line | Evidence |
|------------|-----|-----------------|-----------|----------|
| <id>       | <what changed> | <test path + name> | <file:line> | direct-run / orchestrator-preflight |

## Test-anchor additions (v1.4+ S4)

Tests added during this D.4 round. Each row ties a new test to
the preserved blocker it closes + the spec § 18 anchor it
satisfies. Sections of spec § 18 already resolved at C-close
do NOT appear here; this is strictly the D.4 back-fill delta.

| Test file:line | Test name | Closes blocker | Satisfies spec § 18 anchor | Evidence |
|----------------|-----------|----------------|----------------------------|----------|
| <file:line>    | <name>    | <blocker ID>   | <§ 18 entry or "regression only — no § 18 anchor"> | direct-run / orchestrator-preflight |

If the D.4 round shipped zero new tests (rare: pure-prose fix
or configuration-only change), record: "Zero test-anchor
additions this D.4 round. All blockers closed via non-test
artifact changes; existing test coverage unchanged."

## Regression Coverage (EH-15-A)

Required for every finding closed or dispositioned in this D.4
round. This table is mechanically verified by
`scripts/verify-fix-summary-regressions.sh` and by
`scripts/verify-d6-gate.sh --strict-p3` when the deliverable
manifest declares a v2.0.0+ fix summary.

`Change class` is exactly `code` or `non-code`.

For `code`, `Regression` names one or more repo-relative fixture
paths, separated by commas. Each path must exist and be registered in
`scripts/verify-all.sh` as an exercised runnable regression fixture.
A path that merely appears in comments, generic checks, prose, or
registered markdown fixture inputs is not enough.

For `non-code`, `Regression` must be exactly `no fixture — documented`.
Use `non-code` only for prose / claim-precision changes with no
runnable repro. The verifier cross-checks the `## Commits` table
and rejects a `non-code` row when the row's cited commit touches
code files.

| Finding ID | Change class | Regression |
|------------|--------------|------------|
| <id>       | code / non-code | <repo-relative fixture path(s) OR "no fixture — documented"> |

## Watch-item re-attestation (v1.4+ S4; REQUIRED when manifest declares `watch_item:`)

Omit this section entirely when the deliverable's manifest does
NOT declare `watch_item:`. When `watch_item:` is declared,
carry the same per-lens CLEAN/BREACHED re-attestation shape as
Template 06 § Watch-item re-attestation. The fix-author
re-attests the watch-item against the POST-FIX artifact state
(not against the round-N-minus-1 state; carry-forward discipline
per framework.md § P15 rule 4).

**Watch-item text (verbatim from manifest):** <copy verbatim>

**Per-lens attestation:**

| Lens | Status | Invariants breached (if any) |
|------|--------|------------------------------|
| <fam1> Peer | CLEAN / BREACHED | <inline list + file:line> |
| <fam2> Alignment | CLEAN / BREACHED | ... |
| <fam3> Adversarial | CLEAN / BREACHED | ... |

**Invariant enumeration:**

- **Invariant 1:** <quote or paraphrase>
  - Status post-fix: CLEAN / BREACHED
  - Evidence cited: <file:line per breaching lens, or "no lens flagged" for CLEAN>
- **Invariant 2:** ...

BREACHED at D.4 close = blocker-grade regardless of lens
(framework.md § P15 rule 2). HALT + escalate if the fix
introduces a watch-item breach; do NOT ship a D.4 round that
leaves a watch-item in BREACHED state.

## Should-fix disposition
| Finding ID | Disposition | Rationale |
|------------|-------------|-----------|
| <id>       | addressed / deferred / rejected | <reason> |

## Spec deviations declared
None, OR list each:
- **Blocker addressed:** <id>
- **Spec section affected:** <spec §>
- **Deviation:** <what changed>
- **Authority:** <citation — orchestrator directive path, spec-update pass, etc.>
- **Knock-on effects:** <which other spec clauses, if any, are implicated>

## Scope-lock proof
- Forbidden paths unchanged: <evidence — git diff summary showing no touches outside allowed>
- Cardinality assertions: <each assertion + pass/fail>
- Forbidden symbols: <rg command + exit code>

## Regression count (v1.4+ S4)

Explicit delta for this D.4 round. Surfaces the closure-cost
signal for retro framework-learnings calibration (D9 A-r3 16-for-
1 blast-radius precedent; retro §6 S9 blast-radius counter).

| Counter | Value |
|---------|-------|
| Preserved blockers CLOSED this round | N |
| Preserved blockers REMAINING (re-deferred or not addressed) | N |
| New tests added | N |
| Lines changed (git diff --shortstat summary) | +N / -N |
| Commits in this D.4 round | N |
| New blockers INTRODUCED by this D.4 round (surfaced at D.5 r2) | N — ideally 0 |

The "new blockers introduced" row is the blast-radius counter
per retro §6 S9. Non-zero values indicate the D.4 round widened
scope beyond the preserved-blockers set; surfaces at D.5 r2
and feeds retro framework-learnings.

## Smoke checks after fix
| Check | Result | Evidence |
|-------|--------|----------|

## Smoke-check re-baseline (v1.3+)
Check ONE:

- [ ] No fix in this summary changes the shape of an artifact that a
  manifest `smoke_checks[*].checks[*].command` regex consumes.
  `smoke_checks` as authored at Phase 0 remain correct.
- [ ] At least one fix changes artifact shape (new file format, new
  comment convention, new field ordering, etc.). Manifest
  `smoke_checks` regexes were diffed against the post-fix artifact
  shape and updated in commit `<sha>` to match. Evidence: <diff
  summary>.

Unchecked = unknown state; D.5 verifiers may re-fail smoke checks on
the post-fix branch. Evidence: D7 FL-manifest-smoke-regex (Phase C
smoke regex `=(.*)$` captured inline-comment text after SPEC-6's
§4.9.2 inline-comment format landed at A-r3; false-failed D.5 codex
verification until regex re-baselined mid-D.5 to `=([^#\n]*)`).

## Commits
| SHA | Blocker addressed | Message |
|-----|-------------------|---------|
```

**Halt conditions (extending the contract's fix-author entry).**

- A preserved blocker cannot be reproduced from the evidence in the
  canonical verdict. Halt and request clarification — do not guess.
- A fix would require a spec deviation without authority. Halt and
  escalate to the orchestrator for a spec-update pass before fixing.
- `<SMOKE_CHECKS>` fail after three good-faith attempts on the same fix.
- Scope-lock violation would be required to implement any fix.

## END FIX SUMMARY

## `<FINAL_REPORT_SCHEMA>`

The fix-summary markdown above IS the final report.
