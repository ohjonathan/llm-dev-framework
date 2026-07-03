---
phase: D.3
role: consolidator
family: claude-fable
deliverable_id: i143-sha-binding
status: completed
consolidation_mode: fast-path
---

# D.3 Canonical Verdict - i143-sha-binding

Strict-P3 board for issue #143: enforce `SHA_RE` shape on the same-capture `prompt_sha256` / `artifact_sha256` bindings in `scripts/_lib/route_attestation.py` (strictness-tightening only) and pin the fix plus the EH2-B1-001 sidecar-content negative in `examples/route-attestation-profile-fixture.py`. Reviewer author family `anthropic` (claude-fable) is excluded from review; the board uses codex, gemini via AGY, and attested GLM via OpenCode/NeuralWatt.

## Board outcome

| Phase | codex | gemini | glm |
|---|---|---|---|
| B.1 | Approve | Approve | Approve |
| D.2 | Approve | Approve | Approve |

## D.4 closure (two rounds)

D.2 required two D.4 fix rounds, both triggered by legitimate codex adversarial findings in the same defect class as #143 (a non-hash value accepted by the same-capture binding). gemini and glm approved in every round.

- **Round 1 → 2:** the initial fix applied `SHA_RE` to the `_text()`-normalized binding value, so an unquoted numeric YAML scalar (`prompt_sha256: 1111_…`) that PyYAML parses as an `int` was stringified to 64 digits and matched. Fix: a type-strict `_sha_shaped(value)` helper that matches the **raw** value and requires `isinstance(value, str)`, rejecting non-`str` coercions. Round-1 D.2 artifacts preserved as `.r1.md`.
- **Round 2 → 3:** `_sha_shaped` used `SHA_RE.match(value)`; because `SHA_RE` ends in `$`, `re.match` accepts a value with a single trailing newline (`<64-hex>\n`), which `_same_hash`/`_text` then strip. Fix: `_sha_shaped` uses `SHA_RE.fullmatch(value)`, requiring the whole raw string to match — rejecting trailing newline, surrounding/embedded whitespace, over-length, and double-prefixed values. Round-2 D.2 artifacts preserved as `.r2.md`.

The final (round-3) D.2 codex adversarial pass returned "No findings"; all three reviewers approve the twice-fixed module. The D.4 fix is captured in `review-board/i143-sha-binding-D.4-fix-summary.md`.

## Scope

The tracked diff versus `origin/main` is confined to `scripts/_lib/route_attestation.py` (binding-loop shape enforcement only) and `examples/route-attestation-profile-fixture.py` (additive pins only). `scripts/_lib/route_trust.py` is byte-unchanged; no schema, contract, or historical-receipt edits. Every change is strictness-tightening — only new rejections are added; no previously-accepted well-formed record is now rejected, and the `sha256:`-prefixed vs bare equivalence is preserved and pinned.

## Preserved blockers

None.

## Verdict

Approve
