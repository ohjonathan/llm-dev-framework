# i125-eh15c — local self-review (non-certifying)

**Interim, NON-CERTIFYING evidence.** Author family = Claude/Anthropic, which is
excluded from every countable certifying seat. This self-review does not
substitute for the external verifier board; it records the author's own
adversarial pass before the maintainer authorizes external transmission.
Certification is HELD; none is claimed.

## Scope discharged (2026-07-18 maintainer ruling)

- [x] **(1) Mechanical raw-`sqlite3.connect` guard** — `scripts/verify-defense-in-isolation.sh` + `scripts/_lib/raw_sqlite_scan.py`, registered in `scripts/verify-all.sh`. Executable verifier behavior, not docs-only.
- [x] **(2) General defense-in-isolation convention + non-vacuous fixtures** — `docs/specs/i125-eh15c-spec.md` (convention frozen) + `examples/defense-in-isolation/fixture.py` (must-fire, non-vacuity mutation, per-layer isolation) + one new EH-15-B corpus guard class.
- [x] **EH-15-C selective promotion** — the crisp raw-connect guard PROMOTED to a global lint; the fuzzy swallowed-capability-probe REJECTED (recorded, not shipped as a fuzzy grep).

## Adversarial self-checks

- **Bypass via heredoc?** No — shell-embedded Python (`python3 - <<'PY'` and `python3 -c`) is extracted and AST-parsed; the production `immutable=1` connect in `verify-family-dispatch.sh:516` is detected, and `f.sh`/`g.sh` fixtures prove the vector fires.
- **False-positive on prose?** No — docstrings, string literals, comments, and Markdown are never `Call` nodes / not parsed; the negative-control corpus (comment/docstring/string/Markdown/bare-import/heredoc-prose) yields zero detections. This is why the AST primitive replaces the grep-based parts-bin (which force-counted strings and needed a vacuous allowlist entry).
- **Vacuous guard?** No — `test_non_vacuity_mutation` proves neutering the detection flips reject→pass on an unauthorized connect, so a disabled guard fails the governed suite.
- **Allowlist laundering?** Exact file paths only (no globs / directory exemptions); `production_authorized` may not live under `review-board/`; malformed policy and allowlist rot fail closed; the review-board repro is `archived_excluded`, never a production exception. The per-path count binding catches an **added/removed** connect (count drift); it is **count-drift only** — a same-count in-file move is a documented limitation (not per-site identity), reconciled with the spec/policy under PR-review P4.
- **Boundary minimal + justified?** Yes — the 3 production sites are the only supported connects; each has a purpose justification; the read-only `mode=ro` / `immutable=1` sites are preserved byte-for-byte.
- **Frozen surfaces?** Byte-unchanged vs base `6ab43b8` (run-state engine, `verify-family-dispatch.sh`, `strict_p3_core.py`, receipt/route/capability schemas). No run-state/SQLite/receipt/trust/route/evidence/certification/schema-version/tag/release change.
- **EH-15-C bar honest?** The 10-criterion bar is codified in the spec; the swallowed-capability-probe is rejected against "no semantic guessing" and "zero/low benign hits" — not smuggled in as a fuzzy lint.

## Local verification

Recorded in `docs/logs/2026-07-23_i125-eh15c-implementation.md` and the tracker verification row: guard PASS over the repo (16 connects, all allowlisted); fixture PASS; `verify-eh15b-must-fire-corpus.sh` PASS; schema / p3 / seats OK; frozen-surface + changed-path + `git diff --check` clean; `bash -n` / `py_compile` clean; full `verify-all.sh`; Ontos validation vs base.

## Board outcome (authorized advisory board ran)

The maintainer authorized transmission; the advisory board ran B.1 → D.2 → D.5 (3 of 3 rounds, ceiling). codex/OpenAI: `Request changes` → `Request changes` → **`Approve`**; glm/NeuralWatt: no-verdict (permission-limited) → **`Approve`** → **`Approve`**; gemini/AGY version-gated infeasible. All findings fixed + D.5-verified. Only two route-ready certifying families → **strict-P3 quorum never reached → certification HELD** (none claimed). Final reviewed target `a665e01`.

## Next required decision

Maintainer decision: **merge the draft PR** (advisory board HELD, not strict-P3 certified — mirrors the i87-lean / i129-capture / i124-fb precedents), or hold for a future strict-P3 board (which requires AGY ≥ 1.1.1 to fill the certifying Gemini seat). This session **halts at D.5** and does not merge.
