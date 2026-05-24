---
id: log_20260523_merge-pr-38-v1-9-6-self-receipting-dogfood-readjud
type: log
status: active
event_type: release
source: claude
branch: main
created: 2026-05-23
---

# Merge PR 38 v1.9.6 self-receipting dogfood readjudication

## Summary

Merged [PR #38](https://github.com/ohjonathan/llm-dev-framework/pull/38)
into `main` at merge commit `ff16eef`, shipping v1.9.6. The slice
closes the v1.9.5 same-family D.5 verifier caveat
(`ra-v195-claude-self-d5-verifier`) via a post-release cross-family
Gemini rerun, and widens the orchestrator-artifact re-adjudication
overlap rule from exact family equality to provider equality
(version-gated on `manifest_version >= "1.9.6"`).

The merged PR contains three commits:

1. `4d6a3cc v1.9.6 close self-receipting dogfood readjudication` —
   the slice itself: verifier rule widening, schema enum bump, three
   new fixtures, post-release Gemini D.5 rerun closing the v1.9.5
   caveat, full D.2–D.6 lifecycle artifacts, spec, tracker, retro,
   CHANGELOG, and ROADMAP updates.
2. `6706181 v1.9.6 close verify-gate-commands silent-skip (PR #38
   review)` — review-feedback fix to `scripts/verify-gate-commands.sh`
   where the `while read ... < rows_file` loop's stdin was being
   consumed by `eval "$cmd"`, silently skipping any gate prerequisite
   after a stdin-reading command. One-line `</dev/null` on `eval`;
   post-fix the verifier reports 15/15 PASS for the v1.9.6 manifest.
3. `b439e05 v1.9.6 exempt transcript dirs from whitespace check (PR
   #38 review)` — review-feedback fix to `.gitattributes` exempting
   `review-board/*-transcripts/*` from the strict trailing-whitespace
   check (mirroring the existing `.raw/` + `.prompts/` exemptions),
   so `git diff --check` no longer flags ~312 trailing-whitespace
   diagnostics in the hash-bound codex output captures.

## Key decisions

- **Closure of `ra-v195-claude-self-d5-verifier` via post-release
  evidence, not v1.9.5 tag rewrite.** Gemini (`gemini-3.1-pro-preview`)
  re-verified the v1.9.5 D.5 evidence categories under a non-claude
  family and approved all six (E1–E6). The rerun artifact lives at
  [`review-board/v1-9-5-framework-slice-self-receipting-D.5-gemini-verifier-rerun-v1.9.6.md`](../../review-board/v1-9-5-framework-slice-self-receipting-D.5-gemini-verifier-rerun-v1.9.6.md).
  v1.9.5 release tag and body remain unchanged.

- **Version-gated rule widening.** Provider equality fires for
  `manifest_version >= "1.9.6"` via the existing `_ver_tuple()` /
  `same_provider()` helpers. v1.9.5 fixtures and any deployed v1.9.5
  manifests stay valid under the rule they were authored against.
  The plan initially considered forward-porting v1.9.5 fixtures to
  add `re_adjudication_ref` everywhere; the audit confirmed all 10+
  fixtures would need re-jiggering. Version-gating (in-pattern with
  the existing `v171_required_phase_clarity` gate at line 1077) was
  cleaner.

- **v1.9.6 lifecycle ran genuinely cross-family.** All three D.2
  lenses dispatched via real `codex exec` (gpt-5.5); D.5 via real
  `gemini -p`. The host-classifier carry-forward that affected
  v1.9.3 / v1.9.4 / v1.9.5 did NOT apply. The v1.9.6 D.6 carries no
  operator-judged same-family caveat.

- **D.4 closed one in-slice finding (F1-ALIGN).** Codex D.2 alignment
  caught a miswired manifest cardinality_assertion whose grep window
  was too narrow to capture the load-bearing `same_provider` call.
  Tightened the grep target and widened the `-B` context.

- **Three D.2 adversarial caveats deferred to v1.9.7.** F1-ADV
  (manifest_version semver tolerance), F2-ADV (queue-item integrity
  layering), F3-ADV (transcript SHA semantics). All are pre-existing
  framework-level layering concerns, not regressions introduced by
  v1.9.6. Recorded in the v1.9.6 retro with concrete remediation
  paths.

## Alternatives considered

- **Forward-port v1.9.5 fixtures** instead of version-gating —
  rejected after audit. Would have required adding either fake
  `harness_blocked_providers[]` entries for the same-provider
  self-review case, or a new "self_review_dogfood" blockage category
  that doesn't cleanly exist. Forward-porting also implies
  retroactively re-judging v1.9.5 evidence under a rule it wasn't
  authored against.

- **Strict-P3 certification for v1.9.6.** Out of scope by Phase A
  decision. v1.9.6 is `framework-lifecycle` mode with
  `merge_authority: recommendation_only`. Strict-P3 would have
  required a full real strict-provider dispatch lifecycle which
  expands beyond the dogfood-closure scope.

- **GPT-via-Codex for the cross-family rerun.** Rejected after probe:
  `model-availability-probe.sh` failed for `gpt-5`, `gpt-5-codex`,
  `gpt-4.1`, and `gpt-4o` under the host's ChatGPT-account Codex.
  Gemini was the cleanly available non-claude / non-openai route.

- **In-PR fix vs v1.9.7 defer for the `verify-gate-commands.sh`
  silent-skip.** Initially the bug looked deferrable (pre-existing,
  not v1.9.6-introduced). Chose in-PR fix because the bug HIDES
  v1.9.6's own gate enforcement (only 8 of 15 rows executed), so
  letting it ship would undermine the slice's load-bearing gate
  claims.

## Impacts

- **Verifier doctrine.** The orchestrator-artifact re-adjudication
  overlap rule is now provider-equality (version-gated). Future
  v1.9.6+ framework slices must honor it; the `claude-opus` author +
  `claude-sonnet` D.5 case the v1.9.5 retro flagged now fires the
  rule.

- **Schema.** `manifest_version` enum now accepts `"1.9.6"`. v1.9.5
  schema fields unchanged.

- **Verifier tooling.** `scripts/verify-gate-commands.sh` no longer
  silently skips gate prerequisites after a stdin-reading command.
  `.gitattributes` exempts cross-family transcript directories from
  whitespace validation.

- **Open issues.** [#26](https://github.com/ohjonathan/llm-dev-framework/issues/26)
  and [#27](https://github.com/ohjonathan/llm-dev-framework/issues/27)
  remain v1.10.0 candidates (per orchestrator prompt's scope policy).
  Three v1.9.7 candidates added: F1/F2/F3-ADV.

- **Documentation graph.** Ontos doc count now 73 (was 70 pre-slice).
  New docs: v1.9.6 spec, tracker, manifest, retro, six review-board
  artifacts plus the post-release Gemini rerun.

## Testing

- `bash scripts/verify-all.sh` on post-merge `main` →
  `verify-all: PASSED`. All 11 v1.9.5 fixtures + 3 new v1.9.6 fixtures
  green.
- `bash scripts/verify-gate-commands.sh --manifest manifest/v1.9.6-self-receipting-dogfood-readjudication.yaml` →
  `OK (15 passed)` (was `OK (8 passed)` pre-fix).
- `bash scripts/verify-schema.sh --manifest manifest/v1.9.6-self-receipting-dogfood-readjudication.yaml` → OK.
- `bash scripts/verify-re-adjudication.sh manifest/v1.9.6-self-receipting-dogfood-readjudication.yaml` →
  `PASS — queue has 0 item(s)` (vacuous, by Phase A Q3 design).
- `bash scripts/verify-frontmatter.sh` → OK.
- `bash scripts/verify-version-bump.sh` → OK.
- `git diff --check origin/main...HEAD` → exit 0 (was ~312 lines pre-`.gitattributes` fix).
- Strict-P3 issue-5 production fixture under `--mode strict-p3` →
  `status=strict_p3_review_complete`, exit 0 (unchanged).
- Slice branch deleted on origin and locally; `git fetch --prune`
  cleaned the stale tracking ref.
