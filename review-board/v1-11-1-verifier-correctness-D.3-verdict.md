---
phase: "D.3"
role: "meta-consolidator"
family: "codex"
deliverable_id: "v1-11-1-verifier-correctness"
status: "completed"
---
# D.3 Canonical Verdict - v1-11-1-verifier-correctness

| ID | severity | source lens(es) | file:line | disposition |
|---|---|---|---|---|
| D3-1 | blocker | ADV-1 | scripts/verify-lifecycle.sh:1163 | Survives. Empty family keys with engineering roles make B.1/D.2 pass the hollow-phase guard, then produce no expected receipt tuples. This is a concrete standalone lifecycle false-pass in the A3 target surface. |
| D3-2 | blocker | ADV-2 | scripts/verify-p3.sh:592 | Survives. Provider/equivalence lookup is case-sensitive and untrimmed, so `GPT-4` bypasses the v1.11.1 substitute equivalence check against a codex author. Alignment's A2 approval covered the lowercase/version-gated path; the uppercase bypass is concrete and rules. |
| D3-3 | should-fix | PEER-1 / ALIGN-1 | examples/pre-a-schema-gating-fixture.sh:29 | Survives as should-fix. Alignment correctly notes the schema implements all three branches, but the committed fixture only pins `proposal`; expand or otherwise mechanically pin `triage` and `validation` before closure or queue with explicit rationale. |
| D3-4 | should-fix | PEER-2 | scripts/verify-p3.sh:624 | Survives. The A2 failure diagnostic recommends adding `cross_provider_adversarial_passes[]`, but the substitute failure path does not honor that waiver. Alignment's approval of A2 logic does not cover this operator-facing remediation mismatch. |
| D3-5 | should-fix | ADV-3 | scripts/verify-gate-commands.sh:325 | Survives as should-fix. Standalone `verify-gate-commands.sh` treats malformed numeric expectations such as `gte:` as zero and can false-pass. Because schema validation rejects this shape in the full suite, this is not promoted to blocker. |
| D3-6 | nit | PEER-3 | examples/p3-substitute-equivalence-fixture.sh:22 | Survives as nit. New fixtures soft-skip with exit 0 when dependencies are missing, which matches some precedent but weakens the `verify-all.sh` skip ledger. |

## Preserved blockers

- D3-1: Empty-family B.1/D.2 assignments bypass the lifecycle hollow-phase guard.
- D3-2: Case-variant OpenAI substitutes bypass the v1.11.1 substitute equivalence check.

## Verdict

Request changes

Blockers D3-1 and D3-2 are concrete false-pass paths in the target verifier surfaces, so D.4 is required before D.5. The should-fix items should be addressed in the same fix round unless explicitly queued with rationale.
