---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave2-rp4
status: completed
evidence_mode: static-inspection
---

# Board A+D (RP-4) Alignment Review — code correctness vs charters

This document reviews the implementation of the v2 Wave 2 **RP-4** cache/run-state secret-hygiene diff (D.2 code-correctness lens) against the Board A (run-state) and Board D (cache) charters. The verification is conducted solely via static inspection of the codebase.

## Alignment Verification Table

| Charter / Lens Requirement | Lens Authority | File & Line Citations | Verification Status / Finding |
| :--- | :--- | :--- | :--- |
| **Comment-key coverage** | Board A & D | [route_redaction.py:289-304](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L289-L304) | **Aligned.** `PROFILE_KV_RE` defines the leading boundary to include quotes/spaces before `#?` (e.g. `(?:^\|[\s,{[\"'])#?`), allowing the capturing of no-space `#api_key: <literal>` comment keys. It prevents false-positives on URL fragments like `vault://...#api_key` because the character before `#` is not in the boundary class. |
| **Zero-width de-obfuscation** | Board A & D | [route_redaction.py:120-147](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L120-L147)<br>[route_redaction.py:1036](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1036)<br>[route_redaction.py:1518](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1518)<br>[route_redaction.py:1625](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1625) | **Aligned.** `_strip_zero_width` filters out invisible format characters (`Cf` category, zero-width space characters, and extra default ignorable code points). It is correctly invoked at the entry of `scan_text_for_secrets`, per-line in `_scan_secret_key_literals`, and in `_is_profile_secret_key`. |
| **Additivity** | Board D / D.2 Code Correctness | [route_redaction.py:1596-1652](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1596-L1652) | **Aligned.** The shared `_scan_secret_key_literals` function is the single source of truth used by both `scan_route_profile` and `scan_text_for_secrets` (called during serialization scans). It only appends new findings (`problems.extend(...)`) without suppressing or altering existing rules. |
| **No false positives** | Board D / D.2 Code Correctness | [route_redaction.py:57-72](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L57-L72)<br>[route_redaction.py:239-241](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L239-L241)<br>[route_redaction.py:508-509](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L508-L509)<br>[route_redaction.py:1236-1258](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1236-L1258) | **Aligned.** Repetitive non-secret key names (`cache_key`, `public_key`, `routing_key`, `primary_key`) are explicitly excluded. Safe URL patterns, environment variable indirections (`PROFILE_ENV_REF_RE`), and explicit redaction markers (`POSITIVE_REDACTION_MARKERS`) are checked and bypass matching. |
| **Process-group kill fallback** | Board A & D / D.2 Code Correctness | [cli-probe.sh:163-173](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/cli-probe.sh#L163-L173)<br>[cli-probe.sh:312-385](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/cli-probe.sh#L312-L385) | **Aligned.** When `perl` is missing, the fallback implementation utilizes `setsid` (if available) to spawn the monitored command as a new process-group leader. It performs a full group termination (TERM → grace → KILL). It degrades to direct-child `timeout -k` only when both `perl` and `setsid` are absent. |
| **C1 backwards compatibility** | Board A | [route_redaction.py:977](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L977)<br>[route_redaction.py:1024](file:///Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py#L1024) | **Aligned.** The signatures and semantics of `scan_text_for_secrets` and `validate_structured_redaction` are fully backward-compatible, requiring no structural modifications to `run_state_store.py`. |

---

## Detailed Alignment Analysis

### 1. Comment-Key Coverage
The `PROFILE_KV_RE` regular expression correctly handles no-space comment key indicators by matching `#?` directly prefixing the key name inside the boundary checker. The character class `(?:^|[\s,{[\"'])` guarantees that a preceding letter (e.g. at the end of a URL path prefix or fragment before a `#`) prevents matching, avoiding false positives on fragments like `vault://path#api_key`.

### 2. Zero-Width De-obfuscation
De-obfuscation is successfully unified inside `_strip_zero_width`, which leverages the `unicodedata` library to look up the `Cf` character class and combines this with the manual lists `_ZERO_WIDTH_CHARS` and `_DEFAULT_IGNORABLE_EXTRA` (covering default-ignorable extras like U+034F Combining Grapheme Joiner, Mongolian free variation selectors, and plane-14 tags). The function is applied before scanning, ensuring that obfuscated tokens normalize back to standard text and trigger matching correctly.

### 3. Additivity of Key Scanning
By extracting `_scan_secret_key_literals` as a shared helper, the scan logic for detecting secret key literals is applied identically over route profile files and the serialized content scans during state preservation. It acts as an additional validation layer and cannot lower the detection threshold of high-entropy or token-shape rules.

### 4. Suppression of False Positives
The code explicitly excludes non-secret metadata keys (defined in `NON_SECRET_NAME_EXACT`) and skips flagging when values match the standard environment variable referencing formats (e.g., `${ENV_VAR}`). Legitimate digests, path formats, and public URLs are vetted using auxiliary checkers to ensure that normal repository files do not result in false-positive flags.

### 5. Process-Group Timeout Handling
The process-group signaling fallback inside `cli-probe.sh` addresses the "orphan-pipe" hang defect. Spawning the command via `setsid` ensures that child processes and their descendants are cleaned up together during timeouts, preventing backgrounded helpers from keeping the standard output pipes open and causing indefinite hangs.

### 6. C1 Integrity Enforcement
The signatures of `scan_text_for_secrets` and `validate_structured_redaction` retain their original structure and default arguments, meaning `run_state_store.py` remains completely byte-unchanged while inheriting all secret hygiene updates via the dependency import.

---

## Verdict

Approve
