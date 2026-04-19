# Invalidated by R-17 (issue #32)

Pre-fix Gemini adversarial dispatch artifacts from v1.3.0 Phase 2
Dispatch 5, moved here as audit breadcrumb.

- `v1.3.0-review-gemini-adversarial.md` — 8464-byte substantive
  adversarial review from real Gemini (2026-04-19T13:45:22Z..
  T13:46:37Z), frontmatter `evidence_labels_used: [static-inspection]`,
  verdict: Needs Fixes (rates v1.3.0 High Risk via ADV-01 PATH-shadowing
  and TOCTOU in artifact write). Body was structurally sound; wrapper
  F24 false-positive-fired on backtick-quoted meta-discussion of the
  `direct-run` label class (line 29 of the artifact).
- `llm-dev-v1.3.0-gemini-adversarial.raw.txt` — 8480-byte raw CLI
  stdout capture.
- `llm-dev-v1.3.0-gemini-adversarial.stderr.txt` — 0-byte stderr
  (Gemini headless mode does not banner model; expected after R-16
  fallback).

**Do not consolidate, cite, or hash-match against any of these
files.** They are preserved purely as provenance for the R-17
false-positive reproduction and as "before" evidence for the
wrapper-fix audit.

The post-R-17 re-dispatch produces the authoritative
`review-board/v1.3.0-review-gemini-adversarial.md` with the same
prompt sha256 but a different artifact sha256 (Gemini is
non-deterministic).
