---
phase: D.5
role: verifier
family: codex
deliverable_id: wave-1-route-reliability
status: completed
---

# D.5 Verifier Review — wave-1-route-reliability (#217, #198)

I independently verified commit `97a47a6ed67b17b85802c3e2c865f0818458a65f`. I found no P1 or P2.

## Claim-to-assertion mapping

For #217:

- Widened 64-line/6000-character caps admit genuine agent-loop narration: `agent-loop-narrated` asserts the 12-line, greater-than-500-character sample exceeds the old caps, the old-cap call refuses it, and the default call strips it to `verdict_shaped`/`concur`.
- Garbage is not promoted: `garbage-negative-control` requires no strip and `shape_invalid`.
- Markdown-shaped discarded content fails closed: `impersonation-negative-control` requires refusal for a triple-backtick fence. `crlf-guard-parity` separately requires heading, triple-backtick, and tilde-fence samples to remain unstripped and not `verdict_shaped`, under LF and CRLF.
- CRLF is equivalent to LF without rewriting retained bytes: `crlf-agent-loop-narrated` requires exclusive CRLF input, equal fence index and classification, `verdict_shaped`/`concur`, an exact input suffix, and retained CRLF terminators.
- Ambiguous/multiple terminal verdict candidates are not promoted: `case_transcript_final_sidecar` runs `multiplexed_multiple_final_candidates` and `multiplexed_ambiguous_final_candidates`; each must exit nonzero, avoid completed status and terminal-sidecar promotion, and diagnose `terminal-response-ambiguous`.
- The helper recognizes or rejects existing text only. Its positive assertions require a pre-existing bare verdict, while unsupported vocabulary, `Verified`, labeled verdicts, missing headings/frontmatter, prompt echoes, summaries, and fenced whole artifacts remain `shape_invalid`. No assertion or code path synthesizes a verdict.

For #198:

- Auth-shaped prose inside a genuine review stdout is recoverable: `case_transcript_final_self_referential_authprose` requires exit 0, completed status, `artifact_source: agy_transcript_final`, no fatal class or login recommendation, and a recovered artifact containing both the auth prose and `## Verdict`.
- A genuine stdout-only startup failure remains fatal: `auth_stdout_only_startup` requires nonzero exit and `agy_dispatch_fatal_class: auth-unavailable`. This is correctly documented as an over-permissiveness guard, not the load-bearing fix verifier.
- Other genuine failures remain fail-closed: `listener-bind-denial` requires `local-listener-blocked`; `sandbox-filesystem-denial` requires `sandbox-filesystem-denied` plus log-support/mitigation/path assertions; flag-drift preflight requires halt before AGY invocation; listener-on-stderr precedence cases require `local-listener-blocked`; `auth-failure-after-success` and `auth-stderr-after-log-recovery` require `auth-unavailable`.
- STDERR and the wrapper-owned AGY log remain inputs to `agy_dispatch_fatal_class` unconditionally; only the stdout pathname can be cleared after full F35+H1 recognition. The stderr/log assertions above exercise both channels.

Claims with no shipped enforcing assertion: the fixture does not pin the exact default 64-line/6000-character boundary or the strict 6000/6001 comparison; it also does not use leading whitespace before all three markdown markers. It has no stdout-only listener, filesystem, or flag-drift startup cases (only stdout-only auth), although those error-only streams are structurally unable to satisfy F35. I therefore verified these points directly rather than crediting the shipped suite with coverage it does not contain.

## Direct checks and non-vacuity

Both targeted fixtures pass at this head. An independent matrix constructed preambles of exactly 64 nonblank lines and exactly 6000 characters. After `lstrip()`, `#`, triple-backtick, and `~~~` each refused stripping under LF and CRLF. Plain prose at exactly 6000 characters stripped successfully; the otherwise identical 6001-character input returned `preamble too large`. Thus the documented strict `>` bound is enforced.

Direct F35 classification of stdout-only auth, listener-bind, filesystem-permission, and flag-drift error surfaces returned `shape_invalid` in every case, so `agy_stdout_is_review_stream()` cannot exclude them from fatal scanning. Static inspection confirms the call remains `agy_dispatch_fatal_class "$_agy_fatal_stdout" "$raw_stderr" "$agy_dispatch_log_path_abs"`: stderr and log are unconditional.

I re-ran both mutations and restored immediately:

- Replacing the terminator-free fence view with the keepends view made `examples/verdict-shape-predicate-fixture.py` exit 1: the CRLF narrated positive failed, and the CRLF heading/backtick/tilde guard-reason checks failed.
- Neutralizing the #198 exclusion condition with `if false &&` made `examples/v1_10_0-agy-substrate-fixture.py` exit 1 at the load-bearing self-referential-authprose case (`expected zero, got 1`).

After restoration, `git diff 97a47a6` is empty. `git status --short` contains only the untracked `review-board/wave-1-route-reliability/` board directory.

## Integrity and scope

The cumulative delta `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a..97a47a6ed67b17b85802c3e2c865f0818458a65f` touches exactly:

- `scripts/_lib/verdict_shape.py`
- `scripts/dispatch-family-review.sh`
- `examples/verdict-shape-predicate-fixture.py`
- `examples/v1_10_0-agy-substrate-fixture.py`

There is no change to run-state, receipt formats, trust tiers, route attestation, certification logic, schema versions, family evidence, or strict-P3 eligibility. The dispatch change only prevents proven review stdout from being mistaken for startup diagnostics; downstream F35, intent binding, terminal binding, and hash checks remain required. Nothing in the delta can fabricate a dispatch receipt, family evidence, verdict promotion, or quorum.

This review is ADVISORY and provider-limited. Only codex and glm are route-ready non-author families; gemini/AGY 1.0.8 is below the 1.1.1 certifying gate under the standing no-upgrade ruling, and no valid local qualifying build exists. The three-family quorum is structurally infeasible, certification is HELD, the claude author family is excluded, and `strict_p3_claim: false`. Approval here does not certify the deliverable.

## Verdict
Approve
