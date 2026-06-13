---
phase: "D.2"
role: "alignment"
family: "codex"
deliverable_id: "v1-12-0-lib-consolidation"
status: "completed"
---
# D.2 Alignment Review - v1.12.0 Lib Consolidation

## Findings

### ALIGN-1 - blocker - scripts/append-supplemental-review.sh:218

Spec acceptance criterion 5 and manifest G-cardinality-1 require the provider-equivalence table to exist only in `scripts/_lib/provider_equivalence.py`. The implementation leaves a copied `PROVIDER_EQUIVALENCE = {` table plus local `provider_of`, `_equivalence_class`, and `same_provider` predicates in `scripts/append-supplemental-review.sh`.

Evidence: `rg -n 'PROVIDER_EQUIVALENCE = \{' scripts` returns both `scripts/_lib/provider_equivalence.py:32` and `scripts/append-supplemental-review.sh:218`. The exact manifest gate command `grep -rl 'PROVIDER_EQUIVALENCE = {' scripts | wc -l | tr -d ' '` returns `2`, not the expected `1`; the shell-copy assertion with `--include='*.sh'` returns `1`, not the expected `0`. The comment at `scripts/append-supplemental-review.sh:214` says the semantics are "replicated from scripts/verify-lifecycle.sh", which is the drift class this slice is meant to eliminate.

### ALIGN-2 - should-fix - docs/review-board-archival-policy.md:17

The archival policy overstates what `scripts/llm-dev rebind-artifact` preserves. It says every receipt and result row citing a moved path is rebound through `rebind-artifact`, but the command contract only takes `--result`, `--dispatch-id`, `--artifact`, and `--reason`, and the implementation only rewrites the dispatch result row fields `artifact_path`, `artifact_sha256`, status, reason, and timestamp at `scripts/llm-dev:768`.

`verify-lifecycle.sh:1871` still requires each lifecycle receipt's `output_artifact_path` to exist on disk and hash-match. Moving a review-board artifact and rebinding only the dispatch result therefore leaves receipt paths stale and fails verifiability. Narrow the policy to dispatch-result rebinding plus required receipt updates, or extend tooling to rebind receipts too.

## Alignment Notes

NFKC decision: Ratify. `scripts/_lib/provider_equivalence.py:66` folds with `unicodedata.normalize("NFKC", ...)`, and `verify-p3.sh:241` plus `verify-p3.sh:638` keep the normalized failures gated to `manifest_version >= 1.11.1`. The focused fixture passed the fullwidth fail at `1.11.1` and historical pass at `1.10.3`.

Other probes passed: `python3 examples/lib-primitives-fixture.py`, `bash examples/p3-substitute-equivalence-fixture.sh`, `bash examples/live-docs-version-fixture.sh`, and `bash scripts/verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3` emitted `strict_p3_review_complete`. Scope probe confirmed `git diff 5c5c35a^ 5c5c35a -- scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh` has `0` lines.

## Verdict

Request changes
