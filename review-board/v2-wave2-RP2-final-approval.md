---
id: v2-wave2-RP2-final-approval
deliverable_id: v2-wave2-rp2
role: final-approval
status: passed
deliverable_manifest_path: ../manifest/v2-wave2-RP2.yaml
---

# Final-Approval Gate — v2-wave2-rp2

Strict-P3 D.6 closure for Wave-2 slice **v2-wave2-rp2** (V2-RP-2 capability-cache WRITE PATH +
READ-BACK). **strict-P3 certified** — every required `(phase, role, family)` tuple across B.1 + D.2
+ D.5 (codex / gemini / glm; author family `anthropic` excluded) is backed by a wrapper-attested
execution receipt in `review-board/v2-wave2-RP2-receipts.yaml`, and
`scripts/verify-lifecycle.sh manifest/v2-wave2-RP2.yaml --mode strict-p3` exits 0 with
`status=strict_p3_review_complete`. The two merge-blockers codex surfaced at B.1 (RP2-B1-01
restamp bypass, RP2-B1-CX-01 W0-L3 shape gate) were fixed in-wave with regression fixtures and
ratified by codex re-review + the full D.2 board + all three D.5 verifiers; the canonical verdict
preserves NO blocker.

## v1.8.0 D.6 one-of certification statement (Issue #10)

**strict-P3 certified**

(`verify-lifecycle.sh --mode strict-p3` exits 0 with `strict_p3_review_complete`. This is the sole
certification line; no fallback statement appears.)

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | test: V2-RP-2 capability-cache verification passes on the integrated branch — all six fixtures (SC-2 no-promote, SC-9 identity-lookup, no-secrets write-gate, Q10 expiry/invalidation, EH-4 run-state gate-edges, W0-L3 closed-shape) run and pass, no regression. | PASSED | test-pass | `bash scripts/verify-capability.sh` |
| 2 | scope: only V2-RP-2 allowed paths changed; the frozen surfaces `route_trust.py` / `route_redaction.py` / `run_state_store.py` / `capability-record.schema.yaml` are byte-unchanged and the cache module carries no raw `sqlite3.connect` (EH-4). | PASSED | count-eq | `test "$( { git diff origin/main..HEAD -- scripts/_lib/route_trust.py scripts/_lib/route_redaction.py scripts/_lib/run_state_store.py manifest/capability-record.schema.yaml \| wc -l; } )" -eq 0 && test "$(grep -cE 'sqlite3\.connect' scripts/_lib/capability_cache.py)" -eq 0 && echo 0` |
| 3 | cardinality: all five manifest `cardinality_assertions` pass — cache write path present (gte:1); frozen schema byte-unchanged (eq:0); no evidence-tier WRITE from the cache (eq:0); no receipt-inventory import in the cache (eq:0); no raw `sqlite3.connect` (eq:0). | PASSED | command-exit-0 | `test "$(grep -cE 'def (write\|put\|persist)_' scripts/_lib/capability_cache.py)" -ge 1 && test "$(git diff origin/main..HEAD -- manifest/capability-record.schema.yaml \| wc -l)" -eq 0 && test "$(grep -cE "['\''\"]evidence_trust_tier['\''\"][[:space:]]*[]:=]" scripts/_lib/capability_cache.py)" -eq 0 && test "$(grep -cE '^[[:space:]]*(from\|import)[[:space:]].*(receipt\|lifecycle_receipt)' scripts/_lib/capability_cache.py)" -eq 0 && test "$(grep -cE 'sqlite3\.connect' scripts/_lib/capability_cache.py)" -eq 0 && echo ok` |
| 4 | verdict-presence: the canonical D.3 verdict plus the three D.5 verifier artifacts (codex / gemini / glm) are present on disk. | PASSED | file-exists | `test -f review-board/v2-wave2-RP2-D.2-verdict.md && test -f review-board/v2-wave2-RP2-D.5-codex-verifier.md && test -f review-board/v2-wave2-RP2-D.5-gemini-verifier.md && test -f review-board/v2-wave2-RP2-D.5-glm-verifier.md && echo ok` |
| 5 | verdict-presence: three-family D.2 verdicts present (codex peer + gemini adversarial + glm alignment). | PASSED | count-gte | `ls review-board/v2-wave2-RP2-D.2-*-*.md 2>/dev/null \| grep -vE '\.r1\.md$' \| wc -l` |
| 6 | blocker-closure: the canonical verdict preserves NO open blocker line (`Preserved blockers: None`). | PASSED | grep-empty | `awk '/^## Preserved blockers/,/^## /' review-board/v2-wave2-RP2-D.2-verdict.md \| grep -E '^- \*\*ID:\*\*'` |
| 7 | branch: working tree clean for the deliverable's owned paths; branch ahead of origin/main by N and behind by 0. | PASSED | command-exit-0 | `test "$(git rev-list --left-right --count origin/main...HEAD \| awk '{print $1}')" -eq 0 && git rev-list --count origin/main..HEAD` |
| 8 | Strict-P3 lifecycle receipts verified — every required (phase, role, family) tuple in `model_assignments` (B.1 + D.2 + D.5; codex / gemini / glm) has a hash-bound wrapper-attested execution receipt in `review-board/v2-wave2-RP2-receipts.yaml`, and `verify-lifecycle.sh --mode strict-p3` exits 0 with status=`strict_p3_review_complete`. | PASSED | command-exit-0 | `bash scripts/verify-lifecycle.sh manifest/v2-wave2-RP2.yaml --mode strict-p3` |

## Recorded results (real runs, this session)

- **Row 1 (test):** `bash scripts/verify-capability.sh` → exit 0. All six V2-RP-2 fixtures
  (`v2-wave2-rp2-cache-no-promote`, `-cache-identity-lookup`, `-cache-no-secrets`, `-cache-expiry`,
  `-eh4-run-state-gate-edges`, `-cache-w0l3-shape`) PASS, plus the pre-existing W0/W1 fixtures.
- **Row 2 (scope):** `git diff origin/main..HEAD` over the four frozen surfaces = **0** lines each
  (`route_trust.py`, `route_redaction.py`, `run_state_store.py`, `capability-record.schema.yaml`);
  `grep -cE 'sqlite3\.connect' scripts/_lib/capability_cache.py` = **0**. The V2-RP-2 commits touch
  only the deliverable's `allowed_paths` / `allowed_path_patterns` (cache module, CLI wiring,
  verifier, manifest, `examples/v2-wave2-rp2-*`, `review-board/v2-wave2-RP2*`). Ambient
  sibling-deliverable files on the integration branch (mr-local-cli-class-fix, model-routing) are
  not this deliverable's changes and do not touch any forbidden path.
- **Row 3 (cardinality):** all five manifest assertions pass — write-path methods = 1 (gte:1);
  frozen schema diff = 0 (eq:0); evidence-tier WRITE grep = 0 (eq:0); receipt-inventory import grep
  = 0 (eq:0); `sqlite3.connect` grep = 0 (eq:0). Command → `ok`.
- **Row 4 / Row 5 (verdict-presence):** canonical verdict `review-board/v2-wave2-RP2-D.2-verdict.md`
  present; D.5 verifier artifacts (codex / gemini / glm) present; the three D.2 family verdicts
  (codex-peer / gemini-adversarial / glm-alignment) present → count = 3 (gte:3). At least one D.5
  verifier's own evidence label is `direct-run` (verifiers re-ran `verify-capability.sh`), satisfying
  the strict verdict-presence rule.
- **Row 6 (blocker-closure):** `awk` slice of the "Preserved blockers" section piped to
  `grep -E '^- \*\*ID:\*\*'` returns **exit 1 (no matches)** — no preserved blocker line.
- **Row 7 (branch):** `git rev-list --left-right --count origin/main...HEAD` → **behind = 0**; the
  branch is ahead of origin/main (10 commits pre-commit; this D.6 commit makes it 11). Working tree
  is clean for the deliverable's owned paths after the Step-4 commit.
- **Row 8 (strict-P3):** `bash scripts/verify-lifecycle.sh manifest/v2-wave2-RP2.yaml --mode
  strict-p3` → `verify-lifecycle: status=strict_p3_review_complete`, exit 0.

## D.2 / B.1 board provenance

Six review verdicts (B.1 ×3 + D.2 ×3) plus three D.5 verifiers, all wrapper-attested in
`review-board/v2-wave2-RP2-receipts.yaml`. glm receipts carry
`evidence_trust_tier: attested-third-party` (`route_attestation_profile_id:
neuralwatt-opencode-glm-5-2-v1`) — glm is the countable third provider. gemini is evidence-capped to
`static-inspection` per the manifest `cli_capability_matrix` (no-shell), which is its correct role at
the alignment/adversarial lens. Author family `anthropic` is excluded from every reviewer slot.
codex surfaced RP2-B1-01 + RP2-B1-CX-01 at the B.1 adversarial lens; both were fixed in-wave with
regression fixtures (commits `538849db`, `ad4665dc`) and ratified by codex re-review + the full D.2
board + all three D.5 verifiers.

## Failure diagnosis

No row is FAILED. All eight rows are Result=PASSED with an allowed evidence class.

## Gate outcome

PASSED (all prerequisites Result=PASSED and Evidence class ∈ allowed set).

## Release-action split (v1.5.x+)

D.6 PASSED means the lifecycle / session gate passed. It does NOT mean release operations happened.
The session author and orchestrator are forbidden from tagging, pushing, opening / merging PRs,
creating GitHub releases, or closing issues unless the user has explicitly authorized those actions
for this deliverable. Merge, if any, is per P8 using a fresh non-local clone with `--no-ff` — never
an auto-merge from this worktree.

| Action          | Performed in session? | Deferred to maintainer? | Evidence reference |
|-----------------|------------------------|--------------------------|--------------------|
| `git commit`    | yes                    | no                       | worktree commit "V2-RP-2: canonical verdict (fast-path) + D.6 final-approval gate (strict-P3 certified)" on branch `v2/w2-rp2-cache` |
| `git tag`       | no                     | yes                      | deferred to maintainer |
| `git push`      | no                     | yes                      | deferred to maintainer |
| GitHub release  | no                     | yes                      | deferred to maintainer |
| Issue closure   | no                     | yes                      | deferred to maintainer |

The canonical verdict + this D.6 gate are committed in the worktree (branch `v2/w2-rp2-cache`).
Tag, push, GitHub release, and issue closure are DEFERRED to the maintainer. No auto-merge.

## Recommended next action for orchestrator

Gate PASSED. Merge per P8 using a fresh non-local clone (not this worktree), `--no-ff`, and push from
the fresh clone — only under explicit maintainer authorization. Do not tag, release, or close issues
from this session.
