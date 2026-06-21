---
id: log_20260621_opencode-artifact-path-dogfood-fix
type: log
status: complete
event_type: s4b-opencode-artifact-path-dogfood-fix
source: cli
branch: codex/opencode-artifact-path-dogfood-fix
created: 2026-06-21
---

# S4b OpenCode Artifact-Path Dogfood Fix (F38)

## Goal
Recover the verdict OpenCode actually produces when, as an agentic CLI, it
writes its review to a sibling file (e.g. `<dispatch-id>.review.md`) under the
adopter root instead of the exact `--artifact-path`, and streams only
write-chatter to stdout. Before this fix the expected artifact was missing and
`dispatch-family-review.sh` classified the live GLM/Neuralwatt/OpenCode dogfood
dispatch as `malformed-output` despite a valid verdict existing — not an API
key, base URL, or OpenCode install problem.

## Findings
- The existing F36 recovery promotes verdict-shaped **stdout**; it never fires
  here because OpenCode's stdout is write-chatter, not a verdict. The gap is the
  sibling **file** OpenCode wrote.
- OpenCode runs with `cd "$repo_root"` / `--dir "$repo_root"`, so the sibling
  lands under the adopter root.
- The verifier's R30-B cross-check already requires OpenCode (`glm`/`qwen`)
  results to carry a wrapper-capture `artifact_source`, so a new source value
  had to be admitted there.
- A latent strict-P3 leak: the `--append-receipt` gate had no OpenCode
  exclusion, so a completed advisory route could append a strict-P3 lifecycle
  receipt for `self-asserted-router` evidence.
- Adopter-root containment rejects an adopter nested inside the framework
  checkout, and the redaction high-entropy heuristic flags long path tokens;
  both shaped the fixture/live-probe design (external adopter roots, short
  adopter-relative paths).

## Key Decisions
- Added feature **F38** (OpenCode advisory written-file promotion), gated on
  `opencode_advisory_route==1` (covers both `glm` and `qwen` advisory families,
  consistent with every existing OpenCode gate and the broader F36 precedent;
  safety rests on the validation gates that apply identically to both).
- Promotion is fail-closed and validated in a single Python pass (no TOCTOU):
  deterministic candidate discovery (explicit stdout/stderr write-messages, then
  a bounded set at the adopter root and the expected artifact's directory),
  verdict-shape, adopter-root containment, no-follow symlink walk, frontmatter↔
  intent family/role parity, and secret redaction. The validated bytes are the
  promoted bytes; the original sibling is preserved (copy).
- New receipt provenance: `artifact_source: opencode_written_file_promoted`,
  `opencode_promoted_artifact_path`, `opencode_promoted_artifact_sha256`.
- Verifier admits the new capture source in R30-B and independently re-asserts
  the route, well-formed provenance sha256, adopter-root containment, and on-disk
  verdict-shape; rejects forged provenance and provenance without the source.
- After a recommendation-only adversarial board (Claude-only; cross-provider
  CLIs unavailable) confirmed five of seven hard invariants closed and flagged
  two: added a **freshness gate** (candidate mtime ≥ dispatch start — a stale
  leftover sibling from an id-reusing re-dispatch is never promoted) and a
  **destination-side parent-symlink re-walk** (the agentic CLI has adopter-root
  write access after dispatch-start path validation, so re-walk dest components
  no-follow before write/delete). The whole F38 helper is wrapped to fail closed
  (no promotion) on any unexpected error rather than crash under `set -euo
  pipefail`.
- Hardened the `--append-receipt` gate to refuse OpenCode advisory routes
  (closes the latent strict-P3 leak; strict-P3 eligibility itself is unchanged).
- Live probe now covers the `glm`/`glm-5.2` dogfood target alongside `qwen`,
  uses an external adopter root with short paths, still skips cleanly without
  Neuralwatt env, and still fails closed on auth/404/429/5xx/timeout/malformed.

## Validation
- `model-routing-opencode-fixture.py` extended: happy (write-message + bounded
  set), real dogfood tuple, qwen, direct-write (worker_file), stdout→F36
  regression, content rejections (non-verdict, secret leak, frontmatter
  mismatch), path rejections (outside-root, traversal, symlink-escape), and five
  verifier forgery rejections — all pass.
- Captured local reproduction (Neuralwatt unavailable): a PATH-injected stub
  `opencode` writing a sibling verdict drives the live probe to PASS for both
  `glm` (glm-5.2) and `qwen`, promoted via F38.
- `bash -n` clean on touched scripts; redaction and contract-gates fixtures and
  the full `verify-all.sh` suite pass.

## Next Steps
- Open a draft PR `[codex] Handle OpenCode dogfood artifact paths` (do not
  merge); run the recommendation-only review board on the dispatcher/verifier
  change.
- When Neuralwatt env + OpenCode are available, run the live probe for real
  end-to-end GLM/Neuralwatt dogfood evidence.
