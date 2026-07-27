#!/usr/bin/env bash
# verify-lifecycle.sh — strict-P3 lifecycle receipt verifier (issue #5).
#
# Asserts that a deliverable's D.6 closure is backed by a complete,
# hash-bound multi-family review/verifier execution record. Rejects
# self-attested D.6 completion by requiring one execution receipt per
# expected (phase, role, family) tuple derived from the manifest's
# model_assignments — and validates each receipt's hashes, frontmatter,
# author-family exclusion, and dispatch-bundle attestation.
#
# Reuses (does NOT duplicate):
#   - scripts/verify-family-dispatch.sh --require-complete (per receipt)
#   - scripts/verify-d6-gate.sh row-extraction shape (inline)
#   - scripts/verify-lifecycle-claim.sh validate_provider_limited_exception
#     shape (mirrored, not forked)
#
# Usage:
#   verify-lifecycle.sh <manifest> --mode strict-p3
#                       [--receipt-inventory <path>]
#                       [--final-approval <path>]
#                       [--allow-warn]
#
#   verify-lifecycle.sh <manifest> --mode provider-limited-fallback
#                       [--receipt-inventory <path>]
#                       [--final-approval <path>]
#
# Modes:
#   strict-p3 (legacy default)
#     Validates strict-P3 receipts. --allow-warn tolerates a manifest
#     carrying the v1.5.1 `p3_exception` block and emits
#     `provider_limited_fallback_complete`. v1.8.0 manifests that set
#     `fallback_evidence_mode != strict_p3` are REJECTED in this mode
#     as not certified — use --mode provider-limited-fallback instead.
#   provider-limited-fallback (v1.8.0+)
#     Validates v1.8.0 fallback manifests. Discharges missing
#     strict-P3 receipts against `harness_blocked_families[]` /
#     `harness_blocked_providers[]` evidence and the receipt
#     categories `provider_limited_fallback`, `operator_judged`, and
#     `mechanical_stub`. Requires `provider_limited_review_exception`
#     and (when judgment-bearing) a populated `re_adjudication_queue[]`.
#     Mutually exclusive with --allow-warn (the new mode either
#     passes cleanly or fails with one explicit recovery class).
#
# Status emitted on stdout (one line):
#   manifest_valid | implementation_verified | review_pending |
#   provider_limited_fallback_complete | operator_judged_fallback_complete |
#   strict_p3_review_complete
#
# Exit codes:
#   0 — strict_p3_review_complete (strict-p3 mode), or
#       provider_limited_fallback_complete (strict-p3 + --allow-warn, or
#       provider-limited-fallback mode), or
#       operator_judged_fallback_complete (provider-limited-fallback mode)
#   1 — any other status (review_pending, hash mismatch, missing
#       blockage evidence, mechanical-stub-only, etc.)
#   2 — SKIP (python3 or pyyaml missing)
#   64 — usage error
#
# Honest-provenance note: local receipts are consistency-bound only.
# sha256 ties execution to bytes but the receipt is unsigned; HMAC /
# GitHub attestation is the CI hardening path and remains future work.

# v1.11.1: full strict mode (-e added). The bash layer is argument
# parsing + dependency guards + a single python3 heredoc whose exit
# status is the script's; -e protects any future bash added after the
# heredoc from swallowing a python failure.
set -euo pipefail

mode=""
manifest_path=""
inventory_override=""
final_approval=""
allow_warn=0
skip_dispatch=0
explain_recovery=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mode)
      shift
      mode="${1:-}"
      [[ -n "$mode" ]] || { echo "verify-lifecycle: missing value after --mode" >&2; exit 64; }
      ;;
    --receipt-inventory)
      shift
      inventory_override="${1:-}"
      [[ -n "$inventory_override" ]] || { echo "verify-lifecycle: missing path after --receipt-inventory" >&2; exit 64; }
      ;;
    --final-approval)
      shift
      final_approval="${1:-}"
      [[ -n "$final_approval" ]] || { echo "verify-lifecycle: missing path after --final-approval" >&2; exit 64; }
      ;;
    --allow-warn)
      allow_warn=1
      ;;
    --explain-recovery)
      # F35/F36/F37 (v1.7.0, Issue #17): diagnostic-only flag. When set,
      # the verifier classifies each strict-P3 failure into one of eight
      # recovery classes and prints the next action for each. Pure
      # diagnostic — no artifacts, receipts, or dispatch results are
      # mutated. Exit code is unaffected (still 0 on pass, non-zero on
      # any unresolved problems).
      explain_recovery=1
      ;;
    --skip-dispatch-verification)
      # Fixture / bundle-regression mode ONLY. Production CI must NOT
      # use this flag — strict-P3 closure depends on the dispatch-bundle
      # subprocess. To prevent silent leakage into adopter CI, the flag
      # is gated behind LLM_DEV_TEST_FIXTURE=1 (D.2 review CODE-ADV-3 +
      # SPEC-ADV-1). Adopters who try to use it without the env var
      # get a hard exit-64 refusal, not a quiet warning.
      if [[ "${LLM_DEV_TEST_FIXTURE:-}" != "1" ]]; then
        echo "verify-lifecycle: refusing — --skip-dispatch-verification requires LLM_DEV_TEST_FIXTURE=1 (fixture/test-harness env guard; production CI must NOT bypass dispatch attestation)" >&2
        exit 64
      fi
      skip_dispatch=1
      echo "verify-lifecycle: WARNING — --skip-dispatch-verification bypasses the dispatch-bundle subprocess; LLM_DEV_TEST_FIXTURE=1 is set, so this is a fixture/test-harness run" >&2
      ;;
    -h|--help)
      cat <<'USAGE'
usage: verify-lifecycle.sh <manifest> --mode strict-p3
                           [--receipt-inventory <path>]
                           [--final-approval <path>]
                           [--allow-warn]

       verify-lifecycle.sh <manifest> --mode provider-limited-fallback
                           [--receipt-inventory <path>]
                           [--final-approval <path>]

Lifecycle receipt verifier with two modes:

  strict-p3 (legacy)
    Validates strict-P3 receipts. --allow-warn tolerates a manifest
    carrying the v1.5.1 `p3_exception` block (warning-only fallback)
    and emits `provider_limited_fallback_complete`.

  provider-limited-fallback (v1.8.0+, Issue #10)
    Validates v1.8.0 fallback manifests honestly. Discharges missing
    strict-P3 receipts against `harness_blocked_families[]` /
    `harness_blocked_providers[]` evidence and accepts the new receipt
    categories `provider_limited_fallback`, `operator_judged`, and
    `mechanical_stub`. Requires `provider_limited_review_exception`
    and (for judgment-bearing artifacts) a populated
    `re_adjudication_queue[]`. Mutually exclusive with --allow-warn.

Emits one status line. Exits 0 on strict_p3_review_complete,
provider_limited_fallback_complete, or operator_judged_fallback_complete.
USAGE
      exit 0
      ;;
    --*)
      echo "verify-lifecycle: unknown flag: $1" >&2
      echo "run with -h for usage" >&2
      exit 64
      ;;
    *)
      if [[ -z "$manifest_path" ]]; then
        manifest_path="$1"
      else
        echo "verify-lifecycle: unexpected positional arg: $1" >&2
        exit 64
      fi
      ;;
  esac
  shift || true
done

if [[ -z "$manifest_path" ]]; then
  echo "verify-lifecycle: missing <manifest> path" >&2
  echo "run with -h for usage" >&2
  exit 64
fi
if [[ -z "$mode" ]]; then
  echo "verify-lifecycle: missing --mode (one of: strict-p3, provider-limited-fallback)" >&2
  exit 64
fi
if [[ "$mode" != "strict-p3" && "$mode" != "provider-limited-fallback" ]]; then
  echo "verify-lifecycle: unknown mode '$mode' (one of: strict-p3, provider-limited-fallback)" >&2
  exit 64
fi
if [[ "$mode" == "provider-limited-fallback" && "$allow_warn" == "1" ]]; then
  echo "verify-lifecycle: --allow-warn is incompatible with --mode provider-limited-fallback (the new mode either passes cleanly or fails with an explicit recovery class)" >&2
  exit 64
fi
if [[ ! -r "$manifest_path" ]]; then
  echo "verify-lifecycle: cannot read manifest: $manifest_path" >&2
  exit 64
fi
if [[ -n "$inventory_override" && ! -r "$inventory_override" ]]; then
  echo "verify-lifecycle: cannot read --receipt-inventory: $inventory_override" >&2
  exit 64
fi
if [[ -n "$final_approval" && ! -r "$final_approval" ]]; then
  echo "verify-lifecycle: cannot read --final-approval: $final_approval" >&2
  exit 64
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-lifecycle: SKIP (python3 missing)" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-lifecycle: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

python3 - "$manifest_path" "$mode" "$inventory_override" "$final_approval" "$allow_warn" "$here" "$skip_dispatch" "$explain_recovery" <<'PY'
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

(manifest_path, mode, inventory_override, final_approval, allow_warn_str,
 here, skip_dispatch_str, explain_recovery_str) = sys.argv[1:9]
allow_warn = (allow_warn_str == "1")
skip_dispatch = (skip_dispatch_str == "1")
explain_recovery = (explain_recovery_str == "1")
manifest_path = Path(manifest_path).resolve()
inventory_override = Path(inventory_override).resolve() if inventory_override else None
final_approval = Path(final_approval).resolve() if final_approval else None
here = Path(here).resolve()
dispatch_verifier = here / "verify-family-dispatch.sh"

import importlib.util as _ilu  # noqa: E402


def _load_lib_module(_lib_dir, _name):
    # v1.12.0 P1 import-shadow remediation (external review): load
    # shared _lib modules by ABSOLUTE PATH under the verified bundle —
    # never via sys.path — so a copied script with a missing _lib and
    # ambient shim modules cannot shadow a safety predicate. A missing
    # module is a HARD fail (fail-closed even under verify-all's
    # exit-2-is-skip semantics), not a silent fall-through. This
    # bootstrap loader is the one piece deliberately replicated across
    # _lib consumers: it protects the single-sourced modules and cannot
    # itself live in _lib without the shadowing risk it prevents.
    _p = os.path.join(str(_lib_dir), _name + ".py")
    if not os.path.isfile(_p):
        sys.exit(
            "verify-lifecycle: framework _lib module missing: " + _p
            + " — refusing to import from elsewhere (check framework_path)"
        )
    _spec = _ilu.spec_from_file_location("_llmdev_lib_" + _name, _p)
    _mod = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    return _mod


_lib_dir = str(here / "_lib")

REQUIRED_RECEIPT_FIELDS = (
    "run_id",
    "deliverable_id",
    "phase",
    "role",
    "family",
    "provider",
    "template_id",
    "template_version",
    "prompt_sha256",
    "input_artifact_sha256",
    "output_artifact_path",
    "output_artifact_sha256",
    "transcript_or_log_path",
    "started_at",
    "ended_at",
    "exit_code",
    "strict_p3_candidate",
    "provider_limited_fallback",
    "dispatch_intent_path",
    "dispatch_result_path",
)
ENGINEERING_ROLES = ("peer", "alignment", "adversarial")
SHA_RE = re.compile(r"^(sha256:)?(?P<digest>[0-9a-f]{64})$")
P3_EXCEPTION_NAME = "provider-limited-review-exception"
P3_EXCEPTION_CERTIFICATION = "warning-only"
STRICT_ROW_TEXT = "strict-p3 lifecycle receipts verified"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def emit_status(status):
    print(f"verify-lifecycle: status={status}")


def fail(msg):
    print(f"verify-lifecycle: FAIL — {msg}", file=sys.stderr)


def diag(msg):
    print(f"  ↳ {msg}", file=sys.stderr)


# ADR 0007 §4 vendor equivalence — primitives imported from the shared
# scripts/_lib/provider_equivalence.py (v1.12.0 C1; the v1.11.1 R1
# board proved per-verifier copies drift). provider_of stays the
# literal stem so every shipped receipt validates byte-identically;
# same_provider compares by vendor equivalence class.
_pe = _load_lib_module(_lib_dir, "provider_equivalence")  # noqa: E402
PROVIDER_EQUIVALENCE = _pe.PROVIDER_EQUIVALENCE
provider_of = _pe.provider_of
_equivalence_class = _pe.equivalence_class
same_provider = _pe.same_provider
_rt = _load_lib_module(_lib_dir, "route_trust")  # noqa: E402
STRICT_P3_ELIGIBLE_TRUST_TIERS = _rt.STRICT_P3_ELIGIBLE_TRUST_TIERS
ATTESTED_THIRD_PARTY_S1_PROBLEM = _rt.ATTESTED_THIRD_PARTY_S1_PROBLEM
route_metadata_blank = _rt.route_metadata_blank
validate_route_trust_tier = _rt.validate_route_trust_tier
_rr = _load_lib_module(_lib_dir, "route_redaction")  # noqa: E402
validate_record_redaction = _rr.validate_record_redaction
record_requires_file_scan = _rr.record_requires_file_scan
compare_s2_metadata = _rr.compare_s2_metadata
scan_text_for_secrets = _rr.scan_text_for_secrets
allowed_high_entropy_tokens_from_manifest = _rr.allowed_high_entropy_tokens_from_manifest
# Issue #129: opt-in capture-hygiene read-back (bounded gunzip + metadata checks).
_ch = _load_lib_module(_lib_dir, "capture_hygiene")  # noqa: E402


def is_hollow(value):
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip().lower() in {"", "tbd", "todo", "<todo>", "none", "n/a"}
    return False


def normalize_sha(value):
    if value is None:
        return None
    m = SHA_RE.match(str(value).strip())
    if not m:
        return None
    return m.group("digest").lower()


def validate_declared_sha(raw):
    """Return (normalized_hex, error) for a *required* sha256 field.

    Hard-fails non-string values, empty strings, and strings that
    don't match the canonical 64-char-hex shape. Closes the
    YAML-int-parse bypass surfaced by the 2026-05-21 adopter review
    on PR #22: an unquoted all-numeric digest in YAML parses as int 0
    (or a giant integer), then ``(value or "")`` short-circuits to
    "" and previous code silently skipped validation entirely. This
    helper centralises the strict-string-required check so every
    blockage/disclosure SHA site behaves identically.
    """
    if raw is None:
        return (None, "sha256 not declared")
    if not isinstance(raw, str):
        return (
            None,
            f"sha256 must be a 64-char hex string, got {type(raw).__name__}={raw!r} "
            f"(YAML parsed an unquoted numeric value — quote the digest)"
        )
    stripped = raw.strip()
    if not stripped:
        return (None, "sha256 is empty")
    digest = normalize_sha(stripped)
    if digest is None:
        return (None, f"sha256 not 64-char hex: {raw!r}")
    return (digest, None)


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_capture_hygiene_block(path, hygiene_sub, sha_present, label):
    """Issue #129 — shared additive hygiene verification for ONE committed
    capture (transcript or stderr). Returns (scan_text_or_None, problems).

    Does NOT recompute the primary content hash — the caller owns that for its
    named sha field (transcript_or_log_sha256 / stderr_sha256), binding the
    committed bytes AS STORED. This helper enforces the rest:
      * a `.gz` / gzip-magic committed path requires BOTH a content hash and a
        capture_hygiene sub-block (closes the silent-metadata-drop hole; fails
        closed WITHOUT decompressing an untrusted/unbounded gz);
      * a present hygiene sub-block is internally consistent with the committed
        and decompressed bytes (counts / flags / mode / marker / extension);
      * bounded, safe decompression yields the logical retained text for the
        redaction scan (the marker is part of it; the omitted middle is, by
        design, absent and unscanned). Returns None text when the capture could
        not be safely read, so the caller skips the scan on an already-failing
        row. Legacy rows (no hygiene, plain file) return the plain decoded text,
        exactly as the prior read_text path did."""
    problems = []
    # P1-1: a capture_hygiene sub-block is meaningless without a committed-content
    # hash to bind the bytes it describes. Require the hash whenever the sub-block
    # is present — for PLAIN (truncation-only) captures too, not just gzip —
    # closing the hole where hygiene metadata is kept but the hash is dropped and
    # the retained bytes are swapped for a same-shaped alternate.
    if isinstance(hygiene_sub, dict) and not sha_present:
        problems.append(
            f"capture-hygiene-block-requires-hash: {label} capture_hygiene sub-block "
            f"present without a committed-content hash"
        )
        return None, problems
    # R2-3: the .gz-requires-metadata gate keys on the committed SUFFIX and the
    # DECLARED mode — NOT a 2-byte `1f 8b` magic sniff. A default-off dispatch may
    # emit plain `.txt` bytes that coincidentally begin with the gzip magic; that
    # must not be misread as a compressed capture demanding metadata. Content
    # inspection (is a real gzip member?) is reserved for the undeclared-gzip
    # check below.
    declared_gz = isinstance(hygiene_sub, dict) and hygiene_sub.get("compression") == "gzip"
    is_gz = str(path).endswith(".gz") or declared_gz
    if is_gz and (not sha_present or not isinstance(hygiene_sub, dict)):
        problems.append(
            f"capture-hygiene-missing-metadata: {label} committed .gz capture "
            f"requires both a content hash and a capture_hygiene sub-block"
        )
        return None, problems
    # R2-1: a capture whose committed bytes are a COMPLETE gzip member but is NOT
    # in gzip mode (declared none / undeclared, non-.gz path) would hide its
    # decompressed content from the redaction scan. Reject it (fail-closed). A
    # coincidental 2-byte prefix that is not a valid gzip member is allowed
    # (binary-safe; R2-3).
    if not is_gz and _ch.is_complete_gzip_member(path):
        problems.append(
            f"capture-hygiene-undeclared-gzip: {label} committed bytes are a complete "
            f"gzip member but the capture is not declared/committed as gzip (its "
            f"decompressed content would escape the redaction scan)"
        )
        return None, problems
    declared_hyg = hygiene_sub if isinstance(hygiene_sub, dict) else None
    content, err = _ch.load_committed_capture(
        path, declared_hygiene=declared_hyg,
        max_decompressed_bytes=_ch.ABS_MAX_DECOMPRESS_BYTES,
    )
    if err is not None:
        problems.append(f"capture-hygiene: {label} {err}")
        return None, problems
    # B.1 finding: a committed capture that IS truncated (a well-formed marker is
    # present in the logical content) but whose receipt omits the capture_hygiene
    # metadata (or does not declare truncated=true) must FAIL — truncated evidence
    # is never silently treated as complete. The .gz-requires-metadata rule above
    # covers compressed captures; this covers the truncation-only (plain) case.
    if content is not None and _ch.content_has_truncation_marker(content):
        if not (isinstance(hygiene_sub, dict) and hygiene_sub.get("truncated") is True):
            problems.append(
                f"capture-hygiene-undeclared-truncation: {label} committed capture "
                f"contains a truncation marker but the receipt does not declare "
                f"capture_hygiene.truncated=true"
            )
            return None, problems
    if isinstance(hygiene_sub, dict):
        for hp in _ch.validate_capture_hygiene(hygiene_sub, path, content):
            problems.append(f"capture-hygiene: {label} {hp}")
    scan_text = content.decode("utf-8", errors="replace") if content is not None else None
    return scan_text, problems


def parse_frontmatter(path):
    text = path.read_text()
    fm = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end > 0:
            try:
                fm = yaml.safe_load(text[3:end]) or {}
            except yaml.YAMLError:
                fm = {}
    return fm


STRICT_STATUSES = frozenset({"completed"})
FALLBACK_STATUSES = frozenset({
    "completed",
    "provider-limited-fallback-complete",
    "operator-judged-fallback-complete",
})


def _dispatch_entry_score(entry, *, receipt_prompt_sha,
                          receipt_artifact_sha, receipt_artifact_path):
    """Count how many of (prompt_sha256, artifact_sha256, artifact_path
    basename) normalize on both sides AND agree with the receipt side.

    Used by ``_match_dispatch_entry`` to pick the hash-matching entry
    when a single (family, role) lookup tier yields multiple candidates
    (v1.9.3 D.2 codex F2-ADV).
    """
    score = 0
    if receipt_prompt_sha:
        e_p = normalize_sha(entry.get("prompt_sha256"))
        if e_p and e_p == receipt_prompt_sha:
            score += 1
    if receipt_artifact_sha:
        e_a = normalize_sha(entry.get("artifact_sha256"))
        if e_a and e_a == receipt_artifact_sha:
            score += 1
    if receipt_artifact_path:
        e_path = entry.get("artifact_path")
        if isinstance(e_path, str):
            e_path_s = e_path.strip()
            if e_path_s:
                try:
                    if Path(receipt_artifact_path).name == Path(e_path_s).name:
                        score += 1
                except (TypeError, ValueError):
                    pass
    return score


def _match_dispatch_entry(
    result_entries,
    *,
    family,
    role,
    run_id,
    dispatch_id=None,
    capture_id=None,
    accepted_statuses,
    receipt_prompt_sha=None,
    receipt_artifact_sha=None,
    receipt_artifact_path=None,
    allow_legacy_prefix=True,
    allow_family_role_fallback=True,
):
    """Pick the dispatch-result entry that best supports the receipt.

    Lookup tiers (in order). **Tier-terminal-on-structural-match
    (PR #35 round-2 reviewer P1 closure):** a tier "fires" iff it has
    at least one entry matching its structural criterion (``family +
    role + tier-specific-key``), REGARDLESS of status. A fired tier is
    terminal — the helper does NOT fall through to looser tiers even
    when all structural matches in the fired tier are status-rejected.
    This closes the regression introduced when v1.9.4's first cut
    moved v1.9.3's post-lookup status filter INTO each tier loop: with
    the filter in-loop, an exact-id ``status: failed`` entry silently
    became "no match in tier 1" and the helper fell through to the
    family/role tier, where an unrelated hash-matching ``completed``
    entry could back the receipt. Round-2 fix: collect structural
    matches per tier first, THEN apply the status filter inside the
    fired tier; status-rejected structural matches return None +
    ``rejected_status_first`` rather than fall through.

    Tiers:
      0. ``capture``        — capture_id == receipt.capture_id, when
                              present.
      1. ``exact``          — dispatch_id == expected_did derived from
                              ``run_id`` by stripping trailing ``-<role>``.
      2. ``legacy_prefix``  — (if ``allow_legacy_prefix``) dispatch_id is
                              a non-empty prefix of ``run_id``; longest
                              prefix wins; ties keep all longest-prefix
                              entries as same-tier candidates.
      3. ``family_role``    — (if ``allow_family_role_fallback``) any
                              entry whose ``family`` + ``role`` match;
                              no dispatch_id constraint.

    Within a fired tier (handled by ``_tier_resolve``):
      - Structural matches are filtered by ``accepted_statuses``.
        Non-accepted matches are recorded as ``rejected_status_first``
        (first one) so the caller can emit the v1.9.3-style
        "status not in recognized completion set" diagnostic.
      - If 1 accepted candidate: return it.
      - If >1 accepted candidates: score each by hash-match count and
        pick the highest-scoring entry (ties broken by source order).
        When the max score is 0 (multiple candidates, none hash-match),
        return ``(None, {ambiguous: True})``; caller emits
        ``dispatch-entry-not-found`` (no new diagnostic name).
      - If 0 accepted candidates (all structural matches status-
        rejected): return ``(None, {rejected_status_first: first-rejected})``;
        caller emits the v1.9.3-style status-mismatch diagnostic.
        **No fallthrough to looser tiers.**

    Returns ``(entry, info)`` where ``info`` is a dict:
      ``tier``                   tier label that yielded the (entry or
                                 None) result, or ``None``.
      ``ambiguous``              True iff a tier had >1 candidates all
                                 scoring 0 on hash-match.
      ``rejected_status_first``  first matching entry filtered by
                                 status (or ``None``); lets the caller
                                 preserve the v1.9.3 status-mismatch
                                 diagnostic text.

    History: this helper is the v1.9.4 closure of v1.9.3 D.2 codex peer
    F3-PEER (lookup-order inconsistency between expected-fallback and
    covering-fallback paths) and adversarial F2-ADV (extra-entry
    ordering precedence). Pre-v1.9.4 the three call sites in
    ``scripts/verify-lifecycle.sh`` duplicated tier logic with subtle
    asymmetries (the expected-fallback path lacked the legacy-prefix
    tier) and all used first-match-wins inside the loose-match tier;
    v1.9.4 centralizes the lookup so all three sites are byte-identical
    modulo their caller settings.
    """
    if not isinstance(result_entries, list):
        return (None, {
            "tier": None,
            "ambiguous": False,
            "rejected_status_first": None,
        })

    run_id_s = run_id or ""
    expected_did = (dispatch_id or "").strip() or run_id_s
    if role and expected_did.endswith("-" + role):
        expected_did = expected_did[: -len(role) - 1]
    capture_id_s = (capture_id or "").strip()

    def _family_role_ok(entry):
        if not isinstance(entry, dict):
            return False
        if (entry.get("family") or "").strip() != family:
            return False
        if (entry.get("role") or "").strip() != role:
            return False
        return True

    def _status_ok(entry):
        if entry.get("superseded_by_capture_id"):
            return False
        s_raw = entry.get("status")
        if not isinstance(s_raw, str):
            return False
        return s_raw.strip() in accepted_statuses

    rejected_status_first = None

    def _record_rejected(entry):
        nonlocal rejected_status_first
        if rejected_status_first is None:
            rejected_status_first = entry

    def _select(candidates, tier_label):
        if len(candidates) == 1:
            return (candidates[0], {
                "tier": tier_label,
                "ambiguous": False,
                "rejected_status_first": rejected_status_first,
            })
        scored = [
            (
                _dispatch_entry_score(
                    c,
                    receipt_prompt_sha=receipt_prompt_sha,
                    receipt_artifact_sha=receipt_artifact_sha,
                    receipt_artifact_path=receipt_artifact_path,
                ),
                idx,
                c,
            )
            for idx, c in enumerate(candidates)
        ]
        max_score = max(s for s, _, _ in scored)
        if max_score == 0:
            return (None, {
                "tier": tier_label,
                "ambiguous": True,
                "rejected_status_first": rejected_status_first,
            })
        for s, _idx, c in scored:
            if s == max_score:
                return (c, {
                    "tier": tier_label,
                    "ambiguous": False,
                    "rejected_status_first": rejected_status_first,
                })
        return (None, {
            "tier": tier_label,
            "ambiguous": False,
            "rejected_status_first": rejected_status_first,
        })

    def _tier_resolve(structural_matches, tier_label):
        """Resolve a tier whose structural matches have been collected.

        Tier-terminal-on-structural-match (v1.9.4 PR #35 reviewer P1 fix):
        if a tier has ANY entry matching its structural criterion
        (family + role + tier-specific key), the tier is terminal — do
        NOT fall through to a looser tier. The looser tier could back
        the receipt with an entry whose dispatch_id does not align with
        the receipt's own, masking the fact that the receipt-aligned
        entry exists in the file with a non-accepted status.

        Returns ``(entry, info, terminal)``:
          - ``terminal=False`` only when ``structural_matches`` is
            empty (tier did not fire). Caller falls through.
          - ``terminal=True`` when the tier fired. Either ``entry`` is
            a chosen candidate (after status filter + hash-tiebreak),
            or ``entry`` is None with rejected_status_first populated
            (all structural matches status-rejected, OR multiple
            candidates none hash-matched).
        """
        if not structural_matches:
            return (None, None, False)
        accepted = []
        for entry in structural_matches:
            if _status_ok(entry):
                accepted.append(entry)
            else:
                _record_rejected(entry)
        if accepted:
            entry, info = _select(accepted, tier_label)
            return (entry, info, True)
        # Structural matches exist but ALL status-rejected — tier
        # terminal; do NOT fall through.
        return (None, {
            "tier": tier_label,
            "ambiguous": False,
            "rejected_status_first": rejected_status_first,
        }, True)

    # --- Tier 0: exact capture_id ---
    if capture_id_s:
        capture_structural = []
        for entry in result_entries:
            if not _family_role_ok(entry):
                continue
            eid = entry.get("capture_id")
            eid_s = eid.strip() if isinstance(eid, str) else ""
            if eid_s != capture_id_s:
                continue
            capture_structural.append(entry)
        entry, info, terminal = _tier_resolve(capture_structural, "capture")
        if terminal:
            return (entry, info)

    # --- Tier 1: exact dispatch_id ---
    # Collect ALL structural matches (regardless of status) so the tier
    # is terminal if any exist. v1.9.4 PR #35 reviewer P1: pre-fix the
    # status filter was applied inside the tier loop, which let an
    # exact-id status-rejected entry silently fall through to looser
    # tiers; a looser hash-matching completed entry could then back the
    # receipt. Post-fix the tier fires on structural match and either
    # selects an accepted candidate or returns rejected_status_first
    # without fallthrough.
    exact_structural = []
    for entry in result_entries:
        if not _family_role_ok(entry):
            continue
        did = entry.get("dispatch_id")
        did_s = did.strip() if isinstance(did, str) else ""
        if did_s != expected_did:
            continue
        exact_structural.append(entry)
    entry, info, terminal = _tier_resolve(exact_structural, "exact")
    if terminal:
        return (entry, info)

    # --- Tier 2: legacy prefix (longest wins) ---
    # Same tier-terminal rule. The "longest wins" selection happens on
    # structural matches first; status filter happens inside
    # _tier_resolve so even a longest-prefix status-rejected match
    # terminates the tier rather than falling through to family_role.
    if allow_legacy_prefix and expected_did:
        prefix_by_len = {}
        for entry in result_entries:
            if not _family_role_ok(entry):
                continue
            did = entry.get("dispatch_id")
            did_s = did.strip() if isinstance(did, str) else ""
            if not did_s:
                continue
            if not run_id_s.startswith(did_s):
                continue
            prefix_by_len.setdefault(len(did_s), []).append(entry)
        if prefix_by_len:
            longest = max(prefix_by_len)
            entry, info, terminal = _tier_resolve(
                prefix_by_len[longest], "legacy_prefix")
            if terminal:
                return (entry, info)

    # --- Tier 3: family + role only ---
    if allow_family_role_fallback:
        loose_structural = []
        for entry in result_entries:
            if not _family_role_ok(entry):
                continue
            loose_structural.append(entry)
        entry, info, terminal = _tier_resolve(loose_structural, "family_role")
        if terminal:
            return (entry, info)

    return (None, {
        "tier": None,
        "ambiguous": False,
        "rejected_status_first": rejected_status_first,
    })


def manifest_root():
    """The directory containing the manifest. Used as one of the candidate
    bases when resolving relative paths from the manifest or inventory.
    """
    return manifest_path.parent


def detect_repo_root():
    """Walk up from the manifest's parent until we find a directory that
    looks like a repo root (contains .git, manifest/, or scripts/). Used
    as the path-jail anchor for the strict-P3 inventory + receipt paths
    (gemini CODE-ADV-2). If no anchor is found, fall back to the
    manifest's parent (the most permissive sane default).
    """
    cur = manifest_path.parent.resolve()
    for _ in range(8):  # bounded walk; manifests in real repos are within a few levels
        for marker in (".git", "manifest", "scripts"):
            if (cur / marker).exists():
                return cur
        if cur.parent == cur:
            break
        cur = cur.parent
    return manifest_path.parent.resolve()


def candidate_bases():
    """Ordered list of directories to try when resolving a relative path.

    Order: manifest's directory (works for fixtures whose inventory sits
    next to the manifest); the detected repo root (works for adopter
    manifests that cite repo-root-relative paths like `review-board/...`);
    the cwd as a last resort.
    """
    bases = [manifest_path.parent, detect_repo_root(), Path.cwd()]
    seen = set()
    out = []
    for b in bases:
        rb = b.resolve()
        if rb in seen:
            continue
        seen.add(rb)
        out.append(rb)
    return out


def is_under(path, anchor):
    try:
        path.resolve().relative_to(anchor.resolve())
        return True
    except ValueError:
        return False


def resolve_relative(value, _base_unused=None, jail=True):
    """Resolve a relative path by trying each candidate base in order.

    Path jailing (gemini CODE-ADV-2): in strict-p3 mode the resolved
    path MUST be a descendant of the detected repo root. Absolute paths
    in receipts/manifests are refused unless they happen to fall under
    the repo root (e.g., a CI absolute checkout path). Relative paths
    that escape via `../../` past the repo root are also refused.

    The first base under which the path exists wins; if none match, the
    last candidate's resolution is returned so downstream existence
    checks fail with a deterministic path.
    """
    if value is None or not isinstance(value, str) or not value.strip():
        return None
    p = Path(value).expanduser()
    repo_root = detect_repo_root()
    if p.is_absolute():
        absolute = p.resolve()
        if jail and not is_under(absolute, repo_root):
            # Refuse the escape; return None so the caller's existence
            # check produces a deterministic missing-path diagnostic
            # instead of silently letting an /etc/passwd inventory in.
            return None
        return absolute
    last = None
    for base in candidate_bases():
        candidate = (base / p).resolve()
        last = candidate
        if candidate.exists():
            if jail and not is_under(candidate, repo_root):
                return None
            return candidate
    if last is not None and jail and not is_under(last, repo_root):
        return None
    return last


# ---------------------------------------------------------------------------
# Load manifest
# ---------------------------------------------------------------------------

try:
    manifest = yaml.safe_load(manifest_path.read_text()) or {}
except yaml.YAMLError as e:
    fail(f"cannot parse manifest YAML: {e}")
    emit_status("manifest_valid")
    sys.exit(1)
if not isinstance(manifest, dict):
    fail(f"manifest is not a YAML mapping: {manifest_path}")
    emit_status("manifest_valid")
    sys.exit(1)

deliverable_id = (manifest.get("id") or "").strip()
if not deliverable_id:
    fail("manifest.id is required")
    emit_status("manifest_valid")
    sys.exit(1)


allowed_high_entropy_tokens = allowed_high_entropy_tokens_from_manifest(manifest)

# F37 (v1.7.0, Issue #16): manifest_version drives the parallel
# sibling-slot dispatch attestation check below. Default "1.0.0" so
# pre-v1.7.0 manifests bypass the new rule. The schema enum guarantees
# the value is a known semver string when present.
manifest_version = (manifest.get("manifest_version") or "1.0.0").strip()

# v1.8.0 (Issue #10): fallback evidence mode + blocked-family declarations
# + re-adjudication queue. Pre-v1.8.0 manifests omit these; the verifier
# treats absence as the legacy `strict_p3` mode.
fallback_evidence_mode = (manifest.get("fallback_evidence_mode") or "strict_p3").strip()
harness_blocked_families = manifest.get("harness_blocked_families") or []
harness_blocked_providers = manifest.get("harness_blocked_providers") or []
if not isinstance(harness_blocked_families, list):
    harness_blocked_families = []
if not isinstance(harness_blocked_providers, list):
    harness_blocked_providers = []
re_adjudication_queue = manifest.get("re_adjudication_queue") or []
if not isinstance(re_adjudication_queue, list):
    re_adjudication_queue = []
provider_limited_review_exception = manifest.get("provider_limited_review_exception")
if provider_limited_review_exception is not None and not isinstance(provider_limited_review_exception, dict):
    provider_limited_review_exception = None

# Build (family, phase) → blocked-entry lookup. Used by
# --mode provider-limited-fallback to discharge missing-receipt
# problems against declared blockages with hash-bound evidence.
blocked_lookup_by_family_phase = {}
for be in harness_blocked_families:
    if not isinstance(be, dict):
        continue
    fam = (be.get("family") or "").strip()
    for ph in (be.get("affected_phases") or []):
        if isinstance(ph, str) and ph.strip():
            blocked_lookup_by_family_phase[(fam, ph.strip())] = be

blocked_lookup_by_provider_phase = {}
# Family-membership fallback for harness_blocked_providers[]: when an
# entry declares `provider: openai` + `affected_families: [codex]`,
# the discharge cascade should match a missing codex slot even though
# `provider_of("codex")` returns the literal stem "codex". We index
# the entry under (provider_stem, phase), (equivalence_class, phase),
# AND every (affected_family, phase) pair so the lookup at discharge
# time finds it regardless of which key shape was used in the
# manifest. Closes the second P1 from the 2026-05-21 adopter review
# round 2 on PR #22.
for be in harness_blocked_providers:
    if not isinstance(be, dict):
        continue
    prov = (be.get("provider") or "").strip()
    prov_eq_for_index = _equivalence_class(prov) if prov else ""
    for ph in (be.get("affected_phases") or []):
        if not isinstance(ph, str) or not ph.strip():
            continue
        ph_s = ph.strip()
        if prov:
            blocked_lookup_by_provider_phase[(prov, ph_s)] = be
            eq = _equivalence_class(prov)
            if eq and eq != prov:
                blocked_lookup_by_provider_phase[(eq, ph_s)] = be
        # Index by every affected family whose vendor equivalence
        # class matches the declared provider's. Skipping the
        # equivalence check would let a malformed `provider: openai,
        # affected_families: [codex, gemini]` entry discharge missing
        # gemini slots — surfaced by the 2026-05-21 round-4 adopter
        # review. The manifest-validation block above rejects the
        # malformed shape with a precise diagnostic; this filter is
        # defense-in-depth.
        for af in (be.get("affected_families") or []):
            if not isinstance(af, str) or not af.strip():
                continue
            af_s = af.strip()
            if not prov_eq_for_index:
                # No declared provider on the entry — index permissively.
                blocked_lookup_by_provider_phase[(af_s, ph_s)] = be
                continue
            if _equivalence_class(provider_of(af_s)) == prov_eq_for_index:
                blocked_lookup_by_provider_phase[(af_s, ph_s)] = be

# Index re_adjudication_queue by id (used to validate
# fallback_disclosure.re_adjudication_ref back-pointers).
re_adj_index = {}
for item in re_adjudication_queue:
    if isinstance(item, dict):
        iid = (item.get("id") or "").strip()
        if iid:
            re_adj_index[iid] = item

# v1.8.0: validate each harness_blocked_families[]/harness_blocked_providers[]
# entry's blockage_evidence_path + blockage_evidence_sha256 BEFORE the
# discharge cascade runs. A blockage declaration whose evidence cannot
# be located cannot discharge anything.
manifest_blockage_problems = []


def _validate_blockage_entry(label, be):
    """Validate one harness_blocked_{families,providers}[] entry's
    blockage_evidence_path + blockage_evidence_sha256 strictly.
    `label` is e.g. `harness_blocked_families[codex]` (used in
    diagnostic prose).

    Strict-string SHA contract closes the YAML int-parse bypass
    (adopter review 2026-05-21 / PR #22 round 2): an unquoted
    all-numeric digest parses as int and previously bypassed
    validation. Now non-string / invalid-shape SHA values fail
    closed with a precise diagnostic.
    """
    bep_raw = be.get("blockage_evidence_path")
    if not isinstance(bep_raw, str) or not bep_raw.strip():
        manifest_blockage_problems.append(
            f"blocked-family-evidence-missing: {label} missing blockage_evidence_path"
        )
        return
    bep = bep_raw.strip()
    bep_path = resolve_relative(bep, manifest_root())
    if bep_path is None or not bep_path.is_file():
        manifest_blockage_problems.append(
            f"blocked-family-evidence-missing: {label} "
            f"blockage_evidence_path={bep!r} not found"
        )
        return
    # Strict SHA validation. blockage_evidence_sha256 is required by
    # the schema for both harness_blocked_families[] and
    # harness_blocked_providers[]; absence here is a schema bug, not
    # a verifier-permissive condition.
    declared, err = validate_declared_sha(be.get("blockage_evidence_sha256"))
    if err is not None:
        manifest_blockage_problems.append(
            f"blocked-family-evidence-missing: {label} blockage_evidence_sha256 "
            f"{err}"
        )
        return
    actual = file_sha256(bep_path)
    if declared != actual:
        manifest_blockage_problems.append(
            f"fallback-disclosure-hash-mismatch: {label} "
            f"sha256 declared={declared} actual={actual}"
        )


for be in harness_blocked_families:
    if not isinstance(be, dict):
        continue
    fam = (be.get("family") or "").strip() or "<unknown>"
    _validate_blockage_entry(f"harness_blocked_families[{fam}]", be)

for be in harness_blocked_providers:
    if not isinstance(be, dict):
        continue
    prov = (be.get("provider") or "").strip() or "<unknown>"
    _validate_blockage_entry(f"harness_blocked_providers[{prov}]", be)
    # Cross-pollination guard (adopter review 2026-05-21 round 4):
    # every `affected_families[]` entry MUST resolve to the declared
    # `provider` (by vendor equivalence class). Without this check, a
    # malformed entry like `provider: openai, affected_families:
    # [codex, gemini]` would let a receipt with
    # `blocked_family_ref: gemini` discharge a missing codex slot via
    # _valid_refs_for_missing()'s sibling expansion.
    declared_prov = (be.get("provider") or "").strip()
    if declared_prov:
        prov_eq = _equivalence_class(declared_prov)
        for af in (be.get("affected_families") or []):
            if not isinstance(af, str) or not af.strip():
                continue
            af_stripped = af.strip()
            af_eq = _equivalence_class(provider_of(af_stripped))
            if af_eq != prov_eq:
                manifest_blockage_problems.append(
                    f"blocked-family-evidence-missing: harness_blocked_providers[{declared_prov}] "
                    f"affected_families[] entry {af_stripped!r} resolves to provider "
                    f"equivalence class {af_eq!r}, which does not match declared "
                    f"provider {declared_prov!r} (equivalence class {prov_eq!r}). "
                    f"Schema: affected_families[] must be families under THIS provider."
                )

# v1.8.0 cross-mode invariant: if the manifest declares a non-strict_p3
# fallback_evidence_mode, --mode strict-p3 must refuse to certify.
if mode == "strict-p3" and fallback_evidence_mode != "strict_p3":
    fail(
        f"manifest declares fallback_evidence_mode={fallback_evidence_mode!r} "
        f"which cannot satisfy strict-P3 certification"
    )
    diag(
        "use --mode provider-limited-fallback for honest fallback verification, "
        "or remove fallback_evidence_mode / set it to 'strict_p3' if the "
        "manifest should certify strict-P3"
    )
    emit_status("manifest_valid")
    sys.exit(1)

# Author families. v1.10.3 introduces an explicit authorship split so
# structural orchestration roles do not accidentally become deliverable
# authors. When manifest.authorship.deliverable_author_families[] is
# present, it is authoritative. Legacy manifests fall back to
# model_assignments[A/C/D.4] authoring roles.
def _string_list(value):
    if isinstance(value, str):
        return [value.strip()] if value.strip() else []
    if isinstance(value, list):
        return [item.strip() for item in value if isinstance(item, str) and item.strip()]
    return []


AUTHOR_ROLES = {"spec-author", "author", "implementation-author", "fix-author"}
authorship = manifest.get("authorship") if isinstance(manifest.get("authorship"), dict) else {}
explicit_authors = set(_string_list(authorship.get("deliverable_author_families")))
if isinstance(authorship.get("deliverable_author_family"), str) and authorship.get("deliverable_author_family").strip():
    explicit_authors.add(authorship.get("deliverable_author_family").strip())
structural_orchestrators = set(_string_list(authorship.get("structural_orchestrator_families")))

author_families = set()
if explicit_authors:
    author_families = explicit_authors
else:
    for entry in (manifest.get("model_assignments") or []):
        if not isinstance(entry, dict):
            continue
        phase = (entry.get("phase") or "").strip()
        if phase not in {"A", "C", "D.4"}:
            continue
        for fam, role in (entry.get("assignments") or {}).items():
            fam_s = (fam or "").strip()
            if (role or "").strip() in AUTHOR_ROLES and fam_s:
                author_families.add(fam_s)
    author_families -= structural_orchestrators

if not author_families:
    fail("manifest missing deliverable author family (authorship.deliverable_author_families[] or model_assignments A/C/D.4 author roles)")
    emit_status("manifest_valid")
    sys.exit(1)

# author_family kept as the canonical Phase A author for diagnostic prose.
author_family = ""
if explicit_authors:
    author_family = sorted(author_families)[0]
else:
    for entry in (manifest.get("model_assignments") or []):
        if isinstance(entry, dict) and (entry.get("phase") or "").strip() == "A":
            for fam, role in (entry.get("assignments") or {}).items():
                fam_s = (fam or "").strip()
                if (role or "").strip() in {"spec-author", "author"} and fam_s in author_families:
                    author_family = fam_s
                    break
            break
    if not author_family:
        # Fall back to the first author family in the multi-author set.
        author_family = sorted(author_families)[0]

author_providers = {provider_of(f) for f in author_families if f}
author_provider = provider_of(author_family)

# Cross-provider adversarial waivers (codex CODE-ALIGN-4): the spec
# requires both a manifest entry AND a verdict-presence gate that cites
# the artifact. Build a (phase, family) → artifact_path map; the per-
# receipt waiver check requires the artifact path to appear in some
# gate_prerequisites entry of category 'verdict-presence'.
xprov_waivers = {}
for entry in (manifest.get("cross_provider_adversarial_passes") or []):
    if isinstance(entry, dict):
        ph = (entry.get("phase") or "").strip()
        fam = (entry.get("family") or "").strip()
        ap = (entry.get("artifact_path") or "").strip()
        if ph and fam:
            xprov_waivers[(ph, fam)] = ap

# Build the set of artifact paths referenced by verdict-presence gate
# prerequisites (used to validate the waivers above).
verdict_presence_citations = set()
for gp in (manifest.get("gate_prerequisites") or []):
    if isinstance(gp, dict) and (gp.get("category") or "").strip() == "verdict-presence":
        cmd = ((gp.get("verification") or {}).get("command") or "")
        verdict_presence_citations.add(cmd)


def adversarial_waiver_satisfied(phase, family):
    """Return True iff the (phase, family) is declared in xprov_waivers
    AND its artifact_path is cited by a verdict-presence gate command.
    """
    artifact = xprov_waivers.get((phase, family))
    if artifact is None:
        return False
    if not artifact:
        return False
    return any(artifact in cmd for cmd in verdict_presence_citations)


# ---------------------------------------------------------------------------
# Compute expected receipt set
# ---------------------------------------------------------------------------

def collect_assignments(phase_name):
    out = {}
    for e in (manifest.get("model_assignments") or []):
        if isinstance(e, dict) and (e.get("phase") or "").strip() == phase_name:
            for fam, role in (e.get("assignments") or {}).items():
                out[(fam or "").strip()] = (role or "").strip()
    return out


expected = []  # list of (phase, role, family)
phases_present = {entry.get("phase") for entry in (manifest.get("model_assignments") or []) if isinstance(entry, dict)}


def _ver_tuple(v):
    """Parse a semver-shaped manifest_version string into a comparable
    tuple. Returns (0, 0, 0) for unparseable values so the v1.7.1 gate
    below stays a strict opt-in (only manifests that actually declare
    `manifest_version: "1.7.1"` get the expanded per-phase diagnostics).
    """
    try:
        return tuple(int(x) for x in str(v).strip().split("."))
    except (ValueError, AttributeError):
        return (0, 0, 0)


v171_required_phase_clarity = _ver_tuple(manifest_version) >= (1, 7, 1)

# v1.7.1 Workstream D — strict-P3 hard-required phases (B.1 / D.2 / D.5).
#
# Operator-experience gap closed by v1.7.1: pre-v1.7.1 verifiers emitted
# a single collapsed "['B.1', 'D.2']" message; D.5 was inferred from the
# empty-expected-set check below. v1.7.1 manifests get per-phase named
# diagnostics that explicitly say which receipt category satisfies each
# requirement, plus an explicit D.5 verifier check.
#
# Pre-v1.7.1 manifests preserve the v1.7.0 single-line collapsed
# diagnostic exactly, so every existing fixture exit code and stderr
# match string holds.
#
# B.3 / D.3 are intentionally absent from the hard-required set — they
# may be fast-pathed or pruned under `consolidation_mode: fast-path` or
# unanimous-round rules (framework.md § Orchestrator consolidation
# fast-path). D.6 is the final-approval gate; it is required before
# merge but is NOT itself a substitute for B.1/D.2/D.5 family-dispatch
# proof.
if mode == "strict-p3":
    d5_verifier_present = any(
        (role or "").strip() == "verifier"
        for _, role in collect_assignments("D.5").items()
    )
    if v171_required_phase_clarity:
        # Per-phase diagnostics — operator can see exactly which phase
        # they are missing without inspecting the model_assignments block.
        #
        # v1.11.1: presence alone is not enough. A phase entry that
        # declares no engineering-role assignment ("hollow") used to
        # pass these checks while contributing zero expected receipts,
        # so a standalone verify-lifecycle run never demanded that
        # phase's evidence (verify-p3 catches the same manifest on
        # family cardinality, but the lifecycle gate must fail closed
        # on its own). Safe at >=1.7.1: any manifest passing the
        # documented four-check flow already has non-hollow B.1/D.2.
        def _engineering_role_present(phase_name):
            # D.4 fix for D.2 review ADV-1: an engineering role keyed by
            # an empty family ({"": peer}) must not count — empty
            # families are dropped by the expected-tuple builder below,
            # so they contribute no receipts and the phase is still
            # hollow in evidence terms.
            return any(
                fam and (role or "").strip() in ENGINEERING_ROLES
                for fam, role in collect_assignments(phase_name).items()
            )

        if "B.1" not in phases_present:
            fail("B.1 hard-required for strict-P3 (spec-review family)")
            diag("declare engineering roles peer/alignment/adversarial under phase: B.1 in model_assignments")
            diag("B.3 / D.3 consolidation absence is permitted only under consolidation_mode: fast-path; D.6 final approval is separate from family-dispatch evidence")
            emit_status("manifest_valid")
            sys.exit(1)
        if not _engineering_role_present("B.1"):
            fail("B.1 present but hollow for strict-P3 (no engineering-role assignments)")
            diag("phase B.1 is declared in model_assignments but carries no peer/alignment/adversarial assignment; a hollow phase contributes no expected receipts and cannot count as spec-review evidence")
            diag("declare engineering roles peer/alignment/adversarial under phase: B.1 in model_assignments")
            emit_status("manifest_valid")
            sys.exit(1)
        if "D.2" not in phases_present:
            fail("D.2 hard-required for strict-P3 (code-review family)")
            diag("declare engineering roles peer/alignment/adversarial under phase: D.2 in model_assignments")
            diag("B.3 / D.3 consolidation absence is permitted only under consolidation_mode: fast-path; D.6 final approval is separate from family-dispatch evidence")
            emit_status("manifest_valid")
            sys.exit(1)
        if not _engineering_role_present("D.2"):
            fail("D.2 present but hollow for strict-P3 (no engineering-role assignments)")
            diag("phase D.2 is declared in model_assignments but carries no peer/alignment/adversarial assignment; a hollow phase contributes no expected receipts and cannot count as code-review evidence")
            diag("declare engineering roles peer/alignment/adversarial under phase: D.2 in model_assignments")
            emit_status("manifest_valid")
            sys.exit(1)
        if not d5_verifier_present:
            fail("D.5 hard-required for strict-P3 (verifier role)")
            diag("declare at least one family with role: verifier under phase: D.5 in model_assignments")
            diag("B.3 / D.3 consolidation absence is permitted only under consolidation_mode: fast-path; D.6 final approval is separate from family-dispatch evidence")
            emit_status("manifest_valid")
            sys.exit(1)
    else:
        # Pre-v1.7.1: preserve the v1.7.0 single-line collapsed message.
        missing_required_phases = [ph for ph in ("B.1", "D.2") if ph not in phases_present]
        if missing_required_phases:
            fail(f"strict-P3 requires manifest.model_assignments to declare {missing_required_phases}")
            diag("an empty or hollow model_assignments cannot collapse to strict_p3_review_complete")
            emit_status("manifest_valid")
            sys.exit(1)

for ph in ("B.1", "B.2", "D.2"):
    if ph not in phases_present:
        continue  # B.2 genuinely optional; B.1+D.2 already enforced above.
    role_to_family = {}
    for fam, role in collect_assignments(ph).items():
        if role in ENGINEERING_ROLES:
            role_to_family.setdefault(role, fam)
    for role in ENGINEERING_ROLES:
        fam = role_to_family.get(role)
        if not fam:
            # Will surface as missing-tuple below.
            continue
        expected.append((ph, role, fam))

# D.5 verifiers — every family carrying role=verifier under phase D.5.
for fam, role in collect_assignments("D.5").items():
    if role == "verifier":
        expected.append(("D.5", "verifier", fam))

if mode == "strict-p3" and not expected:
    fail("strict-P3 expected receipt set is empty (no engineering reviewers in B.1/D.2 and no verifiers in D.5)")
    diag("a deliverable cannot pass strict-P3 with no required reviews to verify")
    emit_status("manifest_valid")
    sys.exit(1)


# ---------------------------------------------------------------------------
# Resolve inventory
# ---------------------------------------------------------------------------

if inventory_override is not None:
    inventory_path = inventory_override
else:
    declared = manifest.get("lifecycle_receipt_inventory_path")
    if isinstance(declared, str) and declared.strip():
        inventory_path = resolve_relative(declared.strip(), manifest_root())
    else:
        inventory_path = (manifest_root() / "review-board" / f"{deliverable_id}-lifecycle-receipts.yaml").resolve()

if not inventory_path.is_file():
    fail(f"lifecycle receipt inventory not found at {inventory_path}")
    diag(f"expected one of: --receipt-inventory <path>, manifest.lifecycle_receipt_inventory_path, or default review-board/{deliverable_id}-lifecycle-receipts.yaml")
    emit_status("review_pending")
    sys.exit(1)

try:
    inventory = yaml.safe_load(inventory_path.read_text()) or {}
except yaml.YAMLError as e:
    fail(f"cannot parse inventory YAML: {e}")
    emit_status("review_pending")
    sys.exit(1)
if not isinstance(inventory, dict):
    fail(f"inventory root is not a YAML mapping: {inventory_path}")
    emit_status("review_pending")
    sys.exit(1)

inv_schema = inventory.get("schema_version")
if inv_schema not in (1, 2, 3, 4):
    # v1.9.5 widened (1, 2) → (1, 2, 3) to admit framework-slice self-
    # receipting inventories. v3 ⊇ v2 ⊇ v1 for every existing receipts-
    # side predicate; v3 REQUIRES orchestrator_artifacts on top
    # (see manifest/lifecycle-receipt-inventory.schema.yaml and
    # docs/specs/v1.9.5-framework-slice-self-receipting-spec.md § 5.1).
    # v1.11.0 (issue #64 item 7) widened (1, 2, 3) → (1, 2, 3, 4) to
    # admit supplemental same-provider review records; under v4
    # orchestrator_artifacts becomes optional (validated identically
    # to v3 when present).
    fail(f"inventory schema_version must be 1, 2, 3, or 4, got {inv_schema!r}")
    emit_status("review_pending")
    sys.exit(1)

# v1.9.5 P1 closure (PR #36 round-2, adopter review 2026-05-23):
# v3 inventories MUST carry a non-empty `orchestrator_artifacts[]`
# list. Without this fail-closed guard, a framework slice could
# declare `schema_version: 3` to claim convention engagement but
# omit / empty / malform the array and still discharge
# `review_pending` via the receipts-only path, making the
# self-receipting claim NOT mechanically load-bearing. The schema
# layer also enforces this via the v3 branch of the `allOf` block;
# the verifier-side guard is defense in depth (the verifier loads
# YAML directly without re-running check-jsonschema, so a bypass at
# the schema layer would otherwise slip through).
if inv_schema == 3:
    oa_raw = inventory.get("orchestrator_artifacts")
    if oa_raw is None:
        fail(
            "orchestrator-artifact-required-under-v3: "
            "schema_version=3 requires orchestrator_artifacts[]; "
            "the field is missing. Adopters who do not want the "
            "framework-slice self-receipting convention must stay "
            "on schema_version 2."
        )
        emit_status("review_pending")
        sys.exit(1)
    if not isinstance(oa_raw, list):
        fail(
            "orchestrator-artifact-required-under-v3: "
            "schema_version=3 requires orchestrator_artifacts[] to be a list; "
            f"got {type(oa_raw).__name__} value={oa_raw!r}."
        )
        emit_status("review_pending")
        sys.exit(1)
    if not oa_raw:
        fail(
            "orchestrator-artifact-required-under-v3: "
            "schema_version=3 requires orchestrator_artifacts[] to be "
            "non-empty (minItems: 1). An empty list defeats the "
            "convention's load-bearing claim."
        )
        emit_status("review_pending")
        sys.exit(1)
if (inventory.get("deliverable_id") or "").strip() != deliverable_id:
    fail(
        f"inventory.deliverable_id={inventory.get('deliverable_id')!r} "
        f"does not match manifest.id={deliverable_id!r}"
    )
    emit_status("review_pending")
    sys.exit(1)

receipts = inventory.get("receipts") or []
if not isinstance(receipts, list) or not receipts:
    fail(f"inventory.receipts is empty or not a list at {inventory_path}")
    emit_status("review_pending")
    sys.exit(1)

def _receipt_run_id(receipt):
    return (receipt.get("run_id") or "").strip() if isinstance(receipt, dict) else ""


def _optional_str(value):
    return value.strip() if isinstance(value, str) else ""


def _receipt_round(receipt):
    raw = receipt.get("round") if isinstance(receipt, dict) else None
    try:
        return int(raw or 1)
    except (TypeError, ValueError):
        return 1


receipts_by_run_id = {}
supersession_diag = []
for r in receipts:
    rid = _receipt_run_id(r)
    if not rid:
        continue
    if rid in receipts_by_run_id:
        supersession_diag.append(f"duplicate-run-id: receipt run_id={rid!r}")
    else:
        receipts_by_run_id[rid] = r

superseded_receipt_ids = set()
for r in receipts:
    if not isinstance(r, dict):
        continue
    rid = _receipt_run_id(r)
    raw_target = r.get("superseded_by_run_id")
    if raw_target is not None and not isinstance(raw_target, str):
        supersession_diag.append(
            f"supersession-target-invalid: receipt {rid!r} superseded_by_run_id must be a string"
        )
    target_id = _optional_str(raw_target)
    if target_id:
        superseded_receipt_ids.add(rid)
        if not rid:
            supersession_diag.append("supersession-missing-run-id: superseded receipt has no run_id")
        if target_id == rid:
            supersession_diag.append(f"supersession-self-cycle: receipt {rid!r} supersedes itself")
        target = receipts_by_run_id.get(target_id)
        if target is None:
            supersession_diag.append(
                f"supersession-target-missing: receipt {rid!r} superseded_by_run_id={target_id!r}"
            )
        else:
            for field in ("deliverable_id", "phase", "role", "family"):
                if (target.get(field) or "") != (r.get(field) or ""):
                    supersession_diag.append(
                        f"supersession-field-mismatch: receipt {rid!r} field={field} "
                        f"target={target.get(field)!r} source={r.get(field)!r}"
                    )
            if _receipt_round(target) <= _receipt_round(r):
                supersession_diag.append(
                    f"supersession-round-order: receipt {rid!r} round={_receipt_round(r)} "
                    f"target={target_id!r} round={_receipt_round(target)}"
                )
    supersedes = r.get("supersedes_run_ids")
    if supersedes is not None:
        if not isinstance(supersedes, list) or not all(isinstance(x, str) and x.strip() for x in supersedes):
            supersession_diag.append(f"supersedes-run-ids-invalid: receipt {rid!r} supersedes_run_ids must be a list of non-empty strings")
        else:
            for old_id in supersedes:
                old = receipts_by_run_id.get(old_id)
                if old is None:
                    supersession_diag.append(f"supersedes-target-missing: receipt {rid!r} names {old_id!r}")
                elif _optional_str(old.get("superseded_by_run_id")) != rid:
                    supersession_diag.append(
                        f"supersedes-backlink-missing: receipt {rid!r} names {old_id!r} "
                        f"but old.superseded_by_run_id={old.get('superseded_by_run_id')!r}"
                    )

for start_id in list(receipts_by_run_id):
    seen = set()
    cur_id = start_id
    while cur_id:
        if cur_id in seen:
            supersession_diag.append(f"supersession-cycle: receipt chain from {start_id!r} loops at {cur_id!r}")
            break
        seen.add(cur_id)
        cur = receipts_by_run_id.get(cur_id)
        if not isinstance(cur, dict):
            break
        cur_id = _optional_str(cur.get("superseded_by_run_id"))

# Index by (phase, role, family) → latest round entry.
indexed = {}
duplicate_diag = []
for r in receipts:
    if not isinstance(r, dict):
        continue
    if _receipt_run_id(r) in superseded_receipt_ids:
        continue
    key = (
        (r.get("phase") or "").strip(),
        (r.get("role") or "").strip(),
        (r.get("family") or "").strip(),
    )
    rnd = r.get("round")
    rnd = int(rnd) if isinstance(rnd, int) else 1
    existing = indexed.get(key)
    if existing is None:
        indexed[key] = (rnd, r)
    elif existing[0] == rnd:
        duplicate_diag.append(f"duplicate-receipt: {key} round={rnd}")
    elif rnd > existing[0]:
        indexed[key] = (rnd, r)


# ---------------------------------------------------------------------------
# Validate each expected receipt
# ---------------------------------------------------------------------------

problems = []
seen_dispatch_pairs = set()
fallback_seen = False

if duplicate_diag:
    problems.extend(duplicate_diag)
if supersession_diag:
    problems.extend(supersession_diag)


def _result_entries_from_receipt(receipt):
    """Return the parsed dispatch-result entries for a receipt, if any.

    The lifecycle verifier has several later checks that match one receipt
    against one result row. This helper is intentionally narrower: it reads
    the whole result file so the zero-attempt guard can reason about whether
    the fallback result was preceded by any legitimate wrapper/API attempt in
    the same phase.
    """
    result_value = receipt.get("dispatch_result_path")
    result_path = resolve_relative(result_value) if result_value else None
    if result_path is None or not result_path.is_file():
        return None, None
    try:
        result_doc = yaml.safe_load(result_path.read_text()) or {}
    except (OSError, yaml.YAMLError):
        return result_path, None
    entries = result_doc.get("results") or []
    if not isinstance(entries, list):
        return result_path, None
    return result_path, [e for e in entries if isinstance(e, dict)]


def _check_zero_attempt_provider_limited_fallback():
    """Hard-fail fallback receipts that never attempted a real dispatch.

    Provider-limited fallback is only honest after the orchestrator tried a
    legitimate dispatch substrate and recorded the provider/tool blockage.
    A result file containing only provider-limited/operator-judged fallback
    rows for a phase is a self-grant, not a dispatch outcome.
    """
    if skip_dispatch or mode != "provider-limited-fallback":
        return
    legitimate_methods = {"agy", "external-api", "external-cli"}
    fallback_methods = {
        "operator-judged-fallback",
        "provider-limited-fallback",
    }
    seen_keys = set()
    for (_ph, _role, _fam), (_rnd, receipt) in indexed.items():
        if not (
            receipt.get("provider_limited_fallback") is True
            or receipt.get("operator_judged") is True
        ):
            continue
        result_path, entries = _result_entries_from_receipt(receipt)
        if result_path is None or entries is None:
            continue
        receipt_phase = (receipt.get("phase") or "").strip()
        phase_entries = [
            e for e in entries
            if (e.get("phase") or receipt_phase or "").strip() == receipt_phase
        ]
        if not phase_entries:
            phase_entries = entries
        fallback_seen_here = any(
            str(e.get("dispatch_method") or "").strip() in fallback_methods
            for e in phase_entries
        )
        if not fallback_seen_here:
            continue
        attempts = [
            e for e in phase_entries
            if str(e.get("dispatch_method") or "unknown").strip() in legitimate_methods
        ]
        if attempts:
            continue
        key = (str(result_path), receipt_phase)
        if key in seen_keys:
            continue
        seen_keys.add(key)
        problems.append(
            "zero-attempt-provider-limited-fallback: "
            f"phase={receipt_phase!r} result={result_path.name!r} "
            "recovery_class=orchestrator-self-grant - "
            "0 legitimate dispatch attempts "
            f"(dispatch_method in {sorted(legitimate_methods)!r}) before fallback"
        )


_check_zero_attempt_provider_limited_fallback()


# ---------------------------------------------------------------------------
# F37 (v1.7.0, Issue #16) — parallel sibling-slot dispatch attestation.
#
# For manifest_version: "1.7.0" strict-P3 verification, each strict-P3
# sibling phase with more than one engineering-role receipt at the
# latest round MUST satisfy ONE of:
#   (a) all receipts share one non-empty `dispatch_batch_id`, OR
#   (b) every receipt carries a non-empty `sequential_dispatch_caveat`.
#
# Diagnostic: `parallelism-attestation-missing`. Names the offending
# phase, the receipts, and which field each receipt lacked.
#
# Legacy manifests (≤v1.6.2): emit an informational diag() when partial
# attestation is present, but never append to `problems`. This
# preserves backward compatibility for every existing fixture and
# adopter inventory.
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# F37 SUPPORTED-VERSION POLICY (V2-I246 / #246 item C).
#
# THE DEFECT. The gate below used to read `if manifest_version == "1.7.0":`. The schema enum
# admits nineteen values (1.7.0 through 1.14.0) and deliverable manifests additionally use 2.0.0
# and 2.1.0, so the intended fail-closed rule fired for exactly ONE of them and every later
# version received informational behavior instead. A rule that applies to one literal version is
# not a rule.
def _f37_gate_applies(version):
    """True for every SUPPORTED manifest version at or above 1.7.0.

    Pre-1.7.0 manifests keep their legacy informational behavior, because the attestation fields
    did not exist for them to carry. Everything from 1.7.0 forward is gated — including 2.x, which
    the previous condition silently exempted."""
    parts = []
    for chunk in str(version or "0").split("."):
        digits = "".join(ch for ch in chunk if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:3]) >= (1, 7, 0)


# ---------------------------------------------------------------------------
# THE CLOSED LEGACY PIN TABLE.
#
# B.1 codex-P1-2 (P1). The reviewed design proposed recognizing the manifest's own
# `historical_receipt_gaps` as the disposition for a failing F37 phase. That is an UNRESTRICTED
# OPT-OUT: nothing in the schema proves an entry is historical, pre-feature, or one of the
# measured instances, so any manifest — including a brand-new deliverable that simply failed to
# attest — could add `disposition: accepted-non-blocking-debt` with free-form closure text and
# escape the gate. `strict_p3_certified: false` describes the gap ITEM; it does not stop the
# surrounding lifecycle verifier from treating the deliverable as complete. An exemption wearing a
# disclosure label is worse than the version-keyed condition it replaced.
#
# SO `historical_receipt_gaps` HAS ZERO GATE EFFECT. It stays pure disclosure, which is its actual
# purpose, and is validated as before by scripts/verify-historical-receipt-gaps.sh.
#
# Suppression lives HERE instead, and is closed by construction:
#
#   * NON-SELF-ASSERTED — a manifest cannot add itself to this table. Only a reviewable change to
#     this file can, which is exactly the audit trail codex asked for.
#   * CONTENT-HASH BOUND — each entry pins the sha256 of the FULL CANONICAL CONTENT of the sibling
#     receipts in that phase at its latest round. Re-dispatching changes the content and therefore
#     INVALIDATES the pin, so the exemption cannot be inherited by new evidence. It hashed only
#     four identity labels until codex-D2-P2-3 pointed out that editing those four strings back
#     revived the pin regardless of every other field.
#   * FAIL-CLOSED — an unpinned failing phase is a hard failure. A pinned phase whose hash no
#     longer matches is also a hard failure.
#   * NEVER CERTIFYING — a pinned phase is reported as legacy-unattested. It cannot satisfy a
#     concurrent-wave requirement, strict-P3 completion, or a D.5/D.6 gate. Nothing is
#     retro-certified; the ordering of these waves is genuinely unknown and stays labeled so.
#
# The five entries are MEASURED, not assumed: verify-lifecycle.sh --mode strict-p3 was run across
# every manifest at manifest_version >= 1.7.0 and exactly these seven (deliverable, phase) tuples
# emit F37-info. This table is deliberately not extensible by configuration.
_F37_LEGACY_UNATTESTED_PINS = {
    ("i205-sboxfs", "D.2"): "8fd9645de8b28a91bae07c22d45bceb534ff75979f008cc77bd97b80b1630b10",
    ("eh-2-route-attestation-pins-reratification", "D.5"): "03dc941829720b5cbe0d03f33d496f693d6c7c7eda15d746bd5abe800917814f",
    ("eh14-advslot", "B.1"): "974420dee60a82a1dfc196378e69b99b80b0e93d333d59470357cca14dfcc69a",
    ("eh14-advslot", "D.2"): "0b18396b9c22dfbeced071505a5bea0469820b8ea3fb6c3d7ca4dfa90556f33b",
    ("eh14-advslot", "D.5"): "7642a17be62d40986f4f07430984b31fafbf88fe1fc378f4695115ec3e39cbaa",
    ("v2-wave1-c2", "D.2"): "4192ca2a5369801882c24641bb146733499a3bb2651eb393f116063524383054",
    ("v2-wave3-c3", "D.2"): "e1ce9198654715199564ff6550bf2e5b310822b1165c1565b4cbc223da86a422",
}


def _f37_receipt_content_hash(entries):
    """sha256 over the FULL CONTENT of the sibling receipts in one phase.

    codex-D2-P2-3 (P2). The first version hashed only `run_id|role|family|round` — four
    caller-supplied identity LABELS. A re-dispatch tripped f37-legacy-pin-stale as intended, but
    editing the new receipts' four labels back to the old values REVIVED the pin regardless of any
    other change to those receipts. The table was closed by key, but the claim that it was bound to
    the exact historical evidence was too strong.

    Hashing the canonical serialization of each whole receipt closes that: reviving the pin now
    requires reproducing every field of the original receipts, not four strings."""
    import hashlib as _h, json as _j
    ident = sorted(
        _j.dumps(r, sort_keys=True, separators=(",", ":"), default=str)
        for _role, _family, r in entries
    )
    return _h.sha256("\n".join(ident).encode()).hexdigest()


def _f37_legacy_pin_matches(did, phase, entries):
    key = (str(did or "").strip(), str(phase or "").strip())
    pinned = _F37_LEGACY_UNATTESTED_PINS.get(key)
    if not pinned:
        return False
    actual = _f37_receipt_content_hash(entries)
    if actual != pinned:
        # The pin exists but the evidence moved. That is a HARD failure, not a fallback to the
        # exemption: inheriting a waiver across a re-dispatch is how a stale waiver becomes
        # permanent.
        problems.append(
            f"f37-legacy-pin-stale: phase={phase!r} deliverable={did!r} carries a legacy "
            f"unattested pin, but the receipts in that phase have changed "
            f"(pinned={pinned} actual={actual}). The exemption is bound to the exact "
            f"historical evidence and does NOT transfer to re-dispatched receipts — either restore "
            f"the pinned evidence or attest the new wave properly with a parent-owned "
            f"dispatch_batch_id (scripts/dispatch-wave.sh)"
        )
        return False
    diag(
        f"F37-legacy-unattested: phase={phase!r} deliverable={did!r} — this phase predates the "
        f"parent-owned wave and its real dispatch ordering is UNKNOWN. Labeled unattested under a "
        f"closed, content-hash-bound pin; NOT retro-certified, and it cannot satisfy any "
        f"concurrent-wave requirement, strict-P3 completion, or D.5/D.6 gate"
    )
    return True


def _check_sibling_attestation():
    by_phase = {}
    for (phase, role, family), (rnd, r) in indexed.items():
        # Engineering-role siblings are peer / alignment / adversarial
        # under B.1, B.2, D.2. D.5 verifiers also coordinate but are
        # not sibling-engineering reviews; include them as siblings
        # only when more than one D.5 verifier is present so the
        # attestation requirement is consistent across the strict-P3
        # surface.
        if phase not in {"B.1", "B.2", "D.2", "D.5"}:
            continue
        by_phase.setdefault(phase, []).append((role, family, r))

    informational = []
    for phase, entries in by_phase.items():
        if len(entries) <= 1:
            continue
        batch_ids = set()
        per_receipt = []
        for role, family, r in entries:
            bid = (r.get("dispatch_batch_id") or "").strip() if isinstance(r.get("dispatch_batch_id"), str) else ""
            seq = r.get("sequential_dispatch_caveat") or {}
            seq_reason = (seq.get("reason") or "").strip() if isinstance(seq, dict) else ""
            if bid:
                batch_ids.add(bid)
            per_receipt.append((role, family, bid, seq_reason))

        all_share_one_batch = len(batch_ids) == 1 and all(b for _, _, b, _ in per_receipt)
        all_have_sequential = all(s for _, _, _, s in per_receipt)

        # F37 CANNOT EXPRESS "CONCURRENT WAVE + ONE-SEAT RETRY" (V2-I246 / #246 requirement 7).
        #
        # The two clauses above are binary: either all sibling receipts share ONE batch id, or ALL
        # carry a sequential caveat. Neither holds for a board that was genuinely concurrent and then
        # had ONE seat retried. The retried seat's receipt necessarily carries the RETRY wave's batch
        # id, so the ids differ; and the seats that were never retried have no sequential caveat to
        # carry, because their execution was not sequential. A completely truthful board fails both.
        #
        # This deliverable's own B.1 and D.2 rounds are exactly that shape, which is how the gap
        # surfaced: both were barrier-enforced and receipt-reconciled, and each had one seat retried
        # after a NON-provider failure (an F35 artifact-shape rejection, and an opencode
        # positional-argument parse error).
        #
        # A third clause was drafted and then REMOVED rather than shipped. Any version narrow enough
        # to keep a fully-sequential board from claiming "retry" (requiring >= 2 receipts to share the
        # original batch id) cannot fire on a TWO-seat board, because with two seats and one retry
        # exactly one receipt retains the original id. A clause that passes some truthful boards and
        # fails others of the same shape is worse than none.
        #
        # THE LINKAGE EVIDENCE EXISTS — it is just not here. The parent ledger records `retry_of`
        # binding each retry wave to the original concurrent wave, mechanically, for both rounds; and
        # verify-dispatch-wave.sh validates that binding (self-reference, dangling reference and depth
        # all fire). Wiring the parent ledger into this attestation is the correct fix and is queued as
        # re_adjudication_queue[ra-i246-f37-cannot-express-retry-linked-wave]. Until then a
        # concurrent-plus-retry round reports parallelism-attestation-missing, which is a FALSE
        # NEGATIVE this comment exists to make legible rather than a silent pass.
        none_attested = not any(b or s for _, _, b, s in per_receipt)
        partial = (not all_share_one_batch) and (not all_have_sequential) and any(b or s for _, _, b, s in per_receipt)

        if all_share_one_batch or all_have_sequential:
            continue  # pass

        if _f37_gate_applies(manifest_version) and not _f37_legacy_pin_matches(
            deliverable_id, phase, entries
        ):
            # Build a precise diagnostic naming each offending receipt.
            missing = []
            for role, family, bid, seq in per_receipt:
                fields_missing = []
                if not bid:
                    fields_missing.append("dispatch_batch_id")
                if not seq:
                    fields_missing.append("sequential_dispatch_caveat")
                missing.append(f"({role!r},{family!r})={fields_missing}")
            if none_attested:
                hint = "no receipt carries dispatch_batch_id or sequential_dispatch_caveat"
            elif partial:
                hint = (
                    "partial attestation: receipts must either ALL share one "
                    "dispatch_batch_id OR ALL carry sequential_dispatch_caveat"
                )
            else:
                hint = "inconsistent dispatch_batch_id values across sibling receipts"
            problems.append(
                f"parallelism-attestation-missing: phase={phase!r} "
                f"batch_ids={sorted(batch_ids)} missing={missing}; {hint} "
                f"(F37, all supported manifest versions >= 1.7.0: coordinated "
                f"sibling-slot waves must share a "
                f"dispatch_batch_id, or sequential execution must be "
                f"authorized via --allow-sequential <reason>)"
            )
        else:
            informational.append(
                f"F37-info: phase={phase!r} sibling receipts have no "
                f"dispatch_batch_id / sequential_dispatch_caveat "
                f"(manifest_version={manifest_version!r}; advisory under "
                f"strict-P3 for v1.7.0+)"
            )

    for line in informational:
        diag(line)


_check_sibling_attestation()

HASH_FIELDS = ("prompt_sha256", "input_artifact_sha256", "output_artifact_sha256")

for (phase, role, fam) in expected:
    key = (phase, role, fam)
    entry = indexed.get(key)
    if entry is None:
        problems.append(f"missing-receipt: phase={phase} role={role} family={fam}")
        continue
    rnd, r = entry

    # Field presence + non-hollow. Fix for claude-sonnet F-1 (operator
    # precedence): the previous expression let hollow VALUES on present
    # fields silently pass. Now we check both branches explicitly.
    SPECIAL_TYPED_FIELDS = ("exit_code", "strict_p3_candidate", "provider_limited_fallback", "operator_judged", "mechanical_stub")
    for field in REQUIRED_RECEIPT_FIELDS:
        if field not in r:
            problems.append(f"missing-field: receipt {key} round={rnd} field={field}")
            continue
        if field in SPECIAL_TYPED_FIELDS:
            # Booleans + ints get isinstance checks below; don't apply
            # is_hollow (False / 0 are valid values).
            continue
        if is_hollow(r.get(field)):
            problems.append(f"hollow-field: receipt {key} round={rnd} field={field} value={r.get(field)!r}")

    if "strict_p3_candidate" in r and not isinstance(r.get("strict_p3_candidate"), bool):
        problems.append(f"invalid-field: receipt {key} round={rnd} strict_p3_candidate must be boolean")
    if "provider_limited_fallback" in r and not isinstance(r.get("provider_limited_fallback"), bool):
        problems.append(f"invalid-field: receipt {key} round={rnd} provider_limited_fallback must be boolean")
    if "exit_code" in r and not isinstance(r.get("exit_code"), int):
        problems.append(f"invalid-field: receipt {key} round={rnd} exit_code must be integer")
    actual_executed_family = (r.get("actual_executed_family") or fam)
    if not isinstance(actual_executed_family, str) or not actual_executed_family.strip():
        problems.append(f"invalid-field: receipt {key} round={rnd} actual_executed_family must be a non-empty string when present")
        actual_executed_family = fam
    actual_executed_family = actual_executed_family.strip()

    # Hash field regex validation (codex CODE-ALIGN-2, gemini CODE-ADV-4,
    # claude-sonnet F-6): every receipt SHA field must be 64-char hex
    # (with optional sha256: prefix). Trivial strings like "fake" or
    # short integers no longer pass.
    for field in HASH_FIELDS:
        v = r.get(field)
        if isinstance(v, str) and v.strip() and normalize_sha(v) is None:
            problems.append(
                f"invalid-sha256: receipt {key} round={rnd} {field}={v!r} "
                f"(expected 64-char lowercase hex with optional sha256: prefix)"
            )

    # deliverable_id must match manifest.
    if (r.get("deliverable_id") or "").strip() != deliverable_id:
        problems.append(
            f"deliverable-id-mismatch: receipt {key} round={rnd} "
            f"deliverable_id={r.get('deliverable_id')!r} (expected {deliverable_id!r})"
        )

    # Provider derivation must match the manifest convention.
    declared_provider = (r.get("provider") or "").strip()
    if declared_provider and declared_provider != provider_of(fam):
        problems.append(
            f"provider-mismatch: receipt {key} round={rnd} "
            f"provider={declared_provider!r} (expected {provider_of(fam)!r})"
        )

    # Author-family exclusion (multi-author per gemini SPEC-ADV-5).
    if fam in author_families:
        problems.append(
            f"author-family-in-review: receipt {key} round={rnd} "
            f"family={fam!r} is in the manifest's author-family set "
            f"(authors: {sorted(author_families)})"
        )
    if actual_executed_family in author_families:
        problems.append(
            f"actual-executed-family-in-review: receipt {key} round={rnd} "
            f"actual_executed_family={actual_executed_family!r} is in the "
            f"manifest's deliverable-author set (authors: {sorted(author_families)})"
        )

    # Adversarial provider-distinct (multi-author-aware). Codex
    # CODE-ALIGN-4: the waiver is only valid when the manifest entry
    # ALSO has a verdict-presence gate that cites the artifact path.
    # ADR 0007 §4 (v1.6+): equivalence-class comparison via PROVIDER_EQUIVALENCE
    # so codex and gpt (both vendor=openai) cannot satisfy cross-provider
    # adversarial diversity against each other.
    if role == "adversarial" and any(same_provider(actual_executed_family, af) for af in author_families):
        if not adversarial_waiver_satisfied(phase, fam):
            fam_class = _equivalence_class(provider_of(actual_executed_family))
            author_classes = sorted({_equivalence_class(provider_of(af)) for af in author_families})
            problems.append(
                f"same-provider-adversarial: receipt {key} round={rnd} "
                f"actual_executed_family={actual_executed_family!r} resolves to provider-equivalence class {fam_class!r} "
                f"(via PROVIDER_EQUIVALENCE; ADR 0007 §4) which matches an author "
                f"family's equivalence class (authors: {sorted(author_families)} → classes {author_classes}). "
                f"codex and gpt are distinct families but share the openai provider — one cannot satisfy "
                f"cross-provider adversarial diversity against the other. "
                f"Declare cross_provider_adversarial_passes[(phase={phase}, family={fam})] AND a "
                f"verdict-presence gate_prerequisite citing the artifact_path to waive."
            )

    # exit_code must be 0 for strict-P3 candidates.
    if isinstance(r.get("exit_code"), int) and r["exit_code"] != 0 and r.get("strict_p3_candidate") is True:
        problems.append(
            f"nonzero-exit-strict: receipt {key} round={rnd} exit_code={r['exit_code']} "
            f"with strict_p3_candidate=true"
        )

    # 4-way receipt-category XOR (v1.8.0 extension of the v1.7.0 2-way
    # XOR). A receipt belongs to exactly one of:
    #   - canonical (strict_p3_candidate=true)
    #   - provider_limited_fallback (provider_limited_fallback=true)
    #   - operator_judged (operator_judged=true)    [v1.8.0+, schema v2]
    #   - mechanical_stub (mechanical_stub=true)    [v1.8.0+, schema v2]
    # Any two true simultaneously is illegal; all four false is illegal.
    sc = r.get("strict_p3_candidate")
    pf = r.get("provider_limited_fallback")
    oj = r.get("operator_judged") if isinstance(r.get("operator_judged"), bool) else False
    ms = r.get("mechanical_stub") if isinstance(r.get("mechanical_stub"), bool) else False

    # v1.8.0 booleans require schema_version >= 2.
    if (oj is True or ms is True) and inv_schema < 2:
        problems.append(
            f"invalid-field: receipt {key} round={rnd} operator_judged / "
            f"mechanical_stub require inventory schema_version >= 2"
        )

    truthy = [name for name, val in (
        ("strict_p3_candidate", sc),
        ("provider_limited_fallback", pf),
        ("operator_judged", oj),
        ("mechanical_stub", ms),
    ) if val is True]
    if len(truthy) > 1:
        problems.append(
            f"multi-category: receipt {key} round={rnd} declares "
            f"{truthy} simultaneously; receipts belong to exactly one "
            f"category (canonical / provider_limited_fallback / "
            f"operator_judged / mechanical_stub)"
        )
    elif len(truthy) == 0:
        problems.append(
            f"unknown-receipt-state: receipt {key} round={rnd} declares "
            f"every receipt-category boolean false; exactly one must be true"
        )

    if pf is True or oj is True or ms is True:
        fallback_seen = True

    receipt_route_record = dict(r)
    receipt_route_record["_adopter_root"] = str(detect_repo_root())
    receipt_trust = validate_route_trust_tier(
        family=fam,
        execution_cli=receipt_route_record.get("execution_cli"),
        serving_provider=receipt_route_record.get("serving_provider"),
        wire_protocol=receipt_route_record.get("wire_protocol"),
        stored_tier=receipt_route_record.get("evidence_trust_tier"),
        router_substrate=receipt_route_record.get("router_substrate"),
        route_attestation_profile_id=receipt_route_record.get("route_attestation_profile_id"),
        route_attestation_evidence=receipt_route_record.get("route_attestation_evidence"),
        record=receipt_route_record,
    )
    for trust_problem in receipt_trust["problems"]:
        if sc is not True and trust_problem == ATTESTED_THIRD_PARTY_S1_PROBLEM:
            continue
        problems.append(
            f"route-trust: receipt {key} round={rnd} {trust_problem}"
        )
    if (
        sc is True
        and receipt_trust["explicit_or_route"]
        and receipt_trust["effective_tier"] not in STRICT_P3_ELIGIBLE_TRUST_TIERS
    ):
        problems.append(
            f"route-trust: receipt {key} round={rnd} effective "
            f"evidence_trust_tier {receipt_trust['effective_tier']!r} "
            f"is not strict-P3 eligible"
        )
    redaction_scan_in_scope = record_requires_file_scan(r, receipt_trust)
    for redaction_problem in validate_record_redaction(
        r,
        label=f"receipt {key} round={rnd}",
        route_trust=receipt_trust,
        allowed_high_entropy_tokens=allowed_high_entropy_tokens,
    ):
        problems.append(
            f"route-redaction: receipt {key} round={rnd} {redaction_problem}"
        )

    # v1.8.0 fallback_disclosure block validation. Required on
    # non-canonical receipts that are judgment-bearing or that
    # reference a blocked family.
    fd = r.get("fallback_disclosure")
    if fd is not None and not isinstance(fd, dict):
        problems.append(
            f"invalid-field: receipt {key} round={rnd} fallback_disclosure "
            f"must be a mapping when present"
        )
        fd = None

    # fallback_disclosure is required only on v1.8.0+ inventories
    # (schema_version: 2). v1 inventories (the v1.5.1 warning-only
    # path) continue to validate without it, preserving every
    # ≤v1.7.1 receipt fixture byte-for-byte.
    needs_disclosure = (
        (pf is True or oj is True or ms is True)
        and inv_schema >= 2
    )
    if needs_disclosure:
        if fd is None:
            problems.append(
                f"fallback-disclosure-missing: receipt {key} round={rnd} "
                f"non-canonical receipt requires a fallback_disclosure "
                f"block naming blocked_family_ref + blocked_evidence_path "
                f"+ blocked_evidence_sha256"
            )
        else:
            for req in ("blocked_family_ref", "blocked_evidence_path", "blocked_evidence_sha256"):
                v = fd.get(req)
                if not isinstance(v, str) or not v.strip():
                    problems.append(
                        f"fallback-disclosure-missing-field: receipt {key} "
                        f"round={rnd} fallback_disclosure.{req} required"
                    )
            # blocked_family_ref must resolve to a declared blockage —
            # by family, by provider, or by affected_families[] under
            # a provider entry. The affected_families[] fallback
            # closes the gap where adopters declare
            # `provider: openai` + `affected_families: [codex]` and a
            # receipt later cites `blocked_family_ref: codex`.
            bf_ref = (fd.get("blocked_family_ref") or "").strip()
            if bf_ref:
                family_known = any(
                    (be.get("family") or "").strip() == bf_ref
                    for be in harness_blocked_families if isinstance(be, dict)
                )
                provider_known = any(
                    (be.get("provider") or "").strip() == bf_ref
                    for be in harness_blocked_providers if isinstance(be, dict)
                )
                affected_known = any(
                    bf_ref in [af.strip() for af in (be.get("affected_families") or []) if isinstance(af, str)]
                    for be in harness_blocked_providers if isinstance(be, dict)
                )
                if not (family_known or provider_known or affected_known):
                    problems.append(
                        f"fallback-disclosure-unknown-family: receipt {key} "
                        f"round={rnd} blocked_family_ref={bf_ref!r} does not "
                        f"match any harness_blocked_families[].family, "
                        f"harness_blocked_providers[].provider, or "
                        f"harness_blocked_providers[].affected_families[] entry"
                    )
            # blocked_evidence file must exist + hash must match.
            bep = (fd.get("blocked_evidence_path") or "").strip()
            # Strict SHA validation closes the YAML int-parse bypass.
            declared_disc, disc_err = validate_declared_sha(fd.get("blocked_evidence_sha256"))
            if bep:
                bep_path = resolve_relative(bep, manifest_root())
                if bep_path is None or not bep_path.is_file():
                    problems.append(
                        f"fallback-disclosure-evidence-missing: receipt {key} "
                        f"round={rnd} blocked_evidence_path={bep!r} not found"
                    )
                else:
                    if disc_err is not None:
                        problems.append(
                            f"fallback-disclosure-hash-mismatch: receipt {key} "
                            f"round={rnd} blocked_evidence_sha256 {disc_err}"
                        )
                    else:
                        actual_bes = file_sha256(bep_path)
                        if declared_disc != actual_bes:
                            problems.append(
                                f"fallback-disclosure-hash-mismatch: receipt {key} "
                                f"round={rnd} blocked_evidence sha256 "
                                f"declared={declared_disc} actual={actual_bes}"
                            )
            # If receipt is operator_judged, operator_identity + judgment_scope required.
            if oj is True:
                for req in ("operator_identity", "judgment_scope"):
                    v = fd.get(req)
                    if not isinstance(v, str) or not v.strip():
                        problems.append(
                            f"fallback-disclosure-operator-missing: receipt {key} "
                            f"round={rnd} operator_judged receipt requires "
                            f"fallback_disclosure.{req}"
                        )
            # re_adjudication_ref (when set) must resolve to a queue id.
            raref = (fd.get("re_adjudication_ref") or "").strip()
            if raref and raref not in re_adj_index:
                problems.append(
                    f"fallback-disclosure-unknown-queue-id: receipt {key} "
                    f"round={rnd} re_adjudication_ref={raref!r} does not "
                    f"match any manifest.re_adjudication_queue[].id"
                )

    # Output artifact must exist; recompute sha256.
    out_path_value = r.get("output_artifact_path")
    out_path = resolve_relative(out_path_value, manifest_root()) if isinstance(out_path_value, str) else None
    if out_path is None or not out_path.is_file():
        problems.append(
            f"missing-output-artifact: receipt {key} round={rnd} "
            f"output_artifact_path={out_path_value!r}"
        )
    else:
        actual = file_sha256(out_path)
        declared = normalize_sha(r.get("output_artifact_sha256"))
        if declared is None:
            problems.append(
                f"invalid-sha256: receipt {key} round={rnd} "
                f"output_artifact_sha256={r.get('output_artifact_sha256')!r}"
            )
        elif declared != actual:
            problems.append(
                f"hash-mismatch: receipt {key} round={rnd} output_artifact "
                f"declared={declared} actual={actual}"
            )
        elif redaction_scan_in_scope:
            text = out_path.read_text(encoding="utf-8", errors="replace")
            for redaction_problem in scan_text_for_secrets(
                text,
                f"receipt {key} artifact",
                allowed_high_entropy_tokens=allowed_high_entropy_tokens,
            ):
                problems.append(
                    f"route-redaction: receipt {key} round={rnd} {redaction_problem}"
                )

        # Frontmatter REQUIRED (gemini SPEC-ADV-2 + SPEC-ADV-4): the
        # checks were previously of the form `if fm_phase and fm_phase
        # != phase`, which silently skipped artifacts that omitted the
        # field. Now we require every field to be present AND match.
        fm = parse_frontmatter(out_path)
        for fm_field, expected_value in (
            ("phase", phase),
            ("role", role),
            ("family", fam),
            ("deliverable_id", deliverable_id),
        ):
            actual_value = (fm.get(fm_field) or "").strip()
            if not actual_value:
                problems.append(
                    f"frontmatter-missing: receipt {key} round={rnd} "
                    f"output frontmatter has no {fm_field} (required for strict-P3)"
                )
            elif actual_value != expected_value:
                problems.append(
                    f"frontmatter-mismatch: receipt {key} round={rnd} "
                    f"output frontmatter {fm_field}={actual_value!r} (expected {expected_value!r})"
                )
        fm_status = (fm.get("status") or "").strip()
        if fm_status not in {"completed", "approved"}:
            problems.append(
                f"frontmatter-status: receipt {key} round={rnd} "
                f"output frontmatter status={fm_status!r} (expected 'completed' or 'approved')"
            )

    # Transcript / log presence. Existence is always required (legacy behavior).
    # Issue #129 (opt-in capture hygiene): a present transcript_or_log_sha256
    # byte-binds the COMMITTED transcript bytes (gzip bytes when compressed); a
    # capture_hygiene.transcript sub-block and any .gz committed path are
    # validated for consistency; and the redaction scan runs on the logical
    # retained content (bounded gunzip when compressed). Legacy rows carry
    # neither field and behave exactly as before (existence-only + optional scan).
    transcript_value = r.get("transcript_or_log_path")
    transcript_path = resolve_relative(transcript_value, manifest_root()) if isinstance(transcript_value, str) else None
    _cap_hygiene = r.get("capture_hygiene") if isinstance(r.get("capture_hygiene"), dict) else {}
    if transcript_path is None or not transcript_path.is_file():
        problems.append(
            f"missing-transcript: receipt {key} round={rnd} "
            f"transcript_or_log_path={transcript_value!r}"
        )
    else:
        _t_sha_raw = r.get("transcript_or_log_sha256")
        if _t_sha_raw is not None:
            _t_declared, _t_sha_err = validate_declared_sha(_t_sha_raw)
            if _t_sha_err is not None:
                problems.append(
                    f"invalid-sha256: receipt {key} round={rnd} "
                    f"transcript_or_log_sha256 {_t_sha_err}"
                )
            else:
                _t_actual = file_sha256(transcript_path)
                if _t_declared != _t_actual:
                    problems.append(
                        f"hash-mismatch: receipt {key} round={rnd} transcript "
                        f"declared={_t_declared} actual={_t_actual}"
                    )
        _t_scan_text, _t_hyg_problems = verify_capture_hygiene_block(
            transcript_path,
            _cap_hygiene.get("transcript"),
            _t_sha_raw is not None,
            f"receipt {key} round={rnd} transcript",
        )
        problems.extend(_t_hyg_problems)
        if redaction_scan_in_scope and _t_scan_text is not None:
            for redaction_problem in scan_text_for_secrets(
                _t_scan_text,
                f"receipt {key} transcript",
                allowed_high_entropy_tokens=allowed_high_entropy_tokens,
            ):
                problems.append(
                    f"route-redaction: receipt {key} round={rnd} {redaction_problem}"
                )

    # R2-2 preflight: a capture_hygiene.stderr sub-block is meaningless without
    # the stderr_path it describes (and the hash that binds it). Enforce this
    # BEFORE the optional-path branch below, so a receipt cannot keep the stderr
    # hygiene block, drop stderr_path, and zero stderr_sha256 to escape validation.
    _stderr_hyg = _cap_hygiene.get("stderr") if isinstance(_cap_hygiene.get("stderr"), dict) else None
    if _stderr_hyg is not None and r.get("stderr_path") is None:
        problems.append(
            f"capture-hygiene-stderr-block-requires-path: receipt {key} round={rnd} "
            f"capture_hygiene.stderr present without stderr_path"
        )

    # Optional stderr capture hash. Legacy receipts do not carry this
    # field, but once present it becomes evidence and must be byte-bound.
    stderr_value = r.get("stderr_path")
    if stderr_value is not None:
        stderr_path = resolve_relative(stderr_value, manifest_root()) if isinstance(stderr_value, str) else None
        if stderr_path is None or not stderr_path.is_file():
            problems.append(
                f"missing-stderr: receipt {key} round={rnd} "
                f"stderr_path={stderr_value!r}"
            )
        else:
            declared_stderr, stderr_err = validate_declared_sha(r.get("stderr_sha256"))
            if stderr_err is not None:
                problems.append(
                    f"invalid-sha256: receipt {key} round={rnd} "
                    f"stderr_sha256 {stderr_err}"
                )
            else:
                actual_stderr = file_sha256(stderr_path)
                if declared_stderr != actual_stderr:
                    problems.append(
                        f"hash-mismatch: receipt {key} round={rnd} stderr "
                        f"declared={declared_stderr} actual={actual_stderr}"
                    )
                else:
                    # Issue #129: validate the stderr capture_hygiene sub-block
                    # (and .gz-requires-metadata) and scan the logical retained
                    # content (bounded gunzip when compressed). stderr_sha256
                    # above already byte-bound the committed bytes as stored.
                    _e_scan_text, _e_hyg_problems = verify_capture_hygiene_block(
                        stderr_path,
                        _cap_hygiene.get("stderr"),
                        True,
                        f"receipt {key} round={rnd} stderr",
                    )
                    problems.extend(_e_hyg_problems)
                    if redaction_scan_in_scope and _e_scan_text is not None:
                        for redaction_problem in scan_text_for_secrets(
                            _e_scan_text,
                            f"receipt {key} stderr",
                            allowed_high_entropy_tokens=allowed_high_entropy_tokens,
                        ):
                            problems.append(
                                f"route-redaction: receipt {key} round={rnd} {redaction_problem}"
                            )

    # Dispatch bundle attestation. Dedupe by (intent, result) pair for
    # the subprocess call, but the per-receipt entry-binding below runs
    # for every receipt — that's what closes the soundness gap codex
    # CODE-ALIGN-1 + ALIGN-BLOCKER-2 + gemini SPEC-ADV-3 identified.
    intent_value = r.get("dispatch_intent_path")
    result_value = r.get("dispatch_result_path")
    intent_path = resolve_relative(intent_value, manifest_root()) if isinstance(intent_value, str) else None
    result_path = resolve_relative(result_value, manifest_root()) if isinstance(result_value, str) else None
    if intent_path is None or not intent_path.is_file():
        problems.append(
            f"missing-dispatch-intent: receipt {key} round={rnd} "
            f"dispatch_intent_path={intent_value!r}"
        )
        continue
    if result_path is None or not result_path.is_file():
        problems.append(
            f"missing-dispatch-result: receipt {key} round={rnd} "
            f"dispatch_result_path={result_value!r}"
        )
        continue

    # Entry-level binding (the new soundness layer). Open the cited
    # dispatch_result.yaml, find the entry that matches this receipt's
    # (family, role) or run_id, and confirm prompt_sha256 + artifact
    # sha256 + artifact_path agree. A receipt that points at an unrelated
    # passing dispatch bundle is rejected here.
    if r.get("provider_limited_fallback") is True or r.get("operator_judged") is True:
        # Warning-only branch: receipt does NOT have a wrapper-attested
        # entry (e.g., Agent-tool dispatch, no-CLI fallback evidence,
        # operator-judged artifact). Skip the entry-binding; the
        # v1.9.1 fallback provenance check below validates
        # dispatch_method consistency instead. v1.8.0 covered only
        # provider_limited_fallback here; v1.9.1 (Issue #28) extends to
        # operator_judged so the strict entry-binding check no longer
        # rejects honest operator-judged receipts whose dispatch_result
        # encodes operator-judged-fallback provenance.
        pass
    else:
        try:
            with open(result_path) as rf:
                result_doc = yaml.safe_load(rf) or {}
            result_entries = result_doc.get("results") or []
        except (OSError, yaml.YAMLError) as e:
            problems.append(f"dispatch-result-unparseable: receipt {key} round={rnd} error={e}")
            continue

        # Entry-binding lookup (v1.9.4 lookup-helper call, STRICT site).
        # Delegates to ``_match_dispatch_entry`` so the tier order is
        # identical with the expected-fallback and covering-fallback
        # sites (closes v1.9.3 D.2 codex peer F3-PEER). The strict site
        # filters status to {"completed"} only, and disables the
        # family/role-only tier — strict receipts cannot loose-match.
        # Hash-tiebreaking (F2-ADV closure) applies: when multiple
        # candidates remain inside a tier, the helper picks the one
        # whose hashes match the receipt; ambiguous-without-match cases
        # fail closed via ``dispatch-entry-not-found``.
        rrid = (r.get("run_id") or "").strip()
        receipt_prompt_strict = normalize_sha(r.get("prompt_sha256"))
        receipt_artifact_strict = normalize_sha(r.get("output_artifact_sha256"))
        receipt_artifact_path_strict_raw = r.get("output_artifact_path")
        receipt_artifact_path_strict = (
            receipt_artifact_path_strict_raw.strip()
            if isinstance(receipt_artifact_path_strict_raw, str)
            else ""
        )
        matching, strict_info = _match_dispatch_entry(
            result_entries,
            family=fam,
            role=role,
            run_id=rrid,
            dispatch_id=(r.get("dispatch_id") or "").strip(),
            capture_id=(r.get("capture_id") or "").strip(),
            accepted_statuses=STRICT_STATUSES,
            receipt_prompt_sha=receipt_prompt_strict,
            receipt_artifact_sha=receipt_artifact_strict,
            receipt_artifact_path=receipt_artifact_path_strict or None,
            allow_legacy_prefix=True,
            allow_family_role_fallback=False,
        )
        if matching is None:
            # D.4 fix (closes D.2 peer F1 + adversarial F1): consult
            # the helper's info dict so the strict site emits the same
            # "multiple completed entries... none hash-match" flavor of
            # `dispatch-entry-not-found` that the expected-fallback /
            # covering-fallback sites emit when `info["ambiguous"]` is
            # True. No new diagnostic name (v1.9.1 D.2 F5).
            #
            # PR #35 P1 fix: also surface ``rejected_status_first`` so
            # the strict site fires the v1.9.3-style status-mismatch
            # diagnostic when the tier-terminal-on-structural-match
            # path returns None because the receipt-aligned entry
            # exists with a non-accepted (e.g., ``failed``) status.
            # Without this branch the strict site would emit the
            # generic "no completed entry" message even though the
            # informative cause is "the exact-id entry has status=X".
            rejected_first = strict_info.get("rejected_status_first")
            if strict_info.get("ambiguous"):
                problems.append(
                    f"dispatch-entry-not-found: receipt {key} round={rnd} "
                    f"multiple completed entries in {result_path.name} with "
                    f"family={fam!r} role={role!r} but none hash-match the "
                    f"strict receipt (prompt/artifact/path)"
                )
            elif rejected_first is not None:
                problems.append(
                    f"dispatch-entry-not-found: receipt {key} round={rnd} "
                    f"entry status={rejected_first.get('status')!r} not in recognized strict completion "
                    f"set {sorted(STRICT_STATUSES)}"
                )
            else:
                problems.append(
                    f"dispatch-entry-not-found: receipt {key} round={rnd} "
                    f"no completed entry in {result_path.name} with family={fam!r} role={role!r}"
                )
        else:
            # Cross-check hashes.
            r_prompt = normalize_sha(r.get("prompt_sha256"))
            e_prompt = normalize_sha(matching.get("prompt_sha256"))
            if r_prompt and e_prompt and r_prompt != e_prompt:
                problems.append(
                    f"dispatch-prompt-hash-mismatch: receipt {key} round={rnd} "
                    f"receipt.prompt_sha256={r_prompt} dispatch_result.prompt_sha256={e_prompt}"
                )
            r_artifact_hash = normalize_sha(r.get("output_artifact_sha256"))
            e_artifact_hash = normalize_sha(matching.get("artifact_sha256"))
            if r_artifact_hash and e_artifact_hash and r_artifact_hash != e_artifact_hash:
                problems.append(
                    f"dispatch-artifact-hash-mismatch: receipt {key} round={rnd} "
                    f"receipt.output_artifact_sha256={r_artifact_hash} dispatch_result.artifact_sha256={e_artifact_hash}"
                )
            r_artifact_path = (r.get("output_artifact_path") or "").strip()
            e_artifact_path = (matching.get("artifact_path") or "").strip()
            if r_artifact_path and e_artifact_path:
                # Compare basename+suffix to allow root-relative differences.
                if Path(r_artifact_path).name != Path(e_artifact_path).name:
                    problems.append(
                        f"dispatch-artifact-path-mismatch: receipt {key} round={rnd} "
                        f"receipt={r_artifact_path!r} dispatch_result={e_artifact_path!r}"
                    )
            dispatch_route_record = dict(matching)
            dispatch_route_record["_adopter_root"] = str(detect_repo_root())
            dispatch_trust = validate_route_trust_tier(
                family=fam,
                execution_cli=dispatch_route_record.get("execution_cli"),
                serving_provider=dispatch_route_record.get("serving_provider"),
                wire_protocol=dispatch_route_record.get("wire_protocol"),
                stored_tier=dispatch_route_record.get("evidence_trust_tier"),
                router_substrate=dispatch_route_record.get("router_substrate"),
                route_attestation_profile_id=dispatch_route_record.get("route_attestation_profile_id"),
                route_attestation_evidence=dispatch_route_record.get("route_attestation_evidence"),
                record=dispatch_route_record,
            )
            for trust_problem in dispatch_trust["problems"]:
                if sc is not True and trust_problem == ATTESTED_THIRD_PARTY_S1_PROBLEM:
                    continue
                problems.append(
                    f"route-trust: dispatch result for receipt {key} "
                    f"round={rnd} {trust_problem}"
                )
            if (
                sc is True
                and dispatch_trust["explicit_or_route"]
                and dispatch_trust["effective_tier"] not in STRICT_P3_ELIGIBLE_TRUST_TIERS
            ):
                problems.append(
                    f"route-trust: dispatch result for receipt {key} round={rnd} "
                    f"effective evidence_trust_tier "
                    f"{dispatch_trust['effective_tier']!r} is not strict-P3 eligible"
                )
            for redaction_problem in validate_record_redaction(
                matching,
                label=f"dispatch result for receipt {key} round={rnd}",
                route_trust=dispatch_trust,
                allowed_high_entropy_tokens=allowed_high_entropy_tokens,
            ):
                problems.append(
                    f"route-redaction: dispatch result for receipt {key} "
                    f"round={rnd} {redaction_problem}"
                )
            for redaction_problem in compare_s2_metadata(
                r,
                matching,
                label=f"receipt {key} round={rnd} vs dispatch result",
            ):
                problems.append(
                    f"route-redaction: receipt {key} round={rnd} {redaction_problem}"
                )
            receipt_tier = r.get("evidence_trust_tier")
            dispatch_tier = matching.get("evidence_trust_tier")
            if (
                not route_metadata_blank(receipt_tier)
                and not route_metadata_blank(dispatch_tier)
                and str(receipt_tier).strip() != str(dispatch_tier).strip()
            ):
                problems.append(
                    f"route-trust: receipt {key} round={rnd} evidence_trust_tier "
                    f"{receipt_tier!r} disagrees with dispatch_result "
                    f"{dispatch_tier!r}"
                )

    # v1.9.1 (Issue #28): Receipt-category routing for dispatch
    # attestation. Strict-P3 candidate receipts are routed to
    # verify-family-dispatch.sh --require-complete (the strict
    # external-CLI attestation surface). Provider-limited fallback and
    # operator-judged receipts take an in-process fallback provenance
    # check that validates dispatch_method consistency and reuses the
    # existing fallback_disclosure validation upstream (lines ~1176-1280)
    # and the manifest-level blockage discharge cascade. Mechanical
    # stubs take no dispatch attestation path; the mechanical-stub-only
    # completion guard handles them separately. This routing rule is
    # the fix for issue #28: pre-v1.9.1, every receipt regardless of
    # category was routed through the strict CLI verifier, so honest
    # no-CLI fallback bundles could not pass even when the fallback
    # evidence was complete and hash-bound.
    is_strict = r.get("strict_p3_candidate") is True
    is_fallback = r.get("provider_limited_fallback") is True
    is_op_judged = r.get("operator_judged") is True
    is_stub = r.get("mechanical_stub") is True

    if skip_dispatch:
        # Existence + entry-binding above already done; skip the
        # subprocess for fixture / bundle-regression runs.
        pass
    elif is_strict:
        pair = (str(intent_path), str(result_path))
        if pair not in seen_dispatch_pairs:
            seen_dispatch_pairs.add(pair)
            try:
                proc = subprocess.run(
                    [
                        "bash", str(dispatch_verifier),
                        "--require-complete",
                        "--intent", str(intent_path),
                        "--result", str(result_path),
                        "--manifest", str(manifest_path),
                    ],
                    capture_output=True, text=True,
                )
            except FileNotFoundError:
                problems.append(f"dispatch-verifier-unreachable: {dispatch_verifier}")
                continue
            if proc.returncode != 0:
                tail = "\n".join((proc.stderr or proc.stdout or "").splitlines()[:10]).strip()
                problems.append(
                    f"dispatch-verify-failed: receipt {key} round={rnd} "
                    f"intent={intent_path.name} exit={proc.returncode}"
                )
                if tail:
                    problems.append(f"dispatch-verifier-output: {tail}")
    elif is_fallback or is_op_judged:
        # v1.9.1 fallback provenance check (Issue #28). Validates
        # dispatch-method consistency for receipts that did not go
        # through a strict external-CLI dispatch. The existing
        # fallback_disclosure validation upstream already enforces
        # hash binding for blockage evidence, family-ref discharge,
        # operator identity / judgment scope, and re-adjudication
        # queue linkage; this check covers the remaining hole:
        # dispatch_result.yaml's recorded dispatch_method must be
        # honestly typed.
        try:
            with open(result_path) as rf:
                result_doc = yaml.safe_load(rf) or {}
            with open(intent_path) as ifh:
                intent_doc = yaml.safe_load(ifh) or {}
        except (OSError, yaml.YAMLError) as e:
            problems.append(
                f"fallback-dispatch-result-path-missing: receipt {key} round={rnd} "
                f"could not parse dispatch intent/result: {e}"
            )
            continue
        # v1.9.4 lookup-helper call, EXPECTED-FALLBACK site.
        # Centralizes lookup logic so expected-fallback uses the SAME
        # tier order as covering-fallback (the legacy_prefix tier was
        # missing in the v1.9.3 pre-helper form — closes v1.9.3 D.2
        # codex peer F3-PEER). Hash-tiebreaking within a tier closes
        # v1.9.3 D.2 codex adversarial F2-ADV.
        rrid_fp = (r.get("run_id") or "").strip()
        result_entries_fp = result_doc.get("results") or []
        receipt_prompt_fp = normalize_sha(r.get("prompt_sha256"))
        receipt_artifact_fp = normalize_sha(r.get("output_artifact_sha256"))
        receipt_artifact_path_fp_raw = r.get("output_artifact_path")
        receipt_artifact_path_fp = (
            receipt_artifact_path_fp_raw.strip()
            if isinstance(receipt_artifact_path_fp_raw, str)
            else ""
        )
        matching_fp, info_fp = _match_dispatch_entry(
            result_entries_fp,
            family=fam,
            role=role,
            run_id=rrid_fp,
            dispatch_id=(r.get("dispatch_id") or "").strip(),
            capture_id=(r.get("capture_id") or "").strip(),
            accepted_statuses=FALLBACK_STATUSES,
            receipt_prompt_sha=receipt_prompt_fp,
            receipt_artifact_sha=receipt_artifact_fp,
            receipt_artifact_path=receipt_artifact_path_fp or None,
            allow_legacy_prefix=True,
            allow_family_role_fallback=True,
        )
        if matching_fp is None:
            # Preserve v1.9.3 diagnostic richness: when the dominant
            # miss reason is a status that's not in FALLBACK_STATUSES,
            # emit the v1.9.3 "status not in recognized completion set"
            # message. When multiple same-tier candidates exist and none
            # hash-match (F2-ADV ambiguity case), emit a "multiple
            # entries... none hash-match" flavor of the same
            # dispatch-entry-not-found diagnostic — no new diagnostic
            # names per v1.9.1 D.2 F5.
            rejected_first = info_fp.get("rejected_status_first")
            if info_fp.get("ambiguous"):
                problems.append(
                    f"dispatch-entry-not-found: receipt {key} round={rnd} "
                    f"multiple entries in {result_path.name} with "
                    f"family={fam!r} role={role!r} but none hash-match the "
                    f"receipt (prompt/artifact/path)"
                )
            elif rejected_first is not None:
                problems.append(
                    f"dispatch-entry-not-found: receipt {key} round={rnd} "
                    f"entry status={rejected_first.get('status')!r} not in recognized completion "
                    f"set {sorted(FALLBACK_STATUSES)}"
                )
            else:
                problems.append(
                    f"dispatch-entry-not-found: receipt {key} round={rnd} "
                    f"no entry in {result_path.name} with family={fam!r} role={role!r}"
                )
        else:
            # The helper applied status filtering and hash-tiebreaking;
            # the cross-checks below remain authoritative (they fire
            # when a single tier candidate has wrong hashes — the
            # v1.9.3 D.4 fix for peer F1 + adversarial F1).
            r_prompt = receipt_prompt_fp
            e_prompt = normalize_sha(matching_fp.get("prompt_sha256"))
            if r_prompt:
                if not e_prompt:
                    problems.append(
                        f"dispatch-entry-not-found: receipt {key} round={rnd} "
                        f"receipt has prompt_sha256 but matched entry's "
                        f"prompt_sha256 is missing, empty, or non-string/non-hex: "
                        f"{matching_fp.get('prompt_sha256')!r}"
                    )
                elif r_prompt != e_prompt:
                    problems.append(
                        f"dispatch-prompt-hash-mismatch: receipt {key} round={rnd} "
                        f"receipt.prompt_sha256={r_prompt} "
                        f"dispatch_result.prompt_sha256={e_prompt}"
                    )
            r_artifact_hash = receipt_artifact_fp
            e_artifact_hash = normalize_sha(matching_fp.get("artifact_sha256"))
            if r_artifact_hash:
                if not e_artifact_hash:
                    problems.append(
                        f"dispatch-entry-not-found: receipt {key} round={rnd} "
                        f"receipt has output_artifact_sha256 but matched entry's "
                        f"artifact_sha256 is missing, empty, or non-string/non-hex: "
                        f"{matching_fp.get('artifact_sha256')!r}"
                    )
                elif r_artifact_hash != e_artifact_hash:
                    problems.append(
                        f"dispatch-artifact-hash-mismatch: receipt {key} round={rnd} "
                        f"receipt.output_artifact_sha256={r_artifact_hash} "
                        f"dispatch_result.artifact_sha256={e_artifact_hash}"
                    )
            r_artifact_path = receipt_artifact_path_fp
            e_artifact_path_raw = matching_fp.get("artifact_path")
            e_artifact_path = e_artifact_path_raw.strip() if isinstance(e_artifact_path_raw, str) else ""
            if r_artifact_path:
                if not e_artifact_path:
                    problems.append(
                        f"dispatch-entry-not-found: receipt {key} round={rnd} "
                        f"receipt has output_artifact_path but matched entry's "
                        f"artifact_path is missing, empty, or non-string: "
                        f"{e_artifact_path_raw!r}"
                    )
                elif Path(r_artifact_path).name != Path(e_artifact_path).name:
                    problems.append(
                        f"dispatch-artifact-path-mismatch: receipt {key} round={rnd} "
                        f"receipt={r_artifact_path!r} "
                        f"dispatch_result={e_artifact_path!r}"
                    )
        # Intent dispatch_method. The intent may be a per-receipt YAML
        # (single entry under intents[]) or a per-dispatch wrapper file
        # (single top-level dispatch_method field). Accept both.
        intent_method = ""
        intent_entries = intent_doc.get("intents") or intent_doc.get("dispatches") or []
        for ie in intent_entries:
            if not isinstance(ie, dict):
                continue
            if (ie.get("family") or "").strip() != fam:
                continue
            if (ie.get("role") or "").strip() != role:
                continue
            intent_method = (ie.get("dispatch_method") or "").strip()
            break
        if not intent_method:
            intent_method = (intent_doc.get("dispatch_method") or "").strip()
        # Result dispatch_method + fallback_reason.
        result_method = ""
        fallback_reason = ""
        if matching_fp is not None:
            result_method = (matching_fp.get("dispatch_method") or "").strip()
            fallback_reason = (matching_fp.get("fallback_reason") or "").strip()
        if not result_method:
            result_method = (result_doc.get("dispatch_method") or "").strip()
            if not fallback_reason:
                fallback_reason = (result_doc.get("fallback_reason") or "").strip()
        # Recognized non-CLI fallback methods. We accept both
        # `provider-limited-fallback` and `operator-judged-fallback` as
        # canonical labels for non-CLI provenance. An empty result
        # dispatch_method is allowed (older fixtures predate the field)
        # but only if the intent did NOT declare external-cli; if the
        # intent claimed external-cli and the result is silent, the
        # honest non-CLI provenance must be explicit via
        # fallback_reason.
        FALLBACK_METHODS = {"provider-limited-fallback", "operator-judged-fallback"}
        # F1 fix (D.2 codex review): if the intent declared external-cli
        # but the result records a non-CLI dispatch, the transition itself
        # must be documented via fallback_reason — regardless of whether
        # the result_method is a recognized fallback method or an unknown
        # value. The earlier predicate was inverted: it only fired when
        # result_method was NOT in FALLBACK_METHODS, which let
        # `external-cli → operator-judged-fallback` with no fallback_reason
        # pass silently.
        if intent_method == "external-cli" and not fallback_reason and \
           result_method != "external-cli":
            problems.append(
                f"fallback-intent-mismatch-no-reason: receipt {key} round={rnd} "
                f"dispatch_intent declares dispatch_method='external-cli' but the "
                f"recorded dispatch_result.dispatch_method={result_method!r} omits "
                f"fallback_reason — either restore the original dispatch_method or "
                f"add a fallback_reason documenting the harness blockage that forced "
                f"the transition"
            )
        if intent_method == "external-cli" and result_method == "external-cli" and not fallback_reason:
            # external-cli intent that records external-cli result on a
            # fallback receipt is internally inconsistent: the receipt
            # claims non-CLI provenance but the dispatch_result says CLI
            # ran. Either the receipt is mislabeled or fallback_reason
            # must document why a CLI run is being represented as fallback.
            problems.append(
                f"fallback-intent-mismatch-no-reason: receipt {key} round={rnd} "
                f"dispatch_intent and dispatch_result both declare 'external-cli' "
                f"on a fallback receipt with no fallback_reason — receipts that "
                f"claim provider_limited_fallback / operator_judged must document "
                f"the transition"
            )
        if result_method and result_method not in FALLBACK_METHODS and result_method != "external-cli":
            # F1 follow-up: an honest fallback receipt should record a
            # recognized fallback dispatch method or external-cli (with a
            # fallback_reason). A foreign value (e.g., a future
            # provider-specific label) surfaces here so we don't silently
            # accept drift.
            problems.append(
                f"fallback-dispatch-method-unrecognized: receipt {key} round={rnd} "
                f"dispatch_result.dispatch_method={result_method!r} is not in the "
                f"recognized fallback set {sorted(FALLBACK_METHODS)} (or "
                f"'external-cli' with a documented fallback_reason)"
            )
    elif is_stub:
        # Mechanical-stub receipts take no dispatch attestation path.
        # The mechanical-stub-only completion guard handles them.
        pass
    else:
        # Defensive: the 4-way XOR enforcement upstream should have
        # rejected this receipt earlier. Surfacing here guards against
        # verifier logic drift if a future schema_version weakens the
        # XOR.
        problems.append(
            f"fallback-receipt-uncategorized: receipt {key} round={rnd} carries "
            f"none of strict_p3_candidate / provider_limited_fallback / "
            f"operator_judged / mechanical_stub"
        )


# ---------------------------------------------------------------------------
# Final-approval row check (when --final-approval is supplied)
# ---------------------------------------------------------------------------

def gate_table_rows(path):
    """Yield (line_no, cells_dict) for each data row in the gate table."""
    rows = []
    with open(path) as f:
        lines = f.readlines()
    in_section = False
    header = None
    for i, line in enumerate(lines, start=1):
        s = line.strip()
        if not in_section:
            if s.lower().startswith("## gate table"):
                in_section = True
            continue
        if s.startswith("## "):
            break
        if not s or not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        # Separator row — skip once.
        if all(set(c) <= {"-", ":"} and c for c in cells if c):
            continue
        if len(cells) < len(header):
            continue
        rows.append((i, dict(zip(header, cells))))
    return rows


strict_row_present = False
strict_row_re = re.compile(rf"^{re.escape(STRICT_ROW_TEXT)}(\s*[—\-:.]\s+.+)?$")
if final_approval is not None:
    found = False
    for _line_no, row in gate_table_rows(final_approval):
        prereq = row.get("prerequisite", "")
        # Canonical phrase + optional delimited descriptive suffix
        # (codex CODE-ALIGN-3). A forged suffix like "verified by
        # gemini" no longer satisfies the row.
        norm = re.sub(r"\s+", " ", prereq.replace("`", "").strip().lower())
        if strict_row_re.match(norm):
            evclass = row.get("evidence class", "").strip("`").strip()
            result = row.get("result", "").strip()
            if result != "PASSED":
                problems.append(
                    f"strict-row-not-passed: D.6 row '{prereq}' Result={result!r} (expected PASSED)"
                )
            if evclass != "command-exit-0":
                problems.append(
                    f"strict-row-evidence: D.6 row '{prereq}' Evidence class={evclass!r} "
                    f"(expected 'command-exit-0')"
                )
            found = True
            strict_row_present = True
            break
    if not found:
        problems.append(
            f"missing-strict-row: D.6 final-approval {final_approval} has no row "
            f"with Prerequisite '{STRICT_ROW_TEXT}' / Evidence class 'command-exit-0'"
        )


# ---------------------------------------------------------------------------
# p3_exception (when fallback is observed)
# ---------------------------------------------------------------------------

p3_exc_problems = []
if fallback_seen:
    exc = manifest.get("p3_exception")
    if not isinstance(exc, dict):
        p3_exc_problems.append(
            "p3_exception missing or not an object — required when any receipt has provider_limited_fallback=true"
        )
    else:
        if exc.get("name") != P3_EXCEPTION_NAME:
            p3_exc_problems.append(f"p3_exception.name must be {P3_EXCEPTION_NAME!r}")
        if exc.get("certification") != P3_EXCEPTION_CERTIFICATION:
            p3_exc_problems.append("p3_exception.certification must be 'warning-only'")
        for field in ("authorization_ref", "strict_p3_gap", "caveat_text"):
            if is_hollow(exc.get(field)):
                p3_exc_problems.append(f"p3_exception.{field} is required and non-hollow")
        caveat = exc.get("caveat_text") or ""
        if not isinstance(caveat, str) or "warning-only" not in caveat.lower() \
                or not re.search(r"strict\s+p3", caveat, re.IGNORECASE) \
                or not re.search(r"not\s+certif|uncertif|cannot\s+certif", caveat, re.IGNORECASE):
            p3_exc_problems.append(
                "p3_exception.caveat_text must state that strict P3 is not certified and the exception is warning-only"
            )


# ---------------------------------------------------------------------------
# Status decision + exit
# ---------------------------------------------------------------------------

def _classify_recovery(problem_text):
    """Map a problem string to one of the recovery classes plus a
    next-action hint. v1.7.0 introduced 8 classes; v1.8.0 (Issue #10)
    adds 5 more for the provider-limited fallback surface.

    v1.7.0 classes (ordered roughly by recoverability):
      - missing-receipt
      - failed-dispatch-raw-verdict-candidate-available
      - receipt-present-artifact-frontmatter-invalid
      - stderr-throttle-valid-artifact
      - artifact-summary-stub
      - true-no-evidence
      - dispatch-attestation-failed
      - parallelism-attestation-missing

    v1.8.0 classes (Issue #10):
      - blocked-family-evidence-missing
      - fallback-receipt-missing
      - re-adjudication-missing
      - mechanical-stub-only
      - provider-limited-fallback-incomplete
    """
    p = problem_text
    if p.startswith("zero-attempt-provider-limited-fallback:"):
        return (
            "orchestrator-self-grant",
            "Re-run the affected dispatch through an allowed execution "
            "substrate (external-cli, agy, or external-api) before claiming "
            "provider-limited fallback. Fallback rows with no legitimate "
            "attempt are not evidence.",
        )
    if p.startswith("fallback-disclosure-evidence-missing:") or \
       p.startswith("fallback-disclosure-hash-mismatch:") or \
       p.startswith("fallback-disclosure-unknown-family:"):
        return (
            "blocked-family-evidence-missing",
            "Add the blockage evidence file referenced by "
            "fallback_disclosure.blocked_evidence_path and ensure its "
            "sha256 matches blocked_evidence_sha256, or correct the "
            "manifest's harness_blocked_families[] / "
            "harness_blocked_providers[] entry so blocked_family_ref "
            "resolves.",
        )
    if p.startswith("fallback-disclosure-family-mismatch:"):
        return (
            "fallback-receipt-missing",
            "Covering receipts exist for this (phase, role) but their "
            "fallback_disclosure.blocked_family_ref names a different "
            "family than the missing one. Either correct the covering "
            "receipt's blocked_family_ref to match the blocked family / "
            "provider, OR dispatch a new fallback receipt that explicitly "
            "covers this slot.",
        )
    if p.startswith("fallback-disclosure-missing:") or \
       p.startswith("fallback-disclosure-missing-field:") or \
       p.startswith("fallback-disclosure-operator-missing:"):
        return (
            "fallback-receipt-missing",
            "Add or repair the receipt's fallback_disclosure block. "
            "Non-canonical receipts (provider_limited_fallback / "
            "operator_judged / mechanical_stub) must name "
            "blocked_family_ref, blocked_evidence_path, "
            "blocked_evidence_sha256; operator_judged additionally "
            "requires operator_identity + judgment_scope.",
        )
    if p.startswith("fallback-disclosure-unknown-queue-id:") or \
       p.startswith("re-adjudication-missing:"):
        return (
            "re-adjudication-missing",
            "Add a manifest.re_adjudication_queue[] entry whose id "
            "matches the receipt's "
            "fallback_disclosure.re_adjudication_ref. Queue items "
            "name artifact_under_judgment, blocked_family_ref, "
            "rerun_trigger, owner, priority, and status.",
        )
    if p.startswith("mechanical-stub-only:") or \
       p.startswith("multi-category:"):
        return (
            "mechanical-stub-only",
            "Mechanical stubs do not satisfy strict-P3 or fallback "
            "completion by themselves. Either re-dispatch with a "
            "non-stub family or pair the stub with an "
            "operator_judged / provider_limited_fallback receipt "
            "covering the same (phase, role).",
        )
    if p.startswith("strict-p3-not-certified-by-fallback:") or \
       p.startswith("fallback-mode-requires-exception:"):
        return (
            "provider-limited-fallback-incomplete",
            "Switch --mode to provider-limited-fallback for honest "
            "fallback verification, or declare "
            "provider_limited_review_exception in the manifest with "
            "strict_p3_certified=false.",
        )
    if p.startswith("missing-receipt:"):
        return (
            "missing-receipt",
            "Re-dispatch the missing (phase, role, family) tuple via "
            "scripts/dispatch-family-review.sh --append-receipt <inventory>. "
            "Under --mode provider-limited-fallback, declare the family in "
            "harness_blocked_families[] with hash-bound evidence to "
            "discharge this gap honestly.",
        )
    if p.startswith("parallelism-attestation-missing:"):
        return (
            "parallelism-attestation-missing",
            "Coordinate the sibling-slot wave with "
            "--dispatch-batch-id <id> on every sibling dispatch, OR "
            "authorize sequential execution with "
            "--allow-sequential <reason>.",
        )
    if p.startswith("hash-mismatch:") or p.startswith("frontmatter-mismatch:") or \
       p.startswith("frontmatter-missing:") or p.startswith("frontmatter-status:"):
        return (
            "receipt-present-artifact-frontmatter-invalid",
            "Re-dispatch the receipt's role/family to regenerate the "
            "artifact with the correct frontmatter, or correct the "
            "artifact in place and update the receipt's "
            "output_artifact_sha256.",
        )
    if "F35 shape gate" in p or "artifact-summary-stub" in p or \
       "is shape_invalid" in p:
        return (
            "artifact-summary-stub",
            "Fix the worker output to match Template 02 § GPT/Gemini "
            "output contracts (markdown artifact body, NOT a summary "
            "stub) and re-dispatch.",
        )
    if "stderr_throttle_warning" in p or "stderr-throttle" in p:
        return (
            "stderr-throttle-valid-artifact",
            "Recoverable throttle: the dispatch completed with a "
            "verdict-shaped artifact and the receipt records the "
            "stderr_throttle caveat. No action required — review the "
            "caveat in PR/retro for transparency.",
        )
    if p.startswith("dispatch-verifier-output") or \
       p.startswith("dispatch-verifier-unreachable") or \
       p.startswith("dispatch-result-unparseable") or \
       "dispatch verification failed" in p:
        return (
            "dispatch-attestation-failed",
            "The dispatch-bundle (intent + result) verification failed. "
            "Run scripts/verify-family-dispatch.sh --require-complete "
            "with the same intent/result pair for the precise diagnostic, "
            "and re-dispatch if a hash mismatch is found.",
        )
    if p.startswith("fallback-intent-mismatch-no-reason:"):
        return (
            "provider-limited-fallback-incomplete",
            "The dispatch-intent says external-cli but the dispatch-result "
            "records a non-CLI method without a fallback_reason. Either "
            "restore the original dispatch_method or add a fallback_reason "
            "documenting the harness blockage that forced the transition.",
        )
    if p.startswith("fallback-dispatch-method-unrecognized:"):
        return (
            "provider-limited-fallback-incomplete",
            "The dispatch-result.dispatch_method is not in the recognized "
            "fallback set (provider-limited-fallback, operator-judged-fallback). "
            "Use one of those canonical labels or document the no-CLI "
            "transition via fallback_reason.",
        )
    if p.startswith("fallback-dispatch-result-path-missing:"):
        return (
            "provider-limited-fallback-incomplete",
            "The dispatch_result.yaml cannot be parsed. Even no-CLI "
            "fallback runs must produce a structurally valid "
            "dispatch-intent / dispatch-result pair.",
        )
    if p.startswith("fallback-receipt-uncategorized:"):
        return (
            "provider-limited-fallback-incomplete",
            "The receipt carries none of strict_p3_candidate, "
            "provider_limited_fallback, operator_judged, mechanical_stub. "
            "Choose exactly one (4-way XOR enforced at schema_version 2).",
        )
    if p.startswith("fallback-dispatch-intent-missing:") or \
       p.startswith("fallback-dispatch-result-missing:"):
        return (
            "provider-limited-fallback-incomplete",
            "A non-canonical (fallback / operator-judged) receipt MUST "
            "declare both dispatch_intent_path and dispatch_result_path. "
            "Even a no-CLI fallback dispatch produces a structurally "
            "valid intent/result pair documenting the honest provenance.",
        )
    if p.startswith("missing-output-artifact:") or \
       p.startswith("artifact-missing") or \
       "expected artifact not produced" in p:
        # Without inspecting raw_stdout we cannot tell whether raw-
        # transcript promotion is a candidate. Mark as candidate so the
        # operator runs the wrapper's recovery path first.
        return (
            "failed-dispatch-raw-verdict-candidate-available",
            "Inspect the raw transcript at the receipt's "
            "transcript_or_log_path; if verdict-shaped, re-run the "
            "dispatch — the wrapper's F36 raw-transcript-promotion "
            "path will atomic-write the raw transcript to the artifact "
            "path. If raw is non-verdict, the dispatch must be re-run "
            "with a fixed prompt.",
        )
    if p.startswith("author-family-in-review:") or \
       p.startswith("same-provider-adversarial:") or \
       p.startswith("deliverable-id-mismatch:") or \
       p.startswith("provider-mismatch:") or \
       p.startswith("invalid-sha256:") or \
       p.startswith("nonzero-exit-strict:") or \
       p.startswith("strict-and-fallback:") or \
       p.startswith("unknown-receipt-state:"):
        return (
            "dispatch-attestation-failed",
            "Receipt-vs-manifest invariant violated (author overlap, "
            "provider equivalence, or hash/exit-code shape). Inspect "
            "the receipt and either correct the inventory entry or "
            "re-dispatch with a compliant family/provider.",
        )
    # Fallback when no specific pattern matches.
    return (
        "true-no-evidence",
        "Investigate the problem; the strict-P3 path has no recorded "
        "evidence for this failure class. Consider whether the manifest "
        "or inventory is misconfigured before re-dispatching.",
    )


# ---------------------------------------------------------------------------
# v1.8.0 — Supplemental validation of non-canonical receipts that are
# NOT in the expected set. The expected loop only iterates over
# strict-P3 receipt tuples derived from model_assignments. Under
# --mode provider-limited-fallback, non-canonical receipts (provider-
# limited fallback / operator-judged / mechanical-stub) may COVER a
# blocked nominal family even when the covering family isn't itself
# named in model_assignments. Without this loop their fallback_disclosure
# would never be validated. Soundness layer: walk `indexed` once,
# skip entries already exercised by the expected loop, and validate
# the v1.8 fallback_disclosure block + hash + frontmatter on the rest.
# ---------------------------------------------------------------------------

expected_set = {(p, r, f) for (p, r, f) in expected}

if inv_schema >= 2 or mode == "provider-limited-fallback":
    for (ph_k, role_k, fam_k), (rnd_k, r_k) in indexed.items():
        if (ph_k, role_k, fam_k) in expected_set:
            continue
        # Only run the supplemental check on non-canonical receipts.
        # Canonical receipts that aren't expected are simply extras —
        # they don't add evidence but they don't break anything.
        is_non_canonical = (
            r_k.get("provider_limited_fallback") is True
            or r_k.get("operator_judged") is True
            or r_k.get("mechanical_stub") is True
        )
        if not is_non_canonical:
            continue
        key_k = (ph_k, role_k, fam_k)
        actual_k = r_k.get("actual_executed_family") or fam_k
        if not isinstance(actual_k, str) or not actual_k.strip():
            problems.append(
                f"invalid-field: covering receipt {key_k} round={rnd_k} "
                "actual_executed_family must be a non-empty string when present"
            )
            actual_k = fam_k
        actual_k = actual_k.strip()
        # Author-family exclusion still applies to covering receipts.
        if fam_k in author_families:
            problems.append(
                f"author-family-in-fallback-coverage: receipt {key_k} round={rnd_k} "
                f"family={fam_k!r} is in the author family set; a fallback "
                f"receipt cannot be authored by the deliverable author"
            )
        if actual_k in author_families:
            problems.append(
                f"actual-executed-family-in-fallback-coverage: receipt {key_k} round={rnd_k} "
                f"actual_executed_family={actual_k!r} is in the author family set; "
                f"a fallback receipt cannot be executed by the deliverable author"
            )
        # Hash + frontmatter check for the covering receipt's output artifact.
        out_path_value_k = r_k.get("output_artifact_path")
        out_path_k = (
            resolve_relative(out_path_value_k, manifest_root())
            if isinstance(out_path_value_k, str) else None
        )
        if out_path_k is None or not out_path_k.is_file():
            problems.append(
                f"missing-output-artifact: covering receipt {key_k} round={rnd_k} "
                f"output_artifact_path={out_path_value_k!r}"
            )
        else:
            actual_k = file_sha256(out_path_k)
            declared_k = normalize_sha(r_k.get("output_artifact_sha256"))
            if declared_k is None:
                problems.append(
                    f"invalid-sha256: covering receipt {key_k} round={rnd_k} "
                    f"output_artifact_sha256={r_k.get('output_artifact_sha256')!r}"
                )
            elif declared_k != actual_k:
                problems.append(
                    f"hash-mismatch: covering receipt {key_k} round={rnd_k} "
                    f"output_artifact declared={declared_k} actual={actual_k}"
                )
            fm_k = parse_frontmatter(out_path_k)
            for fm_field, expected_value in (
                ("phase", ph_k),
                ("role", role_k),
                ("family", fam_k),
                ("deliverable_id", deliverable_id),
            ):
                actual_value = (fm_k.get(fm_field) or "").strip()
                if not actual_value:
                    problems.append(
                        f"frontmatter-missing: covering receipt {key_k} round={rnd_k} "
                        f"output frontmatter has no {fm_field}"
                    )
                elif actual_value != expected_value:
                    problems.append(
                        f"frontmatter-mismatch: covering receipt {key_k} round={rnd_k} "
                        f"output frontmatter {fm_field}={actual_value!r} "
                        f"(expected {expected_value!r})"
                    )
        # fallback_disclosure validation on covering receipts.
        fd_k = r_k.get("fallback_disclosure")
        if inv_schema >= 2:
            if not isinstance(fd_k, dict):
                problems.append(
                    f"fallback-disclosure-missing: covering receipt {key_k} "
                    f"round={rnd_k} non-canonical receipt requires a "
                    f"fallback_disclosure block"
                )
            else:
                for req in ("blocked_family_ref", "blocked_evidence_path", "blocked_evidence_sha256"):
                    v = fd_k.get(req)
                    if not isinstance(v, str) or not v.strip():
                        problems.append(
                            f"fallback-disclosure-missing-field: covering receipt {key_k} "
                            f"round={rnd_k} fallback_disclosure.{req} required"
                        )
                bf_ref = (fd_k.get("blocked_family_ref") or "").strip() if isinstance(fd_k, dict) else ""
                if bf_ref:
                    family_known = any(
                        (be.get("family") or "").strip() == bf_ref
                        for be in harness_blocked_families if isinstance(be, dict)
                    )
                    provider_known = any(
                        (be.get("provider") or "").strip() == bf_ref
                        for be in harness_blocked_providers if isinstance(be, dict)
                    )
                    affected_known = any(
                        bf_ref in [af.strip() for af in (be.get("affected_families") or []) if isinstance(af, str)]
                        for be in harness_blocked_providers if isinstance(be, dict)
                    )
                    if not (family_known or provider_known or affected_known):
                        problems.append(
                            f"fallback-disclosure-unknown-family: covering receipt {key_k} "
                            f"round={rnd_k} blocked_family_ref={bf_ref!r}"
                        )
                # Evidence file existence + strict-string sha256.
                bep_k = (fd_k.get("blocked_evidence_path") or "").strip()
                declared_disc_k, disc_err_k = validate_declared_sha(fd_k.get("blocked_evidence_sha256"))
                if bep_k:
                    bep_path_k = resolve_relative(bep_k, manifest_root())
                    if bep_path_k is None or not bep_path_k.is_file():
                        problems.append(
                            f"fallback-disclosure-evidence-missing: covering receipt {key_k} "
                            f"round={rnd_k} blocked_evidence_path={bep_k!r} not found"
                        )
                    else:
                        if disc_err_k is not None:
                            problems.append(
                                f"fallback-disclosure-hash-mismatch: covering receipt {key_k} "
                                f"round={rnd_k} blocked_evidence_sha256 {disc_err_k}"
                            )
                        else:
                            actual_bes_k = file_sha256(bep_path_k)
                            if declared_disc_k != actual_bes_k:
                                problems.append(
                                    f"fallback-disclosure-hash-mismatch: covering receipt {key_k} "
                                    f"round={rnd_k} sha256 declared={declared_disc_k} actual={actual_bes_k}"
                                )
                # operator_judged covering receipt requires operator_identity + judgment_scope.
                if r_k.get("operator_judged") is True:
                    for req in ("operator_identity", "judgment_scope"):
                        v = fd_k.get(req)
                        if not isinstance(v, str) or not v.strip():
                            problems.append(
                                f"fallback-disclosure-operator-missing: covering receipt {key_k} "
                                f"round={rnd_k} operator_judged receipt requires "
                                f"fallback_disclosure.{req}"
                            )
                # operator_judged covering receipt that is judgment-bearing
                # (any operator_judged is) must have a re_adjudication_ref.
                if r_k.get("operator_judged") is True:
                    raref_k = (fd_k.get("re_adjudication_ref") or "").strip()
                    if not raref_k:
                        problems.append(
                            f"re-adjudication-missing: covering receipt {key_k} "
                            f"round={rnd_k} operator_judged but carries no "
                            f"fallback_disclosure.re_adjudication_ref"
                        )
                    elif raref_k not in re_adj_index:
                        problems.append(
                            f"fallback-disclosure-unknown-queue-id: covering receipt {key_k} "
                            f"round={rnd_k} re_adjudication_ref={raref_k!r}"
                        )

        # v1.9.1 (Issue #28): dispatch-method consistency for covering
        # receipts. Mirrors the check in the main per-receipt loop;
        # both expected and covering receipts must record honest
        # dispatch-method provenance.
        intent_value_k = r_k.get("dispatch_intent_path")
        result_value_k = r_k.get("dispatch_result_path")
        intent_path_k = resolve_relative(intent_value_k, manifest_root()) if isinstance(intent_value_k, str) else None
        result_path_k = resolve_relative(result_value_k, manifest_root()) if isinstance(result_value_k, str) else None
        # F2 fix (D.2 codex review): a covering fallback receipt MUST
        # declare both dispatch_intent_path and dispatch_result_path;
        # otherwise it can silently discharge a missing blocked slot
        # without any dispatch attestation at all.
        if not isinstance(intent_value_k, str) or not intent_value_k.strip():
            problems.append(
                f"fallback-dispatch-intent-missing: covering receipt {key_k} round={rnd_k} "
                f"non-canonical receipt MUST declare dispatch_intent_path; "
                f"absent field would otherwise let the receipt skip dispatch "
                f"attestation entirely"
            )
        if not isinstance(result_value_k, str) or not result_value_k.strip():
            problems.append(
                f"fallback-dispatch-result-missing: covering receipt {key_k} round={rnd_k} "
                f"non-canonical receipt MUST declare dispatch_result_path; "
                f"absent field would otherwise let the receipt skip dispatch "
                f"attestation entirely"
            )
        if intent_path_k is not None and intent_path_k.is_file() and \
           result_path_k is not None and result_path_k.is_file():
            try:
                with open(result_path_k) as rfk:
                    result_doc_k = yaml.safe_load(rfk) or {}
                with open(intent_path_k) as ifhk:
                    intent_doc_k = yaml.safe_load(ifhk) or {}
            except (OSError, yaml.YAMLError) as e_k:
                problems.append(
                    f"fallback-dispatch-result-path-missing: covering receipt {key_k} "
                    f"round={rnd_k} could not parse dispatch intent/result: {e_k}"
                )
            else:
                # v1.9.4 lookup-helper call, COVERING-FALLBACK site.
                # Centralizes the previous three-tier (exact → legacy
                # prefix → family/role-only) lookup. The legacy_prefix
                # tier is preserved (covering-receipt run_ids may not
                # encode the round). Hash-tiebreaking closes F2-ADV
                # symmetrically with the expected-loop site.
                result_entries_k = result_doc_k.get("results") or []
                rrid_k = (r_k.get("run_id") or "").strip()
                receipt_prompt_k = normalize_sha(r_k.get("prompt_sha256"))
                receipt_artifact_k = normalize_sha(r_k.get("output_artifact_sha256"))
                receipt_artifact_path_k_raw = r_k.get("output_artifact_path")
                receipt_artifact_path_k = (
                    receipt_artifact_path_k_raw.strip()
                    if isinstance(receipt_artifact_path_k_raw, str)
                    else ""
                )
                matching_k, info_k = _match_dispatch_entry(
                    result_entries_k,
                    family=fam_k,
                    role=role_k,
                    run_id=rrid_k,
                    dispatch_id=(r_k.get("dispatch_id") or "").strip(),
                    capture_id=(r_k.get("capture_id") or "").strip(),
                    accepted_statuses=FALLBACK_STATUSES,
                    receipt_prompt_sha=receipt_prompt_k,
                    receipt_artifact_sha=receipt_artifact_k,
                    receipt_artifact_path=receipt_artifact_path_k or None,
                    allow_legacy_prefix=True,
                    allow_family_role_fallback=True,
                )
                # v1.9.2 (supersedes v1.9.1 PR #31, P1 fix): hash-binding
                # for COVERING receipts mirrors the expected-loop check.
                # Gated on `not skip_dispatch` so v1.8 fixtures (which use
                # --skip-dispatch-verification under LLM_DEV_TEST_FIXTURE=1
                # to model operator-judged receipts whose artifact
                # diverges from a shared dispatch-result file) preserve
                # their semantics. Production / v1.9.x adopter runs do
                # NOT pass the flag and DO get the binding check.
                if not skip_dispatch:
                    if matching_k is None:
                        rejected_first_k = info_k.get("rejected_status_first")
                        if info_k.get("ambiguous"):
                            problems.append(
                                f"dispatch-entry-not-found: covering receipt {key_k} round={rnd_k} "
                                f"multiple entries in {result_path_k.name} with "
                                f"family={fam_k!r} role={role_k!r} but none hash-match the "
                                f"receipt (prompt/artifact/path)"
                            )
                        elif rejected_first_k is not None:
                            problems.append(
                                f"dispatch-entry-not-found: covering receipt {key_k} round={rnd_k} "
                                f"entry status={rejected_first_k.get('status')!r} not in recognized completion "
                                f"set {sorted(FALLBACK_STATUSES)}"
                            )
                        else:
                            problems.append(
                                f"dispatch-entry-not-found: covering receipt {key_k} round={rnd_k} "
                                f"no entry in {result_path_k.name} with family={fam_k!r} role={role_k!r}"
                            )
                    else:
                        # Cross-checks still authoritative (v1.9.3 D.4
                        # missing-field guards preserved here so a
                        # single-tier-single-candidate with wrong/absent
                        # hash side still surfaces).
                        r_prompt_k = receipt_prompt_k
                        e_prompt_k = normalize_sha(matching_k.get("prompt_sha256"))
                        if r_prompt_k:
                            if not e_prompt_k:
                                problems.append(
                                    f"dispatch-entry-not-found: covering receipt {key_k} round={rnd_k} "
                                    f"receipt has prompt_sha256 but matched entry's "
                                    f"prompt_sha256 is missing, empty, or non-string/non-hex: "
                                    f"{matching_k.get('prompt_sha256')!r}"
                                )
                            elif r_prompt_k != e_prompt_k:
                                problems.append(
                                    f"dispatch-prompt-hash-mismatch: covering receipt {key_k} round={rnd_k} "
                                    f"receipt.prompt_sha256={r_prompt_k} "
                                    f"dispatch_result.prompt_sha256={e_prompt_k}"
                                )
                        r_artifact_hash_k = receipt_artifact_k
                        e_artifact_hash_k = normalize_sha(matching_k.get("artifact_sha256"))
                        if r_artifact_hash_k:
                            if not e_artifact_hash_k:
                                problems.append(
                                    f"dispatch-entry-not-found: covering receipt {key_k} round={rnd_k} "
                                    f"receipt has output_artifact_sha256 but matched entry's "
                                    f"artifact_sha256 is missing, empty, or non-string/non-hex: "
                                    f"{matching_k.get('artifact_sha256')!r}"
                                )
                            elif r_artifact_hash_k != e_artifact_hash_k:
                                problems.append(
                                    f"dispatch-artifact-hash-mismatch: covering receipt {key_k} round={rnd_k} "
                                    f"receipt.output_artifact_sha256={r_artifact_hash_k} "
                                    f"dispatch_result.artifact_sha256={e_artifact_hash_k}"
                                )
                        r_artifact_path_k = receipt_artifact_path_k
                        e_artifact_path_raw_k = matching_k.get("artifact_path")
                        e_artifact_path_k = e_artifact_path_raw_k.strip() if isinstance(e_artifact_path_raw_k, str) else ""
                        if r_artifact_path_k:
                            if not e_artifact_path_k:
                                problems.append(
                                    f"dispatch-entry-not-found: covering receipt {key_k} round={rnd_k} "
                                    f"receipt has output_artifact_path but matched entry's "
                                    f"artifact_path is missing, empty, or non-string: "
                                    f"{e_artifact_path_raw_k!r}"
                                )
                            elif Path(r_artifact_path_k).name != Path(e_artifact_path_k).name:
                                problems.append(
                                    f"dispatch-artifact-path-mismatch: covering receipt {key_k} round={rnd_k} "
                                    f"receipt={r_artifact_path_k!r} "
                                    f"dispatch_result={e_artifact_path_k!r}"
                                )
                # Intent dispatch_method from intents[] or top-level.
                intent_method_k = ""
                intent_entries_k = intent_doc_k.get("intents") or intent_doc_k.get("dispatches") or []
                for ie in intent_entries_k:
                    if not isinstance(ie, dict):
                        continue
                    if (ie.get("family") or "").strip() != fam_k:
                        continue
                    if (ie.get("role") or "").strip() != role_k:
                        continue
                    intent_method_k = (ie.get("dispatch_method") or "").strip()
                    break
                if not intent_method_k:
                    intent_method_k = (intent_doc_k.get("dispatch_method") or "").strip()
                result_method_k = ""
                fallback_reason_k = ""
                if matching_k is not None:
                    result_method_k = (matching_k.get("dispatch_method") or "").strip()
                    fallback_reason_k = (matching_k.get("fallback_reason") or "").strip()
                if not result_method_k:
                    result_method_k = (result_doc_k.get("dispatch_method") or "").strip()
                    if not fallback_reason_k:
                        fallback_reason_k = (result_doc_k.get("fallback_reason") or "").strip()
                FALLBACK_METHODS_K = {"provider-limited-fallback", "operator-judged-fallback"}
                # F1 fix (D.2 codex review): mirror the expected-loop
                # predicate. external-cli intent with no fallback_reason
                # always fails, regardless of whether the result_method
                # is a recognized fallback method or unknown.
                if intent_method_k == "external-cli" and not fallback_reason_k and \
                   result_method_k != "external-cli":
                    problems.append(
                        f"fallback-intent-mismatch-no-reason: covering receipt {key_k} "
                        f"round={rnd_k} dispatch_intent declares dispatch_method='external-cli' "
                        f"but the recorded dispatch_result.dispatch_method={result_method_k!r} "
                        f"omits fallback_reason"
                    )
                if intent_method_k == "external-cli" and result_method_k == "external-cli" and not fallback_reason_k:
                    problems.append(
                        f"fallback-intent-mismatch-no-reason: covering receipt {key_k} "
                        f"round={rnd_k} dispatch_intent and dispatch_result both declare "
                        f"'external-cli' on a fallback receipt with no fallback_reason"
                    )
                if result_method_k and result_method_k not in FALLBACK_METHODS_K and result_method_k != "external-cli":
                    problems.append(
                        f"fallback-dispatch-method-unrecognized: covering receipt {key_k} "
                        f"round={rnd_k} dispatch_result.dispatch_method={result_method_k!r} "
                        f"is not in the recognized fallback set {sorted(FALLBACK_METHODS_K)}"
                    )
        elif intent_value_k is not None and (intent_path_k is None or not intent_path_k.is_file()):
            problems.append(
                f"missing-dispatch-intent: covering receipt {key_k} round={rnd_k} "
                f"dispatch_intent_path={intent_value_k!r}"
            )
        elif result_value_k is not None and (result_path_k is None or not result_path_k.is_file()):
            problems.append(
                f"missing-dispatch-result: covering receipt {key_k} round={rnd_k} "
                f"dispatch_result_path={result_value_k!r}"
            )

# ---------------------------------------------------------------------------
# v1.8.0 — Provider-limited fallback discharge cascade (Issue #10).
#
# When --mode is provider-limited-fallback, walk `problems` and
# discharge entries that are explained by declared blockages:
#   - missing-receipt: (phase, role, family) is missing, but the
#     manifest's harness_blocked_families[]/harness_blocked_providers[]
#     declares this family/phase pair as blocked AND a non-canonical
#     receipt (provider_limited_fallback / operator_judged) covers the
#     same (phase, role) tuple from a different family.
# Discharged items are removed from `problems` and recorded in
# `discharged_diag`. Items that cannot be discharged become
# explicit recovery-class failures (blocked-family-evidence-missing,
# fallback-receipt-missing, re-adjudication-missing).
# ---------------------------------------------------------------------------

discharged_diag = []
plre_problems = []

if mode == "provider-limited-fallback":
    # Index non-canonical receipts by (phase, role) — they may discharge
    # missing strict-P3 tuples even when they came from a different
    # family. A covering receipt's
    # fallback_disclosure.blocked_family_ref MUST name the missing
    # family or its provider (P1 soundness fix per adopter review
    # 2026-05-21 / @ohjonathan): without the family-match filter, a
    # fallback receipt claiming "blocked_family_ref: gemini" would
    # otherwise discharge a missing codex slot just by sharing the
    # (phase, role) tuple.
    fallback_receipts_by_phase_role = {}
    for (ph_k, role_k, fam_k), (rnd_k, r_k) in indexed.items():
        if r_k.get("provider_limited_fallback") is True or \
           r_k.get("operator_judged") is True:
            fallback_receipts_by_phase_role.setdefault((ph_k, role_k), []).append((fam_k, r_k))

    # Pre-compute the set of refs that are "valid for fam" — any
    # identifier under which the manifest has declared a blockage that
    # covers this family. Mirrors the broadened blockage lookup used
    # above (literal family, provider stem, vendor equivalence class,
    # affected_families[] membership). Without this mirror, the
    # round-2 P1.B fix only flowed through the BLOCKAGE side: the
    # discharge cascade would find the openai provider entry for a
    # missing codex slot, but `_covering_for_missing` would still
    # reject a receipt whose blocked_family_ref says `openai` because
    # the filter only matched literal family / literal provider stem.
    # Surfaced by the 2026-05-21 adopter review round 3.
    def _valid_refs_for_missing(fam, ph):
        refs = {fam}
        if fam:
            prov_stem = provider_of(fam)
            if prov_stem:
                refs.add(prov_stem)
                eq = _equivalence_class(prov_stem)
                if eq:
                    refs.add(eq)
        # Add the provider key (and every affected_families[] entry)
        # of any harness_blocked_providers[] entry that names this
        # family/provider/equivalence class at this phase.
        for be in harness_blocked_providers:
            if not isinstance(be, dict):
                continue
            be_phases = [p.strip() for p in (be.get("affected_phases") or []) if isinstance(p, str)]
            if ph not in be_phases:
                continue
            be_prov = (be.get("provider") or "").strip()
            be_affected = [
                af.strip() for af in (be.get("affected_families") or [])
                if isinstance(af, str)
            ]
            # If this entry covers fam (by provider equivalence or
            # by affected_families[] membership), every key naming
            # this entry is a valid ref.
            covers_fam = (
                fam in be_affected
                or be_prov == provider_of(fam)
                or be_prov == _equivalence_class(provider_of(fam))
            )
            if covers_fam:
                if be_prov:
                    refs.add(be_prov)
                    refs.add(_equivalence_class(be_prov))
                # Defense-in-depth (adopter review 2026-05-21 round 4):
                # only add affected_families[] entries that share the
                # provider equivalence class with `fam`. Without this
                # filter, a malformed entry like `provider: openai,
                # affected_families: [codex, gemini]` would let a
                # receipt with `blocked_family_ref: gemini` discharge a
                # missing codex slot. The manifest-level check above
                # rejects the malformed shape upfront with a precise
                # diagnostic; this filter prevents a verifier bypass
                # if the malformed entry slips through (custom
                # adopter pipelines that skip schema validation, etc.).
                fam_eq = _equivalence_class(provider_of(fam))
                for af in be_affected:
                    if _equivalence_class(provider_of(af)) == fam_eq:
                        refs.add(af)
        # Drop empty / falsy entries.
        return {r for r in refs if r}

    def _covering_for_missing(ph, role, fam):
        """Return the subset of (phase, role) covering receipts whose
        fallback_disclosure.blocked_family_ref is "valid for fam" —
        i.e., names the missing family, its provider stem, its vendor
        equivalence class, OR the provider/affected_families key of a
        harness_blocked_providers[] entry that covers this family at
        this phase. Mirrors the broadened blockage lookup so a
        receipt that cites `blocked_family_ref: openai` for a
        provider-scoped entry discharges a missing `codex` slot the
        same way `blocked_family_ref: codex` does. Receipts without a
        fallback_disclosure block (schema_version 1 inventories using
        the legacy v1.5.1 form) are accepted only when no v2
        disclosure-capable covering receipt is present — preserves
        backward compatibility for adopters who ship v1 inventories
        under fallback mode without the new field.
        """
        bucket = fallback_receipts_by_phase_role.get((ph, role)) or []
        if not bucket:
            return []
        valid_refs = _valid_refs_for_missing(fam, ph)
        with_match = []
        without_disclosure = []
        for fam_k, r_k in bucket:
            fd = r_k.get("fallback_disclosure")
            if not isinstance(fd, dict):
                without_disclosure.append((fam_k, r_k))
                continue
            ref = (fd.get("blocked_family_ref") or "").strip()
            if not ref:
                without_disclosure.append((fam_k, r_k))
                continue
            if ref in valid_refs:
                with_match.append((fam_k, r_k))
        # v2 disclosure present somewhere in the bucket: require a match.
        if any(isinstance(r_k.get("fallback_disclosure"), dict) for _, r_k in bucket):
            return with_match
        # v1 (no disclosure on any covering receipt): legacy permissive path.
        return without_disclosure

    remaining = []
    for prob in problems:
        if prob.startswith("missing-receipt:"):
            # Parse "missing-receipt: phase=B.1 role=peer family=codex"
            m = re.match(
                r"missing-receipt:\s*phase=(\S+)\s+role=(\S+)\s+family=(\S+)",
                prob,
            )
            if m:
                ph, role, fam = m.group(1), m.group(2), m.group(3)
                # Discharge condition: declared blockage AND coverage
                # receipt whose blocked_family_ref names this family
                # or its provider. The lookup tries family stem,
                # raw family, AND the vendor equivalence class so
                # `harness_blocked_providers[{provider: openai,
                # affected_families: [codex]}]` correctly discharges
                # a missing codex slot. Closes the second P1 from
                # the 2026-05-21 adopter review round 2.
                be = blocked_lookup_by_family_phase.get((fam, ph))
                if be is None:
                    prov_stem = provider_of(fam)
                    be = blocked_lookup_by_provider_phase.get((prov_stem, ph))
                if be is None:
                    prov_eq = _equivalence_class(provider_of(fam))
                    if prov_eq:
                        be = blocked_lookup_by_provider_phase.get((prov_eq, ph))
                if be is None:
                    # Last-resort: a provider entry indexed by family name
                    # via affected_families[].
                    be = blocked_lookup_by_provider_phase.get((fam, ph))
                covering = _covering_for_missing(ph, role, fam)
                if be is not None and covering:
                    discharged_diag.append(
                        f"discharged: missing-receipt phase={ph} role={role} "
                        f"family={fam} explained by harness_blocked entry "
                        f"({be.get('blockage_category', '?')!r}) and covered by "
                        f"fallback/operator-judged receipts whose "
                        f"blocked_family_ref names {fam!r}: "
                        f"families {[c[0] for c in covering]}"
                    )
                    continue
                if be is None:
                    remaining.append(
                        f"blocked-family-evidence-missing: phase={ph} role={role} "
                        f"family={fam} is missing AND has no matching "
                        f"harness_blocked_families[]/harness_blocked_providers[] "
                        f"entry naming family={fam!r} or its provider with "
                        f"affected_phases including {ph!r}"
                    )
                    continue
                if not covering:
                    # Disambiguate: are there covering receipts at
                    # this (phase, role) at all? If so, they're for
                    # the wrong family.
                    any_covering = fallback_receipts_by_phase_role.get((ph, role)) or []
                    if any_covering:
                        bad_refs = []
                        for fam_k, r_k in any_covering:
                            fd_k = r_k.get("fallback_disclosure") or {}
                            ref_k = (fd_k.get("blocked_family_ref") or "").strip() if isinstance(fd_k, dict) else ""
                            bad_refs.append(f"family={fam_k!r} blocked_family_ref={ref_k!r}")
                        remaining.append(
                            f"fallback-disclosure-family-mismatch: phase={ph} "
                            f"role={role} missing family={fam!r} (provider={provider_of(fam)!r}); "
                            f"covering receipts exist but none name this family in "
                            f"fallback_disclosure.blocked_family_ref: [{'; '.join(bad_refs)}]"
                        )
                    else:
                        remaining.append(
                            f"fallback-receipt-missing: phase={ph} role={role} "
                            f"family={fam} is declared blocked but no "
                            f"provider_limited_fallback / operator_judged receipt "
                            f"covers (phase={ph}, role={role})"
                        )
                    continue
        remaining.append(prob)
    problems = remaining

    # provider_limited_review_exception is required in fallback mode.
    if provider_limited_review_exception is None and \
       not (isinstance(manifest.get("p3_exception"), dict)):
        plre_problems.append(
            "fallback-mode-requires-exception: --mode provider-limited-fallback "
            "requires manifest.provider_limited_review_exception (v1.8.0) "
            "or manifest.p3_exception (v1.5.1) to disclose non-certification"
        )
    elif provider_limited_review_exception is not None:
        # Validate the v1.8.0 exception block shape (defense-in-depth
        # alongside schema validation).
        for field in (
            "scope", "strict_p3_roles_unsatisfied", "fallback_roles_used",
            "evidence_type", "authorization_ref", "caveat_text",
        ):
            if is_hollow(provider_limited_review_exception.get(field)):
                plre_problems.append(
                    f"provider_limited_review_exception.{field} required and non-hollow"
                )
        if provider_limited_review_exception.get("strict_p3_certified") is not False:
            plre_problems.append(
                "provider_limited_review_exception.strict_p3_certified must be literal false"
            )
        caveat = provider_limited_review_exception.get("caveat_text") or ""
        if not isinstance(caveat, str) or not re.search(r"strict\s*[-_]?\s*p3", caveat, re.IGNORECASE) \
                or not re.search(r"not\s+certif|uncertif|cannot\s+certif", caveat, re.IGNORECASE):
            plre_problems.append(
                "provider_limited_review_exception.caveat_text must state strict-P3 is not certified"
            )

    # Re-adjudication queue must cover every judgment-bearing fallback
    # artifact (operator_judged receipts in particular). The receipt-level
    # disclosure check above validates that re_adjudication_ref values
    # resolve; here we cross-check that any operator_judged receipt has
    # a queue ref.
    for (ph_k, role_k, fam_k), (rnd_k, r_k) in indexed.items():
        if r_k.get("operator_judged") is True:
            fd = r_k.get("fallback_disclosure") or {}
            raref = (fd.get("re_adjudication_ref") or "").strip() if isinstance(fd, dict) else ""
            if not raref:
                problems.append(
                    f"re-adjudication-missing: receipt (phase={ph_k!r}, "
                    f"role={role_k!r}, family={fam_k!r}, round={rnd_k}) is "
                    f"operator_judged but carries no "
                    f"fallback_disclosure.re_adjudication_ref"
                )

    # Mechanical-stub-only check: a (phase, role) tuple whose only
    # receipt is mechanical_stub cannot satisfy fallback completion.
    coverage_by_phase_role = {}
    for (ph_k, role_k, fam_k), (rnd_k, r_k) in indexed.items():
        if r_k.get("mechanical_stub") is True:
            coverage_by_phase_role.setdefault((ph_k, role_k), {"stub": 0, "substantive": 0})["stub"] += 1
        elif r_k.get("strict_p3_candidate") is True or \
             r_k.get("provider_limited_fallback") is True or \
             r_k.get("operator_judged") is True:
            coverage_by_phase_role.setdefault((ph_k, role_k), {"stub": 0, "substantive": 0})["substantive"] += 1
    for (ph_k, role_k), counts in coverage_by_phase_role.items():
        if counts["stub"] > 0 and counts["substantive"] == 0:
            problems.append(
                f"mechanical-stub-only: phase={ph_k!r} role={role_k!r} "
                f"has only mechanical_stub receipt(s); fallback completion "
                f"requires at least one substantive (provider_limited_fallback "
                f"or operator_judged) receipt for the same (phase, role)"
            )

elif fallback_seen:
    # Legacy strict-P3 path with v1.5.1 fallback. Unchanged from v1.7.x.
    plre_problems = p3_exc_problems

# Manifest-side blockage problems always count — they aren't dischargeable.
problems.extend(manifest_blockage_problems)


# ---------------------------------------------------------------------------
# v1.9.5 — framework-slice self-receipting (orchestrator_artifacts[]).
# v3 inventory only. Receipts-side semantics above are UNCHANGED;
# orchestrator_artifacts is a lifecycle-adjacent class that:
#   - hash-binds D.3 / D.4 / D.6 orchestrator-authored decision artifacts
#   - NEVER discharges a missing receipt tuple
#   - NEVER certifies strict-P3 (defensive `counts_toward_strict_p3: false`
#     constant enforced via `orchestrator-artifact-strict-p3-claim-rejected`)
# In `--mode provider-limited-fallback` the verifier additionally requires
# the full (D.3 canonical-consolidator) + (D.4 fix-author) +
# (D.6 final-approval) tuple set when orchestrator_artifacts is present.
# In strict-p3 mode each artifact is validated for hash-binding +
# defensive constant only (no required-tuple check; strict-P3 is carried
# by the receipts side).
# See docs/specs/v1.9.5-framework-slice-self-receipting-spec.md § 5.
# ---------------------------------------------------------------------------

def _load_orchestrator_artifacts(inv):
    # v4 (issue #64): orchestrator_artifacts is optional under v4 but
    # validated identically to v3 when present.
    if inv.get("schema_version") not in (3, 4):
        return []
    oas = inv.get("orchestrator_artifacts") or []
    return list(oas) if isinstance(oas, list) else []


def _validate_orchestrator_artifact(item, inv, d2_d5_families, manifest_obj,
                                    deliverable_author_families,
                                    provider_equality_widened=False):
    """Return a list of problem strings (empty on success). Fires the
    five v1.9.5 diagnostics:
      orchestrator-artifact-strict-p3-claim-rejected
      orchestrator-artifact-hash-mismatch
      orchestrator-artifact-frontmatter-mismatch
      orchestrator-artifact-re-adjudication-missing
    (orchestrator-artifact-tuple-missing fires at the caller, not here.)

    v1.9.6+ (provider_equality_widened): the re-adjudication overlap
    check switches from exact family equality to provider equality via
    same_provider(); the v1.9.5 retro item #1 documents why exact
    family-equality missed the same-provider/different-family case
    (claude-opus author + claude-sonnet D.5). Pre-v1.9.6 manifests
    retain family-equality so historical evidence stays valid.
    """
    out = []
    if not isinstance(item, dict):
        out.append(f"orchestrator-artifact-hash-mismatch: entry is not a mapping: {item!r}")
        return out
    aid = item.get("artifact_id") or "<no-id>"

    # 1. Defensive constant: counts_toward_strict_p3 MUST be False.
    ctsp = item.get("counts_toward_strict_p3", None)
    if ctsp is not False:
        out.append(
            f"orchestrator-artifact-strict-p3-claim-rejected: artifact_id={aid!r} "
            f"counts_toward_strict_p3 must be literal false (got {ctsp!r}); "
            f"orchestrator artifacts never certify strict-P3"
        )
        return out  # fail-fast on the defensive constant

    phase = item.get("phase")
    role = item.get("role")
    fam = item.get("author_family")
    actual_fam = item.get("actual_executed_family") or fam
    if not isinstance(actual_fam, str) or not actual_fam.strip():
        out.append(
            f"orchestrator-artifact-actual-executor-invalid: artifact_id={aid!r} "
            "actual_executed_family must be a non-empty string when present"
        )
        actual_fam = fam
    actual_fam = actual_fam.strip() if isinstance(actual_fam, str) else actual_fam

    # 2. output_artifact_path exists + sha256 matches.
    out_path_value = item.get("output_artifact_path")
    out_path = (
        resolve_relative(out_path_value, manifest_root())
        if isinstance(out_path_value, str) else None
    )
    if out_path is None or not out_path.is_file():
        out.append(
            f"orchestrator-artifact-hash-mismatch: artifact_id={aid!r} "
            f"output_artifact_path={out_path_value!r} not found on disk"
        )
        return out
    declared = normalize_sha(item.get("output_artifact_sha256"))
    if declared is None:
        out.append(
            f"orchestrator-artifact-hash-mismatch: artifact_id={aid!r} "
            f"output_artifact_sha256={item.get('output_artifact_sha256')!r} not a valid sha256"
        )
        return out
    actual = file_sha256(out_path)
    if declared != actual:
        out.append(
            f"orchestrator-artifact-hash-mismatch: artifact_id={aid!r} "
            f"output_artifact declared={declared} actual={actual}"
        )

    # 3. input_refs all exist + hash-match.
    for i, ref in enumerate(item.get("input_refs") or []):
        if not isinstance(ref, dict):
            out.append(
                f"orchestrator-artifact-hash-mismatch: artifact_id={aid!r} "
                f"input_refs[{i}] is not a mapping"
            )
            continue
        ref_path_value = ref.get("path")
        ref_path = (
            resolve_relative(ref_path_value, manifest_root())
            if isinstance(ref_path_value, str) else None
        )
        if ref_path is None or not ref_path.is_file():
            out.append(
                f"orchestrator-artifact-hash-mismatch: artifact_id={aid!r} "
                f"input_refs[{i}].path={ref_path_value!r} not found on disk"
            )
            continue
        ref_declared = normalize_sha(ref.get("sha256"))
        if ref_declared is None:
            out.append(
                f"orchestrator-artifact-hash-mismatch: artifact_id={aid!r} "
                f"input_refs[{i}].sha256={ref.get('sha256')!r} not a valid sha256"
            )
            continue
        ref_actual = file_sha256(ref_path)
        if ref_declared != ref_actual:
            out.append(
                f"orchestrator-artifact-hash-mismatch: artifact_id={aid!r} "
                f"input_refs[{i}].path={ref_path_value!r} sha declared={ref_declared} actual={ref_actual}"
            )

    # 4. Frontmatter contract: deliverable_id + phase must match. Parallel
    # to receipt-side frontmatter validation (verify-lifecycle.sh:~1603+).
    fm = parse_frontmatter(out_path) or {}
    fm_did = (fm.get("deliverable_id") or "").strip() if isinstance(fm.get("deliverable_id"), str) else fm.get("deliverable_id")
    inv_did = inv.get("deliverable_id")
    if fm_did != inv_did:
        out.append(
            f"orchestrator-artifact-frontmatter-mismatch: artifact_id={aid!r} "
            f"output frontmatter deliverable_id={fm_did!r} (expected {inv_did!r})"
        )
    fm_phase = fm.get("phase")
    if fm_phase != phase:
        out.append(
            f"orchestrator-artifact-frontmatter-mismatch: artifact_id={aid!r} "
            f"output frontmatter phase={fm_phase!r} (expected {phase!r})"
        )

    # 5. Re-adjudication rule for judgment-bearing dogfood case.
    # When phase ∈ {D.3, D.6} AND author_family overlaps the D.2 / D.5
    # receipt author_family set, re_adjudication_ref MUST be present and
    # resolve to a manifest re_adjudication_queue[].id.
    #
    # v1.9.5 used exact family equality (`fam in d2_d5_families`).
    # v1.9.6 widens to provider equality via same_provider() to catch
    # the same-provider/different-family case (e.g., claude-opus author
    # + claude-sonnet D.5) — the v1.9.5 retro item #1 documents the
    # gap. Pre-v1.9.6 manifests keep family-equality so historical
    # evidence stays valid.
    if provider_equality_widened:
        overlap = any(same_provider(fam, rf) for rf in d2_d5_families)
        overlap_diag = (
            f"author_family={fam!r} is provider-equivalent to a D.2/D.5 "
            f"receipt author_family ({sorted(d2_d5_families)})"
        )
    else:
        overlap = fam in d2_d5_families
        overlap_diag = (
            f"author_family={fam!r} overlaps D.2/D.5 receipt "
            f"author_family set ({sorted(d2_d5_families)})"
        )
    if phase in ("D.3", "D.6") and overlap:
        raref = item.get("re_adjudication_ref")
        if not (isinstance(raref, str) and raref.strip()):
            out.append(
                f"orchestrator-artifact-re-adjudication-missing: artifact_id={aid!r} "
                f"phase={phase!r} {overlap_diag}; re_adjudication_ref required"
            )
        else:
            queue = (manifest_obj.get("re_adjudication_queue") or [])
            if not isinstance(queue, list) or not any(
                isinstance(q, dict) and q.get("id") == raref for q in queue
            ):
                out.append(
                    f"orchestrator-artifact-re-adjudication-missing: artifact_id={aid!r} "
                    f"re_adjudication_ref={raref!r} does not resolve in manifest.re_adjudication_queue"
                )

    if phase in ("B.3", "D.3", "D.6") and any(
        same_provider(actual_fam, af) for af in deliverable_author_families
    ):
        out.append(
            f"orchestrator-artifact-breakpoint-executor-overlap: artifact_id={aid!r} "
            f"phase={phase!r} actual_executed_family={actual_fam!r} overlaps "
            f"deliverable author family set ({sorted(deliverable_author_families)}); "
            "B.3/D.3/D.6 break-point artifacts must be executed by a non-author family"
        )

    return out


orchestrator_artifacts_list = _load_orchestrator_artifacts(inventory)
if orchestrator_artifacts_list:
    # Author families of D.2 / D.5 receipts (computed from indexed dict).
    _d2_d5_families = {
        fam for (ph_x, role_x, fam) in indexed.keys()
        if ph_x in ("D.2", "D.5")
    }
    # Required tuples — only in provider-limited-fallback mode. Strict-P3
    # mode validates hash-binding + defensive constant only.
    if mode == "provider-limited-fallback":
        present_tuples = {
            ((a.get("phase") or "").strip(), (a.get("role") or "").strip())
            for a in orchestrator_artifacts_list if isinstance(a, dict)
        }
        required_tuples = {
            ("D.3", "canonical-consolidator"),
            ("D.4", "fix-author"),
            ("D.6", "final-approval"),
        }
        for (ph_m, role_m) in sorted(required_tuples - present_tuples):
            problems.append(
                f"orchestrator-artifact-tuple-missing: phase={ph_m!r} role={role_m!r} "
                f"orchestrator_artifacts must cover D.3 / D.4 / D.6 for framework-slice "
                f"self-receipting discharge"
            )
    # Uniqueness on (phase, role, author_family) within the inventory.
    _seen_keys = {}
    for a in orchestrator_artifacts_list:
        if not isinstance(a, dict):
            continue
        k = ((a.get("phase") or "").strip(),
             (a.get("role") or "").strip(),
             (a.get("author_family") or "").strip())
        if k in _seen_keys:
            problems.append(
                f"orchestrator-artifact-hash-mismatch: duplicate (phase, role, author_family)="
                f"{k!r} — uniqueness required within an inventory"
            )
        _seen_keys[k] = a
    # Per-artifact validation (hash-binding, frontmatter, defensive
    # constant, re-adjudication). Runs in both modes.
    #
    # v1.9.6 widens the re-adjudication overlap rule from exact family
    # equality to provider equality via same_provider(). The flag below
    # gates the new behavior on manifest_version so v1.9.5 artifacts
    # stay valid under the rule they were authored against.
    _provider_equality_widened = _ver_tuple(manifest_version) >= (1, 9, 6)
    for a in orchestrator_artifacts_list:
        problems.extend(
            _validate_orchestrator_artifact(
                a, inventory, _d2_d5_families, manifest, author_families,
                provider_equality_widened=_provider_equality_widened,
            )
        )


# ---------------------------------------------------------------------------
# v1.11.0 (issue #64 item 7) — supplemental same-provider reviews.
# v4 inventory only. A SEPARATE array, deliberately not a fifth receipt
# category: supplemental entries never enter the strict-P3
# (phase, role, family) selection index, never discharge a missing
# receipt tuple, and never certify strict-P3 (defensive
# `counts_toward_strict_p3: false` constant, mirroring
# orchestrator_artifacts). verify-lifecycle reports them on a separate
# summary line so they are structurally impossible to miscount as
# strict-P3 receipts (company-os pr3b retro: "the strict-P3 receipts
# count only the codex/gpt/gemini external CLIs").
# ---------------------------------------------------------------------------

def _validate_supplemental_review(item, inv, manifest_obj, deliverable_author_families,
                                  strict_expected_set):
    """Return a list of problem strings (empty on success)."""
    out = []
    if not isinstance(item, dict):
        out.append(f"supplemental-hash-mismatch: entry is not a mapping: {item!r}")
        return out
    sid = item.get("supplemental_id") or "<no-id>"

    # 1. Defensive constant first (fail-fast, orchestrator_artifacts parity).
    ctsp = item.get("counts_toward_strict_p3", None)
    if ctsp is not False:
        out.append(
            f"supplemental-strict-p3-claim-rejected: supplemental_id={sid!r} "
            f"counts_toward_strict_p3 must be literal false (got {ctsp!r}); "
            f"supplemental same-provider reviews never certify strict-P3"
        )
        return out

    phase = (item.get("phase") or "").strip()
    role = (item.get("role") or "").strip()
    fam = (item.get("family") or "").strip()
    basis = (item.get("provider_overlap_basis") or "").strip()

    # 2. Same-provider invariant: a cross-provider review is regular
    # receipt evidence and must not be demoted to supplemental.
    if not basis or not same_provider(fam, basis):
        out.append(
            f"supplemental-not-same-provider: supplemental_id={sid!r} "
            f"family={fam!r} does not share a provider with "
            f"provider_overlap_basis={basis!r}; a cross-provider review is "
            f"regular receipt evidence — record it as a receipt, not supplemental"
        )

    # 3. Exact-family self-review is the self-review-caveat path's
    # concern, not a supplemental pass.
    if fam in deliverable_author_families:
        out.append(
            f"supplemental-author-self-review: supplemental_id={sid!r} "
            f"family={fam!r} is a deliverable author family "
            f"({sorted(deliverable_author_families)}); same-family review is "
            f"self-review (P13 self_review_caveats), not a supplemental pass"
        )

    # 4. A supplemental entry may not double-represent an expected
    # strict tuple.
    if (phase, role, fam) in strict_expected_set:
        out.append(
            f"supplemental-shadows-strict-tuple: supplemental_id={sid!r} "
            f"(phase={phase!r}, role={role!r}, family={fam!r}) is an expected "
            f"strict-P3 tuple; record that dispatch as a receipt, not supplemental"
        )

    # 5. Hash-binding: artifact exists + sha256 matches.
    out_path_value = item.get("output_artifact_path")
    out_path = (
        resolve_relative(out_path_value, manifest_root())
        if isinstance(out_path_value, str) else None
    )
    if out_path is None or not out_path.is_file():
        out.append(
            f"supplemental-hash-mismatch: supplemental_id={sid!r} "
            f"output_artifact_path={out_path_value!r} not found on disk"
        )
        return out
    declared = normalize_sha(item.get("output_artifact_sha256"))
    if declared is None:
        out.append(
            f"supplemental-hash-mismatch: supplemental_id={sid!r} "
            f"output_artifact_sha256={item.get('output_artifact_sha256')!r} not a valid sha256"
        )
        return out
    actual = file_sha256(out_path)
    if declared != actual:
        out.append(
            f"supplemental-hash-mismatch: supplemental_id={sid!r} "
            f"output_artifact declared={declared} actual={actual}"
        )

    # 6. Frontmatter contract (receipt-side parity).
    fm = parse_frontmatter(out_path) or {}
    for fm_key, expected_value in (
        ("phase", phase), ("role", role), ("family", fam),
        ("deliverable_id", inv.get("deliverable_id")),
    ):
        fm_value = fm.get(fm_key)
        fm_value = fm_value.strip() if isinstance(fm_value, str) else fm_value
        if fm_value != expected_value:
            out.append(
                f"supplemental-frontmatter-mismatch: supplemental_id={sid!r} "
                f"output frontmatter {fm_key}={fm_value!r} (expected {expected_value!r})"
            )

    # 7. Manifest declaration cross-check: when the MANIFEST declares
    # supplemental_reviews[], every inventory item must back-reference a
    # declared id via manifest_ref.
    declared_ids = {
        d.get("id") for d in (manifest_obj.get("supplemental_reviews") or [])
        if isinstance(d, dict)
    }
    if declared_ids:
        mref = item.get("manifest_ref")
        if not (isinstance(mref, str) and mref.strip() in declared_ids):
            out.append(
                f"supplemental-undeclared: supplemental_id={sid!r} "
                f"manifest_ref={mref!r} does not resolve to a declared "
                f"manifest supplemental_reviews[].id ({sorted(d for d in declared_ids if d)})"
            )

    # 8. Dispatch attestation (covering-fallback-site parity; gated on
    # `not skip_dispatch` for fixture runs).
    intent_value = item.get("dispatch_intent_path")
    result_value = item.get("dispatch_result_path")
    intent_path = resolve_relative(intent_value, manifest_root()) if isinstance(intent_value, str) else None
    result_path = resolve_relative(result_value, manifest_root()) if isinstance(result_value, str) else None
    if not skip_dispatch:
        if intent_path is None or not intent_path.is_file() or \
           result_path is None or not result_path.is_file():
            out.append(
                f"supplemental-dispatch-attestation-missing: supplemental_id={sid!r} "
                f"dispatch intent/result not found on disk "
                f"(intent={intent_value!r}, result={result_value!r})"
            )
            return out
        try:
            with open(result_path) as rf_s:
                result_doc_s = yaml.safe_load(rf_s) or {}
        except (OSError, yaml.YAMLError) as e_s:
            out.append(
                f"supplemental-dispatch-attestation-missing: supplemental_id={sid!r} "
                f"could not parse dispatch result: {e_s}"
            )
            return out
        matching_s, info_s = _match_dispatch_entry(
            result_doc_s.get("results") or [],
            family=fam,
            role=role,
            run_id=(item.get("run_id") or "").strip(),
            dispatch_id=(item.get("dispatch_id") or "").strip(),
            capture_id=(item.get("capture_id") or "").strip(),
            accepted_statuses=STRICT_STATUSES,
            receipt_prompt_sha=normalize_sha(item.get("prompt_sha256")),
            receipt_artifact_sha=declared,
            receipt_artifact_path=out_path_value,
            allow_legacy_prefix=True,
            allow_family_role_fallback=True,
        )
        if matching_s is None:
            out.append(
                f"supplemental-dispatch-attestation-missing: supplemental_id={sid!r} "
                f"no completed dispatch-result entry in {result_path.name} backs "
                f"family={fam!r} role={role!r} (tier={info_s.get('tier')!r})"
            )

    return out


supplemental_reviews_raw = inventory.get("supplemental_reviews")
supplemental_reviews_list = []
if supplemental_reviews_raw is not None:
    if inv_schema != 4:
        problems.append(
            f"supplemental-reviews-require-schema-v4: inventory declares "
            f"supplemental_reviews[] under schema_version={inv_schema!r}; "
            f"the array requires schema_version: 4 (bundle >= v1.11.0)"
        )
    elif not isinstance(supplemental_reviews_raw, list):
        problems.append(
            f"supplemental-reviews-require-schema-v4: supplemental_reviews "
            f"must be a list; got {type(supplemental_reviews_raw).__name__}"
        )
    else:
        supplemental_reviews_list = supplemental_reviews_raw
        for s in supplemental_reviews_list:
            problems.extend(
                _validate_supplemental_review(
                    s, inventory, manifest, author_families, expected_set,
                )
            )

# Declared-but-missing manifest entries are informational only —
# supplemental is non-gating by definition.
_manifest_supplemental_ids = {
    d.get("id") for d in (manifest.get("supplemental_reviews") or [])
    if isinstance(d, dict) and d.get("id")
}
_inventory_supplemental_refs = {
    s.get("manifest_ref") for s in supplemental_reviews_list
    if isinstance(s, dict) and s.get("manifest_ref")
}
_supplemental_pending = sorted(_manifest_supplemental_ids - _inventory_supplemental_refs)
if _supplemental_pending:
    print(
        f"verify-lifecycle: note: manifest declares supplemental_reviews not yet "
        f"recorded in the inventory (non-gating): {', '.join(_supplemental_pending)}",
        file=sys.stderr,
    )


# ---------------------------------------------------------------------------
# Terminal status decision (preserves v1.7.x exit codes for legacy paths).
# ---------------------------------------------------------------------------

all_problems = list(problems) + list(plre_problems)

def _emit_supplemental_summary():
    # v1.11.0 (issue #64 item 7): printed ONLY when supplemental entries
    # exist so legacy stderr stays byte-identical.
    if not supplemental_reviews_list:
        return
    fams = sorted({
        (s.get("family") or "").strip()
        for s in supplemental_reviews_list if isinstance(s, dict)
    })
    print(
        f"verify-lifecycle: strict-P3 receipts: {len(expected_set)} expected tuple(s) satisfied",
        file=sys.stderr,
    )
    print(
        f"verify-lifecycle: supplemental same-provider reviews: "
        f"{len(supplemental_reviews_list)} (non-gating; excluded from strict-P3 "
        f"receipt counts) — families: {', '.join(f for f in fams if f)}",
        file=sys.stderr,
    )

if all_problems:
    if mode == "provider-limited-fallback":
        fail(f"provider-limited fallback verification rejected ({len(all_problems)} issue(s))")
    else:
        fail(f"strict-P3 lifecycle verification rejected ({len(all_problems)} issue(s))")
    groups = {}
    for p in all_problems:
        key = p.split(":", 1)[0]
        groups[key] = groups.get(key, 0) + 1
    if len(groups) > 1 or any(count > 1 for count in groups.values()):
        print("verify-lifecycle: problem groups:", file=sys.stderr)
        for key in sorted(groups):
            print(f"  - {key}: {groups[key]}", file=sys.stderr)
    for p in all_problems:
        diag(p)
    if discharged_diag:
        print(file=sys.stderr)
        print("verify-lifecycle: discharged problems (explained by harness_blocked_*):", file=sys.stderr)
        for line in discharged_diag:
            diag(line)
    if explain_recovery:
        print(file=sys.stderr)
        print("verify-lifecycle: --explain-recovery classifications:", file=sys.stderr)
        for p in all_problems:
            cls, next_action = _classify_recovery(p)
            print(f"  recovery_class: {cls}", file=sys.stderr)
            print(f"    problem: {p}", file=sys.stderr)
            print(f"    next_action: {next_action}", file=sys.stderr)
    if mode == "provider-limited-fallback":
        emit_status("provider_limited_fallback_incomplete")
    else:
        emit_status("review_pending")
    sys.exit(1)

if mode == "provider-limited-fallback":
    # Discharged cleanly. Pick the right status string.
    operator_judged_any = any(
        r.get("operator_judged") is True
        for _, (_, r) in indexed.items()
    )
    if discharged_diag:
        print("verify-lifecycle: discharged problems (explained by harness_blocked_*):", file=sys.stderr)
        for line in discharged_diag:
            diag(line)
    if operator_judged_any:
        emit_status("operator_judged_fallback_complete")
    else:
        emit_status("provider_limited_fallback_complete")
    sys.exit(0)

if fallback_seen:
    if p3_exc_problems:
        fail("provider-limited fallback observed but p3_exception is missing or invalid")
        for p in p3_exc_problems:
            diag(p)
        emit_status("review_pending")
        sys.exit(1)
    emit_status("provider_limited_fallback_complete")
    sys.exit(0 if allow_warn else 1)

_emit_supplemental_summary()
emit_status("strict_p3_review_complete")
sys.exit(0)
PY
