---
id: wave-1-route-reliability-D.4-fix-summary
deliverable_id: wave-1-route-reliability
role: fix-author
family: codex
phase: D.4
canonical_verdict_consumed: review-board/wave-1-route-reliability/route-readiness.yaml
template_version: 1.1.0
status: completed
---

# Fix Summary - wave-1-route-reliability / D.4 (post-board correction)

## Scope of this artifact — read this first

This fix summary records ONE fix pass: the post-board correction that followed a
**maintainer-run falsification review** of PR #258 at head
`55d6cf5854fd065534c87bcf122c6ca6f82d8d2d`, which returned **Request changes**
with two reproducible P1s and two P2s.

It does **NOT** retroactively document the B.1 finding closure in `97a47a6`.
The Phase E retro's Observation (7) discloses that `artifacts.fix_summary`
pointed at a file that was never authored, because the B.1 findings were
addressed without a formal D.4 loop, and that back-filling a summary for that
earlier work "would be a reconstruction, not a record." That judgment stands.
This file is a contemporaneous record of the *later* fix pass, written while it
was performed, and it is scoped to that pass only.

**No Round 4 was run.** No provider was dispatched, no external review was
requested, and no board seat was re-run for these corrections. The findings came
from the maintainer, not from an adversarial provider round. Certification
remains **HELD**; nothing here claims strict-P3.

## Per-blocker fix table

| Blocker ID | Fix | Regression test | File:line | Evidence |
|------------|-----|-----------------|-----------|----------|
| P1-A (#217) | The board-approved head only WIDENED the F36 preamble caps (8/500 → 64/6000) and kept a lexical allowlist rejecting any preamble line opening with `#`, ```` ``` ```` or `~~~`. That moved the failure threshold; it did not close #217, which documents 102-line transcripts and markdown/tool-output preambles. Replaced the bounded allowlist on every shipped path with `extract_final_verdict_document()`: a size-unbounded, fence-aware, ambiguity-rejecting structural extraction. A CommonMark-subset fence machine masks fenced regions, every standalone `---` OUTSIDE a fence is a candidate document start, each candidate's full byte suffix is classified through `classify_verdict_shape`, and **exactly one** may be `verdict_shaped`. Headings and fenced tool output in narration are no longer fatal; ambiguity, fence-smuggled verdicts, unclosed fences and truncation all fail CLOSED. Promoted bytes remain an exact byte suffix of the input. | `python3 examples/verdict-shape-predicate-fixture.py` | `scripts/_lib/verdict_shape.py` (`_fenced_code_mask`, `extract_final_verdict_document`, `strip_bounded_leading_preamble` delegation); `scripts/dispatch-family-review.sh` (`classify_verdict_shape_file` modes, `write_promotable_raw_transcript`); `scripts/verify-dispatch-shape.sh` | direct-run |
| P1-B (#198) | `agy_stdout_is_review_stream()` was a BOUNDED HEURISTIC, so 65 narration lines defeated it: the fatal-stream scan then matched the reviewer's own auth prose, forced `exit_code=1`, and the `exit_code -eq 0` guard on transcript-final capture suppressed an already-bindable terminal transcript — a completed review reported as `auth-unavailable`. Reordered per the original contract: `agy_probe_transcript_final()` attempts the securely bound capture BEFORE the fatal-stream scan, using the CLI's own genuine exit status, and a successful bind withdraws only the STDOUT contribution from that scan. Recovery no longer depends on preamble size. Over-recovery is structurally impossible: the probe delegates to `agy_transcript.py capture`, which must bind a conversation id from the wrapper-owned log, open the home-state transcript through fd-rooted no-follow identity-checked handles, reconstruct raw stdout EXACTLY, select exactly one tool-call-free MODEL/DONE terminal row, and validate it against F35 plus the dispatch intent. STDERR and the wrapper log are never withdrawn from the scan. | `python3 examples/v1_10_0-agy-substrate-fixture.py` | `scripts/dispatch-family-review.sh` (`agy_probe_transcript_final`, fatal-scan exclusion, transcript-final consume block) | direct-run |
| P2-A (D.6 vacuity) | D.6 row 21 ran a bare `git diff --check`, which inspects only unstaged working-tree changes and passed trivially on a clean checkout. The row now runs the ranged `git diff --check <base>..HEAD`, which the maintainer showed exits 2 on trailing whitespace inside the archival `reviewed-input-*.diff` captures. Those captures are verbatim `git diff` bytes for the exact range each seat reviewed and were **not** rewritten; instead `.gitattributes` extends the pre-existing recursive `review-board/**` whitespace exemption to `*.diff`, matching how `.raw/`, `.prompts/`, `*.md` and `*.yaml` captures were already exempted. | `git diff --check 4e3330cc8d0ad4a7a98478dfafcab2afebf0507a..HEAD` (exit 0); `bash scripts/verify-d6-gate.sh review-board/wave-1-route-reliability/final-approval.md` | `.gitattributes`; `review-board/wave-1-route-reliability/final-approval.md` row 21 | direct-run |
| P2-B (absent doc ref) | NOT APPLICABLE to this lane — no fix required. A recursive grep for the doc slug over the whole Lane A worktree returned zero matches BEFORE this correction, so no Lane A artifact referenced the untracked control-plane doc. Nothing was committed into this lane and no reference was dropped. NOTE the self-reference: the only occurrence in the tree is now this row's own prose describing the check, which is why the assertion opposite excludes this file rather than asserting zero matches outright. | `test "$(grep -rl per-seat-worktree-isolation-protocol . \| grep -vc D.4-fix-summary.md)" = 0` | n/a | direct-run |
| P1-A prescription (partially REBUTTED) | The review prescribed extracting OpenCode's **structured final assistant event** via `opencode run --format json`. The flag's existence is corroborated in-repo (an archival, receipt-bound capture of OpenCode 1.17.9's own `run --help`, and `docs/logs/2026-06-21_opencode-output-location-contract.md`), but the prescription was NOT implemented, for three reasons documented below. The defect the review identified is nonetheless fixed, provider-agnostically, by the structural extraction above. | see P1-A row | `scripts/_lib/verdict_shape.py` docstring (HONEST SCOPE section) | static-inspection |

## Why the OpenCode structured-event prescription was not implemented

Stated plainly so a later reader is not misled into thinking this route now
consumes OpenCode's JSON event stream. **It does not.** The OpenCode argv is
byte-for-byte unchanged.

1. **The event schema is not observable from this repo.** The only in-repo
   description of `--format json` is the six-word phrase "raw JSON events" in a
   captured help text. There is no sample event, no parser, no fixture, and no
   spec. A parser written against a guessed schema — and validated by a stub
   emitting that same guess — would be self-confirming and would prove nothing
   about real OpenCode. Provider dispatch was forbidden for this correction, so
   the schema could not be observed.
2. **The only captured help is from OpenCode 1.17.9; the installed CLI is
   1.18.4** (`review-board/issue-closure-wave-0-provider-capability-preflight.md`).
   No help capture exists for 1.17.18, 1.18.3 or 1.18.4, and no OpenCode
   capability probe covers `--format` — `opencode_health_detail()` in
   `scripts/cli-probe.sh` greps for `--model` and `--dir` only.
3. **Changing the OpenCode argv is a fail-closed violation of a frozen
   contract.** `docs/specs/i205-sboxfs-spec.md` lists "any argv change" under
   *Explicitly NOT added*, the `historical-compat` check in
   `examples/model-routing-opencode-fixture.py` string-matches the exact argv
   heredoc and asserts it is unchanged, and i205 rev 9 — which had pinned an
   expanded argv — is recorded as **REJECTED / NO-ROUTE**. Adding the flag would
   require an authorized scope change to another lane's frozen spec, not a patch
   here.

The structural extraction delivers the property the review was actually after —
"a heading or fence in narration must no longer be fatal, but a smuggled verdict
inside tool output must still fail CLOSED" — without depending on any CLI
capability that has not been observed. It also closes a hole the caps had and
the review did not name: the old code, faced with two independently valid
verdict documents, silently stripped and promoted the FIRST one. That now fails
CLOSED on ambiguity, which is verified by
`issue-217-ambiguous-two-verdicts`.

## Test-anchor additions

Both fixtures were already registered in `scripts/verify-all.sh` (lines 1250 and
1655); no new registration surface was needed because the corrections extend
existing registered fixtures rather than adding new fixture files.

| Test file | Test name | Closes blocker | Non-vacuity proof | Evidence |
|-----------|-----------|----------------|-------------------|----------|
| examples/verdict-shape-predicate-fixture.py | `issue-217-102-line-transcript` | P1-A | asserts the preamble is exactly 102 nonblank lines AND that the pre-correction 64/6000 predicate refused it | direct-run |
| examples/verdict-shape-predicate-fixture.py | `issue-217-over-6000-char-preamble` | P1-A | asserts the preamble exceeds 6000 chars AND that the pre-correction predicate refused it | direct-run |
| examples/verdict-shape-predicate-fixture.py | `issue-217-heading-preamble` | P1-A | pre-correction predicate refused it ("preamble looked like markdown artifact") | direct-run |
| examples/verdict-shape-predicate-fixture.py | `issue-217-fenced-tool-output-preamble` | P1-A | pre-correction predicate refused it; the fenced region deliberately contains `---` lines that must not read as document boundaries | direct-run |
| examples/verdict-shape-predicate-fixture.py | `issue-217-smuggled-verdict-in-fence` | P1-A (negative control) | a COMPLETE valid verdict inside a fence with none outside must fail CLOSED | direct-run |
| examples/verdict-shape-predicate-fixture.py | `issue-217-fenced-decoy-real-verdict-wins` | P1-A (discriminator) | same fenced decoy plus a real verdict outside; verdict vocabulary proves the REAL document was chosen (decoy `Approve`, real `Concur`) | direct-run |
| examples/verdict-shape-predicate-fixture.py | `issue-217-ambiguous-two-verdicts` | P1-A (negative control) | two valid unfenced candidates must fail CLOSED; the pre-correction code PROMOTED the first | direct-run |
| examples/verdict-shape-predicate-fixture.py | `issue-217-unclosed-fence` | P1-A (negative control) | an unclosed fence masks the remainder | direct-run |
| examples/verdict-shape-predicate-fixture.py | `issue-217-truncated-stream` | P1-A (negative control) | truncation stays fatal | direct-run |
| examples/verdict-shape-predicate-fixture.py | `crlf-guard-parity` | P1-A | every promote and fail-closed decision above is replayed with CRLF and must match its LF twin exactly | direct-run |
| examples/v1_10_0-agy-substrate-fixture.py | `transcript-final-authprose-narrated` | P1-B | 65+ narration lines AND a quoted prior verdict, so the stdout is ambiguous to the TEXT predicate by construction; the fixture asserts both that the pre-correction 64/6000 caps refused it and that the corrected text predicate still cannot strip it — so the recovery it asserts can only have come from the bound STRUCTURED transcript | direct-run |
| examples/v1_10_0-agy-substrate-fixture.py | `auth-stdout-only-startup` | P1-B (over-recovery negative control) | a genuine stdout-only startup auth failure must stay `auth-unavailable`; verified to still PASS under the neutered ordering, so it is a forward guard and not a fix verifier | direct-run |

## Neuter → FAIL → restore → PASS evidence

Each fix was disabled in place, the fixtures re-run, then restored.

| Neuter | Effect | Result |
|--------|--------|--------|
| P1-A: `strip_bounded_leading_preamble` structural delegation disabled (legacy 64/6000 caps restored) | `verdict-shape-predicate-fixture` exit 1 | `issue-217-102-line-transcript` ("no bounded frontmatter fence"), `issue-217-over-6000-char-preamble` ("preamble too large"), `issue-217-heading-preamble`, `issue-217-fenced-tool-output-preamble`, `issue-217-fenced-decoy-real-verdict-wins` (all "preamble looked like markdown artifact") and `issue-217-ambiguous-two-verdicts` (**was stripped and classified verdict_shaped — the pre-correction hole**) all FAIL |
| P1-A restored | — | fixture exit 0 |
| P1-B: `agy_probe_transcript_final` moved back to AFTER the fatal-stream scan and the bound-transcript exclusion removed | `transcript-final-authprose-narrated` FAILS (`wrapper exit: expected zero, got 1`, `CLI exit_code=1`) | the ordering is load-bearing |
| P1-B neutered, negative control | `auth-stdout-only-startup` still PASSES | confirms it is a forward guard, not a fix verifier |
| P1-B restored | — | case PASSES (`status: completed`, `artifact_source: agy_transcript_final`, `agy_dispatch_fatal_class: null`) |

## Reproduction of the findings before the fix

Both P1s were reproduced against `55d6cf5` before any code changed.

- **P1-A**, unit level: all five documented shapes rejected — 65 lines
  ("preamble too large"), 102 lines ("no bounded frontmatter fence"),
  >6000 chars ("preamble too large"), heading preamble and fenced tool output
  (both "preamble looked like markdown artifact").
- **P1-B**, integration level, via the new narrated stub mode:
  `{"wrapper_exit":1,"status":"failed","artifact_source":"raw_stdout","agy_dispatch_fatal_class":"auth-unavailable","agy_transcript_final_path":null}`
  — matching the maintainer's reported JSON.

## Certification posture

Unchanged: **HELD**. `verify-lifecycle.sh --mode strict-p3` still refuses this
manifest (D.6 row 9), the receipt inventory still carries exactly the five
executed seats with `strict_p3_candidate: false`, and this fix pass added no
receipt. This artifact confers no merge, push, tag, release, or issue-closure
authority.
