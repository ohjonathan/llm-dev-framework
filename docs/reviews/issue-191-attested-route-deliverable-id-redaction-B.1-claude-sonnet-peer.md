---
id: issue-191-attested-route-deliverable-id-redaction-B.1-claude-sonnet-peer
deliverable_id: issue-191-attested-route-deliverable-id-redaction
phase: B.1
role: peer
family: claude-sonnet
status: completed
---

## Verdict

Approve. The spec is correct, minimal, and implementable against the current
`scripts/_lib/route_redaction.py` / `scripts/verify-lifecycle.sh` /
`scripts/verify-family-dispatch.sh` code without weakening secret detection.
No blockers.

## Findings

1. **The described false positive is real, not hypothetical.** The example
   token `company-os-phase4-s1-gate-clock-integrity` (41 chars) has Shannon
   entropy ≈4.04. `scan_text_for_secrets`'s per-token loop uses a
   length-adjusted threshold (`4.0` for tokens ≥40 chars, else `4.2`;
   `route_redaction.py:1113-1116`), so this token trips `high-entropy` today
   via `validate_record_redaction` → `_record_scalar_secret_problems` →
   `scan_text_for_secrets` on any `deliverable_id` scalar in a
   record subject to `record_requires_file_scan` (S2 metadata present or
   non-native route trust). The spec's problem statement is empirically
   accurate.

2. **Non-Goal #3 (don't add `deliverable_id`/`id` to the global suppressed-
   field set) is the right call.** `RECORD_HIGH_ENTROPY_SUPPRESSED_FIELDS`
   (`route_redaction.py:506-523`) is a field-name-keyed exemption — adding
   `deliverable_id` there would excuse *any* value in that field, not just
   the active manifest's identity. The spec's exact-token allowlist avoids
   this class of over-suppression, consistent with the existing
   `dispatch_id`/`dispatch_batch_id` precedent comment explicitly warning
   against widening scope.

3. **Threading path is concrete and already wired for reuse.** `deliverable_id`
   is derived once from `manifest.get("id")` early in `verify-lifecycle.sh`
   (line 813) inside a single Python heredoc that also owns every
   `validate_record_redaction`/`scan_text_for_secrets` call site (receipt
   records, dispatch-result records, output artifact, transcript, stderr —
   lines ~1826-2214), so passing a derived allowlist through is a local,
   non-invasive change. Likewise `verify-family-dispatch.sh` already parses
   `--manifest` at the top of its single Python heredoc (lines 185-200) and
   every `scan_committed_artifact`/`validate_record_redaction` call site
   (lines 2967, 3800, 4187) sits in the same process — no cross-process
   plumbing is needed. `verify-lifecycle.sh`'s subprocess call to
   `verify-family-dispatch.sh --require-complete` (line ~2271) does **not**
   currently pass `--manifest`, matching the spec's claim that this is a real
   gap to close, not a no-op.

4. **Token-level exact matching genuinely rejects adjacent/suffixed high-
   entropy content**, given how `HIGH_ENTROPY_TOKEN_RE` (`\b[A-Za-z0-9._~+/=-]
   {32,}\b`) tokenizes: a hyphenated slug matches as one atomic token because
   `-` is inside the character class, but a suffix glued directly onto the
   allowed token (`...integrityXYZ`) extends the match to a *different*
   string that will not equal the allowlisted value, and a space-separated
   adjacent token is a wholly separate regex match. So "still fails" for
   §Fixture Requirements items 3 and 4 is achievable by construction, not
   just by convention.

5. **`scan_committed_artifact`'s existing at-rest-exemption-first, then
   delegate structure (`route_redaction.py:1900-1906`) composes cleanly** with
   an added `allowed_high_entropy_tokens` passthrough to its
   `scan_text_for_secrets` call — no reordering needed, matching the spec's
   explicit sequencing requirement.

## Minor / non-blocking notes (no required changes)

- The "future manifest `deliverable_id` field" clause in §Design is
  speculative (no current manifest shape has it) but is written narrowly
  enough (`only when it exactly matches manifest.id`) that it can't expand
  the allowlist even if such a field appears later. Fine as forward-looking
  guidance; implementation doesn't need to build for it now.
- `composition_targets[].shares_with_deliverable_id` references three sibling
  ids (`v2-route-redaction`, `issue-5-lifecycle-receipts`,
  `external-review-provenance-hardening`) that don't correspond to any
  manifest file currently under `manifests/`. That's consistent with this
  repo's convention of citing historical/archived deliverable ids and isn't
  enforced by the verifier, so it's not a defect — flagging only for
  awareness.
- Implementers should sanity-check that whatever token is chosen for the
  `unknown-deliverable-id-still-fails` fixture case actually clears the
  length-adjusted entropy threshold (4.0 at ≥40 chars, else 4.2) so the
  negative case doesn't silently pass for the wrong reason.

## Required Changes

None.

## Evidence

- `python3 -c` entropy check: `company-os-phase4-s1-gate-clock-integrity` →
  len=41, entropy≈4.0395, which is ≥ the 4.0 threshold applied to tokens
  ≥40 chars in `scan_text_for_secrets` (`scripts/_lib/route_redaction.py:1113-1116`).
- `scripts/_lib/route_redaction.py:506-523` — `RECORD_HIGH_ENTROPY_SUPPRESSED_FIELDS`
  field-keyed exemption pattern the spec correctly avoids widening.
- `scripts/_lib/route_redaction.py:1382-1391` — `_record_field_claims_identifier_shape`,
  the field-name-based suppression mechanism that must NOT gain `deliverable_id`/`id`.
- `scripts/_lib/route_redaction.py:1873-1906` — `scan_committed_artifact` at-rest-
  exemption-then-delegate structure.
- `scripts/verify-lifecycle.sh:813` — `deliverable_id` derivation from `manifest.id`.
- `scripts/verify-lifecycle.sh:210,4080` — single Python heredoc spanning all
  scan call sites (confirms in-process reuse of a derived allowlist).
- `scripts/verify-lifecycle.sh:2266-2280` — subprocess call to
  `verify-family-dispatch.sh --require-complete` currently omits `--manifest`.
- `scripts/verify-family-dispatch.sh:177,185-200,4229` — single Python heredoc,
  `--manifest` already parsed for the R30-B cross-check, reusable for identity
  derivation across the file's other scan call sites (2967, 3800, 4187).
- `manifest/deliverable-manifest.schema.yaml:599-641` — `composition_targets`
  schema confirms `shares_with_deliverable_id` is declarative, not
  resolution-enforced.
