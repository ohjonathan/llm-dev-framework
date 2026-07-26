# D.2 Peer Design Review — wave-1-evidence-rfc (#214)

You are the **codex** family in the **peer** role for phase **D.2** of an advisory **design** review board.

`evidence_cap: direct-run` — you may read files and run commands. You have your own private worktree; restore any TRACKED source files you mutate. Your review artifact under `review-board/` must be LEFT IN PLACE.

**Review target commit:** `eee01b398a28eedbee18a2a2b5edb96b8e2e9626` (branch `codex/wave-1-evidence-rfc`)
**Your B.1 target:** `bcf3bbe4ae80ec48cfcbb73b4de9b723c62f12fc` (direct parent; still in history)
**Base:** `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a`

Delta: `git diff bcf3bbe eee01b3` — ONE file, +1305/-260. The RFC grew 385 -> 1430 lines.
Still **DESIGN-ONLY**: no product code, no evidence relocated, no `verify-all` fixture. Confirm that.

## Round history

B.1 (1 of 3 countable per seat; 2 of 3 families) — **both** non-author seats returned `Request changes`.
codex filed 3xP1 + 2xP2; glm filed a P1 laundering finding plus 5 further items. Both seats independently
identified **receipt->artifact laundering** as a P1 by different routes (codex: historical SHA-only lookup;
glm: duplicate-content join). This is round 2 of a hard 3-round ceiling; there is NEVER a Round 4.

## What the author changed, and what to check

The author reports **11 findings fixed, 7 rebutted with evidence, plus 1 self-found finding (R3)**, and
**one guarantee honestly retracted**. Verify each claim on its merits.

### 1. Laundering closed at the acceptance criterion (both P1s)
Identity is now an **occurrence** identity keyed by `(run_id, slot)`, sealed in an RFC-8785-canonical
descriptor binding provenance AND bytes, published as a `.evd` sibling blob, with `aid = sha256(descriptor)`.
Resolution looks up a **derived** address. Three claimed independent barriers: address (A's bytes are not at
B's path), seal (descriptor names A's run), identity (`aid_B` is not computable from A's descriptor).
Byte-equality is demoted to a necessary condition; `E_AMBIGUOUS` is fatal; `E_NOT_FOUND` split into three.
**Attack this.** Can a receipt still be re-pointed at a different-provenance artifact with identical bytes?
Try to defeat each of the three barriers independently, and all three together. If any single barrier's
failure suffices to launder, that is a P1.

### 2. The empirical grounding — I verified it myself; verify the INFERENCE
The author grounds the design in a corpus measurement. I independently reproduced the numbers exactly:
3965 files under `review-board/`, **745** sha256 classes holding >1 file, **1977** files (49%) in duplicate
classes, empty-file class **293**. The author further reports `run_id` unique 353/353 and `(run_id, slot)`
unique 1743/1743, and that all four descriptor inputs are present in 100% of historical rows — which is why
the fix claims to need **no restamping**. The measurements are sound; **check the inference**: does
`(run_id, slot)` uniqueness on TODAY's corpus actually guarantee occurrence-uniqueness going forward, and
what happens on a retry, a replayed round, a re-dispatched seat, or a legacy row where `slot` must be
derived rather than read?

### 3. The two-phase guarantee was RETRACTED, not fixed
"Orphan, never a dangling receipt" is withdrawn as unachievable. Replaced with scoped **P-local**
(claimed provable) and **P-remote** (conditional on atomic push), a per-window crash table, and five
explicit non-claims — including one residual **dangling-receipt** mode on forges lacking both atomic push
and a pre-receive hook. Judge whether the retraction is honest and complete, whether P-local is actually
provable as stated, and whether the residual mode is disclosed clearly enough that an adopter would not be
surprised by it. A weaker honest claim is acceptable; a hidden residual risk is not.

### 4. Other changes to verify
Create-only publication refs + fast-forward-only index ref (claimed to structurally eliminate
later-ref-advancement and the C1/C2 unreachability scenario); `update-ref --stdin` CAS transaction;
non-forcing fetch into a separate namespace, retracting the dangerous `+refs/evidence/*:refs/evidence/*`;
an 8-probe forge preflight that **fails migration** rather than falling back.

### 5. The rebuttals — adjudicate them, do not rubber-stamp
The author rebuts, with evidence: that legacy receipts carry far more than "path + sha256" (`run_id`,
`dispatch_id`, `capture_id`, `phase`, `round`, `role`, `family`, and `.raw/` paths embedding `capture_id`
by design per #61); that requiring `(commit,tree,path)` match is self-defeating because if all three match
the re-point is a no-op, so H2 was withdrawn and redefined non-mutating; that #129's other fields live in
the receipt hygiene sub-block read by `validate_capture_hygiene(sub, ...)`; that SHA-256 has no public
collision and the weaker link is Git's SHA-1 naming; and that a zero-byte remedy would invalidate 110 of
331 rows because empty stderr is the normal success case. **Where a rebuttal is wrong, say so with
citations. Where it is right, record that your B.1 framing was too strong** — that is a legitimate and
valuable review outcome, not a concession.

### 6. R3 — the author found a defect neither seat did
`validate_capture_hygiene` takes a filesystem path (`.is_file()`, `.stat()`, `.suffix`), so it cannot be
invoked at all on relocated bytes: the blocker is API shape, not missing metadata. The author declares
migrating truncated captures unauthorized until a bytes-based entry point exists. Verify this is real and
that the declared restriction is sufficient.

### 7. Residual scope discipline
Confirm still design-only: no evidence file moved, no product code, no runtime migration claimed as
shipped, non-goals still real constraints, implementation handles still bounded.

## Provider / certification posture

**ADVISORY / provider-limited, NOT strict-P3.** Two route-ready non-author families (codex and glm);
gemini/AGY is version-gated at 1.0.8 below the 1.1.1 certifying gate under a standing maintainer
no-upgrade ruling, so the >=3-family quorum is structurally infeasible. `strict_p3_claim: false`;
certification HELD. Approving a design milestone does not authorize implementation. Author family is
**claude**, excluded from every seat.

## REQUIRED OUTPUT — exact F35 shape (a malformed artifact is discarded)

**Write your review to this exact path:**
`review-board/wave-1-evidence-rfc/D.2-codex-peer.md`

```
---
phase: D.2
role: peer
family: codex
deliverable_id: wave-1-evidence-rfc
status: completed
---

# D.2 Peer Design Review — wave-1-evidence-rfc (#214)

<your adjudication of each item above; then any remaining P1/P2 with RFC section + failure scenario>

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
bash scripts/llm-dev lint-artifact --family codex review-board/wave-1-evidence-rfc/D.2-codex-peer.md
```

Exit 0 = `verdict_shaped`; fix and re-run until 0. Also print the FULL review text to stdout as a
fallback capture path.

## CRITICAL — do NOT delete your review artifact

Your review artifact is the deliverable. **Leave it in place on disk.** It lives under
`review-board/`, which is untracked, so it will never appear in `git diff` and does not need cleaning up.

The mutation-restore requirement applies **only to TRACKED source files you modified while testing**
(e.g. a guard you neutered to prove non-vacuity). Restore those so
`git diff <target> -- ':!review-board'` is empty. Do **NOT** remove, move, or revert your review artifact,
its prompt, or anything else under `review-board/` — deleting the artifact makes the dispatch fail as
"expected artifact not produced" and wastes the entire review.

Do NOT run the full `scripts/verify-all.sh`.
