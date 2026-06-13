# Review-Board Artifact Archival Policy (v1.12.0)

`review-board/` is append-only evidence and grows by dozens of files
per deliverable (650+ tracked files at v1.12.0). This policy bounds
operator-facing clutter WITHOUT weakening the evidence model.

## Rules

1. **Nothing is deleted.** Hash-bound artifacts (lens verdicts,
   dispatch intents/results, receipts, raw captures, D.x gates) are
   referenced by sha256 from receipts and manifests; deletion breaks
   verification. Git history is not an acceptable substitute for a
   working-tree path that a receipt cites.
2. **Archival = relocation with rebinding, never loss.** When a
   release line is superseded by TWO subsequent minors (e.g., v1.9.x
   artifacts once v1.11.x ships), its review-board artifacts MAY move
   to `review-board/archive/<release-line>/`, PROVIDED every citation
   of a moved path is updated and re-verified. NOTE the current
   tooling boundary (v1.12.0): `scripts/llm-dev rebind-artifact`
   rebinds DISPATCH-RESULT rows only (artifact_path + hash + status +
   reason); lifecycle RECEIPTS bind `output_artifact_path` by path and
   hash independently (`verify-lifecycle.sh` requires the path to
   exist and hash-match), and no receipt-rebinding command exists yet.
   Until one ships, an archival pass that moves receipt-cited paths is
   NOT mechanically supported — treat receipt-citing artifacts as
   unarchivable, or scope a receipt-rebinding follow-up first. Bulk
   moves without complete rebinding fail `verify-lifecycle`.
3. **`.prompts/` and `.raw/` move with their round.** Immutable
   captures are part of the round's evidence and archive together.
4. **Active lines never archive.** The current minor and the one
   before it stay at the top level.
5. **The archive is flat per release line** — no deeper nesting; the
   filename convention already encodes deliverable/phase/round.

This policy is documentation-first: no verifier changes ship in
v1.12.0. If an archival pass happens and reveals tooling gaps (e.g.,
bulk rebinding ergonomics), those become a scoped follow-up.
