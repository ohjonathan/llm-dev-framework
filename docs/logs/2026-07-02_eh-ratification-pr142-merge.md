---
id: log_20260702_eh-ratification-pr142-merge
type: log
status: completed
event_type: release
source: codex
branch: codex/eh-ratification-boards
created: 2026-07-02
---

# eh-ratification-pr142-merge

## Goal

Archive and merge PR #142 after merge-gate approval. The PR records EH-1
strict-P3 D.6 certification, EH-5/EH-6/EH-7 light reviews, and the preserved
EH-2 halt record for issue #143 without closing the tracked GitHub issues.

## Key Decisions

- Accepted the merge-gate provenance feedback and relabeled the two D.4 fix
  summaries from `family: claude-opus` to `family: codex`.
- Kept EH-2 explicitly unratified: the B.1 STOP remains the halt record, #134
  remains open, and re-ratification is pending the separately authorized #143
  module fix.
- Preserved the no-touch firewall for `scripts/_lib/route_trust.py` and
  `scripts/_lib/route_attestation.py`.
- Left #133, #135, #136, and #137 as proposed closures only; no issue closure
  was performed in this session.

## Alternatives Considered

- Merging before the D.4 provenance relabel was rejected because the final
  review requested that cleanup as the only pre-merge item.
- Proceeding with EH-2 D.2/D.5 was rejected because the confirmed module-level
  finding makes the RP-3 entry criterion unmet until #143 is fixed.
- Re-running the full board after the provenance-only relabel was not necessary;
  the framework verifiers remained green and the merge-gate reviewer had already
  independently rerun the certification chain at PR head.

## Impacts

- PR #142 is ready to merge with EH-1 marked board-ratified and
  `strict_p3_review_complete`.
- EH-5, EH-6, and EH-7 are recorded as reviewed with light-review D.6 evidence.
- EH-2 remains halted and NOT ratified, with issue #143 carrying the module fix
  and #134 remaining open.
- Closure proposals for #133, #135, #136, and #137 are documented for maintainer
  follow-up.

## Testing

- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-p3.sh`
- `bash scripts/verify-lifecycle.sh manifest/eh-1-route-trust-pins.yaml --mode strict-p3`
  returned `verify-lifecycle: status=strict_p3_review_complete`.
- `bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifest/eh-1-route-trust-pins.yaml review-board/eh-1-route-trust-pins-final-approval.md`
- Earlier PR validation ran the full EH fixture block; the only local
  `verify-all.sh` exclusion was the live-probe data-dir case, which passed on
  fresh `XDG_DATA_HOME` under the GLM mutex.
- Merge-gate review independently re-ran the PR certification claims at head and
  approved merge after the provenance relabel.
