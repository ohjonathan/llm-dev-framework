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

This fix summary records TWO sequential post-board fix passes, both driven by
**maintainer-run falsification reviews** of PR #258 and neither by a provider
round:

| Pass | Reviewed head | Outcome | Recorded in |
|------|---------------|---------|-------------|
| Round 1 | `55d6cf5854fd065534c87bcf122c6ca6f82d8d2d` | Request changes — 2 P1s, 2 P2s | the sections immediately below |
| Round 2 | `4153cdb3285fae1362db561c729f7be29f188cfe` | Request changes — 2 P1s, 1 P2 | § *Round-2 post-board corrections* |

**THE ROUND-1 FENCE INVARIANT WAS FALSIFIED.** Round 1 claimed that a verdict
smuggled inside a code fence could not be promoted. The round-2 re-review showed
that claim was false for the SPLIT shape — top-level frontmatter with a fenced
verdict body — because only the candidate *boundary* had been made fence-aware,
not the classifier. Round 1's own negative control covered only "the whole
document inside a fence", which is why both the author and the board missed it.
Read the round-1 P1-A row below with that correction in mind; it is left intact
as the contemporaneous record, not because its invariant claim held.

It does **NOT** retroactively document the B.1 finding closure in `97a47a6`.
The Phase E retro's Observation (7) discloses that `artifacts.fix_summary`
pointed at a file that was never authored, because the B.1 findings were
addressed without a formal D.4 loop, and that back-filling a summary for that
earlier work "would be a reconstruction, not a record." That judgment stands.
This file is a contemporaneous record of the *later* fix pass, written while it
was performed, and it is scoped to that pass only.

**No Round 4 was run — in either pass.** No provider was dispatched, no external
review was requested, and no board seat was re-run for any of these corrections.
Every finding came from the maintainer, not from an adversarial provider round.
Certification remains **HELD**; nothing here claims strict-P3.

## Per-blocker fix table (round 1)

| Blocker ID | Fix | Regression test | File:line | Evidence |
|------------|-----|-----------------|-----------|----------|
| P1-A (#217) | The board-approved head only WIDENED the F36 preamble caps (8/500 → 64/6000) and kept a lexical allowlist rejecting any preamble line opening with `#`, ```` ``` ```` or `~~~`. That moved the failure threshold; it did not close #217, which documents 102-line transcripts and markdown/tool-output preambles. Replaced the bounded allowlist on every shipped path with `extract_final_verdict_document()`: a size-unbounded, fence-aware, ambiguity-rejecting structural extraction. A CommonMark-subset fence machine masks fenced regions, every standalone `---` OUTSIDE a fence is a candidate document start, each candidate's full byte suffix is classified through `classify_verdict_shape`, and **exactly one** may be `verdict_shaped`. Headings and fenced tool output in narration are no longer fatal; ambiguity, fence-smuggled verdicts, unclosed fences and truncation all fail CLOSED. Promoted bytes remain an exact byte suffix of the input. | `python3 examples/verdict-shape-predicate-fixture.py` | `scripts/_lib/verdict_shape.py` (`_fenced_code_mask`, `extract_final_verdict_document`, `strip_bounded_leading_preamble` delegation); `scripts/dispatch-family-review.sh` (`classify_verdict_shape_file` modes, `write_promotable_raw_transcript`); `scripts/verify-dispatch-shape.sh` | direct-run |
| P1-B (#198) | `agy_stdout_is_review_stream()` was a BOUNDED HEURISTIC, so 65 narration lines defeated it: the fatal-stream scan then matched the reviewer's own auth prose, forced `exit_code=1`, and the `exit_code -eq 0` guard on transcript-final capture suppressed an already-bindable terminal transcript — a completed review reported as `auth-unavailable`. Reordered per the original contract: `agy_probe_transcript_final()` attempts the securely bound capture BEFORE the fatal-stream scan, using the CLI's own genuine exit status, and a successful bind withdraws only the STDOUT contribution from that scan. Recovery no longer depends on preamble size. Over-recovery is structurally impossible: the probe delegates to `agy_transcript.py capture`, which must bind a conversation id from the wrapper-owned log, open the home-state transcript through fd-rooted no-follow identity-checked handles, reconstruct raw stdout EXACTLY, select exactly one tool-call-free MODEL/DONE terminal row, and validate it against F35 plus the dispatch intent. STDERR and the wrapper log are never withdrawn from the scan. | `python3 examples/v1_10_0-agy-substrate-fixture.py` | `scripts/dispatch-family-review.sh` (`agy_probe_transcript_final`, fatal-scan exclusion, transcript-final consume block) | direct-run |
| P2-A (D.6 vacuity) | D.6 row 21 ran a bare `git diff --check`, which inspects only unstaged working-tree changes and passed trivially on a clean checkout. The row now runs the ranged `git diff --check <base>..HEAD`, which the maintainer showed exits 2 on trailing whitespace inside the archival `reviewed-input-*.diff` captures. Those captures are verbatim `git diff` bytes for the exact range each seat reviewed and were **not** rewritten; instead `.gitattributes` extends the pre-existing recursive `review-board/**` whitespace exemption to `*.diff`, matching how `.raw/`, `.prompts/`, `*.md` and `*.yaml` captures were already exempted. | `git diff --check 4e3330cc8d0ad4a7a98478dfafcab2afebf0507a..HEAD` (exit 0); `bash scripts/verify-d6-gate.sh review-board/wave-1-route-reliability/final-approval.md` | `.gitattributes`; `review-board/wave-1-route-reliability/final-approval.md` row 21 | direct-run |
| P2-B (absent doc ref) | NOT APPLICABLE to this lane — no fix required. A recursive grep for the doc slug over the whole Lane A worktree returned zero matches BEFORE this correction, so no Lane A artifact referenced the untracked control-plane doc. Nothing was committed into this lane and no reference was dropped. NOTE the self-reference: the only occurrence in the tree is now this row's own prose describing the check, which is why the assertion opposite excludes this file rather than asserting zero matches outright. | `test "$(grep -rl per-seat-worktree-isolation-protocol . \| grep -vc D.4-fix-summary.md)" = 0` | n/a | direct-run |
| P1-A prescription (partially REBUTTED) | The review prescribed extracting OpenCode's **structured final assistant event** via `opencode run --format json`. The flag's existence is corroborated in-repo (an archival, receipt-bound capture of OpenCode 1.17.9's own `run --help`, and `docs/logs/2026-06-21_opencode-output-location-contract.md`), but the prescription was NOT implemented, for three reasons documented below. The defect the review identified is nonetheless fixed, provider-agnostically, by the structural extraction above. | see P1-A row | `scripts/_lib/verdict_shape.py` docstring (HONEST SCOPE section) | static-inspection |

## Why the OpenCode structured-event prescription was not implemented (round 1)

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

## Test-anchor additions (round 1)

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

## Neuter → FAIL → restore → PASS evidence (round 1)

Each fix was disabled in place, the fixtures re-run, then restored.

| Neuter | Effect | Result |
|--------|--------|--------|
| P1-A: `strip_bounded_leading_preamble` structural delegation disabled (legacy 64/6000 caps restored) | `verdict-shape-predicate-fixture` exit 1 | `issue-217-102-line-transcript` ("no bounded frontmatter fence"), `issue-217-over-6000-char-preamble` ("preamble too large"), `issue-217-heading-preamble`, `issue-217-fenced-tool-output-preamble`, `issue-217-fenced-decoy-real-verdict-wins` (all "preamble looked like markdown artifact") and `issue-217-ambiguous-two-verdicts` (**was stripped and classified verdict_shaped — the pre-correction hole**) all FAIL |
| P1-A restored | — | fixture exit 0 |
| P1-B: `agy_probe_transcript_final` moved back to AFTER the fatal-stream scan and the bound-transcript exclusion removed | `transcript-final-authprose-narrated` FAILS (`wrapper exit: expected zero, got 1`, `CLI exit_code=1`) | the ordering is load-bearing |
| P1-B neutered, negative control | `auth-stdout-only-startup` still PASSES | confirms it is a forward guard, not a fix verifier |
| P1-B restored | — | case PASSES (`status: completed`, `artifact_source: agy_transcript_final`, `agy_dispatch_fatal_class: null`) |

## Reproduction of the round-1 findings before the round-1 fix

Both P1s were reproduced against `55d6cf5` before any code changed.

- **P1-A**, unit level: all five documented shapes rejected — 65 lines
  ("preamble too large"), 102 lines ("no bounded frontmatter fence"),
  >6000 chars ("preamble too large"), heading preamble and fenced tool output
  (both "preamble looked like markdown artifact").
- **P1-B**, integration level, via the new narrated stub mode:
  `{"wrapper_exit":1,"status":"failed","artifact_source":"raw_stdout","agy_dispatch_fatal_class":"auth-unavailable","agy_transcript_final_path":null}`
  — matching the maintainer's reported JSON.

## Round-2 post-board corrections

Driven by a maintainer falsification **re-review** of PR #258 at head
`4153cdb3285fae1362db561c729f7be29f188cfe`, which returned **Request changes —
do not merge** with two P1s and one P2, all reproducible through the production
wrapper. Again **no Round 4, no provider dispatch, no board seat re-run.**

Credited by the re-review as reproducing correctly and preserved unchanged: the
65-line and 102-line narrations, the >6000-character preamble, markdown-heading
and ordinary fenced-tool preambles all still complete as
`raw_transcript_promoted`; the 65-line AGY auth-prose case still recovers; and
genuine stdout-only auth/listener/filesystem startup failures remain fatal.

### Per-blocker fix table (round 2)

| Blocker ID | Fix | Regression test | File:line | Evidence |
|------------|-----|-----------------|-----------|----------|
| R2-P1-A (#217) — **the round-1 invariant was falsified** | Round 1 masked only the candidate BOUNDARY in `extract_final_verdict_document`; `classify_verdict_shape` itself was fence-unaware, so a SPLIT document — valid top-level frontmatter, with its only H1, its `## Verdict` heading and its bare verdict word borrowed from inside a ```` ```markdown ```` fence of quoted tool output — classified `verdict_shaped`, and the wrapper persisted the fenced tool dump as the reviewer's verdict. **The COMPLETE predicate is now fence-aware:** one `_fenced_code_mask` is computed over the body and consulted by every shape scan — `_has_any_heading`, `_has_h1_heading`, `_find_verdict_section`, and `_first_nonblank_below`. F35 requirements 4, 5 and 6 are satisfiable only by TOP-LEVEL lines. A masked first non-blank line under `## Verdict` returns None rather than being skipped, so the hole cannot be reopened from the other side, and the operator diagnostic gains `verdict-line-fenced`. **End-to-end by construction:** `classify_verdict_shape` is the single source of truth for the dispatch wrapper, `verify-dispatch-shape.sh`, `verify-family-dispatch.sh`'s F38 disk check, `llm-dev lint-artifact`, and `agy_transcript.py`'s terminal binding — so the invariant now holds on the promotion path AND for an artifact a provider writes straight to disk. The retro smuggling guard (`_carries_bare_verdict`) is deliberately left fence-UNAWARE, because mirroring the change there would WEAKEN a hard invariant. | `python3 examples/verdict-shape-predicate-fixture.py`; `python3 examples/f36-wrapper-integration-fixture.py` | `scripts/_lib/verdict_shape.py` (`_has_any_heading`, `_has_h1_heading`, `_find_verdict_section`, `_first_nonblank_below`, `classify_verdict_shape`, `validate_retro_shaped`) | direct-run |
| R2-P1-B (#198) | Round 1 moved the transcript-final probe ahead of the AUTH/fatal-stream scan but left the **stdout 429 scan** ahead of it, and the probe's `primary_detected_429` guard then returned early — so adding one `HTTP 429 rate limit exceeded` line to otherwise ordinary, already-bindable review prose reproduced the same class of defect. The probe is now invoked **before every stdout-derived provider-failure classification**, and a successful bind withdraws only the STDOUT contribution from the 429 scan. Stderr runs first and is withdrawn from nothing; the wrapper-owned log is withdrawn from nothing. Genuine throttles are preserved *structurally*, not by assertion: the bind requires an EXACT reconstruction of raw stdout from the transcript's planner responses, and a real 429 enters the stream with no corresponding planner response, so the reconstruction mismatches and the bind fails — leaving the truthful `429_no_fallback_for_agy_substrate` class in force. A bind can succeed only when the 429 text is itself part of the model's bound review content. | `python3 examples/v1_10_0-agy-substrate-fixture.py` | `scripts/dispatch-family-review.sh` (`agy_probe_transcript_final` call site moved above the stdout 429 scan; `agy_transcript_final_probe_ok` added to the stdout 429 condition) | direct-run |
| R2-P2 (#217) | The candidate cap was applied to the PRE-mask count of standalone `---` lines. Because a fenced `---` is never classified, it costs nothing, so counting it made the cap a property of whatever tool output a reviewer happened to quote: 198 fenced separator rows plus one valid outside verdict passed, while the identical 199-row dump failed as malformed once the document's own two real frontmatter fences pushed the pre-mask total to 201. The mask is now applied first and only **mask-eligible top-level candidates** are counted. Cost and count agree; the guard stays live against genuine top-level candidates. | `python3 examples/verdict-shape-predicate-fixture.py` | `scripts/_lib/verdict_shape.py` (`extract_final_verdict_document` candidate counting; `_MAX_DOCUMENT_CANDIDATES` comment) | direct-run |

### Honest consequence of the R2-P1-A tightening

A body whose fences are unbalanced is masked from the stray delimiter onward, so
an artifact that emits a stray closing ```` ``` ```` before its own headings now
fails CLOSED. Exactly one historical in-repo artifact has that defect —
`review-board/framework-integrity-remediation-D.5-gemini-verifier.md`, which
emits a stray ```` ``` ```` on the line after its frontmatter. It is referenced
by no manifest and gates nothing (a sweep of all 651 currently `verdict_shaped`
`.md` files in the tree found it to be the only one affected). Failing closed on
it is the correct reading: its H1 and `## Verdict` genuinely do sit inside an
open fence, and the alternative — letting an unclosed fence stop masking — is
the hole this finding is about. `examples/verdict-shape-predicate-fixture.py`
pins that shape as `issue-217-r2-split-unclosed-fence-body`.

### Surfaced, not fixed (out of scope for this correction)

`is_verdict_shaped_gemini_stdout()` in `scripts/verify-family-dispatch.sh:1423`
is a SEPARATE, fence-unaware regex heuristic over direct-Gemini raw stdout. It
is not on the promotion path and the direct-Gemini route is retired (the F36
fixture asserts refusal before provider invocation), so it is not part of the
P1-A invariant. Named here so it is not mistaken for having been reviewed.

### Test-anchor additions (round 2)

All three fixture files were already registered in `scripts/verify-all.sh`
(lines 1250, 1655, 1903). **No new registration surface was needed** — every
round-2 anchor extends an already-registered fixture rather than adding a fixture
file, so the three registration surfaces and the 0/1/2 exit contract are
untouched.

| Test file | Test name | Closes blocker | Non-vacuity proof | Evidence |
|-----------|-----------|----------------|-------------------|----------|
| examples/verdict-shape-predicate-fixture.py | `issue-217-r2-split-frontmatter-fenced-body` | R2-P1-A | **the case that matters most.** The exact reviewer input. Asserts the document fails CLOSED both as a bare artifact and inside a narrated stream, AND that `pre_correction_accepted()` — the module's own scan helpers driven with `mask=None`, which IS the pre-correction code path, not a re-implementation — accepted it | direct-run |
| examples/verdict-shape-predicate-fixture.py | `issue-217-r2-split-unclosed-fence-body` | R2-P1-A | same split produced by an UNCLOSED fence; same pre-correction acceptance assertion; mirrors the one real in-repo artifact with this defect | direct-run |
| examples/verdict-shape-predicate-fixture.py | `issue-217-r2-split-fenced-h1` | R2-P1-A | only the H1 is fenced (`require_h1` parity); same pre-correction acceptance assertion | direct-run |
| examples/verdict-shape-predicate-fixture.py | `issue-217-r2-split-fenced-verdict-word` | R2-P1-A (**forward guard, NOT a fix verifier**) | fails CLOSED before AND after the correction — pre-correction the first non-blank line under the heading was the ``` delimiter, which is not in the verdict vocabulary. Labelled as such in the fixture. Pins requirement 6 against a future change that skips past a fence to keep hunting, and pins the `verdict-line-fenced` diagnostic | direct-run |
| examples/verdict-shape-predicate-fixture.py | `issue-217-r2-fenced-evidence-non-regression` / `-in-stream` | R2-P1-A (non-regression) | a GENUINE verdict that quotes command output in a fence — including a decoy `## Verdict` / `Reject` / `---` inside it — must still be `verdict_shaped` and still promotable; the vocabulary (`concur`, not `reject`) proves which document was read. Fence awareness removes borrowed SHAPE, not fenced evidence | direct-run |
| examples/verdict-shape-predicate-fixture.py | `issue-217-r2-candidate-cap-after-mask` | R2-P2 | asserts for 199 and 500 fenced rows that the PRE-mask total genuinely exceeds `_MAX_DOCUMENT_CANDIDATES` while the post-mask candidate count is exactly 2, that extraction still succeeds, and that the guard is still LIVE against >cap genuine top-level candidates | direct-run |
| examples/verdict-shape-predicate-fixture.py | `crlf-guard-parity` | R2-P1-A | all three split rows and the fenced-evidence positive are replayed with CRLF; line endings must not reopen the hole | direct-run |
| examples/f36-wrapper-integration-fixture.py | `case5 split-fence-not-promoted` | R2-P1-A | **the SHIPPED-wrapper twin.** Asserts wrapper exit non-zero, `artifact_source != raw_transcript_promoted`, no `raw_transcript_sha256`, and that the fenced dump was never persisted at the artifact path | direct-run |
| examples/v1_10_0-agy-substrate-fixture.py | `transcript-final-authprose-narrated-429` | R2-P1-B | **the case that matters most.** The same securely bindable 65-line narrated review plus one `HTTP 429 rate limit exceeded` line. Asserts recovery as `agy_transcript_final`, `fallback_reason=none`, `wrapper_429_classification=none`, no attempt-level `detected_429`, a non-empty `agy_transcript_final_path`, that the recovered artifact contains the 429 prose, and — non-vacuity — that raw stdout genuinely matches the wrapper's `M5_429_PATTERN`. It also keeps the round-1 ambiguity construction, so the TEXT predicate provably cannot rescue this stream | direct-run |
| examples/v1_10_0-agy-substrate-fixture.py | `genuine-429-unbindable` | R2-P1-B (**preservation direction; forward guard**) | a real throttle emitted into the stream with no matching planner response breaks the exact raw reconstruction, so nothing binds and `429_no_fallback_for_agy_substrate` / `detected_429=true` / no recovery must all hold. Harder than `stdout-429` because a conversation and transcript DO exist, so the probe genuinely runs and genuinely refuses | direct-run |
| examples/v1_10_0-agy-substrate-fixture.py | `stderr-429-not-withdrawn` | R2-P1-B (**withdrawal-scope; forward guard**) | a bindable review whose throttle arrives on STDERR must still fail with the truthful capacity class and recover nothing — pinning that a bind withdraws only STDOUT | direct-run |

### Neuter → FAIL → restore → PASS evidence (round 2)

Each fix was disabled in place, the fixtures re-run, then restored from a
byte-exact copy.

| Neuter | Effect | Result |
|--------|--------|--------|
| R2-P1-A: the four body scans in `classify_verdict_shape` called without `body_mask` (the exact pre-correction path) | `verdict-shape-predicate-fixture` exit 1; `f36-wrapper-integration-fixture` exit 1 | `issue-217-r2-split-frontmatter-fenced-body`, `-split-unclosed-fence-body` and `-split-fenced-h1` each FAIL with "classified verdict_shaped directly … was promoted out of a stream … promoted bytes classified verdict_shaped"; `-fenced-evidence-non-regression` FAILS reading the fenced decoy (`vocab='reject'`); `-split-fenced-verdict-word` loses its diagnostic; `crlf-guard-parity` FAILS on all three split rows in both LF and CRLF; **f36 `case5` FAILS with `expected wrapper exit nonzero; got 0` and a receipt showing `status: completed`, `artifact_source: raw_transcript_promoted`** — the reviewer's reported symptom, reproduced through the shipped wrapper |
| R2-P1-A restored | — | both fixtures exit 0 |
| R2-P2: cap counted PRE-mask again (`len(open_indexes)`) | `verdict-shape-predicate-fixture` exit 1 | `issue-217-r2-candidate-cap-after-mask` FAILS: "199-row: a large FENCED dump consumed the candidate budget (reason='too many candidate document boundaries')"; same for 500 rows |
| R2-P2 restored | — | fixture exit 0 |
| R2-P1-B: round-1 ordering restored (probe moved back after the stdout 429 scan; `agy_transcript_final_probe_ok` removed from the 429 condition) | `v1_10_0-agy-substrate-fixture` exit 1 | `transcript-final-authprose-narrated-429` FAILS (`wrapper exit: expected zero, got 1`). Receipt under the neutered wrapper: `status=failed`, `artifact_source=raw_stdout`, `fallback_reason=429_no_fallback_for_agy_substrate`, `wrapper_429_classification=failed-nonzero`, `agy_dispatch_fatal_class=auth-unavailable`, `agy_transcript_final_path=None`, `detected_429=True` — matching the maintainer's reported output exactly |
| R2-P1-B restored | — | `wrapper exit=0`, `status=completed`, `artifact_source=agy_transcript_final`, `fallback_reason=none`, `wrapper_429_classification=none`, `agy_dispatch_fatal_class=None`, `detected_429=False`, transcript sidecar path populated |
| R2-P1-B preservation, with the fix in place | `multiplexed_genuine_429_unbindable` | `wrapper exit=1`, `status=failed`, `fallback_reason=429_no_fallback_for_agy_substrate`, `detected_429=True`, `agy_transcript_final_path=None` — a genuine throttle still fails truthfully |

### Reproduction of the round-2 findings before the round-2 fix

Both P1s and the P2 were reproduced against `4153cdb` before any code changed.

- **R2-P1-A**, through the production wrapper (codex family, `--test-mode`,
  synthetic CLI): narration → valid top-level frontmatter → fenced
  `# Quoted tool result` / `## Verdict` / `Concur` → a top-level disclaimer.
  Result: `wrapper exit=0`, `status=completed`,
  `artifact_source=raw_transcript_promoted`,
  `recovery_caveat=raw_transcript_promoted_after_bounded_preamble`, and the
  fenced tool dump persisted at the artifact path. After the fix the same input
  gives `wrapper exit=1`, `status=shape_invalid`, `artifact_source=worker_file`,
  and the artifact path still holds the worker's own stub.
- **R2-P1-B**, through the production wrapper via the new stub mode: the receipt
  quoted in the neuter table above, matching the maintainer's report field for
  field.
- **R2-P2**, at the library level: a stream with 198 fenced separator rows plus
  one valid outside verdict was stripped; the identical 199-row stream returned
  `too many candidate document boundaries`. After the fix, 199, 400 and 1000
  fenced rows all strip, while 201 genuine top-level candidates still refuse.

## Certification posture

Unchanged after both passes: **HELD**. `verify-lifecycle.sh --mode strict-p3`
still refuses this manifest (D.6 row 9), the receipt inventory still carries
exactly the five executed seats with `strict_p3_candidate: false`, and neither
fix pass added a receipt. This artifact confers no merge, push, tag, release, or
issue-closure authority.
