---
phase: D.5
role: verifier
family: codex
deliverable_id: wave-1-evidence-rfc
status: completed
---

# D.5 Verifier Review — wave-1-evidence-rfc (#214)

P1a's honest retraction is an acceptable disposition. A design that relocates
lifecycle evidence does not have to prove identical-byte production origin if it
does not claim authenticity and accurately bounds what it does provide.
Revision 3 now does that: G6 is explicitly withdrawn and replaced by G6′;
§§3, 4.1, 4.4.1, 8.1, 13.1–13.2, N10, and Appendix C consistently distinguish
declared-provenance consistency from production provenance. I found no surviving
operative assertion of the retracted strong property. The remaining appearances
of “independent barriers” and “distinguishable and not interchangeable” are
clearly marked historical retractions. The A1–A12 walkthrough also states
honestly that A11 passes when A and B have equal receipt-recorded hashes and A12
passes because byte-identical contents are one Git blob. Retraction therefore
discharges the D.2 identical-byte-origin finding; capture-time proof properly
remains the separate signed-attestation rung.

P1b's occurrence-uniqueness contract is normative and sufficiently concrete:

- U1 uses MUST/MUST NOT to require at least 128 bits of dispatch-time CSPRNG
  entropy in every `run_id`. The cited normal path is conformant:
  `dispatch-family-review.sh` puts `secrets.token_hex(16)` in `capture_id`, and
  `run_id` inherits it. The cited `scripts/llm-dev` fallback is deterministic in
  both `run_id` and `capture_id`. This is blocked, not merely documented:
  §12.2 makes fallback-generated rows migration-ineligible until H7 ships.
- U2 normatively defines the union of product-ref receipts, publication
  manifests, and migration binding indexes as the uniqueness domain. Failure to
  enumerate all of it aborts with `E_DOMAIN_INCOMPLETE`; a visible subset cannot
  select a winner.
- U3 requires collision checks before receipt creation and again at S2, with a
  fatal `E_RUN_ID_REUSE`. It expressly forbids suffixing, overwriting,
  newer/first-match preference, or any other collision recovery.
- U4 makes re-execution a new occurrence with a fresh `run_id` and additive
  supersession, while re-publication is the same occurrence and requires a
  byte-identical descriptor/`aid`. It also bounds `repair-redispatch` before and
  after publication.
- U5 says verbatim that A10 failing closed is not uniqueness, explains both the
  ambiguous-different-bytes and silent-identical-bytes reuse cases, and scopes
  the 353/353 and 1743/1743 measurements solely to frozen historical migration
  eligibility in §§2.1, 10.2, and 12.2.

The three self-reported findings are handled candidly. A11 adds the missing
comparison between served bytes and the receipt's own recorded sha256, closing
the A1–A10 self-certification gap where that receipt binding exists. The RFC
corrects the former “path + its sha” statement and consistently reports that
only 684 of 1743 citations have a receipt-side hash: 1059 do not, both dispatch
slots lack such a field, and the accepted `transcript_or_log_sha256` occurs on
0/353 rows. Appendix B.6 quantifies the HEAD drift as 42 citations across 15
paths plus two absent citations; §12.2 correctly makes absence of a qualifying
history anchor an eligibility failure rather than relaxing acceptance. The
fallback exclusion is accurately described as currently vacuous at 0/353 and
as a forward guard.

The ancillary D.2 dispositions are present: “hygiene-bearing capture” replaces
the too-narrow “truncated capture” in §11, §13.6, H4, and Appendix A.3; the
non-atomic §7.2 procedure is explicitly INFORMATIVE and non-normative, while
§7.3 row 9 and §7.4 item 2 retain the residual it explains.

One P1 remains:

- **P1 — §4.6 / A12 / §12.2: the claimed pre-publication origin anchor has no
  temporal or snapshot binding.** A12 proves only that `origin.commit` is
  reachable from a member of the product-ref set when verification occurs. It
  does not require that commit, or the ref state making it reachable, to predate
  evidence publication. A publisher (or collaborator) able to advance `main` or
  create a matching `refs/tags/v*` ref can first publish substituted bytes, then
  make a new commit containing those bytes at the receipt-recorded path and make
  that commit reachable. No receipt rewrite, history rewrite, or force-push is
  necessary. A12 then passes. This directly contradicts §4.6's statements that
  the object “already existed in committed history before publication,” that
  forging requires a history rewrite plus force-push, and that the anchor is
  publisher-unforgeable. The gap is especially material for the 1059 citations
  with no receipt sha256, for which the RFC calls A12 the only pre-existing byte
  binding. The design needs a normatively frozen, pre-publication product-ref
  snapshot/cutoff (and verification against it), or it must retract the
  pre-publication and publisher-unforgeability claims and acknowledge that A12
  is only a verification-time history-existence check.

The reviewed commit remains design-only: its D.2 delta changes only
`docs/v2/i214-evidence-location-rfc.md`; no evidence was moved, no product or
verifier code changed, and no `verify-all` fixture was added. The non-goals,
bounded future handles, advisory/provider-limited posture, certification hold,
and absence of strict-P3 or shipped-runtime claims remain explicit. The
untracked `examples/.model-routing-opencode-nnetv3vv/` residue is absent from
the target commit and is not scope creep.

## Verdict
Request changes
