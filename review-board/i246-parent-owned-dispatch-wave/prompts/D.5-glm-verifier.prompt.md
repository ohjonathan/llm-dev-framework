# D.5 verification — `i246-parent-owned-dispatch-wave` (TERMINAL round)

Family `glm`, role **verifier**, `evidence_cap: static-inspection`.
Reviewed target: **the commit your worktree is pinned to** — confirm it with
`git rev-parse HEAD` and state that SHA in your artifact. (The target is named this way rather
than hardcoded because a prompt cannot be committed into the commit it names; earlier rounds
carried a stale SHA for exactly that reason.) Base ``.

**This is round 3 of a hard 3-round ceiling. There is no Round 4.** Your verdict is terminal.

### CRITICAL — the first seven lines of your output file

Your artifact's **very first byte** must be the `-` of a `---` line. Nothing before it: no blank
line, no heading, no prose, no code fence. The first seven lines must be exactly:

- line 1: three hyphens
- line 2: `phase: D.5`
- line 3: `role: verifier`
- line 4: `family: glm`
- line 5: `deliverable_id: i246-parent-owned-dispatch-wave`
- line 6: `status: completed`
- line 7: three hyphens

Those five keys are the complete required set. Write the three hyphens literally; they are not a
markdown rule and must not be fenced. (This prompt deliberately does not itself begin with `---`: it
is passed to `opencode run` as a positional argument, and a positional starting with `---` is parsed
as an unknown option. A D.2 attempt failed exactly that way.)

## Your remit: is the tree's account of itself TRUE?

You were the adversarial seat at B.1 (four P1s) and the alignment seat at D.2, where you found the
single most useful finding of that round: the ledger schema stated a **deferred** mitigation as
present-tense fact, making the tree honest three times and misleading once. **Do that again.** This is
the terminal round, so this is the last chance to catch a false claim before D.6.

## Reviewed input

`review-board/i246-parent-owned-dispatch-wave/reviewed-input-d5-<HEAD>.diff` — its sha256 is recorded in D.6 and in the dispatch intent.

Read: the spec's **Revision 2** and **Revision 3**; `D.3-provider-limited-record.yaml`;
`D.4-fix-summary.md`; the manifest; then the diff.

## Judge these

**1. Were your four B.1 P1s and your D.2 P1 actually fixed, or described as fixed?**
Especially: is the ledger schema's `wave_seal` description now truthful about the deferral? Does any
OTHER field description, doc, template or commit message state a deferred thing as done?

**2. THE CENTRAL CLAIM. Is the corrected characterisation honest — and complete?**
The verifier now separates **overlap (RECEIPT-BOUND, proven)** from **launch-all-before-await
(ATTESTED, PARENT-AUTHORED, not independently witnessed)**. Judge whether every surface agrees:
spec, `framework.md` F37, `playbook.md`, `templates/02`, `templates/24`, the ledger schema, the
manifest summary, the fixture pass strings, the commit messages. **One surface still saying "proven"
of the launch discipline is a P1.**

**3. THE LOAD-BEARING EVIDENCE — read the result, do not run it.**
D.3 and D.4 both state the **D.2 ledger does NOT reconcile** and that D.5 is where a clean
reconciliation must be shown. By static inspection of
`review-board/i246-parent-owned-dispatch-wave/waves/D.5-wave-ledger.yaml` and
`lifecycle-receipts.yaml`: do the declared child capture ids match the receipt capture ids one to
one, per batch? Do role, family, `started_at` and `ended_at` agree per matched pair? Is
`children_blocked_before_release` equal to the child count? **If the reconciliation does not hold,
#246's acceptance evidence is absent and a Concur verdict would be wrong.**

**4. The declared scope expansion — you are explicitly asked to judge it.**
`examples/lifecycle-receipt-fixtures/**` and `examples/v1_8-fallback-fixtures/**` were added to the
allowlist and 29 fixture inventories gained a shared `dispatch_batch_id`. Is attesting synthetic
fixture evidence legitimate, or does it launder the gate's blast radius? Is the declaration adequate,
or does it minimise? Confirm `receipts-parallel-batch-missing.yaml` is still unattested.

**5. Field 11 behind a flag.** #246's acceptance criterion says the canonical checker rejects a
handoff saying only "dispatch all three". It now does so only with
`--require-concurrent-wave-contract`. Disclosed as a partial weakening. Acceptable, or must it be
unconditional?

**6. Posture.** strict-P3 NOT certified; two of three families; HELD; two **blocking** residuals;
#246 stays OPEN. Could an adopter reading only the tree conclude otherwise? Could they confuse
overlap-proven with launch-discipline-proven, a parent-owned ledger with a legacy one, or an advisory
2-family board with strict-P3?

**7. Anything the author still has not admitted.** At B.1 you found three undisclosed residuals. Spec
R2-6 and R3-1 now list them. Is the list complete at this head?

## Constraints

- **IN-REPO STATIC INSPECTION ONLY.** The opencode sandbox rejects `/tmp` and `/var`; do NOT run any
  `mktemp`-based fixture, including either dispatch-wave fixture. Read their source.
- **Do NOT run `scripts/verify-all.sh`.**
- `static-inspection` — read and reason only, modify nothing. Your worktree is audited and
  `git diff --stat` must be empty. Give counterexamples as exact fragments in your artifact.
- Your verdict is TERMINAL. Concur/Approve only if the acceptance evidence genuinely exists.

## Output

Write to `review-board/i246-parent-owned-dispatch-wave/D.5-glm-verifier.md`.
End with a bare `## Verdict` line containing exactly one canonical word.
