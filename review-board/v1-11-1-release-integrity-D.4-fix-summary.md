---
phase: "D.4"
role: "fix-author"
family: "claude"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---
# D.4 Fix Summary — v1-11-1-release-integrity

Fix round for the D.3 canonical verdict
(`review-board/v1-11-1-release-integrity-D.3-verdict.md`,
Request changes, blocker D3-1). All six findings addressed; nothing
deferred except the documented D3-6 acceptance.

| D.3 ID | Source | Fix | Regression pin |
|---|---|---|---|
| D3-1 (blocker) | ADV-1 | Banner check v2: the checked line is the first non-blank line OUTSIDE HTML comments (`_first_visible_line()` — a hidden `<!-- v3.1.0 -->` above a stale visible title no longer passes), and the version must match with boundaries (`(?<![0-9A-Za-z.\-])v<cur>(?![0-9A-Za-z\-])` — `v3.1.0-beta` no longer passes via substring). | `examples/live-docs-version-fixture.sh` cases 6–7 |
| D3-2 (should-fix) | PEER-2 / ALIGN-1 | Lazy derivation: `current_version` starts `None`, policy files merge first, derivation runs only if still unset — an explicit policy value now rescues an underivable CHANGELOG exactly as the diagnostics promise. | cases 3–5 |
| D3-3 (should-fix) | PEER-1 | Banner entries are repo-contained: absolute paths rejected outright; resolved paths must stay under the repo root; both fail closed with named hits instead of reading outside-repo files. | case 8 (two sub-cases) |
| D3-4 (should-fix) | ADV-3 | The release-heading regex accepts `[—–-]` dash variants and capitalized `(Released`, updated TEXTUALLY IDENTICALLY at all four sites (three in verify-version-bump.sh, one in cmd_verify_live_docs). | `examples/tag-parity-fixture.sh` cases 5–6 |
| D3-5 (nit, downgraded by D.3) | ADV-2 | Per the D.3 ruling, top-released-heading semantics are spec-defined (CHANGELOG is newest-first by contract); a comment now records the ordering assumption explicitly. | — (documented) |
| D3-6 (nit) | ADV-4 | Accepted as narrow debt with an explicit code comment: the grandfather list is keyed by version string; semver forbids re-releasing a published version, and the nine grandfathered strings are permanently dead. | — (documented) |

## Verification after fixes

- `examples/live-docs-version-fixture.sh`: 9 assertions pass.
- `examples/tag-parity-fixture.sh`: 6 assertions pass.
- `bash scripts/verify-all.sh` exits 0 end-to-end (live-docs stage wired).
- shellcheck clean on every touched file.

## Round 2 (ADV-R2-1)

The round-2 closure check
(`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r2.md`)
closed D3-2/D3-3/D3-4 and the original D3-1 reproductions (including
fresh multi-line-comment, same-line-comment, symlink-escape, and
old-style-heading probes), and found one residual in the same guard:

| ID | Fix | Regression pin |
|---|---|---|
| ADV-R2-1 (should-fix; D3-1 residual) | `.` added to the lookahead of the banner boundary regex — `v3.1.0.1` no longer satisfies the check by prefix. The strictness consequence (a banner ending `v<cur>.` with a literal sentence period now fails) is accepted: titles do not end in periods, and false-stale is the safe direction. | `examples/live-docs-version-fixture.sh` case 7b |

Round-2 hardening notes recorded, not fixed (per the reviewer's own
non-blocker labeling): a non-title first visible line naming the
current version passes (the check's stated scope is first-visible-line,
not first-H1); a lowercase bare `— released` heading is not counted by
the parity regex (matches no real CHANGELOG style).

## Round 3 (ADV-R3-1)

The round-3 closure check
(`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r3.md`)
closed ADV-R2-1 and demonstrated a fresh evasion class: Markdown syntax
that is invisible when rendered — a current-version link DESTINATION
after a stale visible title, and a `[//]: # (v<cur>)` reference-comment
line — satisfied the raw-text regex.

| ID | Fix | Regression pin |
|---|---|---|
| ADV-R3-1 (should-fix; D3-1 residual class) | The banner check now approximates RENDERED text: `_visible_text()` strips inline link/image destinations and raw HTML tags before matching, and `_first_visible_line()` skips Markdown link-reference definitions (including the `[//]: # (...)` comment idiom). Strictly fail-closed: hidden-syntax versions stop counting; visible text untouched. Positive control pins that a legitimate title with a trailing CI badge still passes. | `examples/live-docs-version-fixture.sh` cases 7c–7e |

Scope statement for the closure rounds: the banner guard's contract is
"the first VISIBLE (rendered-text approximation) line names the exact
current version." Stripped syntax: HTML comments, raw HTML tags,
link/image destinations+titles, link-reference definitions. Evasions
requiring a full Markdown rendering engine beyond this approximation
are hardening notes, not blockers — the guard defends against drift
and casual masking, not a hostile README author with commit access
(who could simply edit the checker).

## Round 4 (ADV-R4-1 / ADV-R4-2)

The round-4 closure check
(`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r4.md`)
closed ADV-R3-1 (both reproductions + positive control) and found two
in-scope parser gaps in the stripping itself — both the same defect
class (regex stops at the first delimiter inside quoted/nested
content):

| ID | Fix | Regression pin |
|---|---|---|
| ADV-R4-1 (should-fix) | `_strip_link_spans()` replaces the `\]\([^)]*\)` regex with a paren-depth + quote-aware scanner — a quoted link TITLE after a balanced-paren destination no longer leaks into the matched text; unbalanced spans strip to end of line (fail-closed). | `examples/live-docs-version-fixture.sh` case 7f |
| ADV-R4-2 (should-fix) | `_strip_html_tags()` replaces the `<[^>]*>` regex with a quote-aware scanner — a `>` inside a quoted attribute no longer terminates the tag span; unclosed tags strip to end of line (fail-closed). | case 7g |

Fixture now 15 assertions; suite green.

## Round 5 (ADV-R5-1 / ADV-R5-2)

The round-5 closure check
(`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r5.md`)
closed ADV-R4-1/ADV-R4-2 and found two final in-scope gaps, both
CommonMark-semantics details in the scanners:

| ID | Fix | Regression pin |
|---|---|---|
| ADV-R5-1 (should-fix) | `_strip_link_spans()` honors backslash escapes — `\)` in a destination no longer closes the span early and leaks the quoted title. | `examples/live-docs-version-fixture.sh` case 7h |
| ADV-R5-2 (should-fix) | `_strip_html_tags()` recognizes inline HTML comments and consumes to `-->` (not the first `>`); unterminated comments strip to end of line (fail-closed). | case 7i |

Fixture now 17 assertions; suite green.

## Round 6 (ADV-R6-1/R6-2/R6-3) — structural convergence

The round-6 check
(`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r6.md`)
closed ADV-R5-1/R5-2 and found three more in-scope stripping gaps
(pointy-bracket destinations with `)`; multi-line reference-definition
titles; escaped `]` in reference labels). All three are fixed
concretely (cases 7j–7l), AND the matching strategy is now inverted to
end the arms race structurally:

**Conflicting-version-token rule.** Every leak vector across six rounds
smuggled the CURRENT version past a STALE visible title — and the stale
token is, by definition of the drift class, visible on the raw line.
The banner check now ALSO fails if any version-shaped token
(`v\d+\.\d+\.\d+`, same boundaries) on the RAW banner line differs from
the current version (`conflicting-version-token` hit, case 7m). Hidden
current-version smuggling is therefore irrelevant to the stale-title
class: the stale token itself fails the check no matter what else
leaks. The visible-text approximation remains as defense for
versionless-title masking only.

Consequence accepted and recorded: a banner line legitimately naming an
older three-component version alongside the current one (e.g.
"v3.1.0 (formerly v3.0.0)") now fails — banner lines must name exactly
one version. This strictness is the point of the guard.

Fixture now 21 assertions; suite green; the real repo's README passes.

## Round 7 (ADV-R7-1)

The round-7 check
(`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r7.md`)
confirmed the structural rule holds — the reviewer's own probes show
the stale-title drift class cannot be reopened ("adding a stale
visible token to the same vector is caught by
conflicting-version-token") — and found one residual in the WEAKER
versionless-title class:

| ID | Fix | Regression pin |
|---|---|---|
| ADV-R7-1 (should-fix) | `_visible_text()` strips the second label of full reference-style links (`[docs][label]` renders only "docs"); standalone shortcut references (`[v1.2.3]`) DO render their text and are kept. | `examples/live-docs-version-fixture.sh` cases 7n–7o |

Fixture now 23 assertions; suite green.

## Round 8 (ADV-R8-1) and the versionless-class queue ruling

The round-8 check
(`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r8.md`)
re-confirmed the structural stale-title closure and found ADV-R8-1:
image ALT text (`![v<cur>](badge.svg)`) counted as visible text in the
versionless-title class.

| ID | Fix | Regression pin |
|---|---|---|
| ADV-R8-1 (should-fix) | Whole image spans (`![alt](dest)` / `![alt][ref]`) are stripped — alt text is not rendered when the image displays. The span consumers were refactored into shared escape/quote/depth-aware helpers (`_consume_paren_span`, `_consume_bracket`). | `examples/live-docs-version-fixture.sh` cases 7p–7q |

**Queue ruling (orchestrator, recorded for D.6):** rounds 7 and 8 each
produced exactly one new vector in the versionless-title class, which
the reviewers themselves scope-capped to should-fix ("no stale version
claim is being masked"). The drift class this deliverable exists to
close has been structurally closed since round 6 and has survived two
rounds of explicit reopen attempts. Per the D.3 disposition language
("should-fix items... unless explicitly queued with rationale"),
any FURTHER versionless-class vectors found from round 9 on are
QUEUED to the v1.12.0 `_lib` consolidation (where the visible-text
approximation becomes a shared, unit-tested module) rather than fixed
in-slice. Rationale: the class is unbounded in the tail (CommonMark
has a long syntax inventory), each vector is severity-capped below
blocker, and per-vector patching in a 2,000-line wrapper is exactly
the anti-pattern the v1.12.0 slice exists to end.

Fixture now 25 assertions; suite green.

## Round 9 (ADV-R9-1) — selection-semantics restructure

The round-9 check
(`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r9.md`)
honored the queue ruling (one versionless vector reported as
queued-hardening) and correctly escalated ADV-R9-1 as OUTSIDE the
queued class: a `<script>` line renders to nothing but was selected as
the banner line, shielding the real stale title on the next line from
both the matcher and the conflicting-token rule — reopening the
stale-title class via line SELECTION rather than same-line leakage.

| ID | Fix | Regression pin |
|---|---|---|
| ADV-R9-1 (blocker) | Selection now uses the same visibility semantics as matching: `_strip_blocks()` removes HTML comments and script/style elements INCLUDING bodies block-level (multi-line, case-insensitive, fail-closed on unterminated, newline-preserving for line numbers), and `_first_visible_line()` skips any remaining line whose `_visible_text` is empty. A hidden line can never be the banner line; the first RENDERING line is checked by both rules. | `examples/live-docs-version-fixture.sh` cases 7r–7s |
| (bonus) round-9 queued-hardening item | Closed by the same restructure — script content is stripped entirely, so it cannot satisfy a versionless title either. | case 7t |
| (positive control) | An image-only first line yields to the real title beneath it. | case 7u |

Fixture now 29 assertions; suite green.

## Round 10 (ADV-R10-1) — raw-line invariant restored

The round-10 check
(`review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r10.md`)
confirmed the round-9 closures and rendered-text selection hold, and
caught a regression the round-9 restructure itself introduced: the
conflicting-token rule was scanning the BLOCK-STRIPPED banner line, so
comment/script-embedded conflicting tokens on the banner line stopped
counting — violating the recorded raw-line invariant.

| ID | Fix | Regression pin |
|---|---|---|
| ADV-R10-1 (blocker) | `_first_visible_line()` now returns (line_no, stripped_line, raw_line): selection and matching keep rendered-text semantics; the conflicting-token rule scans the RAW source line at the selected line number (exact mapping — block stripping preserves newline counts and only truncates trailing content). Hit messages report the raw line. | `examples/live-docs-version-fixture.sh` cases 7v–7w |

Fixture now 31 assertions; suite green.

## Verdict

Concur

All findings through round 10 closed. Both structural closures hold by
construction again: selection = first line with rendered text; matcher
= visible text of that line; token rule = raw text of that same line.
Round-11 final gate dispatched under the standing queue ruling.
