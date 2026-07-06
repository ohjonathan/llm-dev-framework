# EH-14 Operational Preflight

- deliverable_id: eh14-advslot
- branch: v2/eh14-advslot
- base_ref: origin/main
- author_family: codex
- review_roster: B.1 and D.2 use claude/adversarial, gemini/alignment via AGY, and glm/peer via attested OpenCode; D.5 uses all three as verifier.
- adversarial_output_paths:
  - review-board/eh14-advslot-B.1-claude-adversarial.md
  - review-board/eh14-advslot-D.2-claude-adversarial.md
- artifact_root: review-board
- adversarial_evidence_cap: direct-run
- no_touch_paths:
  - scripts/dispatch-family-review.sh
  - templates/03-review-board-peer.md
  - templates/04-review-board-alignment.md
  - templates/06-meta-consolidator.md
- governing_spec_path: docs/v2/specs/v2-eh14-adversarial-slot-asymmetry-spec.md
- manifest_path: manifest/eh14-advslot.yaml
- lifecycle_receipt_inventory_path: review-board/eh14-advslot-receipts.yaml
- glm_operator_lock: /tmp/llm-dev-glm-dispatch.lock
- command_syntax_for_review:
  - git diff origin/main -- templates/05-review-board-adversarial.md examples/eh14-adversarial-slot-asymmetry-fixture.py scripts/verify-all.sh manifest/eh14-advslot.yaml docs/trackers/engineering-health.md review-board/eh14-advslot*
  - python3 examples/eh14-adversarial-slot-asymmetry-fixture.py
  - bash scripts/verify-frontmatter.sh
  - bash scripts/verify-portability.sh
  - bash scripts/verify-p3.sh --manifest manifest/eh14-advslot.yaml
  - bash scripts/verify-family-dispatch.sh --require-complete --manifest manifest/eh14-advslot.yaml --intent <intent> --result <result>
  - bash scripts/verify-lifecycle.sh manifest/eh14-advslot.yaml --mode strict-p3
  - bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifest/eh14-advslot.yaml review-board/eh14-advslot-final-approval.md
  - bash scripts/verify-all.sh

No command result summaries, prior-reviewer summaries, or correctness conclusions are provided in this preflight block.
