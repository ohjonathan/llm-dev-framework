# D.2 Point-Fix Correctness Review (adversarial) — mr-local-cli-class-fix

You are the **codex adversarial** D.2 reviewer. Author family = anthropic (EXCLUDED).

This is a D.2 line-level correctness audit of an IMPLEMENTED point-fix diff (code-first,
user-gated). FINAL-ROUND CONTEXT: your round-1 and round-2 reviews (preserved beside the brief
with `.rN.md` suffixes) raised eight blockers, all accepted and fixed on this branch —
D2-CX-001 (local-signature regex tightened to process-local markers only; bare SQL phrases
dropped; negative-control stub case added), D2-CX-002 (Template 02 no longer recommends the
retired Qwen pin), and D2-CX-003 (the probe now runs verify-family-dispatch on a failed ADVISORY
receipt BEFORE softening it to WARN and stays fatal on rejection; the attested failed path
intentionally does not consult the verifier because the verifier hard-fails ANY non-advisory
failed result on result-status alone — see the brief's D2-CX-003 note, including the live
validation in both directions). D2-CX-004 (the probe now fails closed on any non-terminal result status — a queued/pending
row can no longer pass the --allow-pending receipt verification as informational), and
D2-CX-005 (the local-signature regex now requires a STRONG process-local marker — bun:sqlite or
the migration exit-code enum names; a standalone SQLiteError class name is no longer sufficient,
with a second negative-control stub pinning an upstream SQLiteError-leaking 500 as server-5xx
and the local stub carrying a bun:sqlite frame for fidelity), and D2-CX-006 (a malformed
catalog shape — data not a list — now fails open in fetch_catalog_model_ids instead of raising
TypeError out of the helper; unit-checked against int/str/dict data, non-dict payloads, and
non-JSON bodies), and D2-CX-007 (Request construction moved inside the try so malformed
NEURALWATT_BASE_URL values fail open instead of raising at construction; unit-checked on both
of your repros), and D2-CX-008 (generic migration prose dropped from the local regex — the
local set is now exactly bun:sqlite + the camelCase migration exit-code enum names, with a third
negative control pinning an upstream 500 carrying migration prose as server-5xx). Verify the
D2-CX-008 required action actually landed, then re-attack the FULL current diff vs the PR #140
merge base:
`git log --oneline -8` and `git diff $(git merge-base HEAD origin/main)..HEAD -- examples scripts
templates` (the diff spans several commits; review-board and docs/logs commits are round
bookkeeping, not code under review). Read
`review-board/mr-local-cli-class-fix-review-brief.md` for the two defects, reproductions, and
design decisions. Attack the diff as written — find a correctness hole the author missed.

FILES UNDER REVIEW (the whole diff):
- `examples/model-routing-neuralwatt-opencode-live-probe.py`
- `scripts/dispatch-family-review.sh` (failure classifier + case allowlist)
- `scripts/verify-family-dispatch.sh` (OPENCODE_FAILURE_CLASSES)
- `examples/model-routing-opencode-fixture.py`
- `templates/02-phase-dispatch-handoff.md`

ADVERSARIAL CHECKLIST (try to break each):
1. Classifier taxonomy sync: the new `local-cli-error` literal must be IDENTICAL across the
   python classifier branch, the shell case allowlist a few lines below it, the verifier
   frozenset, the probe FAILURE_CLASSES set, the fixture matrices, and Template 02 prose. Any
   drift or typo anywhere = blocker.
2. Classifier precedence + false positives: the local-signature regex fires on combined
   lowercased stdout+stderr of FAILED opencode dispatches only. Can a genuine UPSTREAM failure
   (5xx/429/404/auth) plausibly carry one of the local signatures and get misrouted? Is the
   unanchored regex (no word boundaries) over-broad? Is losing `server error` precedence for text
   that ALSO contains sqlite words acceptable in every failed-dispatch scenario you can construct?
3. Probe gating semantics: enumerate every exit path of `run_probe()` and `main()`. Is there any
   path where a FRAMEWORK-side violation (bad receipt, bad classifier output, verifier rejection,
   missing sidecar) returns a non-gating status? Any path where the attested glm leg can silently
   soften? What happens when the operator pins NEURALWATT_PROBE_FAMILY=qwen, when
   NEURALWATT_GLM_MODEL_ID overrides to a non-attested glm model, when the catalog fetch returns
   an empty/garbage payload, when the /models response is huge?
4. `fetch_catalog_model_ids()`: fail-open on OSError/ValueError — can a partial/malformed catalog
   FAIL a leg (it must not)? Is the urllib use safe (no secret leakage into output, timeout set,
   env-provided base URL — same trust as the dispatch itself)?
5. Fixture: do the new stub cases actually pin the precedence claim (stderr wording matches the
   server-5xx pattern)? You MAY run `python3 examples/model-routing-opencode-fixture.py` (takes a
   few minutes) — note it fails rc=65 on containment when run from inside a `.claude/worktrees/`
   checkout (pre-existing environment behavior; see the brief).
6. bash 3.2 hazard: the classifier lives inside a heredoc inside command substitution; confirm no
   apostrophe/paren imbalance was introduced (`bash -n scripts/dispatch-family-review.sh`).
7. Blast radius: grep for other consumers of the failure-class enum or the qwen default pin that
   the diff missed.

Emit a verdict-shaped artifact: YAML frontmatter (`phase: D.2`, `role: adversarial`,
`family: codex`, `deliverable_id: mr-local-cli-class-fix`, `status: completed`), H1 title, a
findings table (each finding: id, location file:line, severity, authority), then a `## Verdict`
heading whose first non-blank line is exactly `Approve` (the diff is correct; only the brief's
known residuals remain) or `Request changes` (a GENUINE new correctness blocker — give id +
file:line + authority + required action).
