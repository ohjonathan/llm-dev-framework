---
id: log_20260621_opencode-fenced-stdout-fix
type: log
status: complete
event_type: s4b-opencode-fenced-stdout-fix
source: cli
branch: codex/opencode-artifact-path-dogfood-fix
created: 2026-06-21
---

# S4b OpenCode Fenced-Stdout Promotion Fix

## Goal
Make the real OpenCode 1.17.9 + Neuralwatt + GLM-5.2 live probe pass. The live
run revealed the F38 sibling-file work did not cover the actual behavior: real
OpenCode exited 0 and streamed a valid GLM verdict to **stdout wrapped in a
whole-artifact ` ```markdown ` code fence** — it did not write a sibling file.

## Findings
- F36 raw-stdout promotion classified with `strip-preamble`
  (`dispatch-family-review.sh:3438`). `strip_bounded_leading_preamble` refuses to
  strip a ` ``` ` fence (`verdict_shape.py:266-272`), so the fenced stdout was
  `shape_invalid` → F36 did not promote → F38 found no sibling →
  `malformed-output`. Real probe: `FAIL …[glm]: classified provider/tool failure
  malformed-output`.
- The exact fence-strip transform already existed as
  `classify_verdict_shape_file`'s `strip-gemini-fence` mode
  (`dispatch-family-review.sh:2786`), and a separate DC-19 normalization
  (`raw_stdout_normalized_path`) already de-fenced stdout — but ran after F36 and
  was metadata-only.
- The verifier tolerates fence-stripped promoted bytes: no `raw==artifact` hash
  check, `raw_transcript_promoted` is not re-shape-checked, and `recovery_caveat`
  has no allowlist.

## Key Decisions
- For the OpenCode advisory route only, F36 now classifies the raw stdout with
  `strip-gemini-fence,strip-preamble`, so OpenCode's whole-artifact markdown
  fence is stripped before the verdict-shape gate. Non-OpenCode F36 and the
  Gemini path are byte-for-byte unchanged; F38 sibling-file promotion is
  untouched; non-verdict stdout still fails closed.
- `classify_verdict_shape_file` gained an optional output-path arg: when given,
  it writes the post-strip (normalized) text. F36's OpenCode arm writes the
  promoted artifact via the same function+modes that just accepted it, so the
  on-disk bytes equal the bytes that passed the gate — no duplicated fence regex
  to drift. `artifact_source` stays `raw_transcript_promoted`; hashes bind to the
  written de-fenced bytes.
- `is_promotable_raw_verdict_output` (the OpenCode 429-substantiveness gate) also
  strips the fence, so a fenced-but-valid stdout reads as substantive; a genuine
  `HTTP 429` stdout has no verdict and stays non-substantive.
- Added `raw_stdout_normalized_path` to the redaction path-field allowlist
  (`route_redaction.py`): it is now populated for fenced OpenCode stdout, and a
  long repo path must not be mistaken for a high-entropy secret (same class of
  fix as `opencode_promoted_artifact_path`).

## Validation
- `examples/model-routing-opencode-fixture.py`: new `fenced-stdout` stub mode +
  `run_opencode_fenced_stdout` (glm/zai and glm/neuralwatt) assert dispatch rc 0,
  `artifact_source==raw_transcript_promoted`, the on-disk artifact is verdict-
  shaped with no ` ``` ` fence, hashes bind, and the verifier accepts. All F38
  sibling-file cases remain intact.
- `bash -n` clean; redaction and contract-gates fixtures pass;
  `verify-family-dispatch --allow-pending` and full `verify-all.sh` pass.

## Next Steps
- Real GLM live probe requires the operator's Neuralwatt credentials (not present
  in the agent subshell). Operator runs:
  `PATH="$HOME/.opencode/bin:$PATH" NEURALWATT_PROBE_FAMILY=glm python3 examples/model-routing-neuralwatt-opencode-live-probe.py`
  and the pass line is folded into PR #99.
