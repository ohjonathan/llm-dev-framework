---
phase: D.5
role: verifier
family: codex
deliverable_id: v2-wave2-rp4
status: completed
---

# D.5 Verifier — G1 delta (RP-4 at-rest redaction exemption)

| Check | Evidence (qualitative — NO hashes/paths) | Result |
|---|---|---|
| Arbiters green over the fix | Direct lifecycle run did not reach `strict_p3_review_complete`; it stayed pending because D.5 verifier receipts are still absent. D.6 structural rows passed, but strict-P3 delegation failed for the same lifecycle reason. | Not satisfied |
| G1 negative fixture fail-closes | At-rest fixture passed: non-exempt path flags, edited exempt content flags, and capture-time scanning ignores the registry. | Satisfied |
| Credential-free verify-all | Full suite was clean except the expected operator-local Neuralwatt live probe. No route-redaction violations remained in the historical bundle sweep. | Satisfied |
| D.2 delta board | The three active D.2 G1 artifacts all conclude Approve. They confirm at-rest-only scope, void-on-edit behavior, exact nine-file pinning, and byte-unchanged `scan_text_for_secrets`. | Satisfied |

## Verdict

Request changes

The G1 delta itself is sound on the narrow evidence: the exemption is at-rest-only, hash-pinned, void on edit, and does not weaken capture-time detection. The blocker is certification state, not G1 mechanics: strict-P3 is not re-certified until the pending D.5 verifier receipts are present and the lifecycle/D.6 arbiters turn green.
