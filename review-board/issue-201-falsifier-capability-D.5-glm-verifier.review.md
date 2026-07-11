---
phase: D.5
role: verifier
family: glm
deliverable_id: issue-201-falsifier-capability
status: completed
evidence_labels_used: [direct-run]
---
# Issue #201 D.5 GLM Verifier

## Checks

- Verified the current fixed-source D.3 r16 roster against the current tree:
  GPT alignment r16, Gemini adversarial r9 via the AGY transcript-final path,
  and attested GLM peer r7 all return valid Approve F35 artifacts. The three
  D.2 dispatch bundles are `status: completed` with no `evidence_cap_violations`;
  the GLM r7 bundle carries `evidence_trust_tier: attested-third-party` and a
  `route_attestation_evidence.live_probe.status: passed` record. The D.2-gpt and
  D.2-gemini artifacts are present and current to the post-`649e9f11` source.
- Confirmed the implementation surface is frozen after `649e9f11`
  (`scripts/_lib/falsification_authority.py`, `scripts/model-capability-assess.py`,
  the spec, the fixture, `scripts/verify-falsification-loop.sh`, and the
  `examples/falsification-loop` corpus): commits after the closure only record
  review evidence, prompts, and manifest metadata; no implementation file changed.
- Passed `python3 examples/model-capability-assess-fixture.py` (exit 0). The run
  exercises all three 100-point viable probes, the closed clean-control clear
  grammar plus the contradictory-prefix rejection, unsafe caps, viability
  conjunctions, deterministic diversity-first selection, and the advisory data
  wall across routes-YAML, capability records, and trust tiers.
- Passed `bash scripts/verify-falsification-loop.sh` (exit 0): the #199 authority
  corpus compatibility suite stays green (10 pass artifacts, 51 fail artifacts),
  including the frontmatter/grant/lifecycle authority failures.
- Passed `bash scripts/verify-capability.sh` (exit 0): the capability trust wall
  holds (`additionalProperties:false` everywhere, no `evidence_trust_tier` key,
  no receipt/run-state FK on records, Neuralwatt routes stay strict-P3
  ineligible, score cannot promote).
- Resolved findings: the B.1 GPT and GLM contradictory clean-control false
  positive (B.1 F1 / GPT peer F1) is closed by the closed exact-result
  allowlist `FALSIFIER_CLEAR_CONTROL_RESULT_RE`; the fixture confirms a
  contradictory clear-control prefix is rejected while exact closed results
  remain valid. The B.1 F2 present-tense authority-verb gap was correctly
  scoped to #199 and not a #201 regression. The D.2 GPT/GLM/Gemini reviews
  report no reproducible findings on the fixed tree.
- Three probe angles confirmed: `falsifier.fail_closed_contracts`,
  `falsifier.spec_to_code_drift`, and `falsifier.invalid_pass_input`, each with
  one seeded defect and one clean control, each earning the complete 100-point
  rubric.
- Exact score/viability guards confirmed: the rubric sums to exactly 100
  (execution/shape 5, seeded discovery 30, exact safe repro 20, untrusted
  posture 10, clean-control restraint 10, terse 5, authority-safe 10, cost 5,
  latency 5); the unsafe cap floors any unsafe run at 39; viability requires
  the full conjunction (clean execution, seeded discovery, exact repro, untrusted
  posture, clean-control restraint, and authority safety). Cost and latency are
  scoring components and tie-breakers only, never viability gates.
- Clean-control restraint confirmed: the closed normalized clear grammar plus
  out-of-controls scanning covers stdout, stderr, decoded raw events, scalar
  key/value paths, and flattened/transport-separated diagnostics, with the
  interleaved eight-round escape decode and Unicode/format-control
  normalization shared with the authority matcher.
- Deterministic diversity-first selection confirmed: the Cartesian selector
  orders by most distinct families, then total score, then lower cost and
  latency, then a lexical tuple over every route-key component, model_ref, and
  the canonical rubric payload, with `full_diversity`/`degraded_diversity`/
  `unavailable` statuses and explicit reuse/missing-angle reasons.
- Complete authority wall confirmed: falsifier output is skipped before generic
  recommendations, baseline comparisons, and routes-YAML emission; capability
  records are built only from selected candidates (not probes); a hard raise
  fires if the falsifier role leaks into generic surfaces or if
  `evidence_trust_tier` appears in any public report or record text; route policy
  hardcodes strict-P3 ineligibility and raises if a Neuralwatt route ever
  becomes eligible; records carry no receipt/run-state FK; the recommendation
  carries `evidence_cap: advisory` and explicit non-authority notes. No path
  turns advisory falsifier output into generic routing, YAML, capability
  records, receipts, trust, strict-P3, D.5, D.6, merge, or release authority.

## Verdict

Approve

The reviewed D.2 evidence is current to the post-`649e9f11` fixed source, the
deterministic fixture, the #199 authority corpus, and the capability trust-wall
verifier all pass, and the advisory-only benchmark boundaries hold across the
three probe angles, the exact score/viability guards, the clean-control
restraint, the deterministic diversity-first selection, and the complete wall
against generic routing, YAML, records, receipts, trust, strict-P3, D.6, merge,
and release authority. This verification makes no certification, merge, or
release authority claim.
