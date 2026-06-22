---
id: log_20260621_opencode-output-location-contract
type: log
status: complete
event_type: s4b-opencode-output-location-contract
source: cli
branch: codex/opencode-artifact-path-dogfood-fix
created: 2026-06-21
---

# S4b OpenCode Output-Location Contract

## Goal
Make the real OpenCode 1.17.9 + Neuralwatt + GLM-5.2 live probe pass reliably. A
new live failure (distinct from the fenced-stdout one) showed OpenCode exiting 0
and writing the verdict to its own temp scratch dir — `Created
/var/.../T/opencode/review.md` — outside the adopter root, leaving the expected
artifact missing. F38 correctly refused to promote it (containment fail-closed) →
`status: failed`, `malformed-output`.

## Findings
- `opencode agent list` shows the default `build` agent is permitted to write to
  `$TMPDIR/opencode/*` (`external_directory … → allow`). With an unbound prompt
  ("Return only a minimal markdown review artifact…"), GLM used the Write tool
  and dropped the file in OpenCode's temp scratch dir.
- `opencode run` has `--agent` and `--format default|json` but no `--output`
  flag. The read-only `plan` agent would force stdout but its planning system
  prompt risks producing a plan rather than a review verdict — so keep the
  review-capable `build` agent and bind the path via the prompt.
- The probe owns its whole prompt and declares no `prompt_inputs`, so binding the
  output path in the probe prompt is provenance-safe and skips the R13
  blind-review byte-coverage gate. Dispatcher-level prompt injection would break
  blind-review for `prompt_inputs` dispatches, and denying OpenCode's
  `external_directory` globally would break its own session writes — both
  rejected.
- The S2 route file-scan scans the prompt; an absolute temp path would trip the
  redaction high-entropy scanner, so the prompt uses the short relative path
  `arel(artifact)` (< the 32-char high-entropy threshold), which also equals the
  `--artifact-path` the dispatcher passes.

## Key Decisions
- The live probe prompt now explicitly instructs OpenCode to write the COMPLETE
  review artifact to the exact relative artifact path under `--dir`, to create no
  other files, and to use no temporary/scratch/system directory. A compliant
  write lands at the expected path → `artifact_source: worker_file`; stdout → F36
  `raw_transcript_promoted`; adopter-contained sibling → F38
  `opencode_written_file_promoted`; any outside-root write fails closed.
- Containment is unchanged — outside-root temp files are never promoted.

## Validation
- New fixture `run_opencode_temp_escape` faithfully reproduces the real failure
  (stub writes a valid verdict outside the adopter root and announces it on
  stdout/stderr) and asserts the framework refuses it (`status: failed`,
  `malformed-output`, no promotion). `run_f38_worker_file` covers the compliant
  `worker_file` outcome. Fenced-stdout and F38 sibling cases still pass.
- Local: `bash -n`, all example fixtures, `verify-family-dispatch --allow-pending`,
  and full `verify-all.sh` pass.

## Next Steps
- The real GLM live probe needs the operator's Neuralwatt credentials (absent in
  the agent subshell). Operator runs:
  `PATH="$HOME/.opencode/bin:$PATH" NEURALWATT_PROBE_FAMILY=glm python3 examples/model-routing-neuralwatt-opencode-live-probe.py`.
  If OpenCode still escapes to temp, the probe fails clearly and the PR must not
  claim live success.
