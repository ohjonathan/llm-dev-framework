# D.5 Verifier Review — wave-1-dispatch-controls (#228, #246)

You are the **glm** family in the **verifier** role for phase **D.5** — the TERMINAL round of an advisory review board.

**IN-REPO STATIC INSPECTION ONLY** (`evidence_cap: static-inspection`). Your sandbox rejects external
directories — do NOT read or write `/tmp` or `/var`, and do NOT run `mktemp`-based fixtures. Do not modify
any tracked file. You have your own private worktree.

**Review target:** `39b68a0c254c13d1ab3019f6ee30c418cea7a9e6` — cumulative: corrected Lane B `68b41d5`
merged onto post-board Lane A `55d6cf5`. **TERMINAL round (D.5). There is NO Round 4.**
**D.2 target:** `45acba3` · Lane B correction delta: `git diff b1aa367 68b41d5` — 16 files, +568/-94.
Lane C is excluded (held until Lane B integrates).

## Round history

- **B.1** — both seats `Request changes`, converging: the #228 budget was not on the provider dispatch path
  at all, and #246's parent-owned wave was not delivered.
- **D.2** — split on severity: codex `Request changes` (the ungated `CB-GATE=not-enforced` default is a
  **P1**; it reproduced the bypass through Lane B's own `run_auto_dispatch`), glm `Concur` (same issue an
  acceptable **P2** residual). The meta-orchestrator sided with codex and required the fix.

**An unresolved P1 at this terminal round closes the board with an open finding and a maintainer decision —
there is no further correction cycle. Judge accordingly: neither lenient nor performatively harsh.**

## What changed — verify each claim

### 1. Mandatory governing manifest — claimed FAIL-CLOSED (the D.2 P1)
`scripts/dispatch-family-review.sh:1701-1712`: any invocation declaring `--phase` **or** `--append-receipt`
is a review dispatch; if it names neither `--circuit-breaker-manifest` nor `--manifest` the wrapper exits
**64** with `CB-GATE=no-governing-manifest`, stating no provider call was made and the binary was not
executed locally. Keyed on *any* non-empty `--phase`, so a non-enum phase value is claimed to be no escape.
I independently confirmed this block exists and is keyed as described.
**Verify:** is it genuinely unbypassable? Try a non-enum phase, an empty-string phase, a manifest path that
does not exist, an unreadable manifest, and `--append-receipt` without `--phase`.

### 2. Must-fire fixture with dual markers
`examples/circuit-breaker-bound-fixture.sh` case 15: `FIXTURE_PROBE_MARKER` is touched on
`--version`/`--help`; `FIXTURE_PROVIDER_MARKER` only on the dispatch path. On a manifestless review dispatch
**neither** marker appears and no receipt is written. Case 15b is the byte-identical control *with* a
manifest (exit 0, both markers present).
Non-vacuity claim: swapping in the pre-correction wrapper from `b1aa367` failed on exactly five assertions
(`manifestless review dispatch was not refused (exit 0)`, `reached the provider`, `executed the binary
locally`, `still produced a receipt`, `local-probe marker exists`); restored wrapper verified byte-identical
(sha `e1fb394…`). **Reproduce that mutation yourself.**

### 3. Fixtures no longer demonstrate the bypass
13 invocation sites across 9 fixtures now name a new **live** within-budget history
`examples/cb-gate-within-budget.yaml` (not an empty stub), applied inside the shared invoke helper for
`v1_10_0-agy-substrate-fixture.py` and `model-routing-opencode-fixture.py`.
**Verify** the history is actually evaluated each run rather than trivially satisfied.

### 4. Carve-out: `NON-REVIEW-DISPATCH`
No `--phase` and no `--append-receipt` (wrapper-mechanics fixtures, capability/route probes); prints
`CB-GATE=not-applicable`. Claimed unreachable from a review dispatch by a two-step chain: (1)
`--append-receipt` requires `--phase` (pre-existing exit 64); (2) `--phase` requires a manifest (new exit
64) — so no manifestless invocation can emit a strict-P3 receipt. Asserted as 15c/15d.
**Verify there is no third door.**

### 5. Capability-probe ordering — reordered, not deferred
The gate moved to immediately before CLI binary **resolution**, so it precedes every local execution:
`--version`, the `claude --help` alias probe, the AGY `--help`/`--version`/`auth status` probes, and R-27,
plus the round-trip. Disclosed residual: the gate's role token is the caller's `--lens`, validated against
`intent.role` only later; a mismatched lens still cannot reach spend, and the always-in-scope treadmill
bound catches role/family rotation.

### 6. #246 — still OPEN, claimed unupgraded
No completion language; `still_open` reads "OPEN — UNCHANGED AND NOT UPGRADED"; steps i-iv remain
UNIMPLEMENTED; the B.1 `claim_scope` describing the old not-enforced posture is marked SUPERSEDED.
Residuals recorded as `pre_certification_gating_items` in
`manifests/wave-1-dispatch-controls-review-packet.yaml` (tamper-evidence, no anchored time, unsigned
attribution, wide parent window) with a "must not be represented as tamper-evident proof" clause.
**Confirm #246 cannot be mistakenly read as closed.**

### 7. The author's own disclosed limit — rule on it
> "naming a manifest that records no history still clears the gate. That is the already-conceded
> manifest-dishonesty boundary; what's removed is *silent omission*, which required no declaration at all."

**Is that an acceptable boundary for a control governing every later certification wave, or does the gate
need to verify the named manifest actually carries this deliverable's review history?** Answer directly.

### 8. Also
codex's §3 follow-up ambiguity is claimed fixed in the `verify-dispatch-wave.sh` header via explicit
two-phase batch-id binding (seat digest carries no batch id; parent allocates, child attests into its
receipt) plus target-commit / worktree-identity / freshness binding. The three-branch receipt-binding guard
is untouched; the new gate is a single branch so nothing masks it.

## Provider / certification posture

**ADVISORY / provider-limited, NOT strict-P3.** Two route-ready non-author families; gemini/AGY version-gated
at 1.0.8 below the 1.1.1 certifying gate under a standing maintainer no-upgrade ruling, so the >=3-family
quorum is structurally infeasible. `strict_p3_claim: false`; certification HELD. #228/#246 govern every later
certification wave, so a weak guard here weakens all of them. Author family is **claude**, excluded.

## REQUIRED OUTPUT — exact F35 shape (a malformed artifact is discarded)

Do BOTH, because either path can carry your verdict:

1. **Print the whole artifact as your stdout response** (primary path for your seat).
2. **Also** try to write it to `review-board/wave-1-dispatch-controls/D.5-glm-verifier.md`. If the sandbox
   rejects the write, do not abort — the stdout copy suffices.

```
---
phase: D.5
role: verifier
family: glm
deliverable_id: wave-1-dispatch-controls
status: completed
---

# D.5 Verifier Review — wave-1-dispatch-controls (#228, #246)

<items 1-8, with a direct ruling on item 7; then any remaining P1/P2 with file:line and a reproduction>

## Verdict
Concur
```

All six requirements are mandatory: (1) leading YAML frontmatter fenced by `---`; (2) keys `phase`, `role`,
`family`, `deliverable_id`, `status`, non-empty exactly as above; (3) `status: completed` regardless of
verdict; (4) at least one ATX `#` heading outside frontmatter; (5) a `## Verdict` heading; (6) first
non-blank line under `## Verdict` is the **BARE** verdict word — no label, no punctuation, no backticks, not
fenced — exactly one of `Approve` | `Request changes` | `Reject` | `Concur`.

## CRITICAL — do NOT delete your review artifact

Your artifact is the deliverable. **Leave it on disk.** It lives under `review-board/`, which is untracked,
so it never appears in `git diff` and needs no cleanup. Any mutation-restore applies **only to TRACKED
source files you modified while testing** — restore those so `git diff 39b68a0 -- ':!review-board'` is empty.
Deleting the artifact fails the dispatch as "expected artifact not produced" and wastes the whole review.

At D.2 you rated the ungated default an acceptable P2 residual; codex rated it a P1 and the
meta-orchestrator sided with codex, requiring the fail-closed fix you now see. Weigh whether your D.2
severity call was too lenient, and say so plainly if it was. You also correctly conceded your B.1 P2-1
framing at D.2 — apply the same standard here.
