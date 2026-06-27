---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-rp4
status: completed
---

# Board D (RP-4) Alignment Review — V2-RP-4 route-profile secret-hygiene

This review evaluates the alignment of the Wave 1 RP-4/T8 route-profile secret-hygiene implementation against the contract, specs, and invariants outlined in the v2 Proposal.

## Analysis

### Constraint-Verification Table

| Spec/Invariant | Status | File Reference | Rationale |
| :--- | :--- | :--- | :--- |
| **Profile-Hygiene Only** (No capability-cache or run-state scan in Wave 1) | **Conforms** | [verify-route-profile.py](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/scripts/verify-route-profile.py#L75-L105) | The semantic checks are strictly limited to validating configuration profiles (`routes.yaml`). State/evidence keys are explicitly blocked via [FORBIDDEN_KEYS](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/scripts/verify-route-profile.py#L75-L105) in [scan_for_forbidden_state()](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/scripts/verify-route-profile.py#L139-L161). No run-state or capability-cache files are accessed or scanned by the verify script. |
| **Solitary Scan Logic Location** | **Conforms** | [route_redaction.py](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/scripts/_lib/route_redaction.py) | Secret scanning and endpoint auditing logic live exclusively inside [route_redaction.py](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/scripts/_lib/route_redaction.py) (e.g., [scan_text_for_secrets()](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/scripts/_lib/route_redaction.py#L683-L730), [validate_record_redaction()](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/scripts/_lib/route_redaction.py#L1057-L1122)). [route_trust.py](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/scripts/_lib/route_trust.py) is untouched. |
| **"No Raw Secrets in Profiles" Invariant** | **Conforms** | [verify-route-profile.py](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/scripts/verify-route-profile.py#L185-L199) | Raw credentials/tokens in profiles trigger hygiene failures. Env-references (capitalized env names via `credential_refs.env`) and public endpoints/URLs are allowed. |
| **No #108 Regression** (Attested-route path/SHA exemptions) | **Conforms** | [route_redaction.py](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/scripts/_lib/route_redaction.py#L959-L994) | Exemption checks such as [_record_field_claims_safe_hash()](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/scripts/_lib/route_redaction.py#L959-L968) and [_record_field_claims_path_shape()](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/scripts/_lib/route_redaction.py#L970-L982) remain intact, preventing false-positive secret warnings on valid artifact paths and hashes. |
| **Frozen route-profile contract** | **Conforms** | [route-profile.schema.yaml](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/manifest/route-profile.schema.yaml) | The schema file is byte-unchanged versus `origin/main` (checked via preflight). |

---

### Scope-Boundary Check
1. **Wave 1 Focus**: The scope of Wave 1 is limited to offline, static route-profile configuration hygiene. The implementation correctly implements this check via [verify-route-profile.sh](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/scripts/verify-route-profile.sh) and [verify-route-profile.py](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/scripts/verify-route-profile.py).
2. **Capability-Cache / Run-State Separation**: The implementation preserves the hard wall between configuration and runtime state. No run-state files or dynamic capability metrics are parsed or ingested during the verification execution.
3. **Exemptions Handling**: Positive and negative fixtures inside [route-profile-fixture.py](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/examples/route-profile-fixture.py) and [route-profile-fixtures/](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/examples/route-profile-fixtures/) successfully demonstrate validation of secret redactions, environment credentials (env refs), and validation rules without regression.

---

### Deviations
No deviations from [v2-proposal.md](file:///Users/jonathanoh/Developer/workspaces/llm-dev-framework/docs/v2/v2-proposal.md) §11 invariants or the Wave-1 scope boundary were identified.

## Verdict

Approve
