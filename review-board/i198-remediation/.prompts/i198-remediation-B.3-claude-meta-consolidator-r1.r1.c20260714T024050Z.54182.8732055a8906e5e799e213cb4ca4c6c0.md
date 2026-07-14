You are the external Claude meta-consolidator for `i198-remediation` at Phase B.3.

This is a non-counted terminal adjudication of an incomplete B.1 wave. It is
not a replacement review seat and cannot certify strict P3. Work read-only in
the repository. Do not create, edit, stage, restore, or commit files; emit the
single requested artifact on stdout.

## Frozen inputs

Review the implemented target exactly at commit
`4fdca00411f35fea1c1a2f801fefdf8b9e05076c`. The B.1 evidence is committed at
`6204200eaf1c682c70758e6d8f6d584fcf7f5a69`; treat every wrapper-owned byte as
immutable.

Read and adjudicate these inputs directly:

- `review-board/i198-remediation/B.1-codex-peer.md`
- `review-board/i198-remediation/B.1-gemini-alignment.md`
- `review-board/i198-remediation/B.1-dispatch-result.yaml`
- `review-board/i198-remediation/B.1-dispatch-intent.yaml`
- `review-board/i198-remediation/lifecycle-receipts.yaml`
- `manifests/i198-remediation.yaml`
- `docs/specs/i198-remediation-spec.md`
- `docs/v2/handoffs/2026-07-13_i198-remediation-kickoff.md`

Use bounded, read-only commands to inspect the frozen target and reproduce any
accepted blocker. You may run the focused fixtures only after proving the
relevant current-worktree bytes match the frozen target. Do not claim commands
you did not run.

## Immutable terminal facts

- Codex completed with direct-run evidence and returned `Request changes`.
- Gemini/AGY completed with static-inspection evidence and returned `Approve`.
- GLM has `status: failed` and
  `opencode_dispatch_failure_class: rate-limit-429`; there is no GLM verdict
  artifact, receipt, or same-capture S6a sidecar.
- The receipt inventory contains exactly two B.1 receipts in the single shared
  batch and no fallback.
- The exact `verify-family-dispatch --require-complete` command exits 1 on the
  failed GLM result while passing the two completed rows.
- No retry, substitution, provider-limited fallback, D.2 dispatch, merge,
  issue closure, tag, or release is authorized.

You must not convert readiness evidence, raw GLM output, an earlier lifecycle,
or either completed seat into a missing third verdict. The completed
adjudication may use `status: completed`; that describes your B.3 task, not B.1
certification.

## Findings to adjudicate

The Codex peer raised four candidate findings. Independently confirm, narrow,
or reject each with evidence; P15 forbids silently demoting a supported
blocker:

1. Multiplexed AGY transcript-final recovery may still classify completed
   review prose as auth-unavailable before recovered terminal prose is assigned
   completed-response provenance.
2. The target guard may accept explicit YAML null because omission and null
   share a lookup result, and may accept quoted surrounding whitespace because
   the value is stripped before its exact raw-shape check.
3. The completed-review regression may not mutation-test the generic auth
   matcher with a generic-only phrase such as `login required`.
4. The kickoff's exact-path/byte-identity scope wording may remain stale after
   the separately authorized receipt-source parity amendment.

Record whether each item is blocking, should-fix, documentation-only, or
unsupported. Regardless of those dispositions, the incomplete wave itself is
non-certifying and D.2 remains closed.

## Watch-item re-attestation

Quote this manifest watch item verbatim in the artifact:

> Fix input provenance, not vocabulary: auth patterns, class precedence, ordered log recovery, auth-login guidance, and genuine startup-auth true positives remain unchanged. Preserve the exact full-commit review-target guard and the narrowly authorized closed-enum receipt parity for only agy_transcript_final and opencode_written_file_promoted. No fallback, substitution, reduced roster, historical receipt edit, or further runtime/schema expansion is authorized; #198 stays open until strict certification or an explicit maintainer disposition.

Use the exact heading `## Watch-item re-attestation`. Report Codex as
`BREACHED`, Gemini as `CLEAN`, and GLM as
`UNATTESTED — failed dispatch/no artifact`, then independently adjudicate the
aggregate. Do not claim a nonexistent GLM re-attestation. The aggregate cannot
override a supported Codex breach.

## Output contract

Emit only one verdict-shaped Markdown artifact on stdout. The first byte must
be `-`, the first line exactly `---`, and there must be no preamble, narration,
code fence, or trailing commentary.

Required frontmatter:

---
id: i198-remediation-B.3-canonical-verdict
deliverable_id: i198-remediation
phase: B.3
role: meta-consolidator
family: claude
expected_families: [codex, gemini, glm]
families_consulted: [codex, gemini]
verdicts_consulted:
  - review-board/i198-remediation/B.1-codex-peer.md
  - review-board/i198-remediation/B.1-gemini-alignment.md
failed_dispatch_inputs:
  - review-board/i198-remediation/B.1-dispatch-result.yaml
strict_p3_certified: false
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# i198-remediation — B.3 Canonical Verdict

Use these sections:

## Inputs and mechanical status
## Finding adjudication
## Watch-item re-attestation
## Lifecycle disposition
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of `Request
changes` or `Reject`. Do not emit an approving verdict or a successful
lifecycle machine-status string. State explicitly that B.1 is non-certifying,
D.2 is withheld, strict P3 is not certified, and #198 remains open.
