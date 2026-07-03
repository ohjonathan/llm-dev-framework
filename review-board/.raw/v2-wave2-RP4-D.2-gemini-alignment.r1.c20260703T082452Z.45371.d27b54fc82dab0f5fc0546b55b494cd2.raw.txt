---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave2-rp4
status: completed
evidence_mode: static-inspection
---

# G1 delta (RP-4 at-rest exemption) Alignment Review — code correctness vs charter

This document presents the code correctness alignment review of the merge-gating G1 delta patch introduced on top of the approved v2 Wave 2 [RP-4](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/examples/v2-wave2-rp4-at-rest-exemption-fixture.py) slice. This review evaluates the implementation's compliance with the at-rest-only, void-on-edit, exactly-pinned, and capture-time-unweakened charter constraints using static code inspection.

## Static Inspection Verification

The G1 delta introduces a hash-pinned, at-rest-only secret-scanning exemption registry to grandfather 9 historical review-prose and stderr sidecar files containing illustrative fake secrets. This mechanism restores compliance with runbook §8 (existing receipts validate unchanged) and §11 (grandfathered historical receipts) without requiring receipt restamping (violating §2).

### Constraint-Verification Matrix

| Alignment Charter Point | File & Line References | Charter / Runbook Authority | Verification Findings & Evidence |
| :--- | :--- | :--- | :--- |
| **1. AT-REST-ONLY** | [route_redaction.py:1839-1863](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1839-L1863)<br>[verify-family-dispatch.sh:3800-3802](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/verify-family-dispatch.sh#L3800-L3802)<br>[verify-family-dispatch.sh:4186-4188](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/verify-family-dispatch.sh#L4186-L4188) | RP-4 at-rest only scope constraint | `scan_committed_artifact` is the sole entry point calling `load_at_rest_exemptions` and verifying against the registry. It is invoked exclusively at committed-file re-scan points (artifacts and sidecars) in `verify-family-dispatch.sh`. Capture-time, cache, and run-state scans call `scan_text_for_secrets` directly, ensuring the registry is never consulted. |
| **2. Void-on-edit** | [route_redaction.py:1858-1862](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1858-L1862) | RP-4 void-on-edit requirement | Content is encoded and hashed using `hashlib.sha256`. Exemption lookup checks `(path, content_sha)`. Any byte change produces a mismatched hash, bypassing the registry and subjecting the edited file to the full `scan_text_for_secrets` scan. |
| **3. Exactly-pinned** | [redaction-at-rest-exemptions.yaml:18-44](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/manifest/redaction-at-rest-exemptions.yaml#L18-L44) | RP-4 exact pinning rule | No glob patterns or prefix matching are supported. The YAML registry pins exactly the 9 historical GLM sidecar files (from eh-1, v2-wave1-RP4 B.1/D.2/D.5) using their specific path and content SHA256. |
| **4. Capture-time unweakened** | [route_redaction.py:1026-1099](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1026-L1099) | RP-4 capture-time integrity | The body of `scan_text_for_secrets` is byte-unchanged from its parent commit. It does not invoke or import the registry, ensuring that all fresh capture-time dispatch runs and runtime state store validations continue to run at full strength. |
| **5. Fixtures conform** | [v2-wave2-rp4-at-rest-exemption-fixture.py:90-145](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/examples/v2-wave2-rp4-at-rest-exemption-fixture.py#L90-L145) | RP-4 test fixture coverage | Evaluated negative scenarios: identical content at a non-exempt path is flagged; modified content at an exempt path is flagged (void-on-edit); capture-time direct calls to `scan_text_for_secrets` still flag exempt content. |
| **6. §8 / §11 Restored** | [redaction-at-rest-exemptions.yaml:1-45](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/manifest/redaction-at-rest-exemptions.yaml#L1-L45) | Runbook §8 (Receipts unchanged) and §11 (Historical receipts grandfathered) | Grandfathers historical receipts containing fake secrets without modifying their byte integrity or restamping them. Tolerates a missing registry by failing closed (no exemptions allowed). |

### Detailed Findings & Code Path Analysis

1. **At-Rest-Only Isolation**:
   - The exemption registry is defined in `_AT_REST_EXEMPTIONS_PATH = os.path.join("manifest", "redaction-at-rest-exemptions.yaml")` at line 1755 of [route_redaction.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1755).
   - This path is resolved only inside `load_at_rest_exemptions(bundle_root=None)` (lines 1813–1837), which is exclusively called by `scan_committed_artifact(path, content, label, bundle_root=None)` (lines 1839–1863).
   - The capture-time pathway (`dispatch-family-review`) and runtime storage validations (`run_state_store.scan_json_blob`, `capability_cache`) bypass `scan_committed_artifact` entirely and invoke `scan_text_for_secrets` directly, preventing the registry from being used to bypass capture-time checks.
   - In [verify-family-dispatch.sh](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/verify-family-dispatch.sh), the committed-file re-scan site (lines 3800–3802) and sidecar re-scan site (lines 4186–4188) are the only locations in the verification pipeline that call `scan_committed_artifact`.

2. **Strict Verification Mechanics**:
   - The lookup in the loaded exemptions dictionary uses the exact repo-relative file path and the computed content SHA256: `(path, content_sha) in exemptions` (line 1860).
   - If any character or byte is edited in an exempted receipt, its hash will change, causing a cache miss and forcing a full redaction check via `scan_text_for_secrets(content, label)` (line 1862).
   - The parser `_parse_at_rest_exemptions_text` (lines 1762–1810) reads strictly the three fields (`path`, `sha256`, and `reason`) and gracefully ignores comments and blank lines without pulling in any external `yaml` dependency, maintaining the module's lightweight standard library dependency structure.
   - A missing registry is safely caught and returns `{}` in `load_at_rest_exemptions` (line 1831–1833), ensuring the verifier falls back to standard strict scanning without runtime crashes.

3. **Negative Fixture Coverage**:
   - The negative fixture [v2-wave2-rp4-at-rest-exemption-fixture.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/examples/v2-wave2-rp4-at-rest-exemption-fixture.py) verified:
     - The illustrative fake secret is correctly flagged by standard scanning (lines 92–94).
     - Identical content placed at an unregistered path (lines 110–114) is correctly flagged.
     - Modifying the content of an exempted path (lines 116–122) results in the file being flagged.
     - Direct `scan_text_for_secrets` calls and unregistered paths (lines 124–135) ignore the registry and flag content.
     - Missing registry handling resolves to an empty dict and standard scanning behavior (lines 137–145).

### Deviations
No deviations from the alignment charter or code specifications were detected during this review.

## Verdict

Approve
