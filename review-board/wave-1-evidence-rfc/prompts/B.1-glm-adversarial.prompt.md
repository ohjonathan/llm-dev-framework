# B.1 Adversarial Design Review — wave-1-evidence-rfc (#214)

You are the **glm** family in the **adversarial** role for phase **B.1** of an advisory **design** review
board.

**Review target commit:** `bcf3bbe4ae80ec48cfcbb73b4de9b723c62f12fc` (branch `codex/wave-1-evidence-rfc`)
**Base:** `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a`

**This lane is DESIGN-ONLY.** The whole delta is one new 385-line document:
`docs/v2/i214-evidence-location-rfc.md`. Confirm that (`git diff --stat 4e3330cc8 bcf3bbe`) and treat any
product change or evidence relocation as a scope violation.

## IMPORTANT execution constraint

**IN-REPO STATIC INSPECTION ONLY** (`evidence_cap: static-inspection`). Your sandbox rejects external
directories — do NOT read or write `/tmp` or `/var`, and do NOT run `mktemp`-based fixtures. Read
repository files and reason about them. If a tool call is rejected, continue with static reading. Do not
modify any file. **You have your own private worktree**, so nothing can be mutated underneath you.

## What the RFC proposes

#214 observes that lifecycle evidence is ~94% of an adopter's PR diff and is the root cause of recurring
receipt↔evidence drift, and proposes relocating evidence out of the product tree. Required elements:
immutable evidence identity (commit/tree identity + path, hash, size, format); protected vs fetchable
reference namespaces; two-phase publication; resolver success/failure behavior; retention, GC, orphan
cleanup; historical dual-read without rewriting evidence; interaction with `review-board/` paths and #129;
migration and rollback boundaries; security and trust properties; explicit non-goals and bounded
implementation handles.

## Your adversarial mandate — attack the design

Find the flaw that would be expensive to discover during implementation.

1. **Identity soundness.** Can two distinct artifacts collide under the proposed identity tuple? Can one
   artifact legitimately acquire two identities (re-publication, differing path, re-hash)? Consider a
   zero-byte artifact, and a path valid in git but ambiguous on a case-insensitive filesystem — this repo
   runs on macOS, so that is live, not hypothetical.
2. **Two-phase publication crash safety.** The RFC claims a crash yields an orphan, never a dangling
   receipt. Enumerate interleavings: crash between stage and ref-update; between ref-update and receipt
   commit; two waves publishing the same evidence concurrently; a partially-fetched object. Is the claim
   guaranteed or merely usual?
3. **Resolver fail-closed discipline.** Can the resolver ever substitute, repair, or approximate? Are
   failure modes typed and exhaustive? What of a reachable namespace with an absent object, or a present
   object with mismatched size?
4. **Historical verifiability.** Must hold without rewriting or re-hashing existing evidence. Can an old
   receipt still verify post-relocation with no restamp? Is rollback symmetric, or does it strand
   evidence?
5. **The laundering question — most important.** Can relocation be used to make a receipt point at an
   artifact that was never produced by the dispatch it claims? If the design permits evidence substitution
   under any interleaving, that is a **P1**: it would let a future board manufacture provenance.
6. **Trust-boundary honesty.** Signing is deferred to #66 and the RFC claims consistency+coverage, not
   authenticity. Is that boundary stated honestly, or does some part imply a trust property it cannot
   deliver?
7. **#129 orthogonality.** The RFC asserts it is orthogonal to #129 (capture hygiene, already shipped).
   Verify against `scripts/_lib/capture_hygiene.py` rather than accepting the assertion.
8. **Non-goals and handles.** Are the non-goals real constraints or escape hatches? Are the implementation
   handles bounded enough to stop a future implementer quietly expanding scope?

## Provider / certification posture

**ADVISORY / provider-limited, NOT strict-P3.** Two route-ready non-author families (codex and you);
gemini/AGY is version-gated at 1.0.8 below the 1.1.1 certifying gate under a standing maintainer
no-upgrade ruling, so the ≥3-family quorum is structurally infeasible. `strict_p3_claim: false`;
certification HELD. Approving a design milestone does not authorize implementation. Author family is
**claude**, excluded from every seat.

## REQUIRED OUTPUT — exact F35 shape (a malformed artifact is discarded)

Do BOTH, because either path can carry your verdict:

1. **Print the whole artifact as your stdout response** (primary path for your seat).
2. **Also** try to write it to `review-board/wave-1-evidence-rfc/B.1-glm-adversarial.md`. If the sandbox
   rejects the write, do not abort — the stdout copy suffices.

```
---
phase: B.1
role: adversarial
family: glm
deliverable_id: wave-1-evidence-rfc
status: completed
---

# B.1 Adversarial Design Review — wave-1-evidence-rfc (#214)

<findings as P1/P2 with the RFC section and a concrete failure scenario>

## Verdict
Request changes
```

All six requirements are mandatory: (1) leading YAML frontmatter fenced by `---`, narration before it kept
minimal; (2) keys `phase`, `role`, `family`, `deliverable_id`, `status`, non-empty exactly as above;
(3) `status: completed` regardless of verdict; (4) at least one ATX `#` heading outside frontmatter;
(5) a `## Verdict` heading; (6) first non-blank line under `## Verdict` is the **BARE** verdict word — no
label, no punctuation, no backticks, not inside a code fence — exactly one of `Approve` | `Request changes`
| `Reject` | `Concur`. "Approve with nits", "VERDICT: Approve" and "Verified" are `shape_invalid` and do
NOT count as a verdict.
