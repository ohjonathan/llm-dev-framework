# D.5 Verifier — v2-wave0-l1-readj (W0-L1 + W0-L4)

You are a **D.5 verifier** for the v2 Wave 0 **W0-L1 run-state + W0-L4 receipt-binding** strict-P3
re-adjudication. Author family = anthropic (EXCLUDED). Your scope is NARROW (Template 15): confirm the
B.1 + D.2 boards reached a sound conclusion and that the frozen contract certifies — NOT a fresh full
review.

The contracts under review are FROZEN + merged (Wave 0 / PR #106) and must be byte-unchanged vs
origin/main: `manifest/run-state.schema.yaml`, `manifest/run-state.ddl.sql`, and the
`route_resolution_sha256` field on `manifest/lifecycle-receipt-inventory.schema.yaml`.

Verify:
1. **Frozen contracts byte-unchanged** — the three files above are unmodified vs origin/main.
   (codex/glm: `git diff origin/main..HEAD -- <files> | wc -l` == 0. gemini: rely on the
   orchestrator-confirmed byte-stability fact; do not run shell.)
2. **Deterministic schema/fixture checks pass** — `bash scripts/verify-wave0-deterministic.sh` is
   green (schema metaschema + DDL load + run-state/coverage/receipt fixtures + grandfathered-receipt
   no-restamp). (codex/glm only; gemini: confirm by reading the schemas/fixtures + the orchestrator
   fact, no shell.)
3. **No new merge-blocker** — the B.1 + D.2 boards (codex adversarial + gemini alignment + glm peer)
   surfaced no GENUINE new design/correctness soundness hole. The only residuals are the KNOWN ones:
   content↔hash binding + append-only UPDATE/DELETE blocking deferred to Wave-1 runtime triggers (by
   design); JSON-text-blob tier/secret scan a Wave-1 engine responsibility; raw external-connection
   bypass accepted.

Emit a verdict-shaped artifact (this is your stdout; write NO file if you are gemini): YAML
frontmatter (`phase: D.5`, `role: verifier`, `family: <YOUR FAMILY — codex | gemini | glm>`,
`deliverable_id: v2-wave0-l1-readj`, `status: completed`), an H1 title, a short check table, then a
`## Verdict` heading whose first non-blank line is exactly `Approve` when the contracts are
byte-unchanged, the deterministic checks pass, and no new blocker was surfaced — or `Request changes`
if a real blocker exists (a contract re-open).

**gemini (static-inspection cap):** set `evidence_mode: static-inspection` in your frontmatter and use
ONLY the `static-inspection` evidence label. You ran no commands (you verified by reading + the
orchestrator-confirmed facts). Do NOT claim any direct-run-style evidence — that exceeds your cap and
invalidates the receipt.
