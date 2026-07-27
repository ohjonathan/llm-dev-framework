---
phase: D.5
role: verifier
family: glm
deliverable_id: wave-1-route-reliability
status: completed
---

# D.5 Verifier Review — wave-1-route-reliability (#217, #198)

Working-tree note: `git status` flagged `scripts/_lib/verdict_shape.py` as `M`,
but `git diff HEAD` is empty (stat-cache staleness, no content delta). No
`if false &&`-style mutation debris as at D.2. Every assertion below is made
against the COMMITTED state at `97a47a6` (read via `git show 97a47a6:<path>`);
HEAD is `97a47a6`, the review target.

## 1. Claim-to-assertion mapping

### #217 — widened preamble admits genuine narrated verdicts; guard still fails closed; ambiguity rejected.

- **Claim A "widened caps admit a genuine narrated verdict"** is enforced by
  the `agent-loop-narrated` case in `examples/verdict-shape-predicate-fixture.py`.
  It builds 12 nonblank narration lines / >600 chars, materially asserts the
  input EXCEEDS the old 8-line/500-char caps (so the widening is
  load-bearing), asserts `_old` (strip at old caps) does NOT strip, asserts
  the new caps DO strip, and asserts `classify_verdict_shape(stripped,
  require_h1=True)` → `verdict_shaped` / `concur`. No enforcing-assertion gap.
- **Claim B "guard still fails closed"** is enforced by the two negative
  controls — `garbage-negative-control` (20 narration lines, no fence → not
  stripped, `shape_invalid`) and `impersonation-negative-control` (preamble
  carries a ```` ``` ```` fence → reason names "markdown artifact", not
  stripped). The four `crlf_guard_cases` (impersonation / smuggled-heading /
  tilde-fence / garbage) replay each under LF and CRLF and must fail closed
  for the SAME reason as the LF twin.
- **Claim C "ambiguity rejected"** rests on the helper targeting ONLY the
  FIRST standalone `---`; a second/ambiguous verdict in the retained region is
  left for the full `classify_verdict_shape` gate. The truth-table cases
  (`code-fenced-artifact`, `summary-stub`, `prompt-echo`) enforce that the
  classifier itself rejects ambiguity. No claim with no enforcing assertion.

### #198 — review-stream stdout excluded from the fatal scan; genuine startup failures still fatal.

- **Claim A "review-stream stdout excluded"** is enforced by
  `case_transcript_final_self_referential_authprose` in
  `examples/v1_10_0-agy-substrate-fixture.py`, explicitly labelled
  "THE LOAD-BEARING #198 FIX VERIFIER". It drives a multiplexed AGY stream
  whose prose quotes auth-failure shapes, then asserts: `status ==
  "completed"`, `artifact_source == "agy_transcript_final"`,
  `agy_dispatch_fatal_class` is falsy (not `auth-unavailable`), no
  `agy auth login` in stderr, and the recovered artifact body contains BOTH
  `authentication required` (prose) AND `## Verdict` (so a REVIEW was
  recovered, not a failure surface). This case FAILS if the exclusion branch
  (`_agy_fatal_stdout=""`) is reverted.
- **Claim B "genuine startup failures still fatal"** is enforced by the
  `auth_stdout_only_startup` dispatch-fatal case (asserts
  `agy_dispatch_fatal_class == "auth-unavailable"`). Its docstring is honest:
  it is a FORWARD guard only (passes with or without the fix, because an
  auth-only stdout is never F35 verdict_shaped and never takes the exclusion
  branch); it is NOT the fix verifier. Plus the surviving `listener_blocked`,
  `sandbox_fs_denied`, `auth_stdout_listener_stderr`,
  `sandbox_stdout_listener_stderr`, `auth_failure_after_success`, and
  `auth_stderr_after_log_recovery` dispatch-fatal cases all assert their
  fatal class on STDERR/log evidence.

## 2. Residual vacuity sweep (beyond `auth_stdout_only_startup`, adjudicated)

- The 8-row truth table and the spot-checks (`bad-status`, `missing-role`,
  `case-insensitive`, `status-approved`, `concur`, `request-changes`,
  `require-h1`, `verified-rejected`, `labeled-verdict`) each assert a specific
  shape / vocab / missing outcome — any one can fail under a predicate
  regression.
- The `agent-loop-narrated` meta-checks (`nonblank <= 8 or chars_before <= 500`;
  `_old["preamble_stripped"]` must be False) can fail if the narration is
  shrunk below the old caps, which is exactly what makes the widening
  load-bearing.
- The CRLF block checks (`"\r\n" not in CRLF_NARRATED` / `"\n" in
  CRLF_NARRATED.replace("\r\n","")`; `preamble_stripped_lines` LF/CRLF parity;
  `c_text` byte-exact suffix; four `crlf_guard_cases`) can each fail.
- Every `case_*` in the AGY substrate fixture converges on a `fail(...)`;
  `case_transcript_final_sidecar` alone independently binds hashes, intent
  phase, binding schema, and log mutation. No tautology.
Conclusion: no residual vacuous assertion; every enforcing check can fail.

## 3. Guard integrity at the boundary

`strip_bounded_leading_preamble` evaluates cap check BEFORE the markdown-artifact
guard. The cap check is strict `>`:
`len(nonblank_preamble_lines) > max_lines or preamble_chars > max_chars` —
permits exactly 64 lines / 6000 chars, rejects 65 lines / 6001 chars.
At the boundary (64 / 6000) the cap check passes and the markdown-artifact
guard runs: `for line in nonblank_preamble_lines: stripped = line.lstrip();
if stripped.startswith(("#","```","~~~")): return "preamble looked like
markdown artifact"`. So a `#` / ```` ``` ```` / `~~~` line at exactly the
boundary is still REFUSED → fail closed. Beyond the boundary, the cap check
returns "preamble too large" first — same fail-closed result.
LF/CRLF: fence detection runs against the terminator-free `bare =
text.splitlines()` view, so `_FRONTMATTER_OPEN = ^[ \t]*---[ \t]*$` matches
`"---"` under both CRLF and LF at the same index (index-aligned with the
keepends `lines` view, which preserves `\r\n` in the promoted bytes). The
markdown guard uses `lstrip()` (strips leading `\r`/`\n`/spaces/tabs as
whitespace), so `"# foo\r\n".lstrip().startswith("#")`,
`"```python\r\n".lstrip().startswith("```")`, and
`"~~~\r\n".lstrip().startswith("~~~")` all hold under both terminators.
Boundary fail-closed confirmed under LF and CRLF.

## 4. #198 fail-closed direction

Exclusion site (`scripts/dispatch-family-review.sh`, agy_fatal_class block at
~line 3909):
```
_agy_fatal_stdout="$raw_stdout"
if [[ -f "$raw_stdout" ]] && agy_stdout_is_review_stream "$raw_stdout"; then
  _agy_fatal_stdout=""
fi
if class="$(agy_dispatch_fatal_class "$_agy_fatal_stdout" "$raw_stderr" "$agy_dispatch_log_path_abs")"; then
```
- A genuine stdout-only startup failure emits error text, NOT an F35 verdict
  (no `---` frontmatter / `## Verdict` heading / bare verdict word), so
  `agy_stdout_is_review_stream` → `classify_verdict_shape_file(...,
  strip-gemini-fence,strip-preamble,require-h1)` returns `shape_invalid`,
  the exclusion branch is NOT taken, and `_agy_fatal_stdout` keeps the real
  stdout → it reaches the fatal classifier.
- The exclusion nulls ONLY the stdout argument; `$raw_stderr` and
  `$agy_dispatch_log_path_abs` are passed through unchanged on BOTH branches.
  Inside `agy_classify_streams` (defined in `scripts/_lib/agy-health.sh:137`,
  UNCHANGED by this delta), `stderr_text` and `log_text` are read
  unconditionally when their files exist and combined, so genuine
  auth/listener/sandbox faults on STDERR or the wrapper-owned LOG still
  classify fatal regardless of the exclusion branch.
Both fail-closed directions confirmed.

## 5. No manufactured evidence

The delta's runtime additions are (a) `strip_bounded_leading_preamble`
widening — which only ever returns the input unchanged OR a byte-exact SUFFIX
beginning at the first `---` (it never synthesizes frontmatter, a
`## Verdict` heading, or a verdict word), and (b) `agy_stdout_is_review_stream`
— a pure read-only predicate that classifies and returns a shape; it never
writes, promotes, or appends. Actual promotion / receipt remains gated
downstream by the full F35 + intent binding + hash checks (the
`agy_stdout_is_review_stream` comment states this explicitly).
`classify_verdict_shape` / `classify_artifact_shape` are read-only
classifiers. Nothing in this delta can fabricate a dispatch receipt, family
evidence, verdict promotion, or strict-P3 eligibility. The helper only
recognizes or rejects a verdict; it never creates one.

## 6. Scope discipline

`git diff --stat 4e3330cc8..97a47a6` shows exactly the four expected paths:
`scripts/_lib/verdict_shape.py`, `scripts/dispatch-family-review.sh`,
`examples/verdict-shape-predicate-fixture.py`,
`examples/v1_10_0-agy-substrate-fixture.py`. The `verdict_shape.py` diff is
confined to `strip_bounded_leading_preamble` (caps widened 8→64 / 500→6000,
the `bare` terminator-free view for CRLF fence matching, and a docstring).
The `dispatch-family-review.sh` diff is exactly (1) the new
`agy_stdout_is_review_stream` predicate + its comment and (2) the
`_agy_fatal_stdout` exclusion block in the `agy_fatal_class` site.
`scripts/_lib/agy-health.sh` (hosting `agy_classify_streams`) is UNCHANGED
(`git diff` is empty). No changes to run-state, receipts, trust tiers, route
attestation, certification, or schema versions. Scope confirmed.

## Provider / certification posture

ADVISORY / provider-limited. NOT strict-P3. Only two non-author families
(codex and glm) are route-ready; gemini/AGY is version-gated at 1.0.8 below
the 1.1.1 certifying gate under the standing maintainer no-AGY-upgrade
ruling, and no valid ≥1.1.1 build exists locally — the ≥3-family quorum is
structurally infeasible and certification is HELD.
`strict_p3_claim: false`. This verdict does NOT certify the deliverable.
Author family is claude, excluded from every seat.

No P1 / P2 findings.

## Verdict
Concur
