---
phase: D.2
role: adversarial
family: codex
deliverable_id: wave-1-route-reliability
status: completed
---

# D.2 Adversarial Code Review — wave-1-route-reliability (#217, #198)

I find no P1 or P2 defect in the correction delta.

The author's factual rebuttal to B.1 P2-1 is correct. The old helper was CRLF-wrong when called directly with an unnormalized string, but I found no shipped dispatch path that delivered such a string to it. `classify_verdict_shape_file` opens the captured file in ordinary Python text mode (`scripts/dispatch-family-review.sh:3442`); `write_promotable_raw_transcript` uses `Path.read_text` (`scripts/dispatch-family-review.sh:3528`); the F36 candidate reader uses `Path.read_text` (`scripts/dispatch-family-review.sh:4494-4497`); and `verify-dispatch-shape.sh` also uses ordinary text mode. Those reads enable universal-newline translation and convert on-disk CRLF to LF before `strip_bounded_leading_preamble` runs.

I also traced the subprocess route through `scripts/_lib/opencode_capture.py`. It captures provider stdout as bytes, decodes it directly (`scripts/_lib/opencode_capture.py:674-682`), and persists the sanitized text (`scripts/_lib/opencode_capture.py:697-700`), so that layer can preserve CRLF on Unix. It does not call the verdict helper. The later dispatch classifier reopens the persisted file through the universal-newline read above. I found no direct subprocess-capture-to-helper call. The re-scoped characterization is therefore accurate: this was a live defect in the public helper's input contract and a latent integration risk, not a demonstrated live loss on a shipped dispatch path.

The fix at `scripts/_lib/verdict_shape.py:385-425` is correct. I exercised LF, CRLF, CR, VT, FF, FS, GS, RS, U+0085, U+2028, and U+2029, with and without a final terminator, and 1,331 mixed-separator combinations. `splitlines()` and `splitlines(keepends=True)` had equal lengths and corresponding boundaries in every case; the selected fence index was identical and the returned text was the exact original suffix. Strictly, Python universal-newline I/O recognizes LF, CRLF, and CR, while `str.splitlines` additionally recognizes the other tested boundaries; the implementation is safe for the wider `str.splitlines` set.

The widened guard remains fail-closed. Direct tests at the 64-line/6000-character limits rejected preambles containing an lstrip-visible `#`, triple-backtick, or `~~~` marker under LF and CRLF. A two-fence probe confirmed that the helper selects the first standalone `---` and retains everything from that point; it never searches ahead for a more plausible second candidate.

For #198, `agy_stdout_is_review_stream` still requires full F35 shape plus H1 after bounded normalization (`scripts/dispatch-family-review.sh:3576-3580`). Only a proven review stream is removed from the stdout contribution. The fatal classifier invocation continues to receive stderr and the wrapper-owned AGY log unconditionally (`scripts/dispatch-family-review.sh:3920-3924`). The baseline AGY fixture passed genuine auth, listener, filesystem, flag-drift, and stdout-only startup-failure cases.

The requested mutation checks were non-vacuous:

- Reverting the terminator-free `bare` view made `examples/verdict-shape-predicate-fixture.py` fail on `crlf-agent-loop-narrated` and on exactly three CRLF guard-reason checks: impersonation, smuggled heading, and tilde fence. Restoring the fix passed.
- Neutralizing the #198 stdout-exclusion branch made `case_transcript_final_self_referential_authprose` fail with `expected zero, got 1`. With that branch still neutralized and the earlier load-bearing case skipped solely so execution could reach the later guard, `auth-stdout-only-startup` still passed as `auth-unavailable`. This confirms the former is the fix verifier and the latter is only the negative over-permissiveness guard.

Both targeted fixtures pass at the reviewed head. The correction delta is limited to the three stated files: `scripts/_lib/verdict_shape.py`, `examples/verdict-shape-predicate-fixture.py`, and `examples/v1_10_0-agy-substrate-fixture.py`; I found no unrelated scope.

This is an advisory, provider-limited review with `strict_p3_claim: false`; it is not a certification.

## Verdict
Approve
