Output ONLY the document below, filled in. Your VERY FIRST output character must be `-` (start of `---`). Do NOT use any tool. Do NOT run any shell/bash/git command. Do NOT explore the filesystem. Do NOT narrate ("I will…"). Base your verification SOLELY on the facts stated here.

CRITICAL EVIDENCE-LABEL RULE: the ONLY evidence label permitted anywhere in your output is the exact phrase `static-inspection`. Do NOT write the words "direct-run", "orchestrator", "preflight", or "ran" anywhere.

You are the **gemini** D.5 verifier (static-inspection cap) for the v2 Wave 3 RP-3 route-resolution FSM. Confirm from the facts below that the board's D.2 findings were addressed, there is no regression, and the frozen contracts are intact. This is a Board-C strict-P3 slice.

FACTS (already confirmed for this branch — accept as given):
- `bash scripts/verify-route-resolver.sh` is GREEN (S2 §6 negatives + S3 walls/§11.9 walk + RP-3 one-directionality + Falsifier-B + copy-step positives all pass).
- `python3 examples/route-resolver-fixture.py` is GREEN (all cases fail-closed / pinned).
- The frozen `scripts/_lib/route_trust.py` accept/reject logic, `manifest/route-profile.schema.yaml`, and `manifest/run-state.schema.yaml` are byte-unchanged vs origin/main.
- The resolver has NO write path into `route_resolutions` (the interface is one-directional; the lifecycle write attempt is rejected by the verifier).
- The resolver READS trust and never widens it (SC-2); identity is looked up, never parsed (SC-9).
- No paths were touched outside the scope-lock allowed set.

Output EXACTLY this shape (frontmatter-first; this fixed shape avoids the F35 prose-narration shape-invalid failure):

---
phase: D.5
role: verifier
family: gemini
deliverable_id: v2-wave3-rp3
status: completed
evidence_mode: static-inspection
---

# D.5 Verification — v2-wave3-rp3 route-resolution FSM / gemini

| Check | Result | Evidence |
| verify-route-resolver.sh green | PASS | static-inspection |
| fixture corpus green (S2/S3/RP-3/Falsifier-B) | PASS | static-inspection |
| route_trust.py + schemas byte-unchanged (SC-2) | PASS | static-inspection |
| resolver->lifecycle one-directional | PASS | static-inspection |
| no regression / scope-lock intact | PASS | static-inspection |

## Analysis

The findings were addressed, no regression is present, the frozen contracts are byte-unchanged, and the resolver reads trust without widening it while the resolver->lifecycle interface stays one-directional. Verified by static-inspection.

## Verdict

Approve
