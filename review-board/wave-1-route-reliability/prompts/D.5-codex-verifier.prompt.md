# D.5 Verifier Review — wave-1-route-reliability (#217, #198)

You are the **codex** family in the **verifier** role for phase **D.5** — the TERMINAL round of an
advisory review board. You have a direct-run seat (`evidence_cap: direct-run`).

**Review target commit:** `97a47a6ed67b17b85802c3e2c865f0818458a65f` (branch `codex/wave-1-route-reliability`)
**Base:** `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a`
**B.1 target:** `3989499367f98d1f1917c4bebe874fff9ff983eb` (still in history)

This is the same head you reviewed at D.2. D.2 produced zero findings, so no correction was needed and
there is nothing to re-pin.

## Round history (3-round ceiling — this is round 3; there is NEVER a Round 4)

- **B.1** (1 of 3 countable): glm `Approve` with two P2 findings. Your seat produced no verdict (provider 429).
- **D.2** (2 of 3 countable, seats genuinely concurrent): you `Approve`, glm `Concur`. Zero new findings.
  Both seats independently upheld the author's rebuttal that B.1's P2-1 *impact* claim was overstated —
  no shipped dispatch path could deliver CRLF to `strip_bounded_leading_preamble` — and the glm seat
  expressly recorded that its own impact framing had been too strong. The defect was re-scoped as a real
  but latent/contract-level flaw in a public helper, and fixed.

## Your task as VERIFIER (distinct from the adversarial pass you already did)

The verifier role checks that the *evidence* supports the claims — not just that the code looks right.
Do not merely restate your D.2 approval. Verify:

1. **Does the shipped fixture suite actually enforce every claim made?** For each behavioral claim in
   `#217` and `#198`, identify the specific fixture assertion that would fail if the behavior regressed.
   Name any claim with **no** enforcing assertion.
2. **Non-vacuity, independently re-established at this head.** Re-run the two mutations and confirm the
   expected failures. Then **clean up after yourself** — leave the working tree byte-identical to
   `97a47a6` (`git diff 97a47a6` must be empty, and `git status --short` must show nothing but the
   untracked `review-board/wave-1-route-reliability/` board directory). *At D.2 a concurrent seat
   observed leftover `if false &&` mutation debris in the shared working tree; do not repeat that.*
3. **Guard integrity at the boundary.** Confirm the markdown-artifact guard still fails CLOSED for a
   preamble line starting (after `lstrip()`) with `#`, ```` ``` ````, or `~~~`, at exactly the 64-line and
   6000-char limits, under LF and CRLF. Confirm the strict `>` bound behaves as documented (6000 permitted,
   6001 rejected).
4. **#198 fail-closed direction.** Confirm `agy_stdout_is_review_stream()` cannot classify a genuine
   stdout-only startup failure (auth / listener / filesystem / flag-drift) as a recoverable review stream,
   and that STDERR and the wrapper-owned AGY log are passed to the fatal classifier unconditionally.
5. **No manufactured evidence.** Confirm nothing in this delta can fabricate a dispatch receipt, family
   evidence, verdict promotion, or strict-P3 eligibility. The verdict-shape helper must never *create* a
   verdict — only recognize or reject one.
6. **Scope discipline.** Confirm the cumulative delta `4e3330cc8..97a47a6` touches only:
   `scripts/_lib/verdict_shape.py`, `scripts/dispatch-family-review.sh`,
   `examples/verdict-shape-predicate-fixture.py`, `examples/v1_10_0-agy-substrate-fixture.py`.
   Flag any change to run-state, receipts, trust tiers, route attestation, certification, or schema versions.

You may run the targeted fixtures and `bash scripts/llm-dev lint-artifact --family codex <path|->`.
Do NOT run the full `scripts/verify-all.sh` — the meta-orchestrator runs it separately.

## Provider / certification posture — state this honestly in your artifact

**ADVISORY / provider-limited. NOT strict-P3.** Only two non-author families are route-ready (you and
glm). gemini/AGY is version-gated at 1.0.8, below the 1.1.1 certifying gate, under a standing maintainer
no-AGY-upgrade ruling, and no valid ≥1.1.1 build exists locally — so the ≥3-family quorum is
**structurally infeasible** and certification is **HELD**. `strict_p3_claim: false`. Your `Approve` here
does **not** certify this deliverable and must not be described as doing so. Author family is **claude**,
excluded from every seat.

## REQUIRED OUTPUT — exact F35 shape (a malformed artifact is discarded)

**Write your review to this exact path:**
`review-board/wave-1-route-reliability/D.5-codex-verifier.md`

Use this skeleton verbatim, filling in the body:

```
---
phase: D.5
role: verifier
family: codex
deliverable_id: wave-1-route-reliability
status: completed
---

# D.5 Verifier Review — wave-1-route-reliability (#217, #198)

<claim-to-assertion mapping, mutation results, boundary checks, scope confirmation, any P1/P2>

## Verdict
Approve
```

All six requirements are mandatory:
1. Leading YAML frontmatter fenced by `---` lines.
2. Keys `phase`, `role`, `family`, `deliverable_id`, `status` — non-empty, exactly as above.
3. `status:` must be `completed` (keep it `completed` regardless of your verdict).
4. At least one ATX `#` heading outside the frontmatter.
5. A `## Verdict` heading.
6. First non-blank line under `## Verdict` is the **BARE** verdict word — no label, no punctuation, no
   backticks, not fenced. Exactly one of: `Approve` | `Request changes` | `Reject` | `Concur`.
   "Approve with nits", "VERDICT: Approve", and "Verified" are all `shape_invalid` and do not count.

**Self-check before finishing** (direct-run seat — actually run it):

```
bash scripts/llm-dev lint-artifact --family codex review-board/wave-1-route-reliability/D.5-codex-verifier.md
```

Exit 0 = `verdict_shaped`. Exit 1 = fix and re-run until 0. Also print the review to stdout as a fallback.
