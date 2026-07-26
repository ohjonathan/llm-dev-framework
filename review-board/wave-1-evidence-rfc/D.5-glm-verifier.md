---
phase: D.5
role: verifier
family: glm
deliverable_id: wave-1-evidence-rfc
status: completed
---

# D.5 Verifier Review — wave-1-evidence-rfc (#214)

## P1a — publisher-side laundering: is an honest retraction an acceptable disposition?

**Yes. An honest retraction is the correct disposition at this rung, and I
concur with it.** Holding out for a proof of identical-byte origin would
re-label authenticity as a relocation property, which it is not.

The decisive reasoning, weighed against my own premature D.2 discharge on this
specific point (codex was right to keep P1a open; I was wrong to call it
discharged against a publisher):

- This RFC explicitly fences authenticity to #66 (I4, §13.2: "Closing any of
  this requires signing — the separate #66 signed-provenance rung"). Production
  provenance — *which run produced bytes that are byte-identical to another
  run's* — cannot be established at an unsigned/consistency rung; that is the
  definition of authenticity, not a gap in this design. codex's publisher-side
  attack requires an actor already authorized to publish at the consistency
  rung; demanding this design refute that actor is demanding signed
  capture-time attestation under another name.

- The retraction is **complete and internally consistent**. No surviving text
  still asserts the strong G6 property:
  - §3 (lines 272–291): G6 RETRACTED, replaced by G6′ ("declared and
    cross-checked, never proven").
  - §4.4.1: "Three independent barriers" RETRACTED; the descriptor-binding
    structural reason is given.
  - §13.2 (lines 1520–1528): "distinguishable and not interchangeable"
    RETRACTED; the replacement concedes distinguishability is only by
    *declared* provenance, which the publisher writes.
  - §13.1 (lines 1499–1506): tamper-evidence scoped away from origin-evidence
    ("Tamper-evidence is not origin-evidence"); revision 2's flat "any
    provenance mutation flips A6/A7" is explicitly retracted as reading like an
    origin guarantee.
  - §14 N10 records the non-claim; N11 records that U1–U4 are not implemented
    by this lane.
  A grep for `distinguishable`, `not interchangeable`, `production provenance`,
  `provenance mutation is detected` finds them only inside retraction/correction
  contexts — no surviving strong assertion.

- A11/A12's disclosed **ineffectiveness against the attacker is stated
  honestly**. §4.4.1 lines 479–487 walk the publisher through A11 ✓ (equal
  recorded hashes are the attack's premise) and A12 ✓ (byte-identical artifacts
  are one Git object, so the object at B's own historical path *is* the served
  object). Burying this would have repeated revision 1's mistake; the author
  did not. §8.1 line 1147 reiterates: "Neither A11 nor A12 restores G6."

- The anchor's narrower claim is **actually true**. `origin.legacy_path` is
  receipt-determined (publisher cannot aim it); once the path is fixed,
  `origin.blob` is fixed by history, not by the publisher; the resolved bytes'
  git blob oid MUST equal `origin.blob`; so the bytes served were the exact Git
  object this repo's history once held at the receipt's own recorded path at a
  commit reachable from a declared product ref. Forging a different anchor
  commit requires rewriting protected history plus rewriting the receipt the
  anchor is compared against — that is fabrication, not substitution, and is
  outside this RFC's threat model (§7.4 item 3 takes the same posture for GC
  authority). The narrow claim ("removes publishing bytes that were never at
  the row's path") is concretely reachable via the 110-row empty-hash class
  (§2.1) and is genuinely closed. The author does not overclaim: §4.6 lines
  653–660 state plainly that the anchor cannot separate byte-identical origins.

- The retraction carries MORE honest weight than the minimum: A11 closes a real
  self-certification gap neither D.2 seat raised (A3 compared bytes only to the
  publisher-authored `content.hash`); A12 anchors an adjacent case; and §13.2's
  third paragraph discloses that `native`-kind forward publication has *no*
  anchor at all — a disclosure neither seat asked for.

The terminal-round framing does not change this: refusing the retraction here
would close the board with P1a open against a design that has already stated the
strongest claim its rung can support. That would be a category error
(authenticity demanded of a consistency rung), not a finding against this RFC.

## P1b — forward occurrence uniqueness (§4.5), clause by clause

- **U1 — ≥128-bit CSPRNG entropy in every `run_id`.** Normative ("MUST embed",
  "MUST NOT be a pure function…"). Normal path verified conformant at
  `scripts/dispatch-family-review.sh:1466` (`capture_id` includes
  `secrets.token_hex(16)` = 128 bits) flowing into `:6079`
  (`receipt_run_id = "${capture_id}-${lens}"`). Fallback path verified
  NON-conformant at `scripts/llm-dev:1295`
  (`run_id = f"{deliverable_id}-{phase}-{family}-{role}-fallback-r{receipt_round}"`)
  and `:1299` (`capture_id = f"{dispatch_id}.generated-r{receipt_round}"`) —
  neither field carries a nonce, so `capture_id` cannot rescue a retry. The
  non-conformance is **blocked, not merely noted**: §12.2 makes
  fallback-generated rows migration-ineligible; H7 (§15) is the bounded future
  fix; N11 records that U1–U4 are unimplemented by this lane. ✓

- **U2 — declared, fully-enumerable uniqueness domain.** Normative ("MUST be
  fresh with respect to the union of…", "aborts with `E_DOMAIN_INCOMPLETE`",
  "never proceeds over the visible subset"). Domain = declared product refs (§9.2
  set), every `refs/evidence/pub/*` MANIFEST, and migration binding indices.
  codex's requirement that GC state and ref-discovery gaps cannot pick a winner
  is fully met. ✓

- **U3 — collision refusal before receipt creation.** Normative ("MUST verify",
  "MUST repeat the check at S2", "fatal `E_RUN_ID_REUSE`", "Refusal is the only
  outcome"). Explicitly forbids suffix, overwrite, newer-wins, first-match. ✓

- **U4 — retry/replay/re-dispatch semantics decided.** Normative on both ends.
  Re-execution MUST allocate a fresh `run_id` and MUST NOT reuse, with
  supersession via existing additive fields (`superseded_by_run_id`,
  `supersedes_run_ids`, `superseded_at`) — I5-respecting. Re-publication MUST
  recompute byte-identical descriptor or `E_PUBLICATION_CONFLICT`. `repair-redispatch
  --new-run-id` must satisfy U1/U3, and in-place rename is refused once any
  publication ref or binding index cites the old `run_id`. ✓

- **U5 — A10-is-not-uniqueness conceded verbatim.** §4.5 line 590 quotes it
  exactly. §2.1 (lines 249–260) and §10.2 (lines 1240–1248) re-scope the 353/353
  and 1743/1743 measurements to bounded historical migration eligibility over a
  frozen, enumerated legacy corpus. The two-row reuse table (lines 594–597)
  names the silent-merge shape that A10 cannot catch, which is also the
  correction of my own D.2 reading that the identical-bytes case was "a harmless
  re-publish" — that reading held only for the same occurrence, not for two
  distinct executions. ✓

All five clauses are normative (MUST / fatal / abort / typed error), not
aspirational. The U1 fallback non-conformance is the strongest available
disposition short of shipping the fix: an ineligibility block in §12.2 backed by
a named bounded handle (H7).

## Three self-reported findings (neither D.2 seat raised)

1. **A1–A10 were self-certifying on bytes.** VERIFIED. §8.1 A3 (line 1115)
   checks only `sha256(bytes) == content.hash` — a field inside the
   publisher-authored descriptor. A11 (line 1123, `E_RECEIPT_HASH_MISMATCH`)
   adds the missing comparison against the receipt's own recorded sha256. §8.1
   lines 1131–1137 explain why this confines §4.4.1's attack to genuinely
   byte-identical cases rather than merely declared-identical ones. Honest fix;
   closed.

2. **1059 of 1743 slot citations carry no receipt sha256 at all.** VERIFIED via
   Appendix B.6 (lines 1992–1999) and against source:
   - `transcript`: 0/353 rows carry a sha256; the schema field
     `transcript_or_log_sha256` IS accepted by `verify-lifecycle.sh:2110`
     (verified at the source — the function reads `r.get(...)` and proceeds
     only if non-null) but appears on **0 of 353** rows (verified by grep across
     every `*receipts*.yaml`).
   - `dispatch_intent` and `dispatch_result`: 0/353 — the receipt schema has no
     sha256 field for these slots at all.
   - 353 + 353 + 353 = 1059. §2 (lines 179–187) is corrected; the earlier "path
     + its sha" framing is retracted. This is the load-bearing reason A12 must
     exist for 61% of citations, as §4.6 lines 647–651 state.

3. **§5.2 overwrite drift quantified; fallback exclusion measured vacuous.**
   VERIFIED via B.6 (lines 1992–1999) and corpus grep:
   - 42 `output_artifact` citations across 15 distinct paths do not hash-match
     at `HEAD` — the same-path-different-bytes round-overwrite drift.
   - 2 citations absent from `HEAD` (one transcript + one stderr of one run).
   - Fallback-row exclusion measured as currently vacuous: `rg -c
     'fallback-r[0-9]+'` across `*receipts*.yaml` returns 0 rows; `rg -c
     '\.generated-r[0-9]+'` returns 0 captures. So §12.2's fallback-ineligibility
     strands zero existing rows and is correctly stated as a forward guard, not
     counted as present-day coverage.

   §4.6 specifies a history existence search rather than a `HEAD` lookup;
   §12.2 makes an unanchorable citation an eligibility failure (`E_ORIGIN_UNVERIFIABLE`)
   rather than a relaxation. Honest quantification.

## Residual scope check — still design-only

- `git diff eee01b3 0e8146d` = ONE file (`docs/v2/i214-evidence-location-rfc.md`,
  +721/-64). No evidence file moved, no product code, no resolver, no ref
  tooling, no `verify-all` fixture, no verifier change. ✓
- N1–N11 enumerated in §14 are real and maintained; N10 and N11 newly record the
  G6-retraction and U1-unimplemented non-claims. ✓
- H1–H8 bounded; §15 line 1642–1643: "none is authorized or shipped by this
  lane"; §12.5 reaffirms the integration barrier is design-complete
  disposition under maintainer authority. ✓
- §17 reaffirms advisory/provider-limited posture: `strict_p3_claim: false`,
  certification HELD, advisory review is not certification, no transmission
  authorized. ✓
- **Untracked fixture temp dir `examples/.model-routing-opencode-nnetv3vv/`
  confirmed absent from the commit.** `git ls-files --error-unmatch` fails on
  that path; the tracked-file delta (`git diff 0e8146d~1 0e8146d --name-only`)
  is the single RFC file. It is residue from a killed local fixture run, sits in
  the author's worktree only, and is not treated as scope creep.

## Additional findings

No remaining P1 or P2. The disposition is materially complete against the
D.2 record, against the three self-reported findings, and against the residual
scope discipline.

One forward observation — not a finding, surfaced for the maintainer's
downstream sightline only: the G6′ retraction's internal consistency now leans
on the #66 signed-provenance rung eventually landing at or above the boundary
this RFC declares (§13.2: "Closing any of this requires signing"). If #66's
scope or posture shifts, this lane's "production provenance is #66's problem,
not ours" stance will need to be re-opened against this RFC. That is a
cross-lane coupling, not a defect in this design-only artifact.

I note for the record: my D.2 `Concur` discharged P1a prematurely on the
publisher-side, and codex's continuation was the correct call. The author's
terminal-round response — retract honestly, add the two cross-checks the
consistency rung permits, disclose the native-kind no-anchor gap, and walk all
twelve conditions including the publisher passing A11/A12 — is the disposition
the consistency rung can actually support, and it is stated honestly.

## Verdict
Concur
