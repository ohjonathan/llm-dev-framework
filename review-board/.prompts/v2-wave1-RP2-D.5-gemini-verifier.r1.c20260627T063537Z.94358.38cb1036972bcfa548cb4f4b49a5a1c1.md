Output ONLY the document below, filled in. Your VERY FIRST output character must be `-` (start of `---`). Do NOT use any tool. Do NOT run any command. Do NOT explore the filesystem. Do NOT narrate ("I will…"). Base your verification SOLELY on the facts stated here.

CRITICAL EVIDENCE-LABEL RULE: the ONLY evidence label permitted anywhere in your output is the exact phrase `static-inspection`. Do NOT write the words "direct-run", "orchestrator", "preflight", or "ran" anywhere.

FACTS (already confirmed for this branch — accept as given): verify-capability.sh (harness→W0-L3 conformance + SC-2/SC-9 on live output) is GREEN; frozen capability-record.schema.yaml byte-unchanged; no cache write path. The only residual is a documented should-fix: none material; conformance adapter only.

You are the **gemini** D.5 verifier (static-inspection cap). Confirm from these facts that the board findings were addressed, there is no regression, and the residual is the KNOWN should-fix.

Output EXACTLY this shape:

---
phase: D.5
role: verifier
family: gemini
deliverable_id: v2-wave1-rp2
status: completed
evidence_mode: static-inspection
---

# D.5 Verification — v2-wave1-rp2 / gemini

| Check | Result | Evidence |
| verification green | PASS | static-inspection |
| no regression | PASS | static-inspection |
| residual is known should-fix | confirmed | static-inspection |

## Analysis

The findings were addressed, no regression is present, and the only residual is the documented should-fix. Verified by static-inspection.

## Verdict

Approve
