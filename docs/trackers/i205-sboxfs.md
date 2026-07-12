# i205-sboxfs — Tracker

Timestamps are observed UTC captures (`date -u +%Y-%m-%dT%H:%M:%SZ`), not
planned or rounded values.

| Phase | Owner | Status | Artifact | Evidence | Timestamp |
|-------|-------|--------|----------|----------|-----------|
| 0 | claude:orchestrator | complete | manifests/i205-sboxfs.yaml | dedicated worktree `/Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs` on `codex/issue-205-opencode-sandbox-fs`; Ontos activated `usable_with_warnings`; `bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml` exit 0 | 2026-07-11T23:14:12Z |
| 0 (re-lock) | claude:orchestrator | complete | manifests/i205-sboxfs.yaml | rebased onto corrected canonical kickoff `origin/main` `a1d0e3e4` (`local-cli-error` first, `sandbox-filesystem-denied` second); manifest assertions re-pinned to the canonical order; schema revalidated exit 0 | 2026-07-11T23:29:21Z |
| A | claude:spec-author | complete (r2 bytes) | docs/specs/i205-sboxfs-spec.md | spec authored from issue #205 and the #198 precedent, then revised to the corrected canonical contract: `local-cli-error` retains first position; `sandbox-filesystem-denied` is second; signature is stderr-only with slash/name boundaries; ephemeral capture + single scrub boundary + sentinel proof | 2026-07-11T23:28:40Z |
| B.1 r1 | codex:peer | superseded: request changes | review-board/i205-sboxfs/B.1-codex-peer.md | external codex direct-run dispatch, receipt appended; preserved 7 findings (regex engine, boundary false positives, precedence, trap composition, scrub boundary, realpath leak, acceptance exactness); codex shell could not start (`codex-code-mode-host` absent) so its evidence is static in substance | 2026-07-11T23:19:31Z |
| B.1 r1 | gemini:alignment | superseded: approve | review-board/i205-sboxfs/B.1-gemini-alignment.md | external Gemini-through-AGY dispatch, receipt appended; no issues found | 2026-07-11T23:14:47Z |
| B.1 r1 | glm:adversarial | superseded: approve | review-board/i205-sboxfs/B.1-glm-adversarial.md | attested Neuralwatt/OpenCode GLM dispatch, receipt appended; no substantiated defect; bundle later found mechanically non-gating (route-redaction: artifact carries a secret-bearing `Signature:` key label) | 2026-07-11T23:19:52Z |
| B.1 r2 | codex:peer | complete: request changes | review-board/i205-sboxfs/B.1-codex-peer.r2.md | external codex dispatch, receipt appended, supersedes r1; 3 blockers: pathname-freshness race (post-snapshot creation, dangling symlink, pre-existing overwrite, inode swap after scrub), bash defers trapped signals while waiting on a foreground child, byte-identical upstream imitation; shell could not start (`codex-code-mode-host` absent) so evidence is static-inspection | 2026-07-12T00:05:32Z |
| B.1 r2 | gemini:alignment | complete: approve | review-board/i205-sboxfs/B.1-gemini-alignment.r2.md | external Gemini-through-AGY dispatch, receipt appended, supersedes r1; one bounded same-family retry after F35 (AGY planner narration before frontmatter); failed capture preserved and superseded | 2026-07-12T00:05:32Z |
| B.1 r2 | glm:adversarial | complete: approve | review-board/i205-sboxfs/B.1-glm-adversarial.r2.md | attested Neuralwatt/OpenCode GLM dispatch, receipt appended, supersedes r1; no substantiated defect across all 7 attack claims; r1 route-redaction failure fixed | 2026-07-12T00:05:32Z |
| B.3 | claude:meta-consolidator | complete: request changes (r2 normative) | docs/reviews/i205-sboxfs-B.3-canonical-verdict.md | `verify-family-dispatch --require-complete` on the r2 pair exit 0 (3 completed, 0 pending); all 3 codex blockers adjudicated real and accepted; r1 B.3 retained as superseded | 2026-07-12T00:05:32Z |
| A (rev 3) | claude:spec-author | complete | docs/specs/i205-sboxfs-spec.md | absence-snapshot ownership withdrawn for a race-safe child-artifact contract (private per-attempt namespace, lstat/O_NOFOLLOW, fstat-pinned quarantined bytes, atomic sanitized promotion, cleanup never touches the adopter tree); process-group child tracking with TERM/bounded-KILL/reap before cleanup preserving 129/130/143; CX-3 explicitly bounded | 2026-07-12T00:05:32Z |
| A (rev 3 contract) | claude:spec-author | complete | docs/specs/i205-sboxfs-spec.md; docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md | one identity-checked artifact-transaction lease (PID+nonce+capture/attempt+lease inode); NO automatic SIGKILL recovery (dead lease + surviving inflight = fail closed, preserved for operator recovery); per-attempt reservations with fallback reset; Python supervisor with pre-publication signal safety and normal-exit group drain; classifier uses re.escape'd capture-bound path equality (no lowercasing, no generic path regex) via a raw local prepass; F38 durable .raw source verifier-enforced; no-follow adopter-root sentinel sweep; kickoff relinted 10/10 | 2026-07-12T00:27:54Z |
| B.1 r3 | codex:peer | pending (gate: unanimity) | docs/reviews/i205-sboxfs-B.1-codex-peer.r3.md | | |
| B.1 r3 | gemini:alignment | pending (gate: unanimity) | docs/reviews/i205-sboxfs-B.1-gemini-alignment.r3.md | | |
| B.1 r3 | glm:adversarial | pending (gate: unanimity) | docs/reviews/i205-sboxfs-B.1-glm-adversarial.r3.md | | |
| C | claude:implementation-author | LOCKED: blocked on B.1 r3 unanimous approval | scripts/dispatch-family-review.sh; scripts/verify-family-dispatch.sh; examples/model-routing-opencode-fixture.py; examples/model-routing-neuralwatt-opencode-live-probe.py; templates/02-phase-dispatch-handoff.md; CHANGELOG.md | Phase C edits made before the controlling meta adjudication were reverted; product tree byte-identical to `a1d0e3e4` | 2026-07-11T23:27:14Z |
| D.2 | codex:adversarial | pending | docs/reviews/i205-sboxfs-D.2-codex-adversarial.md | | |
| D.2 | gemini:peer | pending | docs/reviews/i205-sboxfs-D.2-gemini-peer.md | | |
| D.2 | glm:alignment | pending | docs/reviews/i205-sboxfs-D.2-glm-alignment.md | | |
| D.3 | claude:meta-consolidator | pending | docs/reviews/i205-sboxfs-D.3-canonical-verdict.md | | |
| D.5 | codex:verifier | pending | docs/reviews/i205-sboxfs-D.5-codex-verifier.md | | |
| D.5 | gemini:verifier | pending | docs/reviews/i205-sboxfs-D.5-gemini-verifier.md | | |
| D.5 | glm:verifier | pending | docs/reviews/i205-sboxfs-D.5-glm-verifier.md | | |
| post-board falsification | codex:adversarial | pending | review-board/i205-sboxfs/post-board-falsification-adjudication.md | | |
| D.6 | claude:final-approval | pending | docs/reviews/i205-sboxfs-D.6-final-approval.md | | |
| E | claude:retrospective | pending | docs/retros/i205-sboxfs-retro.md | | |
