---
id: issue-191-attested-route-deliverable-id-redaction-B.3-canonical-verdict
deliverable_id: issue-191-attested-route-deliverable-id-redaction
phase: B.3
role: meta-consolidator
family: codex
status: completed
---

# Phase B.3 Canonical Verdict

## Verdict

C may proceed.

The Phase A spec is accepted as technically sound and implementable. The completed Codex adversarial and Claude Sonnet peer reviews found no blockers. Codex raised should-fix evidence and implementation guardrails; those are promoted below as Phase C implementation requirements, not preserved blockers.

## Preserved Blockers

None.

## Implementation Requirements

- Keep the allowance manifest-derived, exact, case-sensitive, and token-scoped. The only current source of the allowed token is the active manifest `id`; do not infer it from inventory, receipts, dispatch results, artifact frontmatter/body text, transcripts, or stderr.
- Suppress only high-entropy findings for an exact allowed candidate token. Bearer tokens, `sk-` tokens, GitHub/GitLab/Slack/OAuth/AWS/JWT shapes, secret-bearing URLs, secret-key literal findings, endpoint-origin findings, and unrelated high-entropy tokens must still fail.
- Preserve scanner defaults as fail-closed when no manifest identity is supplied. Do not add `deliverable_id` or `id` to a global field-name suppression set, and do not suppress arbitrary hyphenated slugs.
- Implement the allowance at high-entropy candidate evaluation time while the candidate token string is still available. Do not delete substrings before scanning and do not filter generic high-entropy diagnostics after token identity has been lost.
- Thread the allowed identity set through the public scan entry points used by the verifiers: `scan_text_for_secrets`, `validate_record_redaction`, and `scan_committed_artifact`, or equivalently named parameters with the same behavior.
- In `verify-lifecycle.sh`, pass the manifest-derived allowance to receipt record scans, matching dispatch-result record scans, receipt output artifact scans, transcript scans, and stderr scans.
- When `verify-lifecycle.sh` invokes `verify-family-dispatch.sh`, pass the active manifest path through `--manifest`. In `verify-family-dispatch.sh`, derive the same identity set only from a present readable manifest and pass it to dispatch-result record scans, committed artifact rescans, and committed prompt/stdin/raw-output/stderr sidecar rescans.
- Preserve absent-manifest behavior in `verify-family-dispatch.sh`: no deliverable identity token is allowlisted. Preserve existing hard-error behavior for an explicit unreadable `--manifest`.
- Add or retain fixture evidence for all four named issue #191 redaction cases: `known-deliverable-id-text-pass`, `known-deliverable-id-record-pass`, `known-deliverable-id-still-catches-secret`, and `unknown-deliverable-id-still-fails`. Ensure the unknown-token case actually crosses the entropy heuristic.
- Add either manifest cardinality assertions, fixture labels, or equivalent executable gate evidence so `known-deliverable-id-record-pass` and `unknown-deliverable-id-still-fails` cannot be silently skipped.
- Add one fail-closed dispatch-verifier regression showing `company-os-phase4-s1-gate-clock-integrity` is still reported when `verify-family-dispatch.sh` runs without `--manifest`.
- Phase C must satisfy the manifest smoke checks: `python3 examples/model-routing-redaction-fixture.py` and `scripts/llm-dev verify-lifecycle --mode strict-p3 examples/lifecycle-receipt-fixtures/manifest-issue-191-long-deliverable-id.yaml`.

## Evidence

- The spec narrows the change to suppressing only the exact active manifest deliverable id as a high-entropy token while preserving real-secret and adjacent-token detection (`docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:15`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:17`).
- The spec forbids relaxing entropy thresholds, suppressing arbitrary slugs, globally suppressing `deliverable_id`/`id`, or deriving the allowance from scanned consumer surfaces (`docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:35`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:37`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:46`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:48`).
- The helper contract requires fail-closed defaults, non-empty allowed strings, exact-token high-entropy suppression only, secret-shape preservation, and no substring deletion (`docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:69`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:71`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:72`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:73`).
- The spec identifies the lifecycle and dispatch verifier threading sites and requires no allowlist when `--manifest` is absent or unreadable (`docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:81`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:89`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:91`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:97`).
- The spec names four focused fixture cases and requires the strict-P3 long-deliverable-id lifecycle fixture (`docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:101`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:110`).
- The manifest includes this B.3 verdict path in scope, assigns Codex as the B.3 meta-consolidator and C implementation author, records Gemini's static-inspection-only capability, and lists the C smoke checks (`manifests/issue-191-attested-route-deliverable-id-redaction.yaml:21`, `manifests/issue-191-attested-route-deliverable-id-redaction.yaml:91`, `manifests/issue-191-attested-route-deliverable-id-redaction.yaml:94`, `manifests/issue-191-attested-route-deliverable-id-redaction.yaml:128`, `manifests/issue-191-attested-route-deliverable-id-redaction.yaml:135`).
- Codex B.1 found no blockers, accepted the core safety contract, and raised only should-fix requirements for unskippable fixture evidence, absent-`--manifest` fail-closed coverage, and exact-token candidate-level implementation (`docs/reviews/issue-191-attested-route-deliverable-id-redaction-B.1-codex-adversarial.md:14`, `docs/reviews/issue-191-attested-route-deliverable-id-redaction-B.1-codex-adversarial.md:18`, `docs/reviews/issue-191-attested-route-deliverable-id-redaction-B.1-codex-adversarial.md:20`, `docs/reviews/issue-191-attested-route-deliverable-id-redaction-B.1-codex-adversarial.md:28`).
- Claude Sonnet B.1 approved the spec with no blockers, confirmed the false positive is real, and confirmed the implementation path is local to the current redaction helper and verifier call sites (`docs/reviews/issue-191-attested-route-deliverable-id-redaction-B.1-claude-sonnet-peer.md:12`, `docs/reviews/issue-191-attested-route-deliverable-id-redaction-B.1-claude-sonnet-peer.md:15`, `docs/reviews/issue-191-attested-route-deliverable-id-redaction-B.1-claude-sonnet-peer.md:19`, `docs/reviews/issue-191-attested-route-deliverable-id-redaction-B.1-claude-sonnet-peer.md:39`).

## Gemini Tool-Gap Note

Gemini B.1 did not provide a substantive alignment verdict because the Gemini CLI was unusable in this environment with `IneligibleTierError` / `UNSUPPORTED_CLIENT`. This is a provider/tool gap, not a technical blocker. Per the Gemini artifact's lifecycle disposition, this B.3 verdict relies on the completed Codex adversarial and Claude Sonnet peer reviews and preserves unresolved issues from those seats only; none were blockers (`docs/reviews/issue-191-attested-route-deliverable-id-redaction-B.1-gemini-alignment.md:15`, `docs/reviews/issue-191-attested-route-deliverable-id-redaction-B.1-gemini-alignment.md:19`, `docs/reviews/issue-191-attested-route-deliverable-id-redaction-B.1-gemini-alignment.md:23`).
