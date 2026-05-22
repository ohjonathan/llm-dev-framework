---
id: v1-8-provider-limited-fallback-tracker
deliverable_id: v1-8-provider-limited-fallback
type: tracker
---

# v1.8.0 Provider-Limited Fallback — Tracker

> Single-session lifecycle under v1.5.1 warning-only `p3_exception`
> form. Codex harness-blocked (FW-DEFICIENCY-001); Gemini not invoked.
> Strict-P3 NOT certified — see manifest `p3_exception` block and
> retro for the explicit non-certification statement.

| phase | owner       | status     | artifact                                                         | evidence                                                                                  | timestamp           |
|-------|-------------|------------|------------------------------------------------------------------|-------------------------------------------------------------------------------------------|---------------------|
| 0     | claude-opus | completed  | manifest/v1.8-provider-limited-fallback.yaml                     | scope-locked manifest with p3_exception warning-only                                      | 2026-05-21T00:00:00Z |
| A     | claude-opus | completed  | docs/specs/v1.8-provider-limited-fallback-spec.md                | spec atom with 7 sections + watch-item anchors                                            | 2026-05-21T00:30:00Z |
| B.1   | claude-opus | skipped    | (not dispatched)                                                 | FW-DEFICIENCY-001: codex blocked; Gemini not invoked; canonical board did not run         | 2026-05-21T01:00:00Z |
| B.3   | claude-opus | skipped    | (not dispatched)                                                 | no canonical B.1 verdicts to consolidate                                                  | 2026-05-21T01:00:00Z |
| C     | claude-opus | completed  | schema + script + template + doc + fixture edits                 | verify-all PASSED (16 new fixtures + 12 v1.7.x preserved); verify-shellcheck OK            | 2026-05-21T03:00:00Z |
| D.2   | claude-opus | skipped    | (not dispatched)                                                 | same blockage as B.1                                                                      | 2026-05-21T03:30:00Z |
| D.3   | claude-opus | skipped    | (not dispatched)                                                 | no canonical D.2 verdicts to consolidate                                                  | 2026-05-21T03:30:00Z |
| D.4   | claude-opus | n/a        | (no D.2 findings to fix)                                         | n/a                                                                                       | 2026-05-21T03:30:00Z |
| D.5   | claude-opus | self-      | review-board/v1-8-provider-limited-fallback-D.5-claude-opus-verifier.md | mechanical verification matrix (verify-all, verify-shellcheck, verify-version-bump, git diff --check) | 2026-05-21T04:00:00Z |
| D.6   | maintainer  | completed  | review-board/v1-8-provider-limited-fallback-final-approval.md    | signed by Jonathan Oh 2026-05-21; all 11 gate rows PASSED                                  | 2026-05-21T05:00:00Z |
| E     | claude-opus | completed  | docs/retros/v1-8-provider-limited-fallback-retro.md              | retro with fallback_evidence_mode + harness_blocked_families + upgrade_path                | 2026-05-21T05:15:00Z |
