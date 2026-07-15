---
id: log_20260714_address-pr-225-claude-falsification-nits
type: log
status: complete
event_type: chore
source: cli
branch: codex/control-history-i150-block
created: '2026-07-14'
---

# address-pr-225-claude-falsification-nits

## Summary

Addressed the actionable documentation inconsistency from Claude's
falsification review of PR #225 and clarified the chronology behind its second
SHA observation without changing either truthful historical reference.

## Goal

Keep the order-preserving control-history PR internally clear and current
while preserving its recorded lifecycle states, commit ancestry, and authority
boundaries.

## Changes Made

- Replaced the stale forward claim that Codex/GPT remained quota-exhausted
  with the later observed board record: Codex/GPT and Gemini/AGY supplied the
  two completed/countable seats in both later waves, while GLM was the
  recurring failed seat.
- Time-bounded the `ff20eb90` branch statement to the implementation-handback
  checkpoint. The later `45b7fdde` reference remains the truthful descendant
  and current maintainer-deferral head of draft PR #223.
- Left the pre-existing Move-5/Move-6 residue unchanged because the review
  classified it as backlog outside these PRs.

## Key Decisions

- Treat the stale availability rationale as a valid P3 documentation fix.
- Do not replace either PR #223 SHA: independent history inspection confirmed
  that `45b7fdde` descends from `ff20eb90` by seven commits and the live draft
  PR still points at `45b7fdde`.
- Preserve the stacked publication topology by advancing PR #225 first and
  merging its corrected tip into PR #226 without force-pushing.

## Alternatives Considered

- Rewrite the tracker to cite only `ff20eb90`: rejected because that would
  falsely identify an earlier implementation-handback checkpoint as PR #223's
  current head.
- Leave the handback wording untouched: historically correct, but rejected in
  favor of an explicit checkpoint qualifier that removes avoidable ambiguity.
- Rebase PR #226 after advancing PR #225: valid, but avoided because a merge of
  the corrected base preserves review history and requires no force push.

## Impacts

- PR #225 no longer carries the stale Codex quota rationale.
- The two PR #223 SHAs remain truthful and are now explicitly distinguished by
  lifecycle time.
- No execution order, lifecycle disposition, implementation authority,
  certification claim, issue state, tag, or release state changes.

## Testing

- `git diff --check` passed.
- `bash scripts/verify-frontmatter.sh` passed.
- `bash scripts/verify-portability.sh` passed.
- `bash scripts/verify-tokens.sh` passed with only the existing
  `AUTHOR_RISK_LEVEL` warning.
- `scripts/llm-dev verify-live-docs` passed.
- `bash scripts/verify-all.sh` passed; the opt-in NeuralWatt/OpenCode live
  route probe skipped as expected.
- Independent audits reproduced the stale quota claim, verified the SHA
  chronology, and confirmed the non-destructive stacked-branch update plan.
