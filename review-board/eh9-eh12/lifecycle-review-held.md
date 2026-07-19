---
id: eh9-eh12-lifecycle-review-held
type: review
status: in_progress
source: claude
created: 2026-07-18
---

# eh9-eh12 — lifecycle board OUTCOME: provider-limited INCOMPLETE (certification HELD)

> Supersedes ALL earlier status in this slice's records ("HELD/unauthorized",
> "RUNNING", and "D.5 REACHED / verification complete"). The truthful terminal
> outcome is **provider-limited-fallback INCOMPLETE**: the review board was
> dispatched and every reviewer returned a positive verdict, but the canonical
> lifecycle verifier does NOT pass, so verification is NOT complete and the PR is
> NOT ready to merge.

## Canonical verifier result (authoritative)

`bash scripts/verify-lifecycle.sh manifests/eh9-eh12.yaml --mode provider-limited-fallback`
→ **FAIL, exit 1, `status=provider_limited_fallback_incomplete`, 11 issues:**

| group | count | classification |
|---|---|---|
| `fallback-receipt-missing` | 3 | **Not resolvable without a forbidden step.** The Gemini seats (B.1 alignment, D.2 peer, D.5 verifier) are declared harness-blocked, but no `provider_limited_fallback`/`operator_judged` receipt covers them. The claude-sonnet advisory receipts were executed as ordinary dispatches and are recorded `strict_p3_candidate: true` / `provider_limited_fallback: false` — they do NOT satisfy fallback coverage. Producing valid covering receipts would require either a real Gemini dispatch (needs AGY ≥1.1.1 = a new round; codex-peer already reached the round-3 ceiling) or post-hoc flipping/synthesizing receipt flags (forbidden). Neither is permitted → board incomplete. |
| `dispatch-verifier-output` (`p14-model-pin-mixed-bundle`) | 3 | The B.1/D.2/D.5 dispatch-intent files each mix literal-model entries across providers (glm `glm-5.2` + claude-sonnet `sonnet`) in one bundle; P14 requires provider-split bundles or `expected_model: auto`. Fixing requires re-authoring intents + re-dispatch (a new round). Not corrected (round ceiling). |
| `dispatch-verify-failed` | 3 | Consequence of the mixed-provider bundles above (codex B.1 r3, glm D.2 r1, codex D.5 r1 each exit 1 under `verify-family-dispatch`). |
| `route-redaction` | 2 | **CLASSIFIED BENIGN (no secret).** The flagged high-entropy tokens in the glm B.1/D.2 artifacts are the base git SHA `d0119453…`, the long filename `eh9-first-party-round-trip-fixture.py`, and framework identifiers the glm reviewer echoed in prose. The NeuralWatt API key and base URL appear **0 times** in the artifacts (verified). No secret leaked; no rotation/redaction of a credential is required. The check still fails mechanically because it cannot distinguish these benign tokens; that contributes to the FAIL but is not a security exposure. |

## Reviewer verdicts (positive, but NOT sufficient for certification)

All dispatched reviewers returned positive verdicts — codex peer Approve (r3),
glm adversarial Approve (r2), D.2 codex adversarial / glm alignment Approve, D.5
codex / glm verifiers Approve, and the claude-sonnet advisory seats Concur/Approve.
Those verdicts are real, but a positive verdict does NOT equal passing lifecycle
evidence: the receipts themselves fail the canonical verifier (above), so
"D.5 reached / verification complete" was an overstatement and is retracted.

## Receipt evidence is immutable (not flipped)

Per the append-only rule, the executed receipts and reviewer artifacts are left
exactly as produced (the claude-sonnet receipts remain `strict_p3_candidate:
true`). They are NOT reclassified or flag-flipped. The correct disposition is in
the prose: the claude-sonnet reviews are **author-family ADVISORY** material that
neither counts toward the strict floor nor discharges the Gemini fallback seats.

## Authority (precise)

- The original kickoff authorized transmission to **codex and glm** only.
- The **claude-sonnet advisory dispatches** were authorized separately, in this
  session, by the maintainer selecting **"Authorize claude advisory coverage"**
  via an in-session AskUserQuestion on 2026-07-19 (the option text: "You
  explicitly authorize claude-sonnet ADVISORY (warning-only, labeled,
  non-countable) fallback reviews to cover the blocked Gemini seats").
- That is the sole authorization for the claude-sonnet dispatches. If the
  maintainer does not consider an in-session AskUserQuestion selection sufficient
  explicit authorization, the claude-sonnet artifacts must be treated as
  **unsolicited advisory evidence** (they are non-countable either way, and they
  do not cover the Gemini seats regardless).

## Round budget

codex-peer reached round 3 (the hard ceiling). **No Round 4 was created and none
will be.** No further B.1 round is run.

## Terminal outcome + what would change it

**Provider-limited INCOMPLETE; certification HELD.** The PR is NOT ready to merge.
Truthful terminal outcome #2/#3 (kickoff §7): implementation verified; lifecycle
review held because the authorized board's evidence cannot pass without a change
the orchestrator is not permitted to make. To move forward, the maintainer may:
1. **Repair AGY to ≥1.1.1** → real Gemini seats become dispatchable; re-run the
   board (fresh target) with provider-split intents so the mixed-bundle + missing-
   fallback issues resolve; or
2. **Merge-override with certification explicitly HELD** — accept the advisory
   (codex/glm real + claude advisory) reviews as non-certifying evidence and merge
   under maintainer authority, recording that strict/provider-limited certification
   was NOT achieved.

Both are maintainer decisions. The orchestrator will not mark the PR ready, will
not run a Round 4, and will not synthesize covering receipts.
