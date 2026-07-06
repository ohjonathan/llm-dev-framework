---
id: eh14-advslot-B.1-claude-adversarial
deliverable_id: eh14-advslot
phase: B.1
role: adversarial
family: claude
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# Adversarial Review — eh14-advslot / B.1 / claude

## 1. Input boundary attestation

The dispatched prompt exposed only: operational preflight (identity/location,
process/output-hygiene, command syntax, source references, raw inventory), the
diff/artifact bytes, and the governing spec bytes. The preflight explicitly
disclaimed result summaries ("No command result summaries, prior-reviewer
summaries, or correctness conclusions are provided in this preflight block")
and none were present. No suite outcome, prior approval, guard-discharge,
coverage-sufficiency, or "matches spec" claim was pre-filled. **No blocker
against prompt assembly.**

Provider check: author family `codex`, adversarial family `claude` — distinct
providers, no same-provider halt.

Live-dogfood corroboration: I scanned the real board artifacts for the
canonical substantive phrases. `review-board/eh14-advslot-operational-preflight.md`
is clean. `review-board/eh14-advslot-B.1-dispatch-intent.yaml` line 10 matches
the substring `certified`, but the field is `strict_p3_certified: false` — a
negative status field (orchestrator bookkeeping, not rendered into this
adversarial prompt), not an assurance leak.

## 2. Invariant re-derivation

Re-derived from spec `docs/v2/specs/v2-eh14-adversarial-slot-asymmetry-spec.md`
and the diff:

- **I1.** Template 05 must drop the substantive-facts intake, `AUTHOR_RISK_LEVEL`
  (frontmatter + body), the Codex targeted-prompt pattern, and the
  orchestrator "identifies the 2–3 highest-risk surfaces" pre-identification;
  and must carry the operational/diff/spec boundary, the fixed falsification
  stance, the four generic hunt-list classes, and repro-required-per-finding
  (§4.2, §4.5, §4.6).
- **I2.** Templates 03/04/06 and `scripts/dispatch-family-review.sh` are
  byte-unchanged; asymmetry lives in prompt bytes, not wrapper behavior
  (§4.3, §4.4, §9).
- **I3.** No new evidence label, receipt field, or `strict_p3_core` change
  (§9); frontmatter⇔body token sync preserved after token removal.
- **I4.** Board roster is cross-provider with codex author-barred from review
  seats (§4.7); D.6 final-approval by author/orchestrator is permitted only
  when backed by real non-author review receipts (framework.md P9, L207/L549).

## 3. Assumption attack

| Assumption | Why it might be wrong | Impact if wrong | Reproduction / proof |
|------------|------------------------|-----------------|----------------------|
| The EH-14 fixture protects the *real* dispatch path from substantive-phrase leaks | The stripping renderer `render_adversarial_operational_preflight` lives only in the fixture; the dispatch wrapper is forbidden to change (§4.4/§9), so no production classifier exists | A real adversarial dispatch could leak "the suite passed" and the fixture would stay green | `examples/eh14-adversarial-slot-asymmetry-fixture.py:85-98,252` — renderer is fixture-local; `grep -rn render_adversarial_operational_preflight` finds no production caller. Disclosed in docstring L15-17; spec-consistent. Mitigated: live scan (§1) shows the actual B.1 operational-preflight is clean. static-inspection → Minor. |
| `G-blocker-closure` reliably fails closed on an open preserved blocker | It greps only `- **ID:**` bullets; a different verdict format would fall open | Open blocker merges silently | Refuted: `templates/06-meta-consolidator.md:364-372` emits exactly the `- **ID:**` bullet under `## Preserved blockers (merge-blocking)`; formats match. |
| The awk range in the gate could be closed early by a `## `-line inside a blocker body, hiding IDs | Range terminator is `/^## /` | Open blocker hidden → fail-open | Refuted by T-FT probe (§4): the ID row is the first bullet of each block per Template 06 ordering, so it surfaces before any injected `## ` closes the range → still fails closed. |

## 4. Failure mode analysis

| Failure | How it happens | Would we notice? | Reproduction / proof |
|---------|----------------|------------------|----------------------|
| Frontmatter/body token desync after removing `AUTHOR_RISK_LEVEL` | Optional token removed from frontmatter but referenced in body (or vice versa) | Yes — verify-frontmatter | `bash scripts/verify-frontmatter.sh` → `OK (frontmatter ⇔ body for all templates)`, rc=0. `grep -n AUTHOR_RISK_LEVEL templates/05-...md` → none. |
| Forbidden-path drift (dispatch wrapper / T03/04/06) | Incidental edit | Yes — G-scope-lock | `git diff --name-only origin/main -- scripts/dispatch-family-review.sh templates/03-review-board-peer.md templates/04-review-board-alignment.md templates/06-meta-consolidator.md` → empty. |
| **T-FT (tier-fallthrough) on G-blocker-closure**: structural match in a tier rejected, looser tier silently passes | Missing verdict / missing heading / injected `## ` line in a blocker body | Yes — each tier is terminal & fail-closed | Missing file → echo+exit0→gate expects nonzero→fails closed; missing heading → same; injected `## ` → probe still surfaces the ID: `printf '## Preserved blockers (merge-blocking)\n- **ID:** X-9\n- **Description:** see ## injected\n...' \| awk '/^## Preserved blockers/{f=1;next} /^## /{f=0} f' \| grep -E '^- \*\*ID:\*\*'` → matches (rc=0), gate fails closed. |
| verify-all does not actually run the fixture | Misregistration in `scripts/verify-all.sh` | Yes | Diff hunk registers `python3 "$bundle/examples/eh14-adversarial-slot-asymmetry-fixture.py"` and appends to `failed` on nonzero — correct pattern. |

## 5. Diagram completeness attack

The artifacts under edit (Template 05, fixture, verify-all, manifest, tracker
row) contain no state/sequence/architecture diagrams in the diff. The spec's
diagrams (§10) live in the frozen spec, not under edit here. No prose/diagram
error-path mismatch is in scope. No finding.

## 6. Edge case inventory

- Empty preserved-blocker section (`None.`) → gate accepts (rc≠0 path). ✓
- Missing verdict file / missing heading → gate fails closed. ✓ (§4)
- Blocker body containing a `## ` markdown line → ID still surfaces. ✓ (T-FT probe)
- Substantive phrase embedded as a substring of a neutral field
  (`strict_p3_certified: false`) → not rendered into the adversarial prompt;
  the fixture's line-level `assert_absent` would flag it only if it appeared in
  a review-input block, which it does not.
- Heading suffix variance (`## Preserved blockers (merge-blocking)`) → both the
  gate grep (`^## Preserved blockers`) and fixture awk match on prefix. ✓

## 7. Security surface

No authN/authZ, injection, deserialization, SSRF, or secret-exposure surface:
the diff is prompt-template text, a self-contained Python fixture reading
in-repo templates + writing to `tempfile.TemporaryDirectory()`, a shell
registration line, and manifest/tracker metadata. The fixture executes only
`bash scripts/verify-blind-review.sh` and in-repo Python; no network, no
untrusted input, no credentials. The manifest forbids the `strict_p3_core`
symbol and leaves the dispatch wrapper untouched, so no trust-tier or evidence
path is introduced.

## 8. Issues found

### Blocking (Critical)

None. No failure hypothesis reached a reproduction that breaks a spec-derived
invariant.

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| — | none | — | — | — | — | — |

### Should-fix (Major)

None.

### Minor

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| X-1 | Fixture proves EH-14 asymmetry via a fixture-local stripping renderer, not the production dispatch path (which, per §4.4/§9, has no automated classifier). It cannot catch a real dispatched adversarial artifact that leaks a substantive phrase. | `examples/eh14-adversarial-slot-asymmetry-fixture.py:85-98,252` | static-inspection | `grep -rn render_adversarial_operational_preflight .` → only fixture defines/uses it | Fixture asserts a hypothetical renderer + clean hand-built prompt; real dispatch relies on template text + orchestrator discipline | Disclosed in docstring and spec-consistent; optionally add a board-time scan of the real `eh14-advslot-*-operational-preflight` artifact for `SUBSTANTIVE_PHRASES` (I ran that scan manually in §1 — clean). |
| X-2 | Blind-review scenario is a positive-control tautology: `prompt.md` is literally the concatenation of the four declared blocks, so `--max-residual-bytes 0` coverage is guaranteed by construction and does not exercise a realistically token-substituted prompt. | `examples/eh14-adversarial-slot-asymmetry-fixture.py:298` | static-inspection | Read L298: prompt = `template_05 + operational + diff + spec` | Proves the harness accepts a well-formed prompt; does not prove a rendered prompt with role-header substitutions stays zero-residual | Optional; low value — the residual harness is exercised elsewhere. |

## Verdict

Approve

The implementation faithfully realizes the frozen EH-14 spec. Verified by
direct-run: the fixture passes (rc=0), frontmatter⇔body is synchronized after
`AUTHOR_RISK_LEVEL` removal, the forbidden paths (dispatch wrapper, Templates
03/04/06) are byte-unchanged, `verify-p3` reports strict-P3 satisfied, and the
`G-blocker-closure` gate is fail-closed and matches Template 06's real
`- **ID:**` preserved-blocker format (including under a `## `-injection
tier-fallthrough probe). The Template-05 rubric correctly drops the
substantive-facts intake, the Codex targeted-prompt pattern, and the
orchestrator highest-risk pre-identification, and adds the operational/diff/spec
boundary, the fixed falsification stance, the four generic hunt-list classes,
and repro-required-per-finding. The live B.1 dispatch inputs I received and the
real operational-preflight artifact carry no substantive assurance claims. Only
two Minor coverage observations remain, both disclosed and spec-consistent; no
blocker or should-fix.

## Notes

- Evidence: `direct-run` for fixture / verify-frontmatter / verify-p3 /
  blind-review (via fixture) / git-diff / T-FT probe; `static-inspection` for
  the two Minor coverage observations. Both are within the declared
  `direct-run` evidence cap.
- File-existence attestation: branch `v2/eh14-advslot`, HEAD
  `bffbbbccade5070eeebd929016de4e4f6ff02a6b` (== origin/main; the reviewed
  changes are the working-tree diff on this branch). `verify-blind-review.sh`
  and `_fixture_lib.py` confirmed tracked via `git ls-files`.
- Attack-surface derivation:

| Attack surface | In scope? | Evidence attempted | Result |
| --- | --- | --- | --- |
| Template 05 rubric content (dropped tokens / added stance+hunt-list+repro) | yes | fixture required/forbidden-bit checks (direct-run) + diff read | clean — all removals/additions present |
| Frontmatter⇔body token sync after `AUTHOR_RISK_LEVEL` removal | yes | `verify-frontmatter.sh` (direct-run) | OK |
| Forbidden-path byte-invariance (wrapper, T03/04/06) | yes | `git diff --name-only origin/main` (direct-run) | empty (unchanged) |
| `G-blocker-closure` gate fail-closed + real-format match | yes | fixture gate assertions + Template 06 format grep + T-FT probe (direct-run) | fail-closed; matches `- **ID:**` |
| Live adversarial-prompt substantive-phrase leak (dogfood) | yes | python phrase-scan + received-prompt inspection (direct-run) | operational-preflight clean; prompt carried no result claims |
| Fixture asymmetry coverage vs production dispatch path | yes | fixture read + spec §4.4 (static-inspection) | fixture-local renderer only (Minor X-1) |
| P3 cardinality / roster provider-diversity + codex-at-D.6 legitimacy | yes | `verify-p3.sh` (direct-run) + manifest + framework.md P9/L207/L549 | OK — cross-provider; author D.6 gate permitted with non-author receipts |
| verify-all registration correctness | yes | diff-hunk read (static-inspection) | correct |
| Runtime dispatch-wrapper prompt-hashing behavior | no | — | out of scope: §4.4/§9 forbid wrapper edits; unchanged |
| `strict_p3_core` semantics | no | — | out of scope: manifest `forbidden_symbols`; not touched |
