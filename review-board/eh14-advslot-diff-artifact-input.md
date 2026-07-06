# EH-14 Diff / Artifact Input

Review the repository state at branch `v2/eh14-advslot` against `origin/main`.

Primary implementation artifacts under review:

- templates/05-review-board-adversarial.md
- examples/eh14-adversarial-slot-asymmetry-fixture.py
- scripts/verify-all.sh
- manifest/eh14-advslot.yaml
- docs/trackers/engineering-health.md
- review-board/eh14-advslot-board-preflight.md
- review-board/eh14-advslot-B.1-dispatch-intent.yaml
- review-board/eh14-advslot-D.2-dispatch-intent.yaml
- review-board/eh14-advslot-D.5-dispatch-intent.yaml
- review-board/eh14-advslot-operational-preflight.md
- review-board/eh14-advslot-diff-artifact-input.md

Forbidden implementation artifacts that should have no diff:

- scripts/dispatch-family-review.sh
- templates/03-review-board-peer.md
- templates/04-review-board-alignment.md
- templates/06-meta-consolidator.md

Use `git diff origin/main -- <path>` for exact working-tree hunks when shell access is available. Use direct file reads for the same paths when shell access is unavailable.
