You are providing an ADVISORY alignment review for `eh9-eh12` at phase B.1,
covering the harness-blocked Gemini alignment seat (AGY 1.0.8 < 1.1.1).

IMPORTANT — this is an AUTHOR-FAMILY (claude) ADVISORY review: it is WARNING-ONLY
and NON-COUNTABLE. It does not satisfy the strict-P3 alignment seat and must never
be presented as strict closure. It stands in, advisory-only, until the Gemini
seat is re-adjudicated when AGY is repaired.

CRITICAL OUTPUT RULE: your FINAL action MUST be to write one verdict-shaped
Markdown artifact to `review-board/eh9-eh12/B.1-claude-alignment.md` (and echo the
same to stdout). Do NOT spawn sub-agents or nested dispatches; review by reading
files and running only the read/verify commands below.

Output frontmatter (note self_review + advisory flags):
---
id: eh9-eh12-B.1-claude-alignment
deliverable_id: eh9-eh12
phase: B.1
role: alignment
family: claude
evidence_labels_used: [static-inspection]
self_review: true
advisory_only: true
covers_blocked_family: gemini
status: completed
---

# B.1 Claude Advisory Alignment Review (covering blocked Gemini)

Alignment lens: does the eh9-eh12 slice align with its governing intent and
constraints? Check:
- Issue #138 (EH-9): the delivered fixture pins the plain first-party producer
  round-trip `synthetic CLI → dispatch-family-review.sh (--cli-binary/--test-mode
  + --append-receipt) → verify-lifecycle --mode provider-limited-fallback accepts`
  with a non-vacuous negative control + preserved bypass guard.
- EH-12: the runner is table-driven, ordered, sequential, preserves headings +
  exit handling; EH-9 registered in one line.
- The frozen-scope contract: no production dispatch/verifier/schema/trust/
  certification edits; changed paths within the declared scope lock.
- The provider-limited-fallback framing is warning-only and never overstated as
  strict-P3.

Inspect: `docs/specs/eh9-eh12-spec.md`, `manifests/eh9-eh12.yaml`,
`examples/eh9-first-party-round-trip-fixture.py`, the `python_fixtures=()` block
in `scripts/verify-all.sh`, `docs/trackers/eh9-eh12.md`. You may run:
- `python3 examples/eh9-first-party-round-trip-fixture.py`
- `bash examples/eh12-runner-order-fixture.sh`
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/eh9-eh12.yaml --base d0119453c30a8a395d7ea26e89d8e6581c2f2165`

Use sections:
## Alignment Assessment
## Concerns (if any)
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`,
`Request changes`, `Reject`, or `Concur`. (Advisory — non-countable.)
