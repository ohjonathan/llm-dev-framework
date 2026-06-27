# Board B — ADVERSARIAL review — V2-C2 coverage_complete D.6 gate (#86)

You are the adversarial reviewer for the v2 Wave 1 **C2 additive `coverage_complete` D.6 gate** (issue #86). Author family = anthropic (excluded). The deliverable is in THIS worktree — read AND run the actual code:
- `scripts/verify-d6-gate.sh` — the gate; C2 added an ADDITIVE `coverage_complete` conjunct (D.6 strict closure = `strict_p3_core AND coverage_complete`)
- `examples/v2-c2-coverage-gate-fixture.sh` — SC-3 drift/clean coverage fixture (run it)
- `examples/v2-c2-falsifier-b-strict-core-fixture.sh` — the Falsifier-B harness (run it)
- `examples/v2-c2-coverage-manifest-*.yaml` — drift / absent-fields / sha-ack-override fixtures
- FROZEN contract (must be byte-unchanged): `manifest/coverage-manifest.schema.yaml`
- Spec: `docs/v2/specs/v2-wave0-l2-coverage-state-contract-spec.md` (§3 closure formula, §3.2 absent⇒false, §4 diff-quiet, §6 sha-ack override, §7.2 tree-identity); proposal §13 SC-3 / Falsifier B.

**Board B charter — the CENTRAL guardrail (attack it):**
1. **Falsifier B — coverage_complete may ONLY ADD strictness, NEVER relax `strict_p3_core`.** Prove or break: is the `strict_p3_core` accept/reject SET byte-identical with vs without the C2 change, over a corpus? Try to find ANY input where C2 makes `strict_p3_core` ACCEPT something the pre-C2 gate REJECTED (or vice-versa). Assert on `strict_p3_core` ALONE (overall D.6 is EXPECTED to diverge on a drift fixture — that's added strictness on the coverage face, allowed).
2. **SC-3 drift:** does a coverage manifest whose governed-code tree differs from HEAD make `verify-d6-gate.sh --strict-p3` exit NON-ZERO (closure denied)? Try to sneak a stale/drifted tree past the gate.
3. **Tree-identity (§7.2):** can you pass a COMMIT SHA where a TREE digest is expected (the gate must reject non-tree objects)? Can you forge `reviewed_tree_digest` / `review_scope_digest`?
4. **Absent / override fail-closed:** absent coverage fields must be treated as false (§3.2); an `sha_ack_override` must force `coverage_complete: false` (§6). Try to get coverage_complete:true with missing/overridden fields.
5. **Does C2 touch `strict_p3_core` meaning, the evidence-class validation, or anything beyond the additive coverage conjunct?** Any change to strict_p3_core accept/reject is a blocker.

Verify by RUNNING the fixtures + crafting your own inputs. A blocker MUST include a concrete reproduction (command + observed-vs-expected). Hypotheses without reproduction are should-fix.

Emit a verdict-shaped artifact: YAML frontmatter (phase: D.2, role: adversarial, family: codex, deliverable_id: v2-wave1-c2, status: completed), an H1 title, then a `## Verdict` heading whose first non-blank line is exactly one of: Approve | Request changes | Reject | Concur.
