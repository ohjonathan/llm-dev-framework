---
phase: "D.4"
role: "fix-author"
family: "claude"
deliverable_id: "v1-11-1-docs-truth"
status: "completed"
---
# D.4 Fix Summary — v1-11-1-docs-truth

Fix round for the D.3 canonical verdict (Request changes; blocker D3-1).
All eight findings addressed in one round.

| D.3 ID | Source | Fix |
|---|---|---|
| D3-1 (blocker) | PEER-1/ALIGN-1 | framework.md predicate reflowed so `same-ID rulings agree` is contiguous; AC4 grep returns 1 (and exactly 1 across framework.md + playbook.md combined). Alignment's semantic RATIFICATION of the B4 decision stands. |
| D3-2 | PEER-2 | role_label count corrected to 16. |
| D3-3 (nit) | PEER-3 | Upgrade section now links the v1.11.0 guide first, AGY guide second. |
| D3-4 (nit) | PEER-4 | Pre-existing broken cross-repo link at playbook.md:1219 repointed to the local anchor. |
| D3-5 | ADV-1 | Release-status block now quotes the verifier's REAL status vocabulary (`strict_p3_review_complete` / `provider_limited_fallback_complete` / `operator_judged_fallback_complete`) instead of an invented string, and states framework-slice boards reach none of the strict tier. |
| D3-6 | ADV-2 | Schema row reworded: "additive, version-gated fields through v1.11.1 — new requirements bind only at new manifest_version values" (v1.11.1's pre-A gating adds version-gated REQUIRED fields, not just optional ones). |
| D3-7 | ADV-3 | Receipt-flags paragraph now matches actual wrapper behavior: phase allowlist is fail-fast; template-id/version validated for PRESENCE only (conventions documented as conventions); the `--round` immutability guard fires at receipt-append time, not argument parsing; the prompt-path drift guard runs before dispatch. |
| D3-8 (nit) | ADV-4 | Bare-reference count corrected (58 across 20 templates at the v1.11.1 count). |

## Verification after fixes

`scripts/llm-dev verify-live-docs` PASS; `verify-tokens.sh` PASS;
`bash scripts/verify-all.sh` PASS end-to-end.

## Round 2 (ADV-R2-1 / ADV-R2-2)

The round-2 closure check confirmed all eight D.3 closures and found
two residuals: the Safety-section bullet still used the invented
status string the D3-5 fix had removed from the release-status block
(now reworded with the verifier's real strict-tier framing), and the
bare-reference parenthetical undercounted the file spread (58
references across 21 template files). Both fixed;
`rg framework_lifecycle_complete README.md` now returns nothing.

## Verdict

Concur

All findings through round 2 closed; round-3 closure check requested
as the final gate before D.6.
