# B.1 adversarial review — `i246-parent-owned-dispatch-wave` (design, pre-implementation)

You are the **adversarial** seat on an advisory provider-limited review board. Family: `glm`.
Reviewed target: **`081e2b3a24b93b79ff5eb68845679afbf39edb72`** (immutable). Base:
`e6f914bb80c3666e9f0211f7498766068fd3ea50`.

You are reviewing a **specification**, not an implementation. `scripts/dispatch-wave.sh` does not
exist yet. Your job is to break the *design* on paper so Phase C does not build a defect.

Your remit is deliberately different from the peer seat's. **Assume the design is wrong and that
its own honesty section is incomplete.** The spec's §13 lists five residuals; treat that list as
the author's best case, not the ceiling.

## What to read

1. `docs/specs/i246-parent-owned-dispatch-wave-spec.md` — the artifact under review.
2. `review-board/i246-parent-owned-dispatch-wave/reviewed-input-081e2b3.diff` — the full delta
   (sha256 `61ac22424df715f61f0a4fcc32ec82fd0236cea87b0b2837739830933090872b`).
3. `scripts/verify-dispatch-wave.sh` — read the whole header. It documents three prior
   adversarial findings (P1-1 receipt binding, P2-4 non-advancing clock, P2-3 parent window) and
   two post-board maintainer corrections (the duplicate-capture laundering defect, and the P1-C
   "absence treated as agreement" defect). **Those are the class of bug you are hunting.**
4. `examples/dispatch-wave-fixture.sh` and `examples/dispatch-wave-fixtures/`.
5. `docs/v2/handoffs/2026-07-25_per-seat-worktree-isolation-protocol.md`.
6. `manifests/i246-parent-owned-dispatch-wave.yaml`.

## The specific attack you are hired for

PR #259's verifier has been broken **three times** by the same shape of defect: a check that
*looks* like it binds evidence but accepts a degenerate input as agreement. Each time, the fix
was found by someone constructing the degenerate input, not by reading the prose.

Apply that lens to this design:

**A. Find the new "absence is agreement" defect.**
The P1-C defect was: a receipt that kept its batch id and capture id but omitted `role`, `family`,
`started_at`, `ended_at` matched one-to-one, disagreed with nothing, and certified a seat. Where
does this design create the same hole? Candidates to check, and find more:
- a sealed document with `children: []` — does an **empty wave** satisfy every §6.2 conjunct
  vacuously? `max()` over an empty set, `launch_seq` as a complete permutation of zero elements,
  "every child's `launched_at`" over no children. **If an empty or single-child wave can be
  declared `concurrent`, that is P1.**
- a child with `mutex_scope` present but empty-string vs `null` — do those diverge?
- `wave_seal` present but computed over a document that omits an optional field, so two different
  planned waves seal identically.
- `parent.await_started_at` absent entirely — does the check skip, or fail closed?
- `exit_status` absent on a child — does the wave still finalize as complete?

**B. Attack the state machine for coercion, not just for correctness.**
Seven states (§7). Construct a wave that is genuinely `partial` or genuinely sequential and find
the shortest edit that makes it read as `concurrent`. Then ask whether the spec's rules actually
forbid that edit or merely describe it as forbidden. In particular: `retry_of` binds a
`one-seat-retry` to an original wave — what if `retry_of` names a wave that does not exist, names
itself, or names a wave in a different deliverable? What if two retries chain?

**C. Attack `wave_seal` as an anchor.**
§5.2 claims one mechanism catches mutation, substitution, deletion and symlink replacement. Find
the case it misses. Consider: the seal covers the *sealed document*, and the sealed document
records `intent_sha256` per child — so what catches a change to a field that is in the intent file
but **not** in the §3.1 digested set? Is there any such field? If the intent file contains bytes
outside the digest, those bytes are unprotected — is that exploitable, or genuinely inert?
Also: TOCTOU. Preflight validates, then launch happens. What is the window between
`wave_seal` verification and the child actually reading its intent, and can anything change in it?

**D. Attack the preflight's completeness claim.**
§4.2 lists 14 refusal reasons. Find a 15th that matters — a wave that passes every listed check and
is still invalid. Also check the *ordering*: is any listed check itself capable of executing
something (a `git` call into a seat worktree is a subprocess; is that a "marker"?) before the
all-or-nothing decision is made?

**E. Attack the honesty of §13.**
The spec concedes a consistent forger passes, a wide parent window passes, and `launched_at` is
parent-authored. Is there a **sixth** residual it does not admit? If the design's proof rests on
anything else self-declared, name it. Conversely, if any §13 concession is *worse* than stated —
e.g. if the forgery is cheaper than "N worktrees at the right SHA" implies — say so, because an
understated residual is a form of false claim.

**F. Is this deliverable's own board self-serving?**
This spec ships the machinery that will govern later certification waves, and its own B.1 round
cannot use that machinery (§1.2 of `route-readiness.yaml`, and the manifest's
`hrg-i246-b1-manual-isolated-seats` gap). Judge whether the disclosed limitation is adequately
disclosed or whether it materially undermines the deliverable's claim. Also judge whether
`historical_receipt_gaps` (§8.3) is honest labeling or a self-granted exemption — you are the seat
that should be suspicious of an author who both writes the gate and files the waiver.

## Constraints

- **IN-REPO STATIC INSPECTION ONLY.** The opencode sandbox rejects external directories (`/tmp`,
  `/var`), so do **not** run any `mktemp`-based fixture — including
  `examples/dispatch-wave-fixture.sh`, which creates a temp dir and will fail for sandbox reasons
  that have nothing to do with the design under review. Read the fixture source instead.
- **Do NOT run `scripts/verify-all.sh`.**
- You hold `evidence_cap: static-inspection`. **Read and reason only. Do not modify any file in
  this worktree.** Your worktree will be audited after the round and must be byte-clean —
  `git diff --stat` must be empty. If you need to demonstrate a counterexample, describe the exact
  input in your artifact rather than writing it to disk.
- Reason about the **committed** state at the reviewed SHA.
- Prefer one executed-in-your-head counterexample over three paragraphs of concern. Give concrete
  inputs: exact YAML fragments, exact field values, exact orderings.
- Severity: P1 = would ship a false concurrency claim, break containment, weaken strict-P3, or let
  a degenerate input certify. P2 = real but bounded. P3 = nit. Do not inflate.

## Output

Write the F35 artifact to
`review-board/i246-parent-owned-dispatch-wave/B.1-glm-adversarial.md`.

### CRITICAL — the first seven lines of the file

Two previous attempts produced complete, substantive review content and were **both rejected**
by the F35 shape gate with `status: shape_invalid`, because the file did not start with a YAML
frontmatter block. No receipt could be written either time. Do not let that happen a third time.

The file's **very first byte** must be the `-` of a `---` line. Nothing before it: no blank line,
no heading, no prose, no code fence. The first seven lines of the file must be exactly:

- line 1: three hyphens
- line 2: `phase: B.1`
- line 3: `role: adversarial`
- line 4: `family: glm`
- line 5: `deliverable_id: i246-parent-owned-dispatch-wave`
- line 6: `status: completed`
- line 7: three hyphens

Those five keys are the complete set the gate requires — do not add or omit any. Write the three
hyphens literally; they are not a markdown horizontal rule and must not be fenced.

Line 8 onward: a `#` heading, then your review body.

You may state the reviewed SHA, base SHA and evidence cap as ordinary prose in the body.

End the file with a `## Verdict` heading whose first non-blank following line is the **bare**
canonical word — one of `Approve` / `Request changes` / `Concur` / `Reject` — with no label
prefix, no punctuation, no bold, and nothing after it.
