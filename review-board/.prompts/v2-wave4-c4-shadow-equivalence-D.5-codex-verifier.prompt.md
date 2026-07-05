You are the codex D.5 verifier for deliverable v2-wave4-c4-shadow-equivalence. Author family is anthropic and excluded.

Verifier goal: confirm the B.1 and D.2 review evidence supports certification of the C4 shadow-equivalence board.

Read:
- review-board/v2-wave4-c4-shadow-equivalence-B.1-codex-adversarial.md
- review-board/v2-wave4-c4-shadow-equivalence-B.1-gemini-alignment.md
- review-board/v2-wave4-c4-shadow-equivalence-B.1-glm-peer.md
- review-board/v2-wave4-c4-shadow-equivalence-D.2-codex-adversarial.md
- review-board/v2-wave4-c4-shadow-equivalence-D.2-gemini-alignment.md
- review-board/v2-wave4-c4-shadow-equivalence-D.2-glm-peer.md
- docs/v2/specs/v2-wave4-sc4-shadow-equivalence-protocol-spec.md
- scripts/_lib/shadow_equivalence.py
- examples/v2-wave4-c4-shadow-equivalence-fixtures.py

You may run:
- python3 examples/v2-wave4-c4-shadow-equivalence-fixtures.py
- bash scripts/verify-c4-shadow-equivalence.sh

Do not edit files.

Verify:
- All B.1 and D.2 artifacts conclude Approve or Concur.
- No preserved blocker or STOP finding exists.
- The fixture suite is green and the verify entry passes.
- Negatives fail closed, especially the section 4.5 vacuity guard: passing fixtures use independent hand-authored goldens and the comparator provably fails a known-divergent pair.
- The section 4.4 SC-2 read-only wall holds: no receipt evidence and no trust-tier source is created.
- Frozen trust/store/recovery/schema modules are unchanged and no such edit is proposed.
- Reconstruction stays scheduling-authoritative; C5 is not flipped and is not pre-blessed.

Output begins with:
---
phase: D.5
role: verifier
family: codex
deliverable_id: v2-wave4-c4-shadow-equivalence
status: completed
---

Include a brief check table and a ## Verdict section whose first nonblank line is exactly Approve, Concur, Request changes, or Reject.
