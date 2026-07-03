---
phase: D.3
role: consolidator
family: claude
deliverable_id: v2-wave2-rp4
status: completed
consolidation_mode: author-direct-with-external-lens
---

# D.3 Canonical Verdict — v2-wave2-rp4 (V2-RP-4 cache/run-state secret hygiene, strict-P3)

Cross-provider strict-P3 board for the **V2-RP-4** cache/run-state secret-hygiene diff (Board A
run-state + Board D cache charters, EH-3 depth-audit fold, cli-probe orphan-pipe fix). Author family
`anthropic` (the fix author) → the review families are **codex** (adversarial / openai), **gemini**
(alignment / google), and **glm** (peer / neuralwatt, attested-third-party) across **B.1**
design-vs-charters + **D.2** code correctness. Consolidation is
`author-direct-with-external-lens` (NOT fast-path): codex's D.2 verdict is **Request changes**, so
the consolidator adjudicates the open finding against the two non-author Approve lenses and the
in-wave fix history rather than rubber-stamping a unanimous board.

## Board outcome

| Phase | codex (adversarial) | gemini (alignment) | glm (peer) |
|---|---|---|---|
| B.1 (design-vs-charters) | Approve | Approve | Approve |
| D.2 (code correctness) | Request changes¹ | Approve | Approve |

¹ codex's D.2 lens ran across four review rounds. It surfaced **6 findings** total; **5 were fixed
in-wave** and codex did **not** re-raise any of them in a later round. The FINAL (round-4) codex
artifact's **sole open finding is D2-CODEX-RP4-002**, adjudicated below as an accepted should-fix
residual (not a merge blocker). gemini and glm reviewed the fixed code and Approve. The B.1 board is
3-family certified (all Approve).

Note: at B.1 the glm adversarial lens independently flagged the same combining-mark split class as
**F1 = informational**, "visible glyph, outside named invisible-smuggling scope" — corroborating the
D2-CODEX-RP4-002 deferral rationale below.

## Blockers found + fixed in-wave

All five codex findings below were reproduced, fixed, and pinned with a regression test in-wave.
codex did not re-raise any of them after the fix.

| id | fix | commit | regression pin |
|---|---|---|---|
| **D2-CODEX-001** | `_strip_zero_width` missed non-`Cf` default-ignorable splices → added `_DEFAULT_IGNORABLE_EXTRA` so invisible default-ignorable code points are stripped before KV capture. | `89833cd1` | `v2-wave2-rp4-d2-splice-urlfrag-fixture.py` (both `scan_text_for_secrets` + `scan_route_profile`) |
| **D2-CODEX-002** | `#` KV-boundary false-positived public URL fragments → `#` is now an OPTIONAL comment marker AFTER a real boundary char (quote/space/brace), so `vault://…#api_key` stays clean while no-space `#api_key:` is still caught. | `89833cd1` | `v2-wave2-rp4-d2-splice-urlfrag-fixture.py` (both scanners; benign-URL clean cases) |
| **D2-CODEX-003** | default-ignorable set incomplete (missing supplemental variation selectors U+E0100..E01EF + plane-14 tags) → completed the default-ignorable property. | `61e14382` | `v2-wave2-rp4-d2-splice-urlfrag-fixture.py` (both scanners) |
| **D2-CODEX-004** | cli-probe `setsid` fallback relied on `timeout`'s child grouping → the probed COMMAND is now the process-group leader with a shell watchdog; whole-group TERM→grace→KILL reaps orphan descendants. | `61e14382` | `v2-wave2-rp4-cli-probe-bounded-completion-fixture.py` (host `perl` + `setsid`-fallback supervisors) |
| **D2-CODEX-RP4-001** | `#api_key:` at the START of a JSON/quoted string value evaded the boundary → added `"` / `'` to the leading boundary class so a quoted-value-leading comment-key is captured. | `ecf2e70f` | `v2-wave2-rp4-d2-splice-urlfrag-fixture.py` (both scanners) |

All fixtures + the redaction regression suite + `scripts/verify-run-state.sh` (C1 g1-g3) pass.
`route_trust.py` and `run_state_store.py` are byte-unchanged vs `origin/main`.

## Documented should-fix residual — D2-CODEX-RP4-002

**Finding.** A **visible** combining-mark splice (`#apíkey:`, which renders with a visible accent
`#apíkey:`) evades the key normalizer: an ordinary (non-`Cf`) combining mark splits the key before
`PROFILE_KV_RE` can capture it, so a raw literal under a visually-spliced key can survive in
run-state / cache serialized bytes. codex logs this as a round-4 blocker
([route_redaction.py:120](/Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py)).

**Adjudication — accepted should-fix residual, NOT a merge blocker.** Rationale:

- **(a) Visible, human-detectable obfuscation.** Unlike the invisible zero-width / default-ignorable
  splice class (D2-CODEX-001/003), which was fixed because it hides from a human reader, this splice
  produces a *visible* accented glyph. It is homoglyph/visible-obfuscation class, not the
  invisible-smuggling class the wave charter targets.
- **(b) Fix is broad and regression-prone.** Stripping/normalizing ALL combining marks (or widening
  the frozen key-capture char class) is a broad change, and the visible-obfuscation / homoglyph space
  is unbounded for a regex+normalizer scanner — chasing it invites false positives on legitimate
  accented content and does not close the class.
- **(c) codex's documented non-convergence on security surfaces.** codex characteristically does not
  converge to Approve on open-ended security surfaces; per board protocol the consolidator adjudicates
  the tail with operator sign-off.

**Cross-family sign-off on the deferral.** The two non-author families reviewed the fixed code and
both **Approve** (gemini alignment; glm peer). The glm B.1 adversarial lens independently classified
this same class as **informational / out-of-named-scope (F1)**. The orchestrator signs off on the
deferral. Recorded as a **tracked follow-up (should-fix)**, not an open blocker.

## Charter check

- **Board A (run-state) upheld.** No secret persists in run-state serialized bytes for the fixed
  class; C1 integrity gates g1-g3 intact (`verify-run-state.sh` PASS); `run_state_store.py`
  byte-unchanged (C1 spine off-limits, consumes hygiene via read-only import).
- **Board D (cache) upheld.** Cache/run-state scans reuse the single trusted `route_redaction`
  detector via the shared `_scan_secret_key_literals` helper — additive only, never lowering an
  existing C1 threshold.
- **Trust isolation upheld.** `route_trust.py` byte-unchanged; the trust-tier predicate is untouched.
- **Scope lock intact.** Only `route_redaction.py` + `cli-probe.sh` + fixtures + manifest touched
  (manifest `allowed_paths`); both `forbidden_paths` byte-unchanged.

## Preserved blockers

**None.** The five codex findings are CLOSED (fixed + regression-pinned in-wave, not re-raised).
D2-CODEX-RP4-002 is an ACCEPTED should-fix residual (visible obfuscation, unbounded class,
cross-family Approve + operator sign-off) — a tracked follow-up, not a merge blocker. No blocker
carries forward to D.4.

## Verdict

Approve
