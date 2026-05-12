---
id: issue-5-lifecycle-receipts-B.1-claude-sonnet-peer-r2
deliverable_id: issue-5-lifecycle-receipts
phase: B.1
role: peer
family: claude-sonnet
status: completed
evidence_labels_used: [direct-run]
---

# Peer review (round 2) — issue-5-lifecycle-receipts B.1 (claude-sonnet)

## Summary

**Approve.** All seven solution components are structurally faithful and
the post-D.4 craft quality is high. The fix pass converted symptomatic
patches into real soundness tightening: hash-binding to dispatch_result
entries, env-guarded `--skip-dispatch-verification`, multi-author
exclusion, XOR closure of the strict/fallback "unknown" loophole,
required frontmatter match, model_assignments precondition, and a
canonical-phrase regex that rejects forged suffixes. `verify-all.sh`
passes end-to-end on the post-fix tree (direct-run, just executed). The
remaining items are minor craft polish, not correctness defects, and
are captured under Should-fix.

## Findings

### Component-by-component (structural fidelity + craft)

**1. `scripts/verify-lifecycle.sh` — strict-P3 verifier.** Faithful to
spec §1. Emits exactly the five named statuses; exit-code semantics are
documented in the file header. The path-jail (`detect_repo_root` walking
up to `.git`/`manifest`/`scripts` markers, then `is_under` containment
check) is implemented at every relative-resolution point and refuses
absolute paths that escape the anchor. `is_hollow` precedence fix
(separated `if field not in r` from `is_hollow(r.get(field))`) cleanly
closes claude-sonnet F-1. The XOR check on
`strict_p3_candidate`/`provider_limited_fallback` (lines 673–685) is
explicit about both `(true, true)` AND `(false, false)` being illegal —
the comment cites ALIGN-BLOCKER-3 directly, good provenance.
Multi-author exclusion (lines 380–408) collects every authoring family
across A/C/D.4 into `author_families`; the per-receipt check uses the
set, not just the canonical first. Hash-binding to dispatch_result
entries (lines 783–837) is the right soundness layer — it cross-checks
prompt_sha256, artifact_sha256, and artifact_path against the cited
dispatch result entry, which is what closes CODE-ALIGN-1 /
ALIGN-BLOCKER-1/2 / SPEC-ADV-3.

**2. `scripts/verify-d6-gate.sh --strict-p3 --manifest`.** Faithful to
spec §2. The strict-row regex
`^{re.escape(STRICT_ROW_TEXT)}(\s*[—\-:.]\s+.+)?$` (verify-d6-gate.sh:239–241,
mirrored at verify-lifecycle.sh:905) accepts a delimited descriptive
suffix but rejects `verified by gemini` or `verified-forged` — the
codex CODE-ALIGN-3 fix is correct. The `--strict-p3` without
`--manifest` path now hard-fails exit 1 (lines 322–333) instead of the
previous advisory exit 0; the diagnostic explains both fix paths
(`--manifest` flag or `deliverable_manifest_path:` frontmatter). The
Reproduction column is never `eval`'d; the manifest path is taken from
the CLI flag or a constrained `re.search` against frontmatter only —
the security boundary is honored.

**3. `scripts/dispatch-family-review.sh --append-receipt`.** Faithful
to spec §3. The four flags (`--append-receipt`, `--phase`,
`--template-id`, `--template-version`) are co-required at arg-parse
time (lines 207–235); the diagnostic explicitly cites the strict-P3
"no unknown loophole" principle. `--phase` is enum-checked against
`{B.1, B.2, D.2, D.5}`; `--round` is integer-validated. The `mkdir -p`
before lock acquisition (line 1848) closes claude-sonnet F-2 cleanly.
Atomic write uses `O_NOFOLLOW` (line 1989) to defend against symlink
race; uniqueness check is on `(phase, role, family, round)`; the
schema_version + deliverable_id mismatch refusals (lines 1947–1958)
prevent accidental cross-deliverable inventory writes.

**4. `scripts/llm-dev verify-lifecycle`.** Faithful to spec §4.
Delegates to `verify-lifecycle.sh --mode strict-p3` with `--allow-warn`
passthrough; usage text in the wrapper explicitly contrasts `verify`
(manifest conformance only) vs. `verify-lifecycle` (lifecycle
execution proof). Adopters don't need to remember `--mode strict-p3`
or framework paths.

**5. Manifest schema additive.** Faithful to spec §5.
`lifecycle_receipt_inventory_path` is added as a top-level optional
scalar (deliverable-manifest.schema.yaml:838–854); not in `required`,
no breaking change. `manifest_version` enum widened additively to
include `"1.6.0"` while preserving every prior value (line 217). The
header comment explicitly documents the additive policy. Existing
v1.0.0–v1.5.0 manifests validate unchanged.

**6. Inventory schema.** Faithful to spec §6. All 20 spec'd receipt
fields are present and required at the schema level;
`additionalProperties: false` at both levels prevents drift; SHA fields
have a `^(sha256:)?[0-9a-f]{64}$` pattern; `phase` is enum-constrained;
`role` is enum `[peer, alignment, adversarial, verifier]`; `round`
defaults to 1 with `minimum: 1`. The header comment lists every
verifier rejection condition — a reader can predict the runtime
behavior from the schema doc alone, which is good craft.

**7. Forbiddance prose.** Faithful to spec §7. Template 07 lines
98–144 add the strict-P3 row template, the forbidden-claims clause,
and the consistency-bound-but-unsigned honest-provenance note.
README §"Scope caveat (issue #5)" (lines 237–252), framework.md §P9
(lines 402–423), playbook.md §"Strict-P3 lifecycle receipts" (lines
1316–1344), and the verify-adopter.sh script-level NOTE banner all
converge on the same canonical phrasing. `verify-adopter.sh` itself
prints the caveat in its success line (lines 81–88), satisfying
acceptance criterion 2.

### Internal consistency

- The strict-row regex is identical between verify-d6-gate.sh and
  verify-lifecycle.sh; the constant `STRICT_ROW_TEXT` is duplicated
  but synchronized.
- `detect_repo_root` walks up to `.git`/`manifest`/`scripts` markers;
  the candidate-bases ordering (manifest dir → repo root → cwd) is
  the same across `inventory_path` and per-receipt path resolution.
- Receipt `run_id` convention: wrapper writes `${dispatch_id}-${lens}`
  (dispatch-family-review.sh:1813); verifier accepts via
  `rrid.startswith(dispatch_id)` loose-match (verify-lifecycle.sh:802–806).
  This works but the contract is implicit on both sides — see Should-fix.
- The deliverable's own manifest (manifest/issue-5-lifecycle-receipts.yaml)
  honestly invokes `provider-limited-review-exception (warning-only)`
  with the strict-P3 gap preserved verbatim, the authorization timestamp
  cited, and the required dispatch bundles enumerated. The honest-
  disposition note in the spec is matched by an honest manifest.

### Defensiveness

- `--skip-dispatch-verification` is gated behind `LLM_DEV_TEST_FIXTURE=1`
  (verify-lifecycle.sh:74–80) with a hard exit 64 and an explicit
  diagnostic when bypassed in production CI. This is the right
  default-deny posture.
- Path jail refuses absolute paths outside the repo anchor and
  `../`-escapes alike; resolution returns `None` on jail failure so
  downstream existence checks produce deterministic diagnostics rather
  than silent acceptance.
- Frontmatter is required (not "skip if missing") for every output
  artifact; the SPEC-ADV-2/4 "silently skipped" gap is closed.
- Hash regex applied at three field positions (prompt_sha256,
  input_artifact_sha256, output_artifact_sha256) means trivial values
  like `"fake"` or short integers cannot pass; defense in depth on top
  of the schema's pattern.

### Acceptance criteria (per spec)

1. `verify-all.sh` passes — confirmed by direct-run on the post-fix
   tree just now (15+ checks, all green).
2. `verify-adopter.sh manifest/example-manifest.yaml` prints the
   manifest-only caveat in its success line — confirmed in script
   source (lines 81–88).
3. Self-authored fixture rejected — covered by
   `manifest-self-authored.yaml` (expected exit 1, asserted in
   verify-all.sh:172).
4. Missing-family / fallback-warning-only — covered by
   `manifest-missing-family.yaml` (exit 1) and
   `manifest-fallback-warning-only.yaml` (exit 0 with `--allow-warn`),
   both wired into verify-all.sh:169 and 174.
5. Honest disposition — manifest carries the named warning-only
   exception with the strict-P3 gap and authorization reference in
   place; spec acknowledges issue #5 cannot self-close without follow-
   up real-dispatch receipts.

## Verdict

Approve

## Blockers

None.

## Should-fix

- **Inventory `additionalProperties: false` is schema-level only, not
  enforced at runtime.** `scripts/verify-lifecycle.sh` validates known
  fields but does not reject unknown top-level inventory fields or
  unknown per-receipt fields. The schema YAML carries
  `additionalProperties: false`, but no part of the runtime invokes
  `check-jsonschema` against the inventory. An adopter who hand-edits
  the inventory and adds (e.g.) a typo'd `transcript_path` instead of
  `transcript_or_log_path` would fail the existing required-field check,
  but a typo on an OPTIONAL state-bearing field could pass silently.
  Consider invoking `check-jsonschema` on the inventory at the top of
  `verify-lifecycle.sh` (or wire it into `verify-schema.sh` + add an
  inventory fixture path discovery), then keep the runtime checks as
  defense in depth. (verify-lifecycle.sh:521–536;
  manifest/lifecycle-receipt-inventory.schema.yaml:40,86)

- **Dispatch-entry artifact_path comparison is basename-only.**
  `scripts/verify-lifecycle.sh:833` compares
  `Path(r_artifact_path).name != Path(e_artifact_path).name` — if a
  receipt and the cited dispatch_result entry have artifacts with the
  same basename in different directories, the path mismatch wouldn't
  fire. The artifact sha256 cross-check would still catch a swapped
  artifact, so this is mitigated, but the comment "allow root-relative
  differences" understates the looseness. Either canonicalize both
  sides to repo-relative form before comparison, or document the
  weakening explicitly as a known acceptable simplification.

- **Cross-provider adversarial waiver uses substring match for
  citation.** `verify-lifecycle.sh:445` checks
  `any(artifact in cmd for cmd in verdict_presence_citations)`. A
  short or generically-named artifact path that is a substring of an
  unrelated `verdict-presence` gate command would yield a false-positive
  satisfaction. Tighten to an exact-token match, a path-component match,
  or a full-path equality check. The xprov waiver pathway is
  security-critical (it's the only way same-provider adversarial
  receipts pass strict-P3), so the citation matcher should be strict.

- **`test_mode → provider_limited_fallback=true` semantic conflation.**
  `dispatch-family-review.sh:1782–1785` sets `receipt_fallback="true"`
  when `--test-mode` is set. The runtime effect is correct (test-mode
  receipts cannot pass strict-P3) but the field name implies a
  provider-capacity event, not a synthetic test dispatch. A short
  comment near line 1782 clarifying that `provider_limited_fallback` is
  the strict-P3-disqualification flag (and that test_mode triggers it
  for that reason, not because of an actual 429) would prevent future
  reader confusion.

- **`run_id` ↔ `dispatch_id` contract is implicit on both sides.**
  Wrapper writes `run_id = "${dispatch_id}-${lens}"`
  (`dispatch-family-review.sh:1813`); verifier accepts via
  `rrid.startswith(dispatch_id)` loose match
  (`verify-lifecycle.sh:802–806`). The convention is correct but
  undocumented at either site. Add a one-line comment on each side
  citing the other.

- **Fallback-decision comment is slightly misleading.**
  `verify-lifecycle.sh:972–977` comment says "fall through to
  review_pending" but the code uses `pass` and then falls into the
  `emit_status("review_pending")` branch below. Behavior is correct;
  the wording could be clearer.

- **Inventory schema `template_version` accepts any non-empty
  string.** Spec calls it "semver-shaped" but the schema enforces only
  `minLength: 1`. Either add a semver pattern (`^[0-9]+\.[0-9]+\.[0-9]+`)
  or remove "semver-shaped" from the description. Low priority — the
  field is informational, not consumed for any decision.

- **Optional polish on `verify-d6-gate.sh:311`** — `[[ ! -x
  "$lifecycle_script" && ! -r "$lifecycle_script" ]]` accepts a script
  that is readable but not executable, which works because the call
  site uses `bash "$lifecycle_script"`. The condition is functionally
  fine; flagging only because a reviewer reading the test might first
  wonder whether executability is required.
