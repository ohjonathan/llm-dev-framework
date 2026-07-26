# D.5 Verifier Review — wave-1-route-reliability (#217, #198)

You are the **glm** family in the **verifier** role for phase **D.5** — the TERMINAL round of an advisory
review board.

**Review target commit:** `97a47a6ed67b17b85802c3e2c865f0818458a65f` (branch `codex/wave-1-route-reliability`)
**Base:** `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a`
**B.1 target:** `3989499367f98d1f1917c4bebe874fff9ff983eb` (still in history)

Same head you reviewed at D.2. D.2 produced zero findings, so nothing needed re-pinning.

## IMPORTANT execution constraint

**IN-REPO STATIC INSPECTION ONLY** (`evidence_cap: static-inspection`). Your sandbox rejects external
directories — do NOT read or write `/tmp` or `/var`, and do NOT run `mktemp`-based fixtures. Read
repository files and reason about them. If a tool call is rejected, continue with static reading.

**Review the COMMITTED state at `97a47a6`**, not the working tree. At D.2 you correctly noticed that a
concurrent direct-run seat had left transient mutation debris (`if false &&`) in the shared working tree.
If you see anything similar again, review the committed state and say so explicitly. Use
`git show 97a47a6:<path>` when in doubt.

## Round history (3-round ceiling — this is round 3; there is NEVER a Round 4)

- **B.1** (1 of 3): you filed two P2s and returned `Approve`. The codex seat 429'd, no verdict.
- **D.2** (2 of 3, seats genuinely concurrent): codex `Approve`, you `Concur`, zero new findings. You
  recorded that your own B.1 P2-1 *impact* framing was overstated and that the author's re-scoping to a
  latent/contract-level defect was honest. Both P2s are discharged.

## Your task as VERIFIER (not a repeat of your alignment pass)

The verifier role checks that the *evidence* supports the claims. Verify by reading:

1. **Claim-to-assertion mapping.** For each behavioral claim of `#217` (widened preamble admits genuine
   narrated verdicts; guard still fails closed; ambiguity rejected) and `#198` (review-stream stdout
   excluded from the fatal scan; genuine startup failures still fatal), identify the specific fixture
   assertion that enforces it. Name any claim with **no** enforcing assertion — that is the finding that
   matters most at D.5.
2. **Residual vacuity sweep.** Beyond the `auth_stdout_only_startup` case already adjudicated, check
   whether any *other* assertion in either fixture cannot fail. Justify your conclusion.
3. **Guard integrity at the boundary.** By reading, confirm the markdown-artifact guard fails CLOSED for
   `#` / ```` ``` ```` / `~~~` after `lstrip()` at exactly the 64-line and 6000-char limits, under LF and
   CRLF, and that the strict `>` comparison permits 6000 and rejects 6001.
4. **#198 fail-closed direction.** Confirm a genuine stdout-only startup failure can never be
   `verdict_shaped`, so the exclusion branch is not taken, and that STDERR plus the wrapper-owned AGY log
   reach the fatal classifier unconditionally.
5. **No manufactured evidence.** Confirm nothing in this delta can fabricate a dispatch receipt, family
   evidence, verdict promotion, or strict-P3 eligibility. The helper must only recognize or reject a
   verdict, never create one.
6. **Scope discipline.** Confirm the cumulative delta `4e3330cc8..97a47a6` touches only
   `scripts/_lib/verdict_shape.py`, `scripts/dispatch-family-review.sh`,
   `examples/verdict-shape-predicate-fixture.py`, `examples/v1_10_0-agy-substrate-fixture.py`, and flag
   any change to run-state, receipts, trust tiers, route attestation, certification, or schema versions.

## Provider / certification posture — state this honestly in your artifact

**ADVISORY / provider-limited. NOT strict-P3.** Only two non-author families are route-ready (codex and
you). gemini/AGY is version-gated at 1.0.8 below the 1.1.1 certifying gate under a standing maintainer
no-AGY-upgrade ruling, and no valid ≥1.1.1 build exists locally — the ≥3-family quorum is **structurally
infeasible** and certification is **HELD**. `strict_p3_claim: false`. Your verdict does **not** certify
this deliverable. Author family is **claude**, excluded from every seat.

## REQUIRED OUTPUT — exact F35 shape (a malformed artifact is discarded)

Do BOTH, because either path can carry your verdict:

1. **Print the whole artifact as your stdout response** (primary path for your seat).
2. **Also** try to write it to `review-board/wave-1-route-reliability/D.5-glm-verifier.md`. If the sandbox
   rejects the write, do not abort — the stdout copy suffices.

Use this skeleton verbatim, filling in the body:

```
---
phase: D.5
role: verifier
family: glm
deliverable_id: wave-1-route-reliability
status: completed
---

# D.5 Verifier Review — wave-1-route-reliability (#217, #198)

<claim-to-assertion mapping, residual vacuity sweep, boundary reasoning, scope confirmation, any P1/P2>

## Verdict
Concur
```

All six requirements are mandatory:
1. Leading YAML frontmatter fenced by `---` lines. Keep any narration BEFORE the `---` minimal.
2. Keys `phase`, `role`, `family`, `deliverable_id`, `status` — non-empty, exactly as above.
3. `status:` must be `completed` (keep it `completed` regardless of your verdict).
4. At least one ATX `#` heading outside the frontmatter.
5. A `## Verdict` heading.
6. First non-blank line under `## Verdict` is the **BARE** verdict word — no label, no punctuation, no
   backticks, not fenced. Exactly one of: `Approve` | `Request changes` | `Reject` | `Concur`.
   "Approve with nits", "VERDICT: Approve", and "Verified" are all `shape_invalid` and do not count.
