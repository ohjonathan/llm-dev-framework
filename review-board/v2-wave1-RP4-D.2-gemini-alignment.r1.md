---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-rp4
status: completed
---

# Board D (RP-4) Alignment Review — V2-RP-4 route-profile secret-hygiene

This alignment review evaluates the v2 Wave 1 RP-4/T8 route-profile secret-hygiene slice against the contract, specs, invariants, and scope boundaries specified in [docs/v2/v2-proposal.md](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/docs/v2/v2-proposal.md).

## Constraint-Verification Table

| Constraint / Invariant | Spec Reference | Implementation / Code Authority | Verification Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Profile-Hygiene Scope Boundary** (Wave 1 vs Wave 2) | [docs/v2/v2-proposal.md:853](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/docs/v2/v2-proposal.md#L853) (Invariant 9) | [scripts/_lib/route_redaction.py:1398-1400](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1398-L1400); [scripts/verify-route-profile-hygiene.sh:11-13](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/verify-route-profile-hygiene.sh#L11-L13); [examples/route-profile-hygiene-fixture.py:13-14](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/examples/route-profile-hygiene-fixture.py#L13-L14) | **Conforms** | Verified that no capability-cache or run-state hygiene path was added. The scanning is strictly scoped to declarative route-profile YAML/text. |
| **`route_trust.py` Untouched** | [docs/v2/v2-proposal.md:69](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/docs/v2/v2-proposal.md#L69) | Orchestrator Preflight; [scripts/verify-route-profile-hygiene.sh:13](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/verify-route-profile-hygiene.sh#L13) | **Conforms** | `route_trust.py` is not part of the slice's diff. The verification script invokes only `route_redaction.py` and does not import or touch trust-tier derivation. |
| **Raw Secret / Key-literal Identification** | [docs/v2/v2-proposal.md:832](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/docs/v2/v2-proposal.md#L832), [853](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/docs/v2/v2-proposal.md#L853) | [scripts/_lib/route_redaction.py:134-171](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L134-L171) (PROFILE_SECRET_KEY_NAMES, PROFILE_KV_RE), [1426-1433](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1426-L1433) | **Conforms** | Key-literals resembling profile secrets (e.g. `api_key:`, `bearer:`, `token:`) are correctly scanned and flagged if they contain raw secrets, including short/low-entropy ones. |
| **Credential Reference Allowance** | [docs/v2/v2-proposal.md:346](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/docs/v2/v2-proposal.md#L346), [853](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/docs/v2/v2-proposal.md#L853) | [scripts/_lib/route_redaction.py:162-164](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L162-L164) (PROFILE_ENV_REF_RE), [1355-1369](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1355-L1369) (`_profile_value_is_credential_ref`) | **Conforms** | Valid env indirections (`{env:NAME}`, `$ENV{NAME}`, `${NAME}`, `$NAME`) and redaction markers are correctly parsed and allowed. |
| **Endpoint Origin and URL Hygiene** | [docs/v2/v2-proposal.md:832](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/docs/v2/v2-proposal.md#L832), [853](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/docs/v2/v2-proposal.md#L853) | [scripts/_lib/route_redaction.py:438-450](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L438-L450) (`_url_secret_problem`), [1438](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1438) | **Conforms** | Secret-bearing URLs (containing passwords, userinfo, or query credentials) are flagged. Public URLs are correctly allowed. |
| **No #108 Regression** (Exemptions) | [docs/v2/v2-proposal.md:69](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/docs/v2/v2-proposal.md#L69) | [scripts/_lib/route_redaction.py:922-929](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L922-L929); [examples/route-profile-hygiene-fixture.py:145-153](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/examples/route-profile-hygiene-fixture.py#L145-L153) | **Conforms** | Verified that the repo-relative path and bare git SHA exemptions are preserved. Existing #108 redaction fixtures continue to pass. |
| **Frozen Route-Profile Contract** | [manifest/route-profile.schema.yaml](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/manifest/route-profile.schema.yaml) | [manifest/route-profile.schema.yaml:1-419](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/manifest/route-profile.schema.yaml#L1-L419) | **Conforms** | The schema is frozen and byte-unchanged vs origin/main. No modifications have been made to the profile structure. |

## Scope-Boundary Check

- **Strict Adherence to Wave 1**: The slice only introduces the profile-hygiene scan for route profiles (specifically `.llm-dev/routes.yaml` and related configuration snapshots/artifacts).
- **Isolation of State**: No capability-cache or run-state hygiene pathways were modified or added. The scan functions operate exclusively on declarative route-profile text representations, meaning they run entirely on static YAML contents before any runtime or caching steps occur. This maintains the clean separation of concern between Pillar I (Route plans/profiles) and Pillar II (Lifecycle state).
- **Execution vs. Trust Separation**: The profile scan adheres to the invariant that execution risk controls and secrets redaction are separate axes from `evidence_trust_tier` (Invariant 9). The sanitization of credentials does not influence trust-tier eligibility, which continues to be derived solely through the frozen `route_trust.py` framework.

## Deviations

No deviations from the v2 proposal invariants, the Wave-1 scope boundaries, or the frozen route-profile schema contract were detected in this slice.

## Verdict

Approve
