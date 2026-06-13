---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-docs-truth"
status: "completed"
---
# D.2 Adversarial Closure Check R2 — v1-11-1-docs-truth

## Closure Table

| Check | Result | Re-run evidence |
|---|---|---|
| D3-5 release-status block | Partially closed | README.md:27-30 now quotes verifier status strings present in `scripts/verify-lifecycle.sh` (`strict_p3_review_complete`, `provider_limited_fallback_complete`, `operator_judged_fallback_complete`; emitted at scripts/verify-lifecycle.sh:3938,3940,3950,3954). However README.md:188-190 still carries the invented `framework_lifecycle_complete; strict P3 not certified` string; see ADV-R2-1. |
| D3-6 schema row | Closed | README.md:107 now says “additive, version-gated fields”; schema has v1.11.1 pre-A required artifact gates at manifest/deliverable-manifest.schema.yaml:2389-2443. |
| D3-7 receipt flags | Closed | playbook.md:1063-1077 matches wrapper behavior: presence-only template provenance, phase allowlist, append-time duplicate-round guard, and pre-dispatch round-2 prompt-path guard. Cross-checks: scripts/dispatch-family-review.sh:337-348, 1703-1729, 4040-4056. |
| D3-8 tokens count | Not fully closed | tokens.md:45 says “58 across 20 templates”; direct recount over template bodies found `bare_list_refs=58` and `files_with_refs=21`. See ADV-R2-2. |
| AC4 grep | Closed | `grep -c 'same-ID rulings agree' framework.md` returned `1`; `grep -R` found it only at framework.md:246 across framework.md + playbook.md. |
| 16-role count | Closed | Parsed `manifest/deliverable-manifest.schema.yaml` `definitions.role_label.enum`; count returned `16`. |
| Upgrade-section link | Closed | README.md:93 links `docs/adopter-v1-11-0-upgrade-guide.md`; file exists. |
| Repointed playbook link | Closed | playbook.md:1222 points to `framework.md#p14--model-selection-exclusion-v13`; framework heading exists at framework.md:636. |
| Required commands | Passed | `scripts/llm-dev verify-live-docs` printed `verify-live-docs: PASS`; `bash scripts/verify-tokens.sh` printed `verify-tokens: OK`; `bash scripts/verify-all.sh` ended with `verify-all: PASSED`. |

## New Findings

### ADV-R2-1 — should-fix — README.md:189

A stale invented framework-slice status string survived outside the fixed release-status block. README.md:188-190 still says framework slices ship ``framework_lifecycle_complete; strict P3 not certified`` and points readers back to the release-status note, but that note no longer defines this string.

Concrete evidence: `rg -n "framework_lifecycle_complete|strict P3 not certified" README.md framework.md playbook.md tokens.md scripts manifest docs/specs/v1.11.1-docs-truth-spec.md` finds the string only at README.md:189. `scripts/verify-lifecycle.sh` documents/emits real terminal success statuses as `strict_p3_review_complete`, `provider_limited_fallback_complete`, and `operator_judged_fallback_complete` (scripts/verify-lifecycle.sh:46-47, 3938-3954).

### ADV-R2-2 — nit — tokens.md:45

The corrected bare-reference count still has an inaccurate file/template count. The reference count itself is 58, but the same direct count over `templates/*.md` bodies finds those references across 21 template files, not 20.

Concrete evidence: the recount printed `bare_list_refs=58` and `files_with_refs=21`, including `templates/00-orchestrator-runbook.md` through `templates/24-meta-orchestrator-kickoff.md` where applicable. If Template 00 were intentionally excluded, the count would be 56 across 20 files, so the exact parenthetical should either say 58 across 21 template files or hedge the file count.

## Verdict

Request changes
