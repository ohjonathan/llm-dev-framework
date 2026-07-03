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

## G1 delta re-review round (D.4 → D.2/D.5)

After the original D.2/D.5 board landed, a merge-gating defect surfaced on the **integration tree**
and was fixed in-slice at D.4. A fresh 3-family delta board re-reviewed the G1-fixed code; this
section records the G1 fix, the delta-board outcome, and the resulting Finding-B disposition update.

**G1 = the hash-pinned, at-rest-only redaction exemption.** T2's hardened KV-literal / comment-key
scanner (`route_redaction.scan_text_for_secrets`) is correct at capture time, but on the integration
tree the committed-artifact RE-SCAN in `verify-family-dispatch.sh` retroactively FAILED
`verify-family-dispatch` on **FOUR historical GLM bundles** —
`eh-1-route-trust-pins-D.2-glm-peer` (merged via **PR #142**, on origin/main) plus the Wave-1 trio
`v2-wave1-RP4` **B.1 / D.2 / D.5** glm bundles. The flagged bytes are *illustrative fake secrets*
(`#api_key: <lit>`, `token: <lit>`, `api-key: <lit>`) baked into historical GLM review prose /
stderr sidecars that validated clean before the hardening. That retroactive failure breached runbook
**§8** ("existing receipts validate unchanged") and **§11** (grandfathered historical receipts), and
editing those receipts to satisfy the new scanner is a **§2 hard stop** (no restamping).

The fix (`manifest/redaction-at-rest-exemptions.yaml` + `route_redaction.scan_committed_artifact`,
wired ONLY into verify-family-dispatch's two committed-file re-scan sites) restores §8/§11 **without
modifying any historical receipt**: the registry pins each of the **9** flagged files read-only by
exact `(path, sha256)`, and the exemption is **void on edit** (any byte change → different sha →
scanned in full). `scan_text_for_secrets` is byte-unchanged; capture-time, cache, and run-state
persist paths never consult the registry, so a new secret is caught exactly as before.

**Delta board outcome.**

| Phase | codex | gemini | glm | Result |
|---|---|---|---|---|
| D.2 delta (code) | Approve (adversarial) | Approve (alignment) | Approve (peer) | 3-family cert PASS |
| D.5 delta (verify) | Request changes² (verifier) | Approve (verifier) | Approve (verifier) | Resolved → `strict_p3_review_complete` |

- **D.2 delta — 3-family Approve.** codex verified at-rest-only scope (confined to
  `scan_committed_artifact`, wired into the two re-scan sites only), void-on-edit, exact `(path,
  sha256)` matching with no path/sha fallback, the 9 registry entries, `scan_text_for_secrets`
  byte-unchanged, and no receipt-inventory edits.
- **D.5 delta — gemini + glm Approve; codex "Request changes" ADJUDICATED as resolved.** codex's
  verifier verdict was **Request changes**, but its ONLY "Not satisfied" row was a *mid-D.5
  sequencing observation* — "lifecycle stayed pending because D.5 verifier receipts are still absent"
  — i.e. the arbiters were not yet green because the D.5 board it was itself part of had not finished
  landing its receipts. Every SUBSTANTIVE check was **Satisfied**: G1 is at-rest-only + void-on-edit +
  does not weaken capture-time detection; the negative fixture fail-closes; credential-free verify-all
  is clean bar the operator-local live-probe; and the D.2 delta board is all-Approve. That sequencing
  state is now **RESOLVED**: with all three D.5 receipts present,
  `verify-lifecycle.sh manifest/v2-wave2-RP4.yaml --mode strict-p3` returns
  `status=strict_p3_review_complete` (exit 0, re-confirmed this round). It is **not** a code-fix
  blocker.

**Finding-B disposition update.** Finding B (the T2-hardened scanner retroactively failing
`verify-family-dispatch` on the four historical GLM bundles, breaching §8/§11) was previously carried
as an **accepted exemption / tooling follow-up**. It is now **FIXED in-slice via the G1 hash-pinned
at-rest exemption; §8/§11 restored; the 3 negative fixtures prove at-rest-only + void-on-edit +
capture-time-ignores-registry.**

## Preserved blockers

**None.** The five codex findings are CLOSED (fixed + regression-pinned in-wave, not re-raised).
D2-CODEX-RP4-002 is an ACCEPTED should-fix residual (visible obfuscation, unbounded class,
cross-family Approve + operator sign-off) — a tracked follow-up, not a merge blocker. Finding B is
FIXED in-slice by the G1 at-rest exemption (§8/§11 restored, no historical receipt modified). No
blocker carries forward to D.4.

## Verdict

Approve³

² codex's D.5 delta verdict reads **Request changes**, but — mirroring the codex-D.2 footnote above —
its sole "Not satisfied" row is a mid-D.5 *sequencing* artifact ("lifecycle stayed pending because
D.5 verifier receipts are still absent"), not a G1 code finding; every substantive check was
Satisfied. RESOLVED once the three D.5 receipts landed:
`verify-lifecycle.sh --mode strict-p3` = `strict_p3_review_complete` (exit 0). Not a merge blocker.

³ Verdict **Approve** stands over the G1-fixed code: D.2 delta 3-family Approve; D.5 delta gemini +
glm Approve with codex's Request-changes adjudicated (footnote ²) as a resolved sequencing note.
Preserved blockers: None.
