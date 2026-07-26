# B.1 Design Review — wave-1-evidence-rfc (#214)

You are the **codex** family in the **peer** role for phase **B.1** of an advisory **design** review board.
`evidence_cap: direct-run` — you may read files and run commands.

**Review target commit:** `bcf3bbe4ae80ec48cfcbb73b4de9b723c62f12fc` (branch `codex/wave-1-evidence-rfc`)
**Base:** `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a`

**This lane is DESIGN-ONLY.** The entire delta is one new document, 385 lines:
`docs/v2/i214-evidence-location-rfc.md`. No product code, no evidence relocation, no `verify-all`
fixture. Confirm that is true (`git diff --stat 4e3330cc8 bcf3bbe`) and treat any product change as a
scope violation.

**You have your own private worktree**; no sibling seat shares it. Restore the tree before finishing.

## What the RFC proposes

#214 observes that lifecycle evidence is ~94% of an adopter's PR diff and is the root cause of recurring
receipt↔evidence drift. The RFC proposes relocating evidence out of the product tree. It must define:
immutable evidence identity (commit/tree identity + path, hash, size, format); protected and fetchable
reference namespaces; two-phase publication; resolver success/failure behavior; retention, GC and orphan
cleanup; historical dual-read without rewriting evidence; interaction with existing `review-board/` paths
and #129; migration and rollback boundaries; security and trust properties; explicit non-goals and
bounded implementation handles.

## Review this as a DESIGN, and be hard on it

A design review's job is to find the flaw that would be expensive to discover during implementation.

1. **Is the identity scheme actually immutable and sufficient?** The RFC keys evidence on
   commit/tree identity plus path, hash, size, format. Can two distinct artifacts collide? Can the same
   artifact legitimately have two identities (re-published, re-hashed, different path)? What happens on a
   hash collision, a zero-byte artifact, or a path that is valid in git but not on a case-insensitive
   filesystem (this repo runs on macOS — that is a live concern, not hypothetical)?
2. **Two-phase publication and crash safety.** The RFC claims a crash leaves an orphan, never a dangling
   receipt. Walk the interleavings: crash between stage and ref-update; crash between ref-update and
   receipt commit; concurrent publication of the same evidence by two waves; a partially-fetched object.
   Is "orphan, never dangling receipt" actually guaranteed, or only usually true?
3. **Resolver fail-closed discipline.** Confirm the resolver can never substitute, repair, or
   silently-approximate an artifact. Are the failure modes typed and exhaustive? What happens when the
   protected namespace is reachable but the object is absent, or present but size-mismatched?
4. **Does the migration story actually preserve historical verifiability?** Dual-read must not rewrite or
   re-hash existing evidence. Can an old receipt still be verified after relocation, with no restamp? Is
   rollback genuinely symmetric, or does it strand evidence?
5. **Security/trust boundary.** The RFC defers signing to #66 and claims consistency+coverage rather than
   authenticity. Is that boundary stated honestly, and does anything in the design accidentally imply a
   trust property it cannot deliver? Critically: **can relocation be used to launder evidence** — e.g.
   make a receipt point at an artifact that was never produced by the dispatch it claims?
6. **Interaction with #129 and `review-board/`.** The RFC asserts orthogonality to #129 (capture hygiene,
   already shipped). Verify that claim against `scripts/_lib/capture_hygiene.py` rather than accepting it.
7. **Non-goals and handles.** Are the non-goals real constraints or escape hatches? Are the implementation
   handles bounded enough that a future implementer cannot quietly expand scope?
8. **Design-only discipline.** Confirm no evidence file was relocated and no runtime migration is claimed
   as shipped.

Do NOT run the full `scripts/verify-all.sh`.

## Provider / certification posture

**ADVISORY / provider-limited, NOT strict-P3.** Two route-ready non-author families (you and glm);
gemini/AGY is version-gated at 1.0.8 below the 1.1.1 certifying gate under a standing maintainer
no-upgrade ruling, so the ≥3-family quorum is structurally infeasible. `strict_p3_claim: false`;
certification HELD. This is a design-milestone review; approving it does not authorize implementation.
Author family is **claude**, excluded from every seat.

## REQUIRED OUTPUT — exact F35 shape (a malformed artifact is discarded)

**Write your review to this exact path:**
`review-board/wave-1-evidence-rfc/B.1-codex-peer.md`

```
---
phase: B.1
role: peer
family: codex
deliverable_id: wave-1-evidence-rfc
status: completed
---

# B.1 Design Review — wave-1-evidence-rfc (#214)

<findings as P1/P2 with the RFC section and a concrete failure scenario>

## Verdict
Approve
```

All six requirements are mandatory: (1) leading YAML frontmatter fenced by `---`; (2) keys `phase`,
`role`, `family`, `deliverable_id`, `status`, non-empty exactly as above; (3) `status: completed`
regardless of verdict; (4) at least one ATX `#` heading outside frontmatter; (5) a `## Verdict` heading;
(6) first non-blank line under `## Verdict` is the **BARE** verdict word — no label, no punctuation, no
backticks, not fenced — exactly one of `Approve` | `Request changes` | `Reject` | `Concur`.
"Approve with nits", "VERDICT: Approve" and "Verified" are `shape_invalid` and do NOT count.

**Self-check (direct-run seat — actually run it):**

```
bash scripts/llm-dev lint-artifact --family codex review-board/wave-1-evidence-rfc/B.1-codex-peer.md
```

Exit 0 = `verdict_shaped`; fix and re-run until 0. Also print the review to stdout as a fallback.
