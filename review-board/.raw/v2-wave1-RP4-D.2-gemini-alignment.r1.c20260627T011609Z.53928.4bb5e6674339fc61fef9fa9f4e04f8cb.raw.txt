---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-rp4
status: completed
---

# Board D (RP-4) Alignment Review — V2-RP-4 route-profile secret-hygiene

This document presents the alignment review for the v2 Wave 1 RP-4/T8 route-profile secret-hygiene slice, verifying compliance with invariants, contract specifications, and scope boundaries.

## Analysis

### Constraint Verification

| Requirement / Invariant | File & Line Authority | Status | Details / Proof |
| :--- | :--- | :--- | :--- |
| **Profile-Hygiene Only** | [verify-route-profile-hygiene.sh:L11-13](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/verify-route-profile-hygiene.sh#L11-L13)<br>[route_redaction.py:L1453-1456](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1453-L1456) | **Conforms** | Verified that scan capability only targets declarative route-profile text (`.llm-dev/routes.yaml`). No capability-cache or run-state scanning was introduced. |
| **`route_trust.py` Untouched** | Orchestrator-Preflight | **Conforms** | Verified that `scripts/_lib/route_trust.py` is untouched. All scanning and key-redaction rules live in `route_redaction.py`. |
| **Flags Raw Secrets & Secret-bearing URLs** | [route_redaction.py:L1437-1445](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1437-L1445) | **Conforms** | Raw secret tokens (`sk-…`, `ghp_…`, JWTs, bearer headers) and secret-bearing endpoint URLs (credentials in query strings or userinfo) are correctly flagged. |
| **Allows Env-Refs & Public URLs** | [route_redaction.py:L1447-1450](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1447-L1450) | **Conforms** | Indirections matched via `PROFILE_ENV_REF_RE` and public URLs verified via `_safe_public_url` are allowed without false positives. |
| **No #108 Regression** | [route_redaction.py:L965-972](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L965-L972)<br>[route-profile-hygiene-fixture.py:L195-203](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/examples/route-profile-hygiene-fixture.py#L195-L203) | **Conforms** | High-entropy path/SHA exemptions remain intact. Existing `model-routing-redaction-fixture.py` passes successfully. |
| **Hyphen/Dot Secret Key Hyphenation** | [route_redaction.py:L1379-1407](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1379-L1407)<br>[route_redaction.py:L201-209](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L201-L209) | **Conforms** | Regex key-token characters match the normalizer's domain exactly, ensuring hyphenated/dotted secret key aliases (e.g. `api-key`, `auth.token`) fold to `api_key` and fail-closed correctly. |

### Scope Boundary Check

1. **Wave-1 / Wave-2 Split**: This slice is strictly limited to the declarative route profile hygiene scan. The capability cache scanning and active runtime state check logic (Wave 2) are completely out of scope and do not appear in the codebase changes.
2. **First-party Contract**: The route-profile schema `manifest/route-profile.schema.yaml` remains byte-identical to `origin/main`, complying with the preflight constraint.

### Deviations
- **No deviations** from the proposal §11 invariants, Wave-1 scope boundaries, or the frozen route-profile contract were identified during inspection.

## Verdict

Approve
