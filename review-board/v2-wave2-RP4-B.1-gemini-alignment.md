---
phase: B.1
role: alignment
family: gemini
deliverable_id: v2-wave2-rp4
status: completed
evidence_mode: static-inspection
---

# Board A+D (RP-4) Alignment Review — design-vs-charters

This review evaluates the B.1 design alignment of the **RP-4** (Wave 2) deliverable ([manifest/v2-wave2-RP4.yaml](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/manifest/v2-wave2-RP4.yaml)) against the Board A (run-state) and Board D (cache) charters, verifying constraints and safety invariants under static-inspection evidence rules.

## Constraint Verification

The table below outlines each architectural and behavioral constraint established by the charters and design notes, referencing the specific files, lines, and authorities checked via static inspection of the codebase.

| Constraint / Invariant | Authority | Static Inspection & Implementation Verification | Status |
| :--- | :--- | :--- | :--- |
| **1. Same Detector Reuse (Additive Detection)** | Board A & Board D Charters; Design §2.1 | [scan_text_for_secrets](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L981) has been extended to call [_scan_secret_key_literals](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1553). This ensures the cache and run-state hygiene checks leverage the exact same detection engine as the route profile scan. Because it only appends detected secret findings to the `problems` list, this modification is additive by construction; it can never mask or suppress an existing finding. | **Conform** |
| **2. Key-Literal Single Source of Truth** | Board A & Board D; Design §2.1 & §2.2 | The profile Pass-1 KV-literal scan is extracted into a shared helper function, [_scan_secret_key_literals](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1553), which is invoked from both [scan_route_profile](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1612) (line 1680) and [scan_text_for_secrets](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1051). Exclusions for non-secret lookup keys (`cache_key`, `public_key`, `routing_key`, etc.) are preserved in `NON_SECRET_NAME_EXACT` (lines 57–72) to prevent false positives. | **Conform** |
| **3. Comment-Key & Zero-Width Coverage** | Board A Charter; Design §2.1 | Leading boundary of [PROFILE_KV_RE](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L253) updated to `(?:^|[\s,{[#])` to detect no-space `#api_key:` residuals. The trailing query value match anchors to `\s*[:=]\s*(\S.*?)`, which ensures a `vault://…#api_key` fragment stays clean (lacking `:`/`=` value tail). The helper [_strip_zero_width](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L93) drops formatting characters (`Cf` category code points and zero-width chars) to neutralize key-name obfuscation. | **Conform** |
| **4. Core Byte-Stability & Trust Isolation** | Board A Charter; Design §1 & §2.3 | Static verification confirms [scripts/_lib/route_trust.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_trust.py) and [scripts/_lib/run_state_store.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/run_state_store.py) are byte-unchanged relative to `origin/main`. Route hygiene logic is entirely decoupled from the trust-tier derivation predicate. Run-state verification script `verify-run-state.sh` remains unmodified. | **Conform** |
| **5. cli-probe.sh Process-Group Bounding** | Defect #109 (Board D execution); Design §3 | [scripts/cli-probe.sh](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/cli-probe.sh) has been hardened under fallback timeout scenarios. When the perl primary is absent, the fallback path checks for `_PROBE_HAS_SETSID` (lines 163-166) and runs the target command as a process group leader (line 334). A cleanup routine propagates signals (`TERM` followed by a timed-wait loop, escalating to `KILL`) to the entire process group (lines 342–350), terminating orphan descendants. | **Conform** |
| **6. EH-3 Depth-Audit Pins** | EH-3 Charter; Design §4 | Regression checks are pinned via [examples/v2-wave2-rp4-eh3-depth-audit-fixture.py](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/examples/v2-wave2-rp4-eh3-depth-audit-fixture.py) covering entropy splits, fake data-URI/SRI bypass attempts, URL query-string scanning, and provider-token adversarial false-negatives. | **Conform** |

---

## Verdict

Approve
