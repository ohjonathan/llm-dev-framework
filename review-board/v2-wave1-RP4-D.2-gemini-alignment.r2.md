---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave1-rp4
status: completed
---

# Board D (RP-4) Alignment Review — V2-RP-4 route-profile secret-hygiene

This document presents the alignment review for the v2 Wave 1 RP-4/T8 route-profile secret-hygiene implementation. The review evaluates the slice's design, code additions, and test fixtures against v2 invariants, scope boundaries, and the frozen schema contract.

## Verdict

Approve

---

## 1. Constraint Verification

Below is the verification of the implementation against key architectural constraints and invariants detailed in [v2-proposal.md](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/docs/v2/v2-proposal.md#L841-L855):

| Constraint / Invariant | Status | Reference / Verification Authority |
| :--- | :--- | :--- |
| **No Raw Secrets in Profiles** (Invariant 9) | **Verified** | Verified that raw secrets (e.g. `sk-...`, `ghp_...`, JWTs) and credential keys carrying raw literals in [routes.yaml](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/manifest/route-profile.schema.yaml) fail-closed. Handled in [route_redaction.py:L1392-1462](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1392-1462). |
| **Exemptions for Env-Refs / Public URLs** | **Verified** | Env-refs (`{env:NAME}`, `$ENV{NAME}`, `${NAME}`, `$NAME`) and clean public URLs are permitted without tripping the scanner. Governed by [route_redaction.py:L1375-1390](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1375-1390) and `PROFILE_ENV_REF_RE` ([L162-164](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L162-164)). |
| **No #108 Regression** (Path & Git SHA exemptions) | **Verified** | Verified that the repo-relative path and bare git SHA exemptions added in #108 remain intact. The scanner delegates to `scan_text_for_secrets()` in [route_redaction.py:L1461](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1461), preserving all path/SHA filtering rules ([L942-951](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L942-951)). |
| **Untouched `route_trust.py`** (Preflight Fact) | **Verified** | Verified by orchestrator-preflight. No imports or modifications to `route_trust.py` exist in the diff. Scan logic is entirely localized to `route_redaction.py`. |
| **Quoted Secret Keys Fail-Closed** | **Verified** | Fixed a potential bypass where quoted secret keys (e.g. `"api_key": ...`) could evade the kv-parser. Verified that both bare and quoted keys are matched by `PROFILE_KV_RE` ([L178-186](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L178-186)). |

---

## 2. Scope-Boundary Verification

The scope of this slice is strictly bounded to **Wave 1 (Profile Hygiene)**. We have verified that the slice contains no code or configurations related to Wave 2 features:

1. **No Cache Hygiene Logic:** There are no scanners, models, or entrypoints implemented for the capability-cache (`.llm-dev/capabilities.db` or related JSON/YAML stores). The boundary specified in §11.6 and §11.9 is preserved.
2. **No Run-State/Event Store Scanners:** The implementation does not scan SQLite run-state files (`run_event_log`) or dispatch receipts for runtime hygiene. It is restricted to the raw-text analysis of route-profile configurations (`.llm-dev/routes.yaml`).
3. **Scan Execution Bounded to Text Analysis:** In [verify-route-profile-hygiene.sh:L70-92](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/verify-route-profile-hygiene.sh#L70-92), the script only invokes `scan_route_profile()` over the raw text of the profile, ensuring no filesystem state or external processes are audited.

---

## 3. Implementation Details & Traceability

### 3.1 Key-Value Extraction and Pattern Matching
The scanner uses a robust regex to ensure both quoted and unquoted identifiers are evaluated:
* **`PROFILE_KV_RE`** ([route_redaction.py:L178-186](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L178-186)):
  ```python
  PROFILE_KV_RE = re.compile(
      r"(?:^|[\s,{[-])"
      r"(?:"
      r"([\"'])([A-Za-z_][A-Za-z0-9_]*)\1"  # quoted key: "api_key" / 'api_key'
      r"|"
      r"([A-Za-z_][A-Za-z0-9_]*)"            # bare identifier key
      r")"
      r"\s*[:=]\s*(\S.*?)\s*$"
  )
  ```
  This captures quoted secret keys (resolving a critical regression target) and handles trailing comments inline ([L1446-1448](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1446-1448)).

### 3.2 Evaluation of Values
* **Credential Key Detection** ([L1356-1372](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1356-1372)): Uses a combined list of config-style lowercase key names (`api_key`, `bearer`, etc.) and system environment patterns (`*_API_KEY`) to flag secret-bearing configurations.
* **Credential References** ([L1375-1390](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1375-1390)): Evaluates if values are secure indirections (env variables or redaction tokens), ensuring that actual credentials are not committed.

---

## 4. Test & Fixture Suite Verification

We inspected the test fixture suite in [route-profile-hygiene-fixture.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/examples/route-profile-hygiene-fixture.py) and verified that all target scenarios are covered:
* **Negative Cases:** YAML fixtures covering raw API keys, bearer headers, raw key literals, quoted keys, secret endpoint URLs, userinfo credentials, and comment-smuggled secrets successfully fail the hygiene checks ([L44-54](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/examples/route-profile-hygiene-fixture.py#L44-54)).
* **Positive Cases:** Profiles utilizing only env-refs, public URLs, and long repo-relative paths successfully pass clean ([L56-59](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/examples/route-profile-hygiene-fixture.py#L56-59)).
* **Unit Cases:** Direct validation of `scan_route_profile` mode fall-through ([L113-119](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/examples/route-profile-hygiene-fixture.py#L113-119)) and regression checks for the #108 build block ([L162-171](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/examples/route-profile-hygiene-fixture.py#L162-171)).

---

## 5. Deviations

No deviations from the frozen `route-profile.schema.yaml` contract, v2 invariants, or Wave 1 scope boundaries were found in this slice.
