---
id: issue-212-agy-transcript-final-spec
type: spec
deliverable_id: issue-212-agy-transcript-final
phase: A
role: spec-author
family: codex
status: completed
depends_on:
  - v1.10.0-agy-google-dispatch-spec
  - issue-198-agy-health-classification-spec
---

# Issue #212 — AGY Transcript-Final Sidecar Contract

## Goal

Allow a completed Gemini-through-AGY review to retain strict F35 evidence when
AGY's print transport multiplexes planner narration ahead of the terminal model
response. The raw transport evidence remains immutable.

## Contract

The normal AGY path remains artifact_source: raw_stdout. The only new source
is artifact_source: agy_transcript_final, and it is valid only for
family: gemini, execution_cli: agy, and gemini_via_agy_substrate: true.

The dispatcher may create that source only when it:

1. Finds exactly one matching conversation UUID in its own AGY log from both
   "Created conversation <uuid>" and "Print mode: conversation=<uuid>, sending
   message".
2. Reads the fixed transcript_full.jsonl for that UUID below the effective AGY
   home state. The file must be fresh for the print invocation, regular,
   bounded, UTF-8 JSONL, and free of symlink traversal.
3. Reconstructs captured raw stdout from all nonempty planner-response
   contents exactly, accepting only one extra terminal LF.
4. Selects exactly one final, last, tool-call-free MODEL/DONE
   PLANNER_RESPONSE.
5. Requires that response itself to pass F35 with an H1 and exact intent
   phase, role, family, deliverable ID, and status: completed.
6. Writes that exact response to
   review-board/.raw/<capture-id>.agy-final.md, copies the same bytes to the
   expected artifact, and records its hashes plus non-secret transcript and
   conversation hashes.

Any absence, ambiguity, transcript mismatch, malformed record, stale file,
symlink, unsafe path, non-F35 response, or intent mismatch fails closed. The
dispatcher neither strips the raw preamble nor uses an undocumented AGY mode.

## Portable verification

The verifier never reads a home-directory transcript. It requires the committed
raw capture and sidecar to be under .raw, regular, hash-bound, and
symlink-free; requires the artifact to equal the sidecar exactly; replays the
raw-suffix relation; and rechecks F35 plus intent binding. Existing raw_stdout
AGY records remain compatible.

## Non-goals

- No retroactive promotion or counting of prior failed AGY captures.
- No relaxation of F35, strict-P3, receipt, or review-family rules.
- No model-family substitution and no change to AGY authentication behavior.

## Acceptance

- python3 examples/v1_10_0-agy-substrate-fixture.py covers a successful
  multiplexed stream, removal of host transcript before verification, and
  fail-closed marker/reconstruction/terminal/frontmatter failures.
- The family-dispatch verifier rejects forged sidecar paths, hashes, source
  discriminators, and raw/artifact mutations.
- Existing AGY raw-stdout behavior and all repository gates remain green.
