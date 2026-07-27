# D.2 alignment review — `i246-parent-owned-dispatch-wave` (IMPLEMENTATION)

Family `glm`, lens **alignment**, `evidence_cap: static-inspection`.
Reviewed target **`8415f820ac6af17cf25710bee3aa03828fe70342`** (immutable).
Base `e6f914bb80c3666e9f0211f7498766068fd3ea50`.

### CRITICAL — the first seven lines of your output file

Your artifact's **very first byte** must be the `-` of a `---` line. Nothing before it: no blank
line, no heading, no prose, no code fence. A B.1 attempt was rejected twice as `shape_invalid` for
omitting this. The first seven lines must be exactly:

- line 1: three hyphens
- line 2: `phase: D.2`
- line 3: `role: alignment`
- line 4: `family: glm`
- line 5: `deliverable_id: i246-parent-owned-dispatch-wave`
- line 6: `status: completed`
- line 7: three hyphens

Those five keys are the complete required set — do not add or omit any. Write the three hyphens
literally; they are not a markdown horizontal rule and must not be fenced.

(This prompt deliberately does NOT itself begin with a `---` block. It is passed to `opencode run`
as a positional argument, and a positional starting with `---` is parsed as an unknown option — the
first D.2 attempt failed exactly that way, with opencode printing its usage and exiting 1.)

Then a `#` heading, then your body. End with a `## Verdict` heading whose first non-blank following
line is the BARE canonical word (`Approve` / `Request changes` / `Concur` / `Reject`) — no label, no
punctuation, no bold.

## Your remit: ALIGNMENT, not a second adversarial pass

You were the adversarial seat at B.1 and found four P1s. The codex seat is attacking the
implementation this round. **Your job is different: judge whether the implementation matches what
the board actually asked for, and whether the record of it is honest.** Misalignment between what
was demanded, what was built, and what the tree CLAIMS was built is your target.

## Reviewed input

`review-board/i246-parent-owned-dispatch-wave/reviewed-input-d2-8415f820ac6af17cf25710bee3aa03828fe70342.diff`
— sha256 `37c154b14316bc599a5ce7ab62ac7b79df380e3d9d65d4d064613d20c9cc6c26`, 17 files, +4260/-22.

Read in this order: `docs/specs/i246-parent-owned-dispatch-wave-spec.md` § "Revision 2" (what the
author says changed), then `review-board/i246-parent-owned-dispatch-wave/B.3-provider-limited-record.yaml`
(what the board said), then the diff (what actually changed).

## Judge these

**1. Were YOUR four B.1 P1s actually fixed, or just described as fixed?**
   - **glm-P1-1** `exit_status` required and `== 0` for every child — find the check.
   - **glm-P1-2** `wave_seal` binding raw intent bytes, and `prompt_sha256` restored — find both.
   - **glm-P1-3** every new field fails closed on absence — test the claim field by field:
     `await_started_at`, `launch_barrier`, `children_blocked_before_release`, `exit_status`,
     `mutex_scope`, `launch_seq`, `launched_at`. Any one that silently skips is the same
     absence-as-agreement defect recurring a third time.
   - **glm attempt-2 P1-1** the `N >= 2` floor named explicitly with a correct diagnostic.

**2. The adjudicated split — was it resolved honestly?**
You rated `historical_receipt_gaps` **P3** ("adequately machine-locked"); codex rated it **P1**. The
author sided with codex and reports that your disclosure concern is preserved because the field
becomes pure disclosure. Judge that adjudication: is it a fair reading of your finding, or does it
misrepresent what you said? Is the resulting pin table genuinely better than what you assessed, or
did siding with codex introduce a NEW problem (data in code, a table only a maintainer can extend,
seven hardcoded hashes that will rot)?

**3. THE HONESTY OF THE RECORD — your highest-value target.**
This deliverable's tree makes many claims about itself. Check them against reality:
   - Spec § R2-7 says the child-attests-the-seal mitigation is **NOT implemented** and the TOCTOU
     residual is **open**. Is that accurately stated, or does anything elsewhere imply it IS done?
   - § R2-8 lists five self-found defects. Are they all really fixed, and is the list complete?
   - `B.3-provider-limited-record.yaml` discloses that the glm B.1 retry was non-independent, that
     both artifacts state a different `reviewed_sha` than their worktrees, and that one adopted
     blocker came from a non-receipted attempt. Are those disclosures adequate or minimising?
   - The manifest claims the five F37-affected manifests are deliberately not edited. Agree?
   - Commit messages claim things (e.g. "PR #259's 34 assertions still pass unchanged"). Spot-check.

**4. Does anything in the implementation exceed or fall short of the frozen allowlist?**
19 non-board files changed. The spec froze the Phase C allowlist at revision 1. Is every change
within it? Were `templates/00-orchestrator-runbook.md`, `scripts/dispatch-family-review.sh` and
`examples/dispatch-wave-fixtures/**` listed as in-scope but left untouched — and if so, does any
FROZEN COMMITMENT go unmet as a result? Specifically: revision 1 §10 promised wrapper integration;
§ R2-7 now says it was deferred. Is that deferral honest scope management or an unmet commitment
wearing a disclosure?

**5. Doctrine consistency.**
`framework.md` F37, `playbook.md`, `templates/02` and `templates/24` §10.5 were all edited. Are they
mutually consistent, and consistent with the code? Any place still describing the old behavior? The
author claims three docs-truth defects were fixed — verify each, and look for a fourth.

**6. Would an adopter reading only the tree be misled about what is proven?**
Distinguish: overlap proven vs launch-all-before-await proven; parent-owned ledger vs legacy ledger;
advisory 2-family board vs strict-P3. If any of those blur anywhere in the tree, that is your P1.

## Constraints

- **IN-REPO STATIC INSPECTION ONLY.** The opencode sandbox rejects `/tmp` and `/var`, so do NOT run
  any `mktemp`-based fixture — including both dispatch-wave fixtures. Read their source instead.
- **Do NOT run `scripts/verify-all.sh`.**
- `evidence_cap: static-inspection` — read and reason only, modify nothing. Your worktree is audited
  after the round and `git diff --stat` must be empty. Give counterexamples as exact YAML/code
  fragments in your artifact rather than writing files.
- Severity: P1 = a false or misleading claim in the tree, a broken invariant, or an unfixed P1 from
  B.1. P2 = real but bounded. P3 = nit.

## Output

Write to `review-board/i246-parent-owned-dispatch-wave/D.2-glm-alignment.md`.
