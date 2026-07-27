---
phase: D.5
role: verifier
family: codex
deliverable_id: wave-1-dispatch-controls
status: completed
---

# D.5 Verifier Review — wave-1-dispatch-controls (#228, #246)

1. The governing-manifest correction fails closed before binary resolution. A manifestless B.1 review dispatch exited 64 with `CB-GATE=no-governing-manifest`; neither probe/provider marker nor receipt appeared. A non-enum phase also exited 64 before any marker or receipt (the earlier phase validator reports the invalid phase rather than the gate's reason). An empty phase plus receipt exited 64 because receipt append requires a phase. A nonexistent manifest and a mode-000 unreadable manifest both exited 3 before markers or receipt. `--append-receipt` without `--phase` exited 64. Thus the non-enum wording is slightly overstated, but there is no spend escape.

2. `bash examples/circuit-breaker-bound-fixture.sh` passed all assertions. Case 15 refused the manifestless review invocation without either marker or a receipt; 15b's governed control exited 0 and reached both the local probe and provider path. Replacing `scripts/dispatch-family-review.sh` with `b1aa367` made the mutation fail and reproduced all five named case-15 failures: no refusal, provider reached, local binary executed, receipt written, and local-probe marker present. The run also exposed two expected assertions introduced outside that five-item list (the earlier blocked-seat probe-order check and the new `CB-GATE=not-applicable` label), so the packet's literal “exactly five” description is imprecise but its non-vacuity claim is sound. The wrapper was restored byte-identically; its SHA-256 was `8c3f5f6debfb337c8b63f6a7e7090e38053d98c1d8171ed4d0faaf5165e12521`.

3. `examples/cb-gate-within-budget.yaml` contains one live unresolved B.1 round at 1/3 cycles and 1/6 attempts, and the shared helpers pass its path to review dispatches. I mutated its review-cycle budget from 3 to 1 and ran `python3 examples/model-routing-opencode-fixture.py`: the run failed because gated dispatch result artifacts were not produced, demonstrating that the named history is evaluated rather than treated as a label or empty stub. I then restored the manifest byte-for-byte.

4. I found no third door around `NON-REVIEW-DISPATCH`. A receipt append requires a nonempty phase; any valid phase-bearing review invocation requires a governing manifest; and an invocation lacking both fields emits `CB-GATE=not-applicable` but cannot write a lifecycle receipt. Cases 15c/15d passed.

5. The gate at `scripts/dispatch-family-review.sh:1701-1744` precedes CLI binary resolution at line 1746, so provider version/help/auth/signature probes and the round trip are downstream. The dual-marker blocked/control cases prove ordering. The disclosed unvalidated-lens consequence does not permit spend: later intent validation blocks a mismatch, while the always-scoped treadmill bound covers rotation.

6. #246 cannot reasonably be read as closed. `manifests/wave-1-dispatch-controls-review-packet.yaml:237-251` says “OPEN — UNCHANGED AND NOT UPGRADED,” says steps i-iv are `UNIMPLEMENTED`, and characterizes the two-phase binding as requirements rather than shipped behavior. Lines 260 onward retain tamper-evidence, anchored-time, unsigned-attribution, and parent-window limitations as pre-certification blockers with an explicit prohibition on representing the artifacts as tamper-evident proof.

7. Direct ruling: the manifest-dishonesty boundary is acceptable for this advisory, provider-limited, non-strict-P3 lane because it is explicit, carried forward, and certification remains held. It is not acceptable as the final control for a later strict-P3 certification wave governing this deliverable. Before certification, the named governing manifest must be bound to this deliverable and its durable review history with integrity/provenance checks strong enough to reject an empty, substituted, truncated, or fabricated history. The current fix closes silent omission; it does not establish trustworthy history.

8. The `scripts/verify-dispatch-wave.sh` header now resolves the follow-up ambiguity: phase 1 seat digests omit batch ID but bind target commit, worktree/adopter-root identity, and freshness; phase 2 has the parent allocate the batch ID and children attest it in receipts. This remains clearly prospective under open #246. I found no change suggesting the existing three-branch receipt-binding guard masks the new single-branch gate.

No remaining P1 or P2 blocks approval under the declared advisory posture. The manifest-integrity boundary is a recorded pre-certification blocker, not an approval of strict-P3 certification.

## Verdict

Approve
