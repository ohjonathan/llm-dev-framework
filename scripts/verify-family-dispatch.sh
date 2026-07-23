#!/usr/bin/env bash
# verify-family-dispatch.sh — cross-verify dispatch-intent × dispatch-
# result × verdict artifacts for v1.3+ external family dispatch.
#
# Catches the v1.3.0 incident class: provider-mismatch (labeled gemini,
# produced by claude), missing artifacts, and evidence-cap violations.
#
# Two modes:
#   --allow-pending   (default; used by verify-all.sh)  — pending-status
#                     intent entries emit INFO, not FAIL. Missing result
#                     file is tolerated as long as no intent entry is
#                     marked `status: completed` prematurely.
#   --require-complete — every intent dispatch must have a matching
#                     result entry with status: completed, matching
#                     hashes, matching provider/CLI/model, and zero
#                     evidence-cap violations. Advisory-only entries
#                     may be non-gating only when they declare a
#                     rationale and name a completed superseding
#                     dispatch. Used by Template 06 before canonical
#                     consolidation.
#
# Default input discovery:
#   - Newest file matching review-board/v*.*.*-dispatch-intent.yaml
#     (glob sort; if multiple, highest version tag wins).
#   - If no intent file is discoverable, exits 0 with skip message —
#     this keeps verify-all green for adopters not using external
#     dispatch.
#
# Exit codes:
#   0 — all checks pass (including the no-intent-found path)
#   1 — FAIL (hash mismatch, provider mismatch, evidence-cap violation,
#       missing expected artifact, resolved_executable not in allowlist,
#       --require-complete with pending entries)
#   2 — prerequisite unavailable (python3 or pyyaml missing)
#
# Dependency: `python3` with pyyaml. `shasum` (macOS + BSD + GNU).
#
# Reference for intent/result schema: templates/02-phase-dispatch-
# handoff.md § Dispatch provenance contract (v1.3+).

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

# ---- arg parsing -----------------------------------------------------

mode="allow-pending"
intent_override=""
result_override=""
host_audit="no"
adopter_root_override=""
manifest_override=""
# V2-I94 (Move 6, W0-L4): OPTIONAL read-only run-state store for resolving a
# receipt's route_resolution_sha256 binding. Empty => resolution left unchecked
# (a non-gating warning); never a mandatory dependency for legacy verification.
run_state_store_override=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --allow-pending)     mode="allow-pending" ;;
    --require-complete)  mode="require-complete" ;;
    --intent)            shift; intent_override="${1:-}" ;;
    --result)            shift; result_override="${1:-}" ;;
    --host-audit)        host_audit="yes" ;;
    --adopter-root)      shift; adopter_root_override="${1:-}" ;;
    --manifest)          shift; manifest_override="${1:-}" ;;
    --run-state-store)   shift; run_state_store_override="${1:-}" ;;
    -h|--help)
      cat <<'USAGE'
usage: verify-family-dispatch.sh [--allow-pending|--require-complete]
                                 [--intent <path>] [--result <path>]
                                 [--host-audit] [--adopter-root <path>]
                                 [--manifest <path>] [--run-state-store <path>]

Cross-verify v1.3+ external family dispatch attestation files. Reads
review-board/<ver>-dispatch-intent.yaml and review-board/<ver>-dispatch-
result.yaml, cross-checks provider/CLI/model match, artifact existence +
hash, executable allowlist, and evidence-cap enforcement.

Modes:
  --allow-pending     (default) pending intent entries emit INFO
  --require-complete  pending or missing intent entries FAIL
  --host-audit        opt-in same-host audit: require that
                      resolved_executable_realpath exists as a regular
                      file on this host (host-local check; off by
                      default for portable cross-host verification).
  --adopter-root <p>  (v1.6.1+ F31) override the walk-up adopter-root
                      discovery and anchor at <p>. Use for fixtures or
                      self-tests where the framework checkout is not
                      hosted inside an adopter repo. When absent, walk
                      upward from intent_path / cwd / bundle looking
                      for .llm-dev/config.yaml, then .git, then
                      manifests/ (mirrors dispatch-family-review.sh).
  --manifest <p>      (v1.13.0 R-30/R30-B) opt-in capability↔receipt
                      cross-check. Reads cli_capability_matrix from <p>
                      and asserts that a family declared
                      writes_files_non_interactively: false (or any
                      gemini-via-agy dispatch) records a wrapper-capture
                      artifact_source (raw_stdout / raw_transcript_
                      promoted / agy_transcript_final), not worker_file. FAIL under
                      --require-complete; INFO (non-gating) under
                      --allow-pending. Absent = no cross-check.
  --run-state-store <p>  (v2 W0-L4 / V2-I94) OPTIONAL read-only run-state
                      store used to resolve a receipt's route_resolution_
                      sha256 binding. A well-formed hash that resolves is
                      silent; one that resolves to no committed record, or
                      when no store is supplied / the store is unavailable,
                      emits a NON-GATING warning (dangling / unchecked).
                      Never mandatory; never mutates run-state; never
                      changes a strict-P3 verdict. Malformed hashes FAIL
                      regardless of this flag.

Default discovery verifies EVERY *-dispatch-intent.yaml under review-
board/ (not just the latest); a bad earlier intent cannot be masked
by a pending later one.

See templates/02-phase-dispatch-handoff.md § Dispatch provenance
contract for the schema definitions.
USAGE
      exit 0
      ;;
    *)
      echo "verify-family-dispatch: unknown arg: $1" >&2
      echo "run with -h for usage" >&2
      exit 1
      ;;
  esac
  shift || true
done

# ---- prerequisite check ---------------------------------------------

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-family-dispatch: SKIP (python3 missing)" >&2
  exit 2
fi

if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-family-dispatch: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

if [[ -n "$manifest_override" && ! -r "$manifest_override" ]]; then
  echo "verify-family-dispatch: --manifest <path> must be readable: $manifest_override" >&2
  exit 1
fi

# ---- intent-file discovery ------------------------------------------

if [[ -n "$intent_override" ]]; then
  intent_files=("$intent_override")
else
  # F8 + F16: discover ALL *-dispatch-intent.yaml files under review-board/
  # (not just the latest sort-V match). A review-board with multiple
  # adopter-named intents needs every one verified — an earlier bad
  # intent cannot be masked by a pending later one. sort -V keeps semver
  # natural ordering for adopter reporting; non-semver names sort
  # lexically.
  intent_files=()
  while IFS= read -r candidate; do
    intent_files+=("$candidate")
  done < <(find "$bundle/review-board" -maxdepth 1 -name '*-dispatch-intent.yaml' -type f 2>/dev/null | sort -V)
fi

if [[ ${#intent_files[@]} -eq 0 ]]; then
  echo "verify-family-dispatch: no dispatch intent found; skipping"
  exit 0
fi

# ---- main verification (python payload, run per intent file) --------

rc_overall=0
for intent_file in "${intent_files[@]}"; do
  if [[ ! -r "$intent_file" ]]; then
    echo "verify-family-dispatch: cannot read intent: $intent_file" >&2
    rc_overall=1
    continue
  fi
  if [[ -n "$result_override" ]]; then
    result_file="$result_override"
  else
    # Sibling of intent (swap suffix).
    result_file="${intent_file%-dispatch-intent.yaml}-dispatch-result.yaml"
  fi

  # `|| rc=$?` captures a non-zero exit without tripping `set -e`, so the
  # loop continues through all discovered intents and reports the worst
  # outcome via rc_overall.
  rc=0
  python3 - "$intent_file" "$result_file" "$mode" "$bundle" "$host_audit" "$adopter_root_override" "$manifest_override" "$run_state_store_override" <<'PY' || rc=$?
import importlib.util
import json
import os, sys, yaml, hashlib, subprocess, re, sqlite3, unicodedata
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

intent_path, result_path, mode, bundle, host_audit_arg, adopter_root_override = sys.argv[1:7]
manifest_path = sys.argv[7] if len(sys.argv) > 7 else ""
# V2-I94 (Move 6, W0-L4): OPTIONAL run-state store path for read-only
# resolution of a receipt's route_resolution_sha256 binding. Empty => the
# resolution is left explicitly unchecked (truthful non-gating warning), never
# a false "resolved" and never a hard failure.
run_state_store_path = sys.argv[8] if len(sys.argv) > 8 else ""

# R30-B (v1.13.0): load cli_capability_matrix from the optional manifest
# for the writes_files_non_interactively ↔ receipt artifact_source
# cross-check. Absent/empty --manifest disables the check entirely
# (back-compat: verify-all runs without --manifest, so it is a no-op there).
manifest_doc = {}
r30b_capability_matrix = {}
if manifest_path:
    try:
        with open(manifest_path) as _mf:
            loaded_manifest = yaml.safe_load(_mf) or {}
        if isinstance(loaded_manifest, dict):
            manifest_doc = loaded_manifest
        r30b_capability_matrix = manifest_doc.get("cli_capability_matrix") or {}
    except (OSError, yaml.YAMLError) as _exc:
        print(
            f"verify-family-dispatch: SKIP R30-B — cannot read --manifest "
            f"{manifest_path}: {_exc}",
            file=sys.stderr,
        )
        r30b_capability_matrix = {}


allowed_high_entropy_tokens = frozenset()
bundle = Path(bundle).resolve()
intent_path = Path(intent_path).expanduser()
result_path = Path(result_path).expanduser()
if not intent_path.is_absolute():
    intent_path = (Path.cwd() / intent_path).resolve()
if not result_path.is_absolute():
    result_path = (Path.cwd() / result_path).resolve()


def _load_lib_module(_lib_dir, _name):
    _p = os.path.join(str(_lib_dir), _name + ".py")
    if not os.path.isfile(_p):
        sys.exit(
            "verify-family-dispatch: framework _lib module missing: " + _p
            + " — refusing to import from elsewhere"
        )
    _spec = importlib.util.spec_from_file_location("_llmdev_lib_" + _name, _p)
    if _spec is None or _spec.loader is None:
        sys.exit(
            "verify-family-dispatch: could not construct framework _lib spec: " + _p
        )
    _mod = importlib.util.module_from_spec(_spec)
    # Dataclass and postponed-annotation resolution consult sys.modules while
    # a module body executes. Register the framework-owned spec first, then
    # remove it on failure so a partially initialized helper cannot leak into
    # later verification work.
    sys.modules[_spec.name] = _mod
    try:
        _spec.loader.exec_module(_mod)
    except BaseException:
        sys.modules.pop(_spec.name, None)
        raise
    return _mod


_rt = _load_lib_module(bundle / "scripts" / "_lib", "route_trust")
STRICT_P3_ELIGIBLE_TRUST_TIERS = _rt.STRICT_P3_ELIGIBLE_TRUST_TIERS
ATTESTED_THIRD_PARTY_S1_PROBLEM = _rt.ATTESTED_THIRD_PARTY_S1_PROBLEM
validate_route_trust_tier = _rt.validate_route_trust_tier
_rr = _load_lib_module(bundle / "scripts" / "_lib", "route_redaction")
validate_record_redaction = _rr.validate_record_redaction
record_requires_file_scan = _rr.record_requires_file_scan
scan_text_for_secrets = _rr.scan_text_for_secrets
allowed_high_entropy_tokens_from_manifest = _rr.allowed_high_entropy_tokens_from_manifest
allowed_high_entropy_tokens = allowed_high_entropy_tokens_from_manifest(manifest_doc)
# RP-4 (Wave 2, G1): the committed-artifact RE-SCAN of a historical capture file
# goes through scan_committed_artifact so a hash-pinned at-rest exemption
# (manifest/redaction-at-rest-exemptions.yaml) can grandfather illustrative fake
# secrets in §11 historical GLM prose/stderr. Capture-time and cache/run-state
# scanning still call scan_text_for_secrets directly (registry not consulted).
scan_committed_artifact = _rr.scan_committed_artifact
# Issue #129: opt-in capture-hygiene read-back so the committed raw-sidecar
# redaction re-scan sees the logical retained content (bounded gunzip when a
# capture was compressed). The sha256 bind below already covers the committed
# bytes as stored; only the scan text needs decompression.
_ch = _load_lib_module(bundle / "scripts" / "_lib", "capture_hygiene")
# F38: reused to assert a promoted OpenCode sibling file is verdict-shaped.
_vs = _load_lib_module(bundle / "scripts" / "_lib", "verdict_shape")
classify_verdict_shape = _vs.classify_verdict_shape
_agy_transcript = _load_lib_module(bundle / "scripts" / "_lib", "agy_transcript")
verify_agy_terminal_sidecar = _agy_transcript.verify_sidecar_evidence
AGY_TRANSCRIPT_PROTOCOL = _agy_transcript.PROTOCOL
AGY_TRANSCRIPT_BINDING_PROTOCOL = "agy-transcript-binding-v1"
AGY_TRANSCRIPT_BINDING_SOURCE = "wrapper-owned-agy-log-v1"
AGY_MAX_LOG_BYTES = 2 * 1024 * 1024
AGY_CONVERSATION_RE = re.compile(
    r"\bCreated\s+conversation\s+"
    r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\b",
    re.IGNORECASE,
)
AGY_PRINT_CONVERSATION_RE = re.compile(
    r"\bPrint\s+mode:\s+conversation="
    r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})"
    r",\s*sending\s+message\b",
    re.IGNORECASE,
)


def detect_repo_root(bundle_path, intent_path):
    """Find the adopter repo root for artifact paths.

    Framework checkouts are used in two layouts:
      - repo/frameworks/<framework-name> during framework self-tests
      - repo/.llm-dev/framework in adopter repos

    The old heuristic knew only the first layout. In adopter repos it treated
    `.llm-dev/framework` as the repo root, so repo-relative artifacts under
    `docs/reviews` were incorrectly searched under
    `.llm-dev/framework/docs/reviews`.

    F31 (v1.6.1): promote `.llm-dev/config.yaml` to PRIMARY marker so this
    matches dispatch-family-review.sh:find_adopter_root exactly — both
    scripts must agree on the adopter boundary or committed receipts and
    re-verification disagree (Issue #53).
    """
    for start in (intent_path.parent, Path.cwd()):
        cur = start.resolve()
        for _ in range(8):
            if (cur / ".llm-dev" / "config.yaml").is_file():
                return cur
            if (cur / ".git").exists() or (cur / "manifests").exists():
                return cur
            if cur.parent == cur:
                break
            cur = cur.parent
    if bundle_path.parent.name in {"frameworks", ".llm-dev"}:
        return bundle_path.parent.parent.resolve()
    return bundle_path


# R-26 (MIN-01): promote repo_root to module scope so under_invalidated
# can take a relative-path check (see below). Previously computed only
# inside resolve_artifact_path.
# F31 (v1.6.1): --adopter-root CLI override wins. Used by self-test
# fixtures (e.g., gemini-wrapper-maintenance-fixture.py) that host the
# framework checkout outside any adopter repo, or that want to anchor
# at a synthetic adopter for isolation. Falls back to detect_repo_root
# walk-up when omitted.
if adopter_root_override:
    _ar = Path(adopter_root_override).expanduser()
    if not _ar.is_absolute():
        _ar = (Path.cwd() / _ar).resolve()
    if not _ar.is_dir():
        print(
            f"verify-family-dispatch: --adopter-root path is not a directory: {_ar}",
            file=sys.stderr,
        )
        sys.exit(64)
    repo_root = _ar.resolve()
else:
    repo_root = detect_repo_root(bundle, intent_path)
host_audit = (host_audit_arg == "yes")
cap_rank = {"direct-run": 2, "orchestrator-preflight": 1, "static-inspection": 0}

# F12: mirror the wrapper's basename allowlist exactly. Real CLIs resolve
# to names like `codex-aarch64-apple-darwin` (Homebrew) or `gemini.js`
# (npm entrypoint). The wrapper accepts these; the verifier MUST accept
# the same pattern or real dispatches pass the wrapper and fail at
# --require-complete (split-brain).
ALLOW_RE = re.compile(r"^(codex|gemini|claude|gpt|agy|opencode)(\.(js|mjs|cjs|py|exe)|-[A-Za-z0-9._-]+)?$")
# v1.10.0 Slice 2 (G-scope-1.5): `agy` is added to the executable
# allowlist only to support the narrow gemini-via-agy substrate
# exception below. The substrate is recorded as
# `family: gemini, execution_cli: agy`; there is no
# `family: agy`. Future verifier edits must cite a named substrate
# exception schema (e.g., the F8a/F8b fixtures) and the fixture
# matrix that proves the exception, not just an allowlist widening.
# G-scope-1 is retired for v1.10.0; G-scope-1.5 is its successor.
#
# S3/S4a: `opencode` is added to the executable allowlist only for the
# named OpenCode advisory route predicate below. It must verify as a real
# model family + execution_cli=opencode + advisory_mode=route with
# self-asserted OpenAI-compatible route metadata; family=opencode and
# family=neuralwatt are always rejected and OpenCode/Neuralwatt never
# contribute strict-P3 cardinality.
#
# v1.10.0 Slice 5 (F-FALLBACK closure): closed enum of fallback
# reason codes the wrapper may emit and the intent may authorize.
# Adding a new code requires updating
# docs/specs/v1.10.0-agy-fallback-contract-spec.md §3 in the same
# slice. The verifier rejects any other code at intent or result
# parse time.
ALLOWED_FALLBACK_REASON_CODES = frozenset({
    "agy-missing",
    "agy-flag-drift",
    "agy-auth-unobservable",
    "agy-disabled",
    "agy-unhealthy",
})
ALLOWED_FALLBACK_CLIS = frozenset({"gemini"})
OPENCODE_FAILURE_CLASSES = frozenset({
    "missing-auth",
    "auth-401-403",
    "not-found-404",
    "rate-limit-429",
    "server-5xx",
    # local-cli-error: the LOCAL opencode CLI/runtime failed before any
    # upstream HTTP request (e.g. a corrupt XDG_DATA_HOME sqlite data dir
    # failing migrations at startup). Distinguished from server-5xx so a
    # local fault is never misattributed to the upstream provider.
    "local-cli-error",
    # sandbox-filesystem-denied (i205 R1): OpenCode was denied opening its OWN
    # log file inside this capture's wrapper-owned XDG_DATA_HOME and died
    # before any upstream request existed. It ranks after the strong Bun/SQLite
    # migration class and before every HTTP/timeout/output class, so a local
    # sandbox-filesystem fault is never misreported as an upstream HTTP failure
    # or as malformed-output. The enum stays CLOSED: an unknown class still
    # fails the verifier closed.
    "sandbox-filesystem-denied",
    "timeout",
    "malformed-output",
})
# i205 R4.4 — the two exact redacted XDG markers a producer emits on every newly
# produced OpenCode result and appended receipt. The generated runtime root is
# never persisted.
OPENCODE_XDG_MARKER_KEYS = ("XDG_DATA_HOME", "XDG_STATE_HOME")
OPENCODE_XDG_MARKER_VALUE = "<redacted>"


def opencode_xdg_marker_problems(command_env_redacted, where):
    """Pair-atomicity + exact-value check for the two redacted XDG markers.

    Enforced only when a key is PRESENT: a row carrying NEITHER key stays
    historical-compatible, because no age discriminator exists and none is
    added. Shared by the result-row and receipt-row checks so both surfaces are
    validated by the same rule.
    """
    if not isinstance(command_env_redacted, dict):
        return []
    problems = []
    present = [k for k in OPENCODE_XDG_MARKER_KEYS if k in command_env_redacted]
    if not present:
        return []
    if len(present) != len(OPENCODE_XDG_MARKER_KEYS):
        missing = [k for k in OPENCODE_XDG_MARKER_KEYS if k not in command_env_redacted]
        problems.append(
            f"{where} command_env_redacted presents {present!r} without {missing!r}: "
            "the XDG redacted markers are both-or-neither"
        )
    for key in present:
        if command_env_redacted.get(key) != OPENCODE_XDG_MARKER_VALUE:
            problems.append(
                f"{where} command_env_redacted.{key} must be exactly "
                f"{OPENCODE_XDG_MARKER_VALUE!r}, got {command_env_redacted.get(key)!r}"
            )
    return problems
PROBE_HASH_RE = re.compile(r"^sha256:[a-f0-9]{64}$")


def _rrs_state(obj):
    """V2-I94 (W0-L4): explicit KEY-PRESENCE classification of
    route_resolution_sha256 on a mapping — never inferred from a `.get()` value.
    Returns ('absent', None) | ('valid', <str>) | ('malformed', <value>). A
    present key whose value is falsey / non-string / wrong-shape (false, 0,
    null, '', [], {}, ints, lists, uppercase / missing-prefix / short / long /
    whitespace) is 'malformed', NOT 'absent' — a present-but-falsey value can
    never masquerade as legacy absence."""
    if not isinstance(obj, dict) or "route_resolution_sha256" not in obj:
        return ("absent", None)
    v = obj["route_resolution_sha256"]
    if isinstance(v, str) and PROBE_HASH_RE.fullmatch(v):
        return ("valid", v)
    return ("malformed", v)


def _rrs_store_lookup(store_path, rrs_hash):
    """V2-I94 (W0-L4): genuinely READ-ONLY resolution of a
    route_resolution_sha256 against an L1 run-state store. Returns
    (status, found, note) with status in {'available', 'unavailable'}.

    Opens SQLite through an IMMUTABLE read-only URI (`immutable=1`): SQLite reads
    the main database file directly and bypasses locking and the WAL/-shm
    mechanism entirely, so it NEVER creates or consults a `-wal` / `-shm` /
    rollback-journal sidecar — even for a WAL-journal-mode database (a plain
    `mode=ro` open of a WAL database DOES create `-shm`/`-wal`, which this avoids).
    It never creates the database, applies DDL/triggers, commits, repairs,
    initializes, or migrates; runs exactly ONE narrow SELECT keyed by
    route_resolution_sha256; and closes the handle deterministically. Uses stdlib
    sqlite3 only and does NOT touch the frozen run-state writer/engine (no
    RunStateStore construction, which would open writable and re-apply triggers).

    An immutable read is only safe when the main file holds all committed data.
    A PRE-EXISTING `-wal` / `-shm` (WAL) or `-journal` (hot rollback journal)
    sidecar signals possible un-committed/un-checkpointed state an immutable read
    would MISS (a stale read); such a store is reported 'unavailable' (unchecked)
    rather than read — and is never touched, so no sidecar is created or removed.
    Sidecars are checked beside BOTH the lexical path AND the symlink-RESOLVED
    real target, because a symlinked store path hides sidecars that sit beside its
    target. A missing / empty / invalid store is likewise 'unavailable'."""
    if not store_path or store_path == ":memory:":
        return ("unavailable", False, "no durable store path supplied")
    _abs = os.path.abspath(store_path)
    _real = os.path.realpath(store_path)
    _sidecars = []
    for _base in dict.fromkeys((_abs, _real)):  # dedupe when not a symlink
        for _sfx in ("-wal", "-shm", "-journal"):
            if os.path.exists(_base + _sfx):
                _sidecars.append(os.path.basename(_base) + _sfx)
    if _sidecars:
        return ("unavailable", False,
                f"pre-existing sidecar(s) {sorted(set(_sidecars))} (possible "
                f"un-checkpointed WAL / hot rollback journal; not read, to avoid "
                f"a stale read or sidecar creation)")
    con = None
    try:
        uri = Path(_real).as_uri() + "?immutable=1"
        con = sqlite3.connect(uri, uri=True)
        row = con.execute(
            "SELECT 1 FROM route_resolutions "
            "WHERE route_resolution_sha256 = ? LIMIT 1",
            (rrs_hash,)).fetchone()
        return ("available", row is not None, "")
    except Exception as _exc:  # missing/invalid store -> unavailable
        return ("unavailable", False, f"{type(_exc).__name__}: {_exc}")
    finally:
        if con is not None:
            con.close()
# Computed once from the active bundle plus the historical v1 bundle
# prefix so extracted checkouts and old dispatch records both resolve.
BUNDLE_PREFIXES = tuple(dict.fromkeys((f"frameworks/{bundle.name}/", "frameworks/llm-dev-v1/")))
# F18: dispatch_id must be a safe basename — the wrapper interpolates it
# into prompt/raw filenames, so traversal-unsafe values (e.g.,
# '../../playbook') could overwrite repo files. Reject during intent
# parse so malformed committed intents fail fast.
DISPATCH_ID_RE = re.compile(r"^[A-Za-z0-9._-]+$")
CAPTURE_ID_RE = DISPATCH_ID_RE
LEGACY_GEMINI_STDOUT_RESULT_KEYS = {
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-proposal-r1-gemini",
        "sha256:11d55c83b6586db858a5136e27a1c0b7b3292db89b7bd495b4543be797a92470",
        "sha256:3c52c1929a3fd5b042496e938af99a4ccaceb3a3dbd8daa9b9039d028678c748",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-proposal-round2-r2-gemini",
        "sha256:1f10a8632223d10c6fa7ae39bc5b2b0cd1dbaf4946616d3b99a17ae35fb440b5",
        "sha256:1f10a8632223d10c6fa7ae39bc5b2b0cd1dbaf4946616d3b99a17ae35fb440b5",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-r10-attestation-gemini",
        "sha256:d055d8418b49da5cadf297b7d9e433c2eeb6419c021e5921d7c043ee263be9f6",
        "sha256:0122b9d50c40e86a8a3a41f2214d591e813f7e75cacf6ab510b72925a9888c08",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-r10-attestation-gemini-rev2",
        "sha256:0768323b8812f611ce1079a60404bf66a0786ea2f717a004b11edc215fe5b7d3",
        "sha256:46c086555a62d23b647356b2fc6f7225453e0a0bbd249f0de37b93a8f03a3f1e",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-B.1-r1-gemini-adversarial",
        "sha256:831b2cd32fed4d5c9f123b11e0a4f382b67a8ff6ecab561c7b9b6dec73b5700e",
        "sha256:96c999e361513eb7ddbd5c50b15f92ef230b0bb7549de2e4ec7306ac33ae3a62",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-B.1-r2-gemini-adversarial",
        "sha256:b1f06225320bd7912a6d3d62105aa387be61a6fb7ce8171f1cc72b4fec893941",
        "sha256:cd6c570fc8450bc32ed0d3789588d512c6171c5540ce8f213d38efac56282210",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-r10-attestation-B.1-gemini",
        "sha256:9ea219ffcf6b6a5969c17a82cb0c6cecf2f6d01fbfde24467a41d184c491ff93",
        "sha256:d71b95b75848b81e837b65192f3ed7540c2ea56efd7f42ac57be14594740f5d3",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-B.1-r3-gemini-adversarial",
        "sha256:a266af8c9da34e36dc529fe719ca0bf2f8f5c612f27f27eeb609b2110db6c9f3",
        "sha256:a266af8c9da34e36dc529fe719ca0bf2f8f5c612f27f27eeb609b2110db6c9f3",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-r10-attestation-r3-gemini",
        "sha256:c6c5eef409ffe42947820a90a14702b05064d0b77ade903e3588b69836a49305",
        "sha256:4b93672b460ce6e691f1b2ae1d9de48ee169dd5cc286bd8f9a360f1b3cd6b8cb",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-B.1-r4-gemini-adversarial",
        "sha256:614a57a854cc09558ed9071f664813af376a816e6cbbbbfd057b5c06555f95ce",
        "sha256:614a57a854cc09558ed9071f664813af376a816e6cbbbbfd057b5c06555f95ce",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-B.1-r4-gemini-adversarial-fallback",
        "sha256:614a57a854cc09558ed9071f664813af376a816e6cbbbbfd057b5c06555f95ce",
        "sha256:614a57a854cc09558ed9071f664813af376a816e6cbbbbfd057b5c06555f95ce",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-B.1-r4-gemini-adversarial-clean",
        "sha256:5c59627ea25c7fafece76a759955a1a8a40ff8c2bfde8d3f102782279d6b3d19",
        "sha256:5c59627ea25c7fafece76a759955a1a8a40ff8c2bfde8d3f102782279d6b3d19",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-B.1-r4-gemini-adversarial-policy-fixed",
        "sha256:ff3356284b15d750b9069dd3f226c74d469a905058ebb3099ed7f57f89424f82",
        "sha256:ff3356284b15d750b9069dd3f226c74d469a905058ebb3099ed7f57f89424f82",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-B.1-r4-gemini-adversarial-retry",
        "sha256:7602483b224377c4ac9c2789ab568aa86d8632697dcc2cfe6760e674c51927d4",
        "sha256:7602483b224377c4ac9c2789ab568aa86d8632697dcc2cfe6760e674c51927d4",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-B.1-r4-gemini-adversarial-resume",
        "sha256:a70c33d52007978a0000f0b302ff10e2bbb46e82b1f07027fd829ffaeed332c0",
        "sha256:a70c33d52007978a0000f0b302ff10e2bbb46e82b1f07027fd829ffaeed332c0",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-B.1-r5-gemini-adversarial",
        "sha256:4fd262d03ef725d5da7d05a29228422996d5d158d310f7da83d6d35d4d9cae3f",
        "sha256:4fd262d03ef725d5da7d05a29228422996d5d158d310f7da83d6d35d4d9cae3f",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-B.1-r6-gemini-adversarial",
        "sha256:8f42b71de3b73bc40591e4178e5dc180e6458874056f7a40a23da213e0f95a16",
        "sha256:8f42b71de3b73bc40591e4178e5dc180e6458874056f7a40a23da213e0f95a16",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-r10-attestation-r5-r6-gemini",
        "sha256:ed866abc5795e9276280b4356ab343558eedefd02e3658c0a091b2c6e2b56d82",
        "sha256:ed866abc5795e9276280b4356ab343558eedefd02e3658c0a091b2c6e2b56d82",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-D.2-gemini-adversarial",
        "sha256:ddebe1c164520ecddf41763cb86a388b7d43afbb2ba642f5e04c18e80e92bdeb",
        "sha256:ddebe1c164520ecddf41763cb86a388b7d43afbb2ba642f5e04c18e80e92bdeb",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-D.2-gemini-adversarial-retry",
        "sha256:bb8a8fe03d46f5421cc21575d87df54cc00f82f934f74aadcc26c4e7b8ff5450",
        "sha256:bb8a8fe03d46f5421cc21575d87df54cc00f82f934f74aadcc26c4e7b8ff5450",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-r10-attestation-r5-r6-gemini-retry",
        "sha256:ecec85481a0af7b01b13ab97b33e95b67059ac01459859e9c2241cd3eccefb48",
        "sha256:ecec85481a0af7b01b13ab97b33e95b67059ac01459859e9c2241cd3eccefb48",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-B.1-r7-gemini-adversarial",
        "sha256:1fa53fa961d4e2239c604fae49d06490e9fd59ce62fa418c9eea520ca9eac259",
        "sha256:1fa53fa961d4e2239c604fae49d06490e9fd59ce62fa418c9eea520ca9eac259",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-D.2-r2-gemini-adversarial",
        "sha256:bacb6e3cb63d01ee805d1519cda40ecc7a361ee77643893df16a9e0226cf4988",
        "sha256:bacb6e3cb63d01ee805d1519cda40ecc7a361ee77643893df16a9e0226cf4988",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-D.2-r3-gemini-adversarial",
        "sha256:d0036fbb2f4462d3e043aede358849c25759f7c74e0e21b34a270b36018a61bd",
        "sha256:d0036fbb2f4462d3e043aede358849c25759f7c74e0e21b34a270b36018a61bd",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-dispatch-result.yaml",
        "johnny-os-phase-3-D.5-gemini-verifier",
        "sha256:39b7eef40bea43aa1970b944ca7ba03f8a8864c50727cd7a82b0b8f9b3f93def",
        "sha256:39b7eef40bea43aa1970b944ca7ba03f8a8864c50727cd7a82b0b8f9b3f93def",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-p14exception-r4-gemini-dispatch-result.yaml",
        "johnny-os-phase-3-B.1-r4-gemini-adversarial-pinned-25pro",
        "sha256:cc30dd986591f246145a77620a88e1181f19d98ff5757033f34d920c50e47bec",
        "sha256:cc30dd986591f246145a77620a88e1181f19d98ff5757033f34d920c50e47bec",
    ),
    (
        "docs/.project-internal/reviews/johnny-os-phase-3-ontos-reference-integration-scope-p14exception-r4-gemini-v2-dispatch-result.yaml",
        "johnny-os-phase-3-B.1-r4-gemini-adversarial-pinned-25pro-v2",
        "sha256:5752a9e373cd98d9ac4a5a57ed929c786506385396321250eb5e69b548407848",
        "sha256:f9eee732378897368a291053195315e7fab962db720310ace230584d231b87d7",
    ),
    (
        "frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-dispatch-result.yaml",
        "framework-integrity-remediation-D.2-gemini-adversarial",
        "sha256:c4f23e647aedb7a26dbec80b34ea7661ce31a05f487a85608149a63e9b0810d7",
        "sha256:4d892dc7047c85fa406a328bbf68ebcef1dde7aaca888162375a5d1fed647327",
    ),
    (
        "frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.5-dispatch-result.yaml",
        "framework-integrity-remediation-D.5-gemini-verifier",
        "sha256:d6bbe01e7e53e8ed000704d7c835dee93c8964e31098efc37bae45077ec35593",
        "sha256:b945acc5ab10bd05e26419d80ba9a0390045ae9b0ab2290de1d9ac5e7c0f8313",
    ),
    (
        "frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-result.yaml",
        "framework-integrity-remediation-B.1-gemini-adversarial",
        "sha256:2f7e0bd1050d611f2e144da790bceb2fecfc87aad9f4572224a2a149bfab042e",
        "sha256:2f7e0bd1050d611f2e144da790bceb2fecfc87aad9f4572224a2a149bfab042e",
    ),
    (
        "frameworks/llm-dev-v1/review-board/framework-integrity-remediation-r5-dispatch-result.yaml",
        "framework-integrity-remediation-B.1-r5-gemini-adversarial",
        "sha256:54b66c77c6d0334f52eb3900697380b12ff869402de899ff83fe713963407221",
        "sha256:54b66c77c6d0334f52eb3900697380b12ff869402de899ff83fe713963407221",
    ),
    (
        "frameworks/llm-dev-v1/review-board/framework-integrity-remediation-r6-dispatch-result.yaml",
        "framework-integrity-remediation-B.1-r6-gemini-adversarial",
        "sha256:01df4e1a15c1bcf2089c4165d21ca496f4331277548732b72fd642dab0f89f44",
        "sha256:01df4e1a15c1bcf2089c4165d21ca496f4331277548732b72fd642dab0f89f44",
    ),
    (
        "frameworks/llm-dev-v1/review-board/framework-integrity-remediation-r7-dispatch-result.yaml",
        "framework-integrity-remediation-B.1-r7-gemini-adversarial",
        "sha256:9deb175a46637f5963e24c92cceb87e8bc96ff71160d2d045ce304b3d4bb817a",
        "sha256:9deb175a46637f5963e24c92cceb87e8bc96ff71160d2d045ce304b3d4bb817a",
    ),
    (
        "frameworks/llm-dev-v1/review-board/framework-integrity-remediation-r8-dispatch-result.yaml",
        "framework-integrity-remediation-B.1-r8-gemini-adversarial",
        "sha256:d34af589fb5c7a46e7076e4e9354f41b35f43a37f1b377a1674906bc718439e6",
        "sha256:d34af589fb5c7a46e7076e4e9354f41b35f43a37f1b377a1674906bc718439e6",
    ),
    (
        "frameworks/llm-dev-v1/review-board/framework-integrity-remediation-r9-dispatch-result.yaml",
        "framework-integrity-remediation-B.1-r9-gemini-adversarial",
        "sha256:fa2ccad996ab92d7967e55de9b12742385135d8daf973b7311c91bbe59a6f01b",
        "sha256:fa2ccad996ab92d7967e55de9b12742385135d8daf973b7311c91bbe59a6f01b",
    ),
    (
        "frameworks/llm-dev-v1/review-board/v1.3.0-dispatch-result.yaml",
        "llm-dev-v1.3.0-gemini-peer",
        "sha256:78a794c681e78d6df219a5e3b8ec3fcdcde42bbcd09c4c8c759b8ce161c502ac",
        "sha256:233b1baec753aba8707ae780660f84af3638cab012ee28e05f234fc2cdb66088",
    ),
    (
        "frameworks/llm-dev-v1/review-board/v1.3.0-dispatch-result.yaml",
        "llm-dev-v1.3.0-gemini-alignment",
        "sha256:af7a231c9d3883661b9868fb8361d0275545e8c2f212b61c8d777e515a6859dc",
        "sha256:28e178900c1c8d488836a4f56ce1858c6cce2cab13ee00bd9e186dcf413415cd",
    ),
    (
        "frameworks/llm-dev-v1/review-board/v1.3.0-dispatch-result.yaml",
        "llm-dev-v1.3.0-gemini-adversarial",
        "sha256:c380ceb07a727b62dccc527852d81b95b0ff380b140e9af91a129e59de12952e",
        "sha256:f22fe4b3ae75da5853727d8153fad0bdd315317ebdd6677f5d8a9ad6953426fc",
    ),
    (
        "frameworks/llm-dev-v1/review-board/v1.3.0-dispatch-result.yaml",
        "llm-dev-v1.3.0-gemini-consolidator",
        "sha256:8e7b787afbf3cc559bac22cb142425e2e30ead52985e883b37cce52df9b43428",
        "sha256:70eb9a658f37412e36d5bbb8689474471b830f1b7ebf4cb0fd0beb07be833bfe",
    ),
    (
        "frameworks/llm-dev-v1/review-board/v1.3.0-dispatch-result.yaml",
        "llm-dev-v1.3.0-gemini-audit",
        "sha256:a47e81b893e511c0328b64319c359b539e330f6a71bb9578a4adf0f6291ed603",
        "sha256:4fb1524aa9ee3b33fae3076ab3e70ec4a0ec96293993d288d190729f48b1507f",
    ),
    (
        "frameworks/llm-dev-v1/review-board/v1.4-phase-3-checkpoint/v1.4-phase-3-checkpoint-dispatch-result.yaml",
        "v1.4-phase-3-checkpoint-gemini-adversarial",
        "sha256:d5f380f1b96d0737b85382c1f9ee98bf32c30e46a84f00f1c074fd76ae75e7d5",
        "sha256:dbed80fbfe6a644c11c05a82f6625d86342c107934991226ee0d8bab129181aa",
    ),
    (
        "frameworks/llm-dev-v1/review-board/v1.4-phase-3-checkpoint/v1.4-phase-3-checkpoint-dispatch-result.yaml",
        "v1.4-phase-3-checkpoint-gemini-adversarial-r2",
        "sha256:4f5de55ed2a825870e3e9765e6e5c64a86e994a88fc0ec9a704e3ef5640b1b03",
        "sha256:4f5de55ed2a825870e3e9765e6e5c64a86e994a88fc0ec9a704e3ef5640b1b03",
    ),
    (
        "frameworks/llm-dev-v1/review-board/v1.4-phase-3-checkpoint/v1.4-phase-3-checkpoint-dispatch-result.yaml",
        "v1.4-phase-3-checkpoint-gemini-adversarial-r3",
        "sha256:af52e7f7de900de45f91f1b93f3d766ee4a4840ba4f573eb428cc255d745f213",
        "sha256:afc7cd8b71a5dbcc249fc074e7877dd69bac8e113efe441480168f443d521d3d",
    ),
    (
        "frameworks/llm-dev-v1/review-board/v1.4-phase-3-checkpoint/v1.4-phase-3-checkpoint-dispatch-result.yaml",
        "v1.4-phase-3-checkpoint-gemini-adversarial-r4",
        "sha256:e3308ea8182f7c3b311b4fc432969d5520f69864620896e12ad760173b9588f1",
        "sha256:595eda82a677c8bf38444dc388ed0f3a51214b7b6059fead8ff1395ce1d80cef",
    ),
    (
        "frameworks/llm-dev-v1/review-board/v1.4.0-release-dispatch-result.yaml",
        "llm-dev-v1.4.0-gemini-adversarial",
        "sha256:590ba0fd7df07a34c9c63fd2cc84c04799a0ed258dfedcac4b8195a77fa43978",
        "sha256:590ba0fd7df07a34c9c63fd2cc84c04799a0ed258dfedcac4b8195a77fa43978",
    ),
    (
        "frameworks/llm-dev-v1/review-board/v1.4.0-release-dispatch-result.yaml",
        "llm-dev-v1.4.0-gemini-audit",
        "sha256:6807b604103d2f87eb5d1f8a09ac8e892ce74e02a21d671e5bcf4c05e53f851e",
        "sha256:5a873ba8480f854f183f58081c3646c1bee229a560b356f2222f44cc302b9e34",
    ),
}


def is_legacy_gemini_stdout_result(res):
    try:
        rel_result_path = str(Path(result_path).resolve().relative_to(repo_root.resolve()))
    except ValueError:
        return False
    rel_key = rel_result_path.replace(os.sep, "/")
    rel_candidates = [rel_key]
    if bundle.parent.name != "frameworks" and not any(rel_key.startswith(prefix) for prefix in BUNDLE_PREFIXES):
        for prefix in BUNDLE_PREFIXES:
            rel_candidates.append(prefix + rel_key)
    return any(
        (
            candidate,
            str(res.get("dispatch_id") or ""),
            str(res.get("artifact_sha256") or ""),
            str(res.get("raw_output_hash") or ""),
        )
        in LEGACY_GEMINI_STDOUT_RESULT_KEYS
        for candidate in rel_candidates
    )


def stem_of_basename(basename):
    # Leading stem: everything before the first '.' or '-'.
    #   codex                       -> codex
    #   codex-aarch64-apple-darwin  -> codex
    #   gemini.js                   -> gemini
    for i, c in enumerate(basename):
        if c in ('.', '-'):
            return basename[:i]
    return basename


def same_family_model(family, model):
    m = str(model or "").strip().lower()
    f = str(family or "").strip().lower()
    if not m:
        return False
    if f == "gemini" or f.startswith("gemini-"):
        return m.startswith("gemini-") or (f.startswith("gemini-") and (m == f.split("-", 1)[1] or m == f))
    if f == "claude":
        return m in {"opus", "sonnet", "haiku"} or m.startswith("claude-")
    # Variant-family entries (claude-opus / claude-sonnet / claude-haiku)
    # introduced by --family-as: each must match its named variant
    # (PR #6 caveat fix). The match accepts the bare suffix ('sonnet')
    # or the prefixed model id ('claude-sonnet-4-5'); other claude
    # variants are not accepted (a claude-opus dispatch must NOT be
    # backed by a sonnet model and vice versa).
    if f == "claude-opus":
        return m == "opus" or m.startswith("claude-opus")
    if f == "claude-sonnet":
        return m == "sonnet" or m.startswith("claude-sonnet")
    if f == "claude-haiku":
        return m == "haiku" or m.startswith("claude-haiku")
    if f == "codex":
        return m.startswith("codex") or m.startswith("gpt-") or re.match(r"^o[0-9]", m) is not None
    # ADR 0007 §4 + v1.6: gpt-family dispatches MUST use a literal gpt-*
    # model identifier. codex-family already accepts gpt-* models (line
    # above) so model-name alone does not distinguish the two families;
    # the distinguishing axes are the receipt's `family` field literal
    # AND the dispatch wrapper's gpt branch (codex exec with
    # --output-last-message + --model <gpt-* literal> + positional
    # prompt, vs codex-family's modern three-flag form + stdin '-'
    # sentinel since PR #13 / merge ea7ec35). The same-provider
    # equivalence-class guardrail in verify-{lifecycle,p3,lifecycle-claim}
    # ensures codex and gpt cannot double-count for cross-provider
    # adversarial diversity.
    if f == "gpt" or f.startswith("gpt-"):
        return m.startswith("gpt-") or m == "gpt"
    if f == "glm" or f.startswith("glm-"):
        return "/" not in m and (m.startswith("glm-") or m == "glm")
    if f == "qwen" or f.startswith("qwen-"):
        parts = m.split("/")
        return bool(parts) and all(
            part and re.match(r"^qwen(?:[0-9]+)?(?:[-_.:]|$)", part) is not None
            for part in parts
        )
    return False


def same_family_or_delegated_model(family, model):
    m = str(model or "").strip()
    if not m or m == "cli-default-unknown":
        return True
    return same_family_model(family, m)


def norm_model(value):
    return str(value or "").strip().lower()


DELEGATED_MODEL_MARKERS = {"", "auto", "cli-default-unknown", "cli-config-default"}


def merge_model_restrictions(intent, dispatch, family):
    problems = []
    denied = set()
    allowed_sets = []
    allowed_keys = {"denied_models", "allowed_models"}

    def read_policy(raw, label):
        if raw in (None, ""):
            return
        if not isinstance(raw, dict):
            problems.append(f"{label} must be a mapping")
            return
        extra = sorted(str(k) for k in raw.keys() if k not in allowed_keys)
        if extra:
            problems.append(f"{label} has unsupported key(s): {', '.join(extra)}")
        values = raw.get("denied_models") or []
        if not isinstance(values, list):
            problems.append(f"{label}.denied_models must be a list")
        else:
            for item in values:
                if not isinstance(item, str) or not item.strip():
                    problems.append(f"{label}.denied_models entries must be non-empty strings")
                else:
                    denied.add(norm_model(item))
        values = raw.get("allowed_models") or []
        if not isinstance(values, list):
            problems.append(f"{label}.allowed_models must be a list")
        elif values:
            allowed = set()
            for item in values:
                if not isinstance(item, str) or not item.strip():
                    problems.append(f"{label}.allowed_models entries must be non-empty strings")
                else:
                    allowed.add(norm_model(item))
            if allowed:
                allowed_sets.append(allowed)

    def normalized_top_policies(raw_top):
        policies = {}
        duplicates = []
        for raw_key, raw_policy in raw_top.items():
            key_norm = norm_model(raw_key)
            if key_norm in policies:
                duplicates.append(raw_key)
            else:
                policies[key_norm] = (raw_key, raw_policy)
        if duplicates:
            problems.append(
                "model_restrictions contains duplicate family keys after "
                f"case-normalization: {duplicates!r}"
            )
        return policies

    top = intent.get("model_restrictions") or {}
    if top:
        if not isinstance(top, dict):
            problems.append("model_restrictions must be a mapping keyed by family")
        else:
            top_policies = normalized_top_policies(top)
            dispatch_families = {
                str(item.get("family") or "").strip().lower()
                for item in (intent.get("dispatches") or [])
                if isinstance(item, dict) and str(item.get("family") or "").strip()
            }
            unknown = []
            for key, _policy in top_policies.values():
                key_norm = norm_model(key)
                if not any(fam == key_norm or fam.startswith(key_norm + "-") for fam in dispatch_families):
                    unknown.append(key)
            if unknown:
                problems.append(
                    "model_restrictions contains family keys with no matching dispatch: "
                    f"{unknown!r}"
                )
            family_key = str(family).strip().lower()
            provider_key = family_key.split("-", 1)[0]
            seen_policy_keys = set()
            for key in (family_key, provider_key):
                if key in top_policies and key not in seen_policy_keys:
                    seen_policy_keys.add(key)
                    raw_key, raw_policy = top_policies[key]
                    read_policy(raw_policy, f"model_restrictions.{raw_key}")
    read_policy(dispatch.get("model_restrictions"), f"{dispatch.get('dispatch_id', '<unnamed>')} model_restrictions")
    return {"denied": denied, "allowed_sets": allowed_sets}, problems


def model_restriction_problem(model, policy):
    m = norm_model(model)
    if m in DELEGATED_MODEL_MARKERS:
        if m == "cli-default-unknown" and (policy["denied"] or policy["allowed_sets"]):
            return (
                "model 'cli-default-unknown' cannot prove model_restrictions compliance; "
                "use a concrete resolved model or remove the restriction policy"
            )
        return None
    if m in policy["denied"]:
        return f"model {model!r} is denied by model_restrictions"
    if policy["allowed_sets"] and not all(m in allowed for allowed in policy["allowed_sets"]):
        return f"model {model!r} is not listed in allowed_models"
    return None


M5_429_RE = re.compile(
    r"(^|[^0-9])429([^0-9]|$)|too many requests|rate.?limit|quota.?exceeded|RESOURCE_EXHAUSTED",
    re.IGNORECASE,
)
SUPERSESSION_MODES = {"same_family", "cross_family_substitution"}
PROVIDER_FAILURE_CLASSES = {
    "429_exhausted",
    "fallback_exhausted",
    "non_verdict_stdout",
    "provider_cli_error",
    "provider_unavailable",
    "operator_aborted_after_provider_failure",
}
BROAD_SUBSTITUTION_RE = re.compile(
    r"\b("
    r"blanket|permanent(?:e)?|provider[- ]?wide|future[- ]deliverable|"
    r"indefinite(?:ly)?|evergreen|until\s+further\s+notice|"
    r"all\s+dispatches|all\s+future|subsequent\s+deliverables?"
    r")\b",
    re.IGNORECASE,
)
SUBSTITUTION_AUTHORITY_ID_RE = re.compile(r"^D-[A-Z0-9][A-Z0-9-]*-[0-9]{2,}$")
PROVIDER_UNAVAILABLE_RE = re.compile(
    r"\b("
    r"502\s+(bad\s+gateway|service\s+unavailable)|"
    r"503\s+service\s+unavailable|"
    r"504\s+(gateway\s+)?timeout|"
    r"service\s+unavailable|temporarily\s+unavailable|provider\s+unavailable|"
    r"(service|provider)\s+outage|server\s+overloaded|"
    r"(request|provider|gateway)\s+tim(eout|ed\s+out)|"
    r"connection\s+refused|dns\s+(resolution\s+)?fail(ed|ure)|"
    r"network\s+(error|failure)"
    r")\b",
    re.IGNORECASE,
)
PROVIDER_FAILURE_EVIDENCE_SOURCES = {"status_page", "monitoring_dashboard", "cli_stderr"}
OPERATOR_ID_RE = re.compile(r"^[A-Za-z0-9._@-]{3,}$")
ABORT_WINDOW_SECONDS = 24 * 60 * 60
# Keep the default authority surface narrow. Forks with a different
# decision-log layout can audit and change this one tuple without hunting
# through the resolver; do not widen it implicitly from environment state.
CFS_AUTHORITY_ROOTS = ("docs/logs", "docs/decisions")
CFS_AUTHORITY_PREFIXES = tuple(f"{root}/" for root in CFS_AUTHORITY_ROOTS)
# Stable diagnostic rule ids. Keep these tokens append-only so fixtures,
# review-board harnesses, and downstream adopters can assert the rule id
# without coupling to the explanatory prose.
CFS_RULE = {
    "SUPERSEDER_ROLE": "CFS-01",
    "SUPERSEDER_FAMILY": "CFS-02",
    "SUPERSEDER_PROVIDER": "CFS-03",
    "SUPERSEDER_MODEL": "CFS-04",
    "SUPERSEDER_METHOD": "CFS-05",
    "FAILED_METHOD": "CFS-06",
    "SUBSTITUTED_FOR": "CFS-07",
    "FAILED_IDS_TYPE": "CFS-08",
    "FAILED_IDS_INCLUDE": "CFS-09",
    "BACKLINK": "CFS-10",
    "ADVERSARIAL_AUTHOR_FAMILY": "CFS-11",
    "ADVERSARIAL_PROVIDER_DISTINCT": "CFS-12",
    "EVIDENCE_CAP_KNOWN": "CFS-13",
    "EVIDENCE_CAP_BOUND": "CFS-14",
    "PROVIDER_FAILURE_CLASS": "CFS-15",
    "AUTHORITY_REQUIRED": "CFS-16",
    "AUTHORITY_PRINTABLE": "CFS-17",
    "AUTHORITY_RESOLVES": "CFS-18",
    "REASON_REQUIRED": "CFS-19",
    "REASON_PRINTABLE": "CFS-20",
    "REASON_SCOPED": "CFS-21",
    "SCOPE_SINGLE": "CFS-22",
    "BROAD_WAIVER": "CFS-23",
    "FAILED_STATUS": "CFS-24",
    "FAILED_EVIDENCE": "CFS-25",
    "EXIT_CODE_INT": "CFS-26",
    "FALLBACK_REASON_429": "CFS-27",
    "RECORDED_429": "CFS-28",
    "PROVIDER_CLI_NONZERO": "CFS-29",
    "PROVIDER_UNAVAILABLE_EVIDENCE": "CFS-30",
    "NON_VERDICT_STDOUT": "CFS-31",
    "OPERATOR_ABORT_RECORD": "CFS-32",
    "OPERATOR_ABORT_EVIDENCE": "CFS-33",
    "SUPERSEDER_RESULT_EXISTS": "CFS-34",
    "SUPERSEDER_RESULT_COMPLETED": "CFS-35",
    "EXPECTED_ARTIFACT_DISTINCT": "CFS-36",
    "REPLACEMENT_PATH_DISTINCT": "CFS-37",
}
INVISIBLE_CODEPOINTS = {
    0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF,   # zero-width + WJ + BOM
    0x00A0,                                    # non-breaking space
    0x2028, 0x2029,                            # line / paragraph sep
    0x034F, 0x180E,                            # CGJ + historical MVS
    0x200E, 0x200F, 0x202A, 0x202B, 0x202C, 0x202D, 0x202E,
    0x2061, 0x2062, 0x2063,
    *range(0xFE00, 0xFE10),                    # variation selectors
}
CONTROL_CHAR_RE = re.compile(r"[\x00-\x1f\x7f-\x9f]")


def has_429_evidence(value):
    return bool(M5_429_RE.search(str(value or "")))


def cfs_problem(rule_key, message):
    return f"[{CFS_RULE[rule_key]}] {message}"


def normalize_audit_text(value):
    text = unicodedata.normalize("NFKC", str(value or ""))
    return "".join(
        ch
        for ch in text
        if ord(ch) not in INVISIBLE_CODEPOINTS and unicodedata.category(ch) != "Cf"
    )


def has_control_char(value):
    text = str(value or "")
    return bool(CONTROL_CHAR_RE.search(text)) or any(
        ord(ch) in INVISIBLE_CODEPOINTS or unicodedata.category(ch) == "Cf"
        for ch in text
    )


def parse_execution_cli_fallback_policy(dispatch):
    """v1.10.0 Slice 5: parse + validate intent.execution_cli_fallback.

    Returns (policy_dict_or_None, list_of_problems). When the policy is
    absent or `allowed: false`, returns (None, []). When present and
    valid, returns (dict, []). When present but malformed, returns
    (None, [problems...]) so the dispatch loop emits the diagnostics
    via the existing metadata_problems channel.

    The closed enum is enforced here so downstream verifier checks can
    trust the policy shape. See
    docs/specs/v1.10.0-agy-fallback-contract-spec.md §3.
    """
    raw = dispatch.get("execution_cli_fallback")
    if raw is None:
        return None, []
    if not isinstance(raw, dict):
        return None, ["execution_cli_fallback must be a mapping"]
    problems = []
    allowed = raw.get("allowed")
    if not isinstance(allowed, bool):
        problems.append("execution_cli_fallback.allowed must be boolean")
        return None, problems
    if not allowed:
        return None, []
    clis = raw.get("allowed_clis") or []
    if not isinstance(clis, list) or not clis:
        problems.append(
            "execution_cli_fallback.allowed_clis must be a non-empty list when allowed=true"
        )
    elif any(not isinstance(c, str) for c in clis):
        problems.append(
            "execution_cli_fallback.allowed_clis entries must all be strings"
        )
    elif set(clis) - ALLOWED_FALLBACK_CLIS:
        bad = sorted(set(clis) - ALLOWED_FALLBACK_CLIS)
        problems.append(
            f"execution_cli_fallback.allowed_clis contains values outside "
            f"the v1.10.0 narrow scope {sorted(ALLOWED_FALLBACK_CLIS)!r}: {bad!r}"
        )
    codes = raw.get("allowed_reason_codes") or []
    if not isinstance(codes, list) or not codes:
        problems.append(
            "execution_cli_fallback.allowed_reason_codes must be a non-empty list when allowed=true"
        )
    elif any(not isinstance(c, str) for c in codes):
        problems.append(
            "execution_cli_fallback.allowed_reason_codes entries must all be strings"
        )
    else:
        bad_codes = sorted(set(codes) - ALLOWED_FALLBACK_REASON_CODES)
        if bad_codes:
            problems.append(
                f"execution_cli_fallback.allowed_reason_codes contains unknown codes: "
                f"{bad_codes!r}; allowed enum: {sorted(ALLOWED_FALLBACK_REASON_CODES)!r}"
            )
    if problems:
        return None, problems
    return {
        "allowed": True,
        "allowed_clis": list(clis),
        "allowed_reason_codes": list(codes),
    }, []


def broad_substitution_match(value):
    return BROAD_SUBSTITUTION_RE.search(normalize_audit_text(value))


def path_mentions_dispatch(path, failed_dispatch_id, substitute_dispatch_id):
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False
    dispatch_ids = [str(value) for value in (failed_dispatch_id, substitute_dispatch_id) if str(value or "")]
    return bool(dispatch_ids) and any(dispatch_id in text for dispatch_id in dispatch_ids)


def is_safe_repo_relative_authority_path(value, failed_dispatch_id, substitute_dispatch_id):
    raw = str(value or "").strip()
    if not raw or raw.startswith(("/", "~")):
        return False
    parts = Path(raw).parts
    if ".." in parts or raw.startswith("review-board/") or raw.startswith("."):
        return False
    if not any(raw.startswith(prefix) for prefix in CFS_AUTHORITY_PREFIXES):
        return False
    candidate = repo_root / raw
    try:
        resolved = candidate.resolve()
        resolved.relative_to(repo_root.resolve())
    except (OSError, ValueError):
        return False
    return candidate.is_file() and path_mentions_dispatch(candidate, failed_dispatch_id, substitute_dispatch_id)


def authority_id_is_recorded(value, failed_dispatch_id, substitute_dispatch_id):
    raw = str(value or "").strip()
    if not SUBSTITUTION_AUTHORITY_ID_RE.match(raw):
        return False
    search_roots = [repo_root / Path(root) for root in CFS_AUTHORITY_ROOTS]
    for root in search_roots:
        paths = [root] if root.is_file() else list(root.rglob("*.md")) if root.is_dir() else []
        for path in paths:
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
                dispatch_ids = [
                    str(value)
                    for value in (failed_dispatch_id, substitute_dispatch_id)
                    if str(value or "")
                ]
                if raw in text and dispatch_ids and any(dispatch_id in text for dispatch_id in dispatch_ids):
                    return True
            except OSError:
                continue
    return False


def substitution_authority_resolves(value, failed_dispatch_id, substitute_dispatch_id):
    raw = str(value or "").strip()
    return is_safe_repo_relative_authority_path(
        raw,
        failed_dispatch_id,
        substitute_dispatch_id,
    ) or authority_id_is_recorded(raw, failed_dispatch_id, substitute_dispatch_id)


def substitution_reason_is_scoped(value, dispatch_id):
    text = normalize_audit_text(value)
    return str(dispatch_id or "") in text


def parse_iso_datetime(value):
    raw = str(value or "").strip()
    if not raw:
        return None
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(raw)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def timestamp_within_failed_result_window(value, res):
    target = parse_iso_datetime(value)
    if target is None:
        return False
    anchors = [
        parse_iso_datetime(res.get("started_at")),
        parse_iso_datetime(res.get("ended_at")),
    ]
    anchors = [anchor for anchor in anchors if anchor is not None]
    if not anchors:
        return False
    return any(abs((target - anchor).total_seconds()) <= ABORT_WINDOW_SECONDS for anchor in anchors)


def valid_provider_evidence_url(value):
    parsed = urlparse(str(value or ""))
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def provider_unavailable_text_has_signal(value):
    return PROVIDER_UNAVAILABLE_RE.search(str(value or "")) is not None


def provider_segment(value):
    text = normalize_audit_text(value).strip().casefold()
    return text.split("-", 1)[0] if text else ""


def model_pin_provider(family, model):
    fam = provider_segment(family)
    m = normalize_audit_text(model).strip().casefold()
    if fam in {"codex", "gpt"} or m.startswith("gpt-") or re.match(r"^o[0-9]", m):
        return "openai"
    if fam == "gemini" or m.startswith("gemini-"):
        return "google"
    if fam == "claude" or m in {"opus", "sonnet", "haiku"} or m.startswith("claude-"):
        return "anthropic"
    return fam


def strict_int(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    return None


def has_recorded_429_attempt(res):
    for attempt in res.get("fallback_attempts") or []:
        if not isinstance(attempt, dict):
            continue
        if attempt.get("detected_429") is True and has_429_evidence(attempt.get("stderr_tail_200")):
            return True
    return False


def primary_attempts_for_result(res):
    return [
        attempt
        for attempt in (res.get("fallback_attempts") or [])
        if isinstance(attempt, dict) and attempt.get("mode") == "primary"
    ]


def has_provider_unavailable_evidence(res, dispatch_id):
    if strict_int(res.get("exit_code")) is None:
        return False
    for attempt in primary_attempts_for_result(res):
        if provider_unavailable_text_has_signal(attempt.get("stderr_tail_200")):
            return True
    failure_evidence = res.get("provider_failure_evidence")
    if isinstance(failure_evidence, dict):
        source = str(failure_evidence.get("source") or "").strip()
        detail = str(failure_evidence.get("detail") or "").strip()
        evidence_url = str(failure_evidence.get("evidence_url") or "").strip()
        if (
            source in PROVIDER_FAILURE_EVIDENCE_SOURCES
            and valid_provider_evidence_url(evidence_url)
            and str(dispatch_id or "") in detail
            and not has_control_char(detail)
            and provider_unavailable_text_has_signal(detail)
        ):
            return True
    return False


def has_non_verdict_stdout_evidence(res):
    if strict_int(res.get("exit_code")) != 0:
        return False
    for attempt in primary_attempts_for_result(res):
        if strict_int(attempt.get("exit_code")) == 0 and attempt.get("stdout_substantive") is False:
            return True
    return False


def has_operator_abort_record(res, dispatch_id):
    record = res.get("operator_abort_record")
    if not isinstance(record, dict):
        return False
    for field in ("aborted_by", "aborted_at", "reason"):
        value = record.get(field)
        if not isinstance(value, str) or not value.strip() or has_control_char(value):
            return False
    if not OPERATOR_ID_RE.match(record.get("aborted_by", "").strip()):
        return False
    if not timestamp_within_failed_result_window(record.get("aborted_at"), res):
        return False
    return substitution_reason_is_scoped(record.get("reason"), dispatch_id)


def has_operator_abort_provider_failure_evidence(res, dispatch_id):
    return has_recorded_429_attempt(res) or has_provider_unavailable_evidence(res, dispatch_id)


def is_known_claude_version_manager_realpath(provider, exec_path, exec_base, realpath):
    real_base = os.path.basename(realpath)
    version_re = re.compile(r"^[0-9]+([.][0-9]+){1,3}([-+][A-Za-z0-9._-]+)?$")
    if provider != "claude" or exec_base != "claude":
        return False
    if not version_re.match(real_base):
        return False
    m = re.match(r"^(/Users/[^/]+|/home/[^/]+)/\.local/bin/claude$", exec_path)
    if not m:
        return False
    expected_realpath = f"{m.group(1)}/.local/share/claude/versions/{real_base}"
    return realpath == expected_realpath


def normalized_gemini_stdout_text(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    bt = chr(96)
    text = re.sub(r"^\s*" + bt * 3 + r"[a-zA-Z0-9_+-]*\s*\n", "", text, count=1)
    text = re.sub(r"\n\s*" + bt * 3 + r"\s*$", "\n", text)
    return text


def normalized_gemini_stdout_bytes(path):
    return normalized_gemini_stdout_text(path).encode("utf-8")


def is_verdict_shaped_gemini_stdout(path):
    text = normalized_gemini_stdout_text(path)
    plain = text.strip()
    if not plain:
        return False
    low = plain.lower()
    if re.fullmatch(r"(done|complete|completed|i have completed.*|review complete[.]?)", low):
        return False
    nonempty = [line.strip() for line in plain.splitlines() if line.strip()]
    if nonempty and all(re.match(r"^(print\(|read_file\(|cat\s+)", line) for line in nonempty):
        return False
    has_frontmatter = text.lstrip().startswith("---") and re.search(r"\n---\s*\n", text)
    has_heading = bool(re.search(r"(?m)^#\s+\S", text))
    has_verdict_section = bool(re.search(r"(?mi)^##\s+Verdict\b", text))
    has_verdict_value = bool(
        re.search(r"(?mis)^##\s+Verdict\b.{0,500}\b(approve|request changes|reject|concur)\b", text)
    )
    return bool(
        has_frontmatter
        and has_heading
        and has_verdict_section
        and has_verdict_value
        and len(plain) >= 512
    )


AGY_PRINT_FILE_REFERENCE_MIN_VERSION = (1, 1, 1)
AGY_STABLE_SEMVER_RE = re.compile(
    r"(?<![0-9A-Za-z.+-])v?"
    r"(0|[1-9][0-9]*)[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)"
    r"(?:[+][0-9A-Za-z-]+(?:[.][0-9A-Za-z-]+)*)?"
    r"(?![0-9A-Za-z.+-])"
)


def agy_version_supports_print_file_reference(value):
    """Return whether a receipt records stable AGY >= 1.1.1 @file support."""
    match = AGY_STABLE_SEMVER_RE.search(str(value or ""))
    if not match:
        return False
    return tuple(int(part) for part in match.groups()) >= AGY_PRINT_FILE_REFERENCE_MIN_VERSION


def canonical_repo_path_key(path_value, rb_lexical):
    if not path_value:
        return ""
    resolved = resolve_artifact_path(bundle, str(path_value), rb_lexical).resolve()
    try:
        return str(resolved.relative_to(repo_root.resolve())).replace(os.sep, "/")
    except ValueError:
        return str(resolved)


def repo_or_bundle_prefixed_path(path_value):
    raw = str(path_value or "")
    for prefix in BUNDLE_PREFIXES:
        if raw.startswith(prefix):
            repo_candidate = repo_root / raw
            if bundle.parent.name == "frameworks" or repo_candidate.exists():
                return repo_candidate
            return bundle / raw[len(prefix):]
        if raw == prefix.rstrip("/"):
            return bundle
    if raw.startswith("frameworks/"):
        return repo_root / raw
    return None


def is_temp_or_mock_exec_path(path_value):
    raw = str(path_value or "")
    if not raw:
        return False
    if "/mock_bin/" in raw:
        return True
    try:
        resolved = Path(raw).expanduser().resolve()
    except (OSError, RuntimeError):
        candidates = [raw]
    else:
        try:
            resolved.relative_to(repo_root.resolve())
            return False
        except (OSError, RuntimeError, ValueError):
            candidates = [str(resolved), raw]
    return any(
        p.startswith("/tmp/")
        or p.startswith("/private/tmp/")
        or "/mock_bin/" in p
        for p in candidates
    )


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def agy_log_conversation_id(log_path):
    """Return a uniquely marker-bound AGY conversation id or a fail-closed reason.

    This deliberately replays only the capture-local AGY log contract. It
    never consults ``$HOME`` or a live transcript, so a committed binding can
    be verified on CI or another host. Keep the marker semantics byte-for-byte
    aligned with scripts/_lib/agy_transcript.py.
    """
    try:
        if log_path.stat().st_size > AGY_MAX_LOG_BYTES:
            return None, "log-too-large"
        log_text = log_path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return None, "log-not-utf8"
    except OSError:
        return None, "log-unreadable"
    created_ids = {match.group(1).lower() for match in AGY_CONVERSATION_RE.finditer(log_text)}
    printed_ids = {match.group(1).lower() for match in AGY_PRINT_CONVERSATION_RE.finditer(log_text)}
    if not created_ids:
        return None, "conversation-id-missing"
    if len(created_ids) != 1 or len(printed_ids) != 1:
        return None, "conversation-id-ambiguous"
    created_id = next(iter(created_ids))
    printed_id = next(iter(printed_ids))
    if created_id != printed_id:
        return None, "conversation-id-mismatch"
    return created_id, None


def repo_relative_path_or_none(path):
    try:
        return path.resolve().relative_to(repo_root.resolve()).as_posix()
    except (OSError, RuntimeError, ValueError):
        return None


def load_yaml(p):
    with open(p) as f:
        return yaml.safe_load(f) or {}


def under_invalidated(resolved_path):
    # R-26 (MIN-01, Gemini adversarial): component-based check against
    # repo-relative path so a repo cloned into a parent directory whose
    # path happens to contain "_invalidated/" does NOT false-fail every
    # artifact. The pre-fix substring match on the absolute path fired
    # on any ancestor component — e.g., a repo cloned into
    # /tmp/review-board/_invalidated/mock-clone/ made verify-all
    # systematically fail for that user. The component check only
    # fires when _invalidated/ sits inside the repo root's relative
    # path, which is the only case that actually indicates a
    # quarantined artifact.
    try:
        rel = resolved_path.relative_to(repo_root)
    except ValueError:
        # Resolved outside repo_root; the repo-boundary check is the
        # authority on that. under_invalidated reports no concern.
        return False
    return "_invalidated" in rel.parts


def resolve_artifact_path(bundle, artifact_path, rb_lexical=None):
    """Resolve an intent/result artifact_path to an absolute Path.

    Paths starting with 'frameworks/' are treated as repo-root-relative
    (bundle lives under frameworks/<bundle-name>). Paths starting with
    'review-board/' are resolved relative to bundle in the v1.3 legacy
    mode only. Absolute paths are returned as-is.

    For non-prefix non-absolute paths, the reference frame depends on
    whether a configured artifact_root is in play (M8, v1.4+):
      - Legacy mode (rb_lexical == bundle/review-board OR rb_lexical is
        None): bundle-relative (v1.3 behavior).
      - Deliverable/configured mode (rb_lexical is a different path,
        e.g. docs/.project-internal/reviews): repo-root-relative.
    Containment under rb_lexical is enforced by the caller.
    """
    legacy_rb = bundle / "review-board"
    is_legacy = (rb_lexical is None) or (Path(rb_lexical) == legacy_rb)
    prefixed = repo_or_bundle_prefixed_path(artifact_path)
    if prefixed is not None:
        return prefixed
    if artifact_path.startswith("review-board/") and is_legacy:
        return bundle / artifact_path
    p = Path(artifact_path)
    if p.is_absolute():
        return p
    return (bundle / artifact_path) if is_legacy else (repo_root / artifact_path)


def parse_verdict_frontmatter(path):
    # Return dict of frontmatter + list of evidence labels in body +
    # structural frontmatter errors. Malformed verdict metadata is a hard
    # provenance failure; callers must not silently treat it as absent.
    with open(path) as f:
        text = f.read()
    frontmatter_text = text.lstrip()
    fm = {}
    fm_errors = []
    if frontmatter_text.startswith("---"):
        end = frontmatter_text.find("\n---", 3)
        if end <= 0:
            fm_errors.append("unterminated verdict frontmatter")
        else:
            try:
                parsed = yaml.safe_load(frontmatter_text[3:end])
            except yaml.YAMLError as e:
                fm_errors.append(f"malformed verdict frontmatter: {e}")
            else:
                if parsed is None:
                    fm = {}
                elif not isinstance(parsed, dict):
                    fm_errors.append(
                        f"verdict frontmatter must be a mapping, got {type(parsed).__name__}"
                    )
                else:
                    fm = parsed
    # Body evidence label scan. F21: prior revision only matched labels
    # on lines that also contained the word "evidence" — a verdict could
    # say "I ran the test suite and cite this as direct-run support" and
    # bypass the cap entirely. Scan for each label with a boundary that
    # rejects alphanumeric/hyphen neighbors (so `some-direct-run-foo`
    # does not false-match `direct-run`). The body's stance is now:
    # labels appear only in evidence_labels_used frontmatter; any
    # in-body mention counts against the cap.
    # R-17 (#32 / Gemini ADV-06): strip fenced code blocks and inline
    # backtick spans before the scan so meta-discussion of label classes
    # (e.g., adversarial lenses that quote the F21/F24 regex or name the
    # labels they are auditing) does not false-positive. Parity with
    # dispatch-family-review.sh F24 scan.
    # R-24 (#43 / Gemini ADV-02): NFKC normalize + strip invisible /
    # zero-width characters BEFORE the backtick-strip and label regex
    # so a label like `direct\u200Brun` (zero-width space between
    # `direct-` and `run`) cannot slip past the regex's alphanumeric/
    # hyphen boundary. Without normalization the verifier ignored the
    # label while the downstream LLM consolidator read it natively as
    # the higher-tier tag. NFKC also collapses compat-decomposable
    # variants (e.g., fullwidth or compatibility-ligature letters). The
    # codepoint list covers ZWSP/ZWNJ/ZWJ/WJ/BOM, NBSP, and line/
    # paragraph separators; extend here if a new parser differential
    # surfaces.
    INVISIBLE_CODEPOINTS = {
        0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF,   # zero-width + WJ + BOM
        0x00A0,                                    # non-breaking space
        0x2028, 0x2029,                            # line / paragraph sep
    }
    def _normalize_for_scan(s):
        s = unicodedata.normalize("NFKC", s)
        return "".join(ch for ch in s if ord(ch) not in INVISIBLE_CODEPOINTS)
    scan_text = _normalize_for_scan(text)
    scan_text = re.sub(r"```[\s\S]*?```", "", scan_text)
    scan_text = re.sub(r"~~~[\s\S]*?~~~", "", scan_text)
    scan_text = re.sub(r"`[^`\n]*`", "", scan_text)
    body_labels = set()
    for line in scan_text.splitlines():
        low = line.lower()
        for label in ("direct-run", "orchestrator-preflight", "static-inspection"):
            if re.search(rf"(^|[^a-z0-9-]){re.escape(label)}([^a-z0-9-]|$)", low):
                body_labels.add(label)
    return fm, body_labels, fm_errors


# Load intent.
try:
    intent = load_yaml(intent_path)
except Exception as e:
    print(f"verify-family-dispatch: FAIL — cannot parse intent file: {e}", file=sys.stderr)
    sys.exit(1)

dispatches = intent.get("dispatches") or []
intent_by_id = {d.get("dispatch_id", ""): d for d in dispatches if d.get("dispatch_id")}
if not isinstance(dispatches, list) or not dispatches:
    print(f"verify-family-dispatch: FAIL — intent has no dispatches[]", file=sys.stderr)
    sys.exit(1)

review_board_classification_raw = intent.get("review_board_classification") or {}
review_board_classification = (
    review_board_classification_raw
    if isinstance(review_board_classification_raw, dict)
    else {}
)
audit_only_failed_raw = review_board_classification.get("audit_only_failed_dispatches") or []
if isinstance(audit_only_failed_raw, str):
    audit_only_failed_raw = [audit_only_failed_raw]
if not isinstance(audit_only_failed_raw, list) or any(
    not isinstance(item, str) or not item.strip() for item in audit_only_failed_raw
):
    print(
        "verify-family-dispatch: FAIL — review_board_classification.audit_only_failed_dispatches must be a list of dispatch_id strings",
        file=sys.stderr,
    )
    sys.exit(1)
audit_only_failed_dispatches = {item.strip() for item in audit_only_failed_raw}
if audit_only_failed_dispatches:
    if review_board_classification.get("strict_p3_certified") is not False:
        print(
            "verify-family-dispatch: FAIL — audit_only_failed_dispatches requires strict_p3_certified: false",
            file=sys.stderr,
        )
        sys.exit(1)
    if review_board_classification.get("merge_authority") != "recommendation_only":
        print(
            "verify-family-dispatch: FAIL — audit_only_failed_dispatches requires merge_authority: recommendation_only",
            file=sys.stderr,
        )
        sys.exit(1)

# Check for duplicate dispatch_ids in intent + enforce safe-basename
# character set (F18).
seen_ids = set()
dup_ids = set()
for d in dispatches:
    did = d.get("dispatch_id", "")
    if not DISPATCH_ID_RE.match(did):
        print(
            f"FAIL invalid-dispatch-id in intent: {did!r} "
            f"— must match {DISPATCH_ID_RE.pattern} (traversal-unsafe values refused; "
            f"dispatch_id is interpolated into prompt/raw filenames by the wrapper)",
            file=sys.stderr,
        )
        sys.exit(1)
    if did in seen_ids:
        dup_ids.add(did)
    seen_ids.add(did)
if dup_ids:
    for did in sorted(dup_ids):
        print(f"FAIL duplicate-dispatch-id in intent: {did}", file=sys.stderr)
    sys.exit(1)
unknown_audit_only_failed = audit_only_failed_dispatches - seen_ids
if unknown_audit_only_failed:
    for did in sorted(unknown_audit_only_failed):
        print(
            f"FAIL audit-only-failed-dispatch: unknown dispatch_id {did}",
            file=sys.stderr,
        )
    sys.exit(1)

# R-3 (P14): cross-provider model-pin check. No orchestrator may
# specify a literal model version for another provider family. The
# intent MUST declare its top-level `authoring_session_family` when
# any dispatch carries `expected_model` != "auto". A mismatch between
# the authoring session's family and any dispatch's family (for a
# literal expected_model) is a framework violation — FAIL (no phase-
# in period per framework.md § P14 + R-3).
authoring_session_family = (intent.get("authoring_session_family") or "").strip()

# F34 (v1.7.0, Issue #18): dispatch identity split. v1.7.0 intents may
# declare the deliverable author family explicitly so B8.5 can compare
# reviewer vs. true author rather than reviewer vs. orchestrator
# session. Legacy ≤v1.6.2 intents (which set only
# `authoring_session_family`) keep the existing proxy semantics for
# back-compat; a legacy proxy hit downgrades to an advisory note only
# for `advisory_only: true` intent entries and otherwise still fails.
# New v1.7.0 intents whose reviewer family overlaps the explicit
# author set fail closed.
meta_orchestrator_family = (intent.get("meta_orchestrator_family") or "").strip()
_dl_author_single = (intent.get("deliverable_author_family") or "").strip()
_dl_author_list_raw = intent.get("deliverable_author_families") or []
if isinstance(_dl_author_list_raw, str):
    _dl_author_list_raw = [_dl_author_list_raw]
if not isinstance(_dl_author_list_raw, list):
    print(
        f"FAIL identity-split: intent.deliverable_author_families must be a "
        f"list of strings (got {_dl_author_list_raw!r})",
        file=sys.stderr,
    )
    sys.exit(1)
deliverable_author_families = set()
if _dl_author_single:
    deliverable_author_families.add(_dl_author_single)
for _fam in _dl_author_list_raw:
    if not isinstance(_fam, str) or not _fam.strip():
        print(
            f"FAIL identity-split: intent.deliverable_author_families entries "
            f"must be non-empty strings (got {_fam!r})",
            file=sys.stderr,
        )
        sys.exit(1)
    deliverable_author_families.add(_fam.strip())
# When explicit author identity is present, B8.5 becomes a hard check
# against it. Otherwise the legacy authoring_session_family proxy is used.
explicit_identity_intent = bool(deliverable_author_families)


def version_at_least(raw, target):
    match = re.search(r"(\d+)\.(\d+)\.(\d+)", str(raw or ""))
    if not match:
        return False
    return tuple(int(part) for part in match.groups()) >= target


manifest_version = str(intent.get("manifest_version") or "").strip()
gemini_legacy_requires_reason = version_at_least(manifest_version, (1, 10, 1))

literal_pin_providers = {}
for d in dispatches:
    did = d.get("dispatch_id", "<unnamed>")
    fam = str(d.get("family") or "").strip().lower()
    exp_cli = str(d.get("expected_cli") or "").strip().lower()
    advisory_mode = str(d.get("advisory_mode") or "").strip()
    advisory_only = d.get("advisory_only") is True
    if fam == "opencode":
        print(
            f"FAIL family-opencode: {did} — family 'opencode' is not a review family; "
            "OpenCode is recorded as execution_cli=opencode under a real model family "
            "for advisory routes only",
            file=sys.stderr,
        )
        sys.exit(1)
    if fam == "claude-code-router":
        print(
            f"FAIL family-claude-code-router: {did} — family 'claude-code-router' is not a review family; "
            "Claude Code Router is recorded as router_substrate=claude-code-router metadata "
            "under a real model family for advisory routes only",
            file=sys.stderr,
        )
        sys.exit(1)
    if fam == "neuralwatt":
        print(
            f"FAIL family-neuralwatt: {did} — family 'neuralwatt' is not a review family; "
            "Neuralwatt is recorded as serving_provider=neuralwatt metadata under a real model family",
            file=sys.stderr,
        )
        sys.exit(1)
    opencode_attested_route = (
        fam == "glm"
        and exp_cli == "opencode"
        and not advisory_only
        and str(d.get("evidence_trust_tier") or "") == "attested-third-party"
        and str(d.get("route_attestation_profile_id") or "") == "neuralwatt-opencode-glm-5-2-v1"
    )
    if exp_cli == "opencode" and not (
        (fam in {"glm", "qwen"} and advisory_only and advisory_mode == "route")
        or opencode_attested_route
    ):
        print(
            f"FAIL opencode-advisory-route: {did} — expected_cli=opencode requires "
            "family in {glm,qwen}, advisory_only=true, and advisory_mode='route', "
            "or the named S6a attested GLM/Neuralwatt/OpenCode profile",
            file=sys.stderr,
        )
        sys.exit(1)
    exp_model = (d.get("expected_model") or "").strip()
    if exp_model and exp_model != "auto":
        provider = model_pin_provider(d.get("family"), exp_model)
        literal_pin_providers.setdefault(provider, []).append(d.get("dispatch_id", "<unnamed>"))
if len(literal_pin_providers) > 1:
    details = ", ".join(f"{provider}: {ids}" for provider, ids in sorted(literal_pin_providers.items()))
    print(
        "FAIL p14-model-pin-mixed-bundle: literal expected_model pins span "
        f"multiple providers ({details}). Split provider-specific dispatch "
        "bundles, or use expected_model: auto for cross-provider entries.",
        file=sys.stderr,
    )
    sys.exit(1)

for d in dispatches:
    did = d.get("dispatch_id", "<unnamed>")
    exp_model = (d.get("expected_model") or "").strip()
    fam = (d.get("family") or "").strip()
    model_policy, model_policy_problems = merge_model_restrictions(intent, d, fam)
    if model_policy_problems:
        print(
            f"FAIL model-restrictions: {did} — " + "; ".join(model_policy_problems),
            file=sys.stderr,
        )
        sys.exit(1)
    exp_model_policy_problem = model_restriction_problem(exp_model, model_policy)
    if exp_model_policy_problem:
        print(
            f"FAIL model-restrictions: {did} — expected_model {exp_model_policy_problem}",
            file=sys.stderr,
        )
        sys.exit(1)
    fallback_models = d.get("fallback_models") or []
    if not isinstance(fallback_models, list):
        print(
            f"FAIL p14-fallback-model: {did} — fallback_models must be a list",
            file=sys.stderr,
        )
        sys.exit(1)
    for fallback_model in fallback_models:
        if not isinstance(fallback_model, str) or not fallback_model.strip():
            print(
                f"FAIL p14-fallback-model: {did} — fallback_models entries must be non-empty strings",
                file=sys.stderr,
            )
            sys.exit(1)
        if not same_family_model(fam, fallback_model):
            print(
                f"FAIL p14-fallback-model: {did} — fallback_models entry "
                f"{fallback_model!r} is not in dispatch family {fam!r}; "
                f"cross-family substitution requires a separate intent entry",
                file=sys.stderr,
            )
            sys.exit(1)
        fallback_policy_problem = model_restriction_problem(fallback_model, model_policy)
        if fallback_policy_problem:
            print(
                f"FAIL model-restrictions: {did} — fallback_models entry "
                f"{fallback_policy_problem}",
                file=sys.stderr,
            )
            sys.exit(1)
    if not exp_model:
        print(
            f"FAIL intent-parse: {did} — missing expected_model "
            f"(use 'auto' to delegate selection to the target CLI per P14)",
            file=sys.stderr,
        )
        sys.exit(1)
    if exp_model == "auto":
        continue  # delegation is always safe under P14
    p14_opencode_advisory_route = (
        fam in {"glm", "qwen"}
        and str(d.get("expected_cli") or "").lower() == "opencode"
        and d.get("advisory_only") is True
        and str(d.get("advisory_mode") or "") == "route"
    )
    p14_opencode_attested_route = (
        fam == "glm"
        and str(d.get("expected_cli") or "").lower() == "opencode"
        and d.get("advisory_only") is not True
        and str(d.get("evidence_trust_tier") or "") == "attested-third-party"
        and str(d.get("route_attestation_profile_id") or "") == "neuralwatt-opencode-glm-5-2-v1"
    )
    p14_ccr_advisory_route = (
        str(fam or "").lower() == "glm"
        and str(d.get("expected_cli") or "").lower() == "claude"
        and d.get("advisory_only") is True
        and str(d.get("advisory_mode") or "") == "route"
        and str(d.get("router_substrate") or "").strip().lower() == "claude-code-router"
    )
    if p14_opencode_advisory_route:
        # S3 OpenCode routes are operator-owned tooling metadata, not an
        # orchestrator-authored cross-provider model selection. The stricter
        # route tuple is validated later in this verifier.
        if not same_family_model(fam, exp_model):
            print(
                f"FAIL p14-model-pin: {did} — OpenCode advisory route "
                f"expected_model={exp_model!r} is not in {fam.upper()} lineage",
                file=sys.stderr,
            )
            sys.exit(1)
        continue
    if p14_opencode_attested_route:
        # S6a admits exactly one named third-party route profile. It remains
        # family/cardinality-derived from GLM, never from Neuralwatt/OpenCode.
        if exp_model != "glm-5.2":
            print(
                f"FAIL p14-model-pin: {did} — S6a attested OpenCode route "
                "requires expected_model='glm-5.2'",
                file=sys.stderr,
            )
            sys.exit(1)
        continue
    if p14_ccr_advisory_route:
        # S5 CCR routes are operator-owned lower-trust router metadata, not an
        # orchestrator-authored cross-provider model selection. The stricter
        # route tuple is validated later in this verifier.
        if not same_family_model(fam, exp_model):
            print(
                f"FAIL p14-model-pin: {did} — Claude Code Router advisory route "
                f"expected_model={exp_model!r} is not in {fam.upper()} lineage",
                file=sys.stderr,
            )
            sys.exit(1)
        continue
    # Literal expected_model. Require authoring_session_family, except
    # infer gpt when the entry itself is family:gpt with a gpt-* model.
    effective_authoring_session_family = authoring_session_family
    if not effective_authoring_session_family and fam == "gpt" and exp_model.lower().startswith("gpt-"):
        effective_authoring_session_family = "gpt"
    if not effective_authoring_session_family:
        print(
            f"FAIL p14-model-pin: {did} — expected_model={exp_model!r} is a "
            f"literal but intent lacks top-level `authoring_session_family`. "
            f"Under P14 (R-3), literal model pins require explicit "
            f"orchestrator-family attestation at the intent level. "
            f"Set `authoring_session_family: <claude|codex|gemini|gpt>` at "
            f"the intent's top level, pass `--orchestrator-family gpt` when "
            f"authoring GPT dispatch bundles, or switch expected_model to "
            f"'auto' to delegate selection to the target CLI.",
            file=sys.stderr,
        )
        sys.exit(1)
    # P14 (R-3): the orchestrator may not specify model versions for
    # another provider family. The check is at the PROVIDER level
    # (the binary that runs), not the variant level (claude-opus vs
    # claude-sonnet share provider 'claude' and may self-select
    # models per P14's same-family carve-out).
    fam_provider = provider_segment(fam)
    auth_provider = provider_segment(effective_authoring_session_family)
    if fam_provider != auth_provider:
        print(
            f"FAIL p14-model-pin: {did} — family={fam!r} (provider {fam_provider!r}) "
            f"with literal expected_model={exp_model!r}, but intent "
            f"authoring_session_family={effective_authoring_session_family!r} "
            f"(provider {auth_provider!r}). Framework P14 (R-3): the "
            f"orchestrator may not specify model versions for another "
            f"provider. Use `expected_model: auto` (wrapper delegates to "
            f"the target CLI) or re-author this intent from a same-provider "
            f"orchestrator session.",
            file=sys.stderr,
        )
        sys.exit(1)

# Fail-fast: every intent.expected_artifact MUST resolve under the
# configured artifact root AND no component of the lexical path may
# be a symlink. F25 only checked the leaf, which misses parent-
# component symlinks like `<root>/alias -> .` that redirect writes
# without making the leaf itself a symlink. F26 walks every component.
#
# M8 (v1.4+): read optional top-level `artifact_root:` from intent.
# When declared, it's a repo-relative path; containment under it
# replaces the v1.3 bundle/review-board default.
_intent_artifact_root = (intent.get("artifact_root") or "").strip().rstrip("/")
if _intent_artifact_root:
    if os.path.isabs(_intent_artifact_root):
        print(
            f"verify-family-dispatch: FAIL intent.artifact_root must be "
            f"repo-relative, got absolute: {_intent_artifact_root!r}",
            file=sys.stderr,
        )
        sys.exit(1)
    # M8 (1.1-fix): reject values that resolve OUTSIDE the repo root.
    # A value like '../outside' or '../../tmp/evil' would otherwise
    # relocate the trusted F19/F23 boundary to an arbitrary filesystem
    # location, defeating the overwrite-containment guarantee. .resolve()
    # is filesystem-aware (follows symlinks), so an in-repo symlink
    # pointing outside is also caught. Both sides resolved so /var vs
    # /private/var on macOS compares cleanly.
    _candidate_path = repo_or_bundle_prefixed_path(_intent_artifact_root) or (repo_root / _intent_artifact_root)
    _candidate = _candidate_path.resolve()
    try:
        _candidate.relative_to(repo_root.resolve())
    except ValueError:
        print(
            f"verify-family-dispatch: FAIL intent.artifact_root "
            f"{_intent_artifact_root!r} resolves outside repo root "
            f"{repo_root!s}: {_candidate!s} "
            f"(values like '../outside' or in-repo symlinks pointing "
            f"outside the repo are rejected; artifact_root must stay "
            f"inside the repo boundary)",
            file=sys.stderr,
        )
        sys.exit(1)
    rb_lexical = _candidate_path
else:
    rb_lexical = bundle / "review-board"
review_board_root = rb_lexical.resolve()


def first_symlink_component(lexical, rb):
    """Return the first path (lexical) along rb → leaf that is a symlink,
    or None. rb itself included so a symlinked review-board/ trips the gate."""
    if os.path.islink(str(rb)):
        return rb
    try:
        rel_parts = lexical.relative_to(rb).parts
    except ValueError:
        return None  # lexical not under rb; boundary check will handle it
    cur = rb
    for part in rel_parts:
        cur = cur / part
        if os.path.islink(str(cur)):
            return cur
    return None


for d in dispatches:
    exp_artifact = d.get("expected_artifact", "")
    if not exp_artifact:
        print(f"FAIL intent-parse: {d.get('dispatch_id', '<unnamed>')} — missing expected_artifact", file=sys.stderr)
        sys.exit(1)
    lexical = resolve_artifact_path(bundle, exp_artifact, rb_lexical)
    sym = first_symlink_component(lexical, rb_lexical)
    if sym is not None:
        print(
            f"FAIL intent-parse: {d.get('dispatch_id', '<unnamed>')} — "
            f"expected_artifact {exp_artifact!r} traverses a symlink at {sym} → {sym.resolve()}",
            file=sys.stderr,
        )
        sys.exit(1)
    resolved = lexical.resolve()
    try:
        resolved.relative_to(review_board_root)
    except ValueError:
        print(
            f"FAIL intent-parse: {d.get('dispatch_id', '<unnamed>')} — "
            f"expected_artifact {exp_artifact!r} resolves outside {review_board_root}: {resolved}",
            file=sys.stderr,
        )
        sys.exit(1)

# Load result (may not exist yet in allow-pending mode).
results_by_id = {}
result_loaded = False
if os.path.isfile(result_path):
    try:
        result = load_yaml(result_path)
        result_loaded = True
    except Exception as e:
        print(f"verify-family-dispatch: FAIL — cannot parse result file: {e}", file=sys.stderr)
        sys.exit(1)
    raw_result_rows = [r for r in (result.get("results") or []) if isinstance(r, dict)]
    results_grouped = {}
    seen_result_keys = set()
    result_shape_failures = []
    for r in raw_result_rows:
        rid = r.get("dispatch_id", "")
        if not DISPATCH_ID_RE.match(rid):
            print(
                f"FAIL invalid-dispatch-id in result: {rid!r} "
                f"— must match {DISPATCH_ID_RE.pattern}",
                file=sys.stderr,
            )
            sys.exit(1)
        raw_capture_id = r.get("capture_id")
        if raw_capture_id is not None and not isinstance(raw_capture_id, str):
            print(
                f"FAIL invalid-capture-id in result: {raw_capture_id!r} "
                "— capture_id must be a string",
                file=sys.stderr,
            )
            sys.exit(1)
        capture_id = (raw_capture_id or "").strip()
        if capture_id and not CAPTURE_ID_RE.match(capture_id):
            print(
                f"FAIL invalid-capture-id in result: {capture_id!r} "
                f"— must match {CAPTURE_ID_RE.pattern}",
                file=sys.stderr,
            )
            sys.exit(1)
        # Legacy rows omit capture_id; treat that as capture_id=dispatch_id
        # so mixed old/new histories cannot create two logical captures
        # for the same execution identity.
        effective_capture_id = capture_id or rid
        row_key = (rid, effective_capture_id)
        if row_key in seen_result_keys:
            label = f"{rid} capture_id={capture_id!r}" if capture_id else rid
            print(f"FAIL duplicate-dispatch-result-capture: {label}", file=sys.stderr)
            sys.exit(1)
        seen_result_keys.add(row_key)
        results_grouped.setdefault(rid, []).append(r)
    # Orphan detection: every result.dispatch_id must exist in intent.
    for rid in results_grouped:
        if rid not in seen_ids:
            print(f"FAIL orphan-result: dispatch_id '{rid}' not in intent", file=sys.stderr)
            sys.exit(1)
    def _effective_capture_id(row, rid):
        capture = row.get("capture_id")
        return capture.strip() if isinstance(capture, str) and capture.strip() else rid

    def _optional_capture_ref(row, field):
        raw = row.get(field)
        if raw is None:
            return ""
        if not isinstance(raw, str) or not raw.strip():
            return None
        return raw.strip()

    def _result_round(row):
        raw = row.get("round")
        if raw is None:
            return 1
        try:
            return int(raw)
        except (TypeError, ValueError):
            return None

    for rid, rows in results_grouped.items():
        capture_to_row = {_effective_capture_id(r, rid): r for r in rows}
        active_rows = [r for r in rows if not r.get("superseded_by_capture_id")]
        for r in rows:
            source_capture = _effective_capture_id(r, rid)
            source_round = _result_round(r)
            if source_round is None:
                result_shape_failures.append(
                    f"dispatch-id {rid!r} capture {source_capture!r} has invalid round={r.get('round')!r}"
                )

            target_capture = _optional_capture_ref(r, "superseded_by_capture_id")
            if target_capture is None:
                result_shape_failures.append(
                    f"dispatch-id {rid!r} capture {source_capture!r} has empty/non-string superseded_by_capture_id"
                )
            elif target_capture:
                if not CAPTURE_ID_RE.match(target_capture):
                    result_shape_failures.append(
                        f"dispatch-id {rid!r} capture {source_capture!r} has invalid superseded_by_capture_id={target_capture!r}"
                    )
                if target_capture == source_capture:
                    result_shape_failures.append(
                        f"dispatch-id {rid!r} capture {source_capture!r} supersedes itself"
                    )
                target_row = capture_to_row.get(target_capture)
                if target_row is None:
                    result_shape_failures.append(
                        f"dispatch-id {rid!r} capture {source_capture!r} superseded_by_capture_id={target_capture!r} has no target row"
                    )
                else:
                    target_round = _result_round(target_row)
                    if source_round is not None and target_round is not None and target_round < source_round:
                        result_shape_failures.append(
                            f"dispatch-id {rid!r} capture {source_capture!r} round={source_round} "
                            f"targets lower-round capture {target_capture!r} round={target_round}"
                        )
                    supersedes = target_row.get("supersedes_capture_ids")
                    if not isinstance(supersedes, list) or source_capture not in supersedes:
                        result_shape_failures.append(
                            f"dispatch-id {rid!r} capture {source_capture!r} target {target_capture!r} "
                            "does not back-link via supersedes_capture_ids"
                        )
                for required in ("supersession_reason", "superseded_at"):
                    value = r.get(required)
                    if not isinstance(value, str) or not value.strip():
                        result_shape_failures.append(
                            f"dispatch-id {rid!r} capture {source_capture!r} missing {required}"
                        )

            supersedes = r.get("supersedes_capture_ids")
            if supersedes is not None:
                if not isinstance(supersedes, list) or not all(isinstance(x, str) and x.strip() for x in supersedes):
                    result_shape_failures.append(
                        f"dispatch-id {rid!r} capture {source_capture!r} supersedes_capture_ids must be a list of non-empty strings"
                    )
                else:
                    for old_capture in supersedes:
                        if old_capture == source_capture:
                            result_shape_failures.append(
                                f"dispatch-id {rid!r} capture {source_capture!r} lists itself in supersedes_capture_ids"
                            )
                            continue
                        old_row = capture_to_row.get(old_capture)
                        if old_row is None:
                            result_shape_failures.append(
                                f"dispatch-id {rid!r} capture {source_capture!r} supersedes missing capture {old_capture!r}"
                            )
                            continue
                        backlink = _optional_capture_ref(old_row, "superseded_by_capture_id")
                        if backlink != source_capture:
                            result_shape_failures.append(
                                f"dispatch-id {rid!r} capture {source_capture!r} supersedes {old_capture!r} "
                                f"but old.superseded_by_capture_id={backlink!r}"
                            )

        for start_capture in list(capture_to_row):
            seen_chain = set()
            cur_capture = start_capture
            while cur_capture:
                if cur_capture in seen_chain:
                    result_shape_failures.append(
                        f"dispatch-id {rid!r} supersession cycle from {start_capture!r} loops at {cur_capture!r}"
                    )
                    break
                seen_chain.add(cur_capture)
                cur_row = capture_to_row.get(cur_capture)
                if cur_row is None:
                    break
                next_capture = _optional_capture_ref(cur_row, "superseded_by_capture_id")
                cur_capture = next_capture if isinstance(next_capture, str) else ""

        if len(rows) > 1:
            missing_capture = [
                r for r in rows
                if not str(r.get("capture_id") or "").strip()
                and not r.get("superseded_by_capture_id")
            ]
            if missing_capture:
                result_shape_failures.append(
                    f"duplicate-dispatch-id {rid!r} contains active legacy rows without capture_id; "
                    "run scripts/llm-dev repair-redispatch --issue-ref <ref> --freeze-new-captures or split the rows"
                )
            if len(active_rows) != 1:
                result_shape_failures.append(
                    f"duplicate-dispatch-id {rid!r} has {len(active_rows)} active result rows; "
                    "older captures must carry superseded_by_capture_id"
                )
        if active_rows:
            results_by_id[rid] = active_rows[-1]
        else:
            results_by_id[rid] = rows[-1]
    if result_shape_failures:
        for failure in result_shape_failures:
            print(f"FAIL result-supersession: {failure}", file=sys.stderr)
        sys.exit(1)

# Per-dispatch checks.
fail_count = 0
info_count = 0
print(f"=== verify-family-dispatch ({mode}) ===")
print(f"Intent:  {intent_path} ({len(dispatches)} dispatches)")
completed = sum(1 for d in dispatches if results_by_id.get(d.get('dispatch_id', ''), {}).get('status') == 'completed')
pending = len(dispatches) - completed
print(f"Result:  {result_path if result_loaded else '(not present yet)'} ({completed} completed, {pending} pending)")

for d in dispatches:
    did = d.get("dispatch_id", "<unnamed>")
    fam = d.get("family", "")
    role = d.get("role", "")
    exp_provider = d.get("expected_provider", "")
    exp_cli = d.get("expected_cli", "")
    exp_model = d.get("expected_model", "")
    exp_artifact = d.get("expected_artifact", "")
    intent_cap = d.get("evidence_cap", None)
    intent_status = d.get("status", "")
    intent_dispatch_method = d.get("dispatch_method", "external-cli")
    advisory_only = d.get("advisory_only") is True
    advisory_mode = str(d.get("advisory_mode") or "").strip()
    opencode_advisory_route_intent = (
        advisory_only
        and advisory_mode == "route"
        and str(fam or "").lower() in {"glm", "qwen"}
        and str(exp_cli or "").lower() == "opencode"
    )
    opencode_attested_route_intent = (
        not advisory_only
        and str(fam or "").lower() == "glm"
        and str(exp_cli or "").lower() == "opencode"
        and str(d.get("evidence_trust_tier") or "") == "attested-third-party"
        and str(d.get("route_attestation_profile_id") or "") == "neuralwatt-opencode-glm-5-2-v1"
    )
    opencode_route_intent = opencode_advisory_route_intent or opencode_attested_route_intent
    ccr_advisory_route_intent = (
        advisory_only
        and advisory_mode == "route"
        and str(fam or "").lower() == "glm"
        and str(exp_cli or "").lower() == "claude"
        and str(d.get("router_substrate") or "").strip().lower() == "claude-code-router"
    )
    opencode_base_url_env_intent = ""
    opencode_api_key_env_intent = ""
    advisory_reason = str(d.get("advisory_reason") or "").strip()
    superseded_by = str(d.get("superseded_by_dispatch_id") or "").strip()
    supersession_mode = str(d.get("supersession_mode") or "same_family").strip()
    provider_failure_class = str(d.get("provider_failure_class") or "").strip()
    substitution_authority_raw = d.get("substitution_authority")
    substitution_reason_raw = d.get("substitution_reason")
    substitution_authority = str(substitution_authority_raw or "").strip()
    substitution_reason = str(substitution_reason_raw or "").strip()
    substitution_scope = str(d.get("substitution_scope") or "").strip()
    advisory_notes = []

    res = results_by_id.get(did)
    metadata_problems = []
    legacy_reason = str(d.get("legacy_execution_cli_override_reason") or "").strip()
    if gemini_legacy_requires_reason and fam == "gemini":
        if not exp_cli:
            metadata_problems.append(
                "legacy-gemini-without-override: manifest_version >= 1.10.1 "
                "Gemini dispatches must declare expected_cli: agy; direct "
                "Gemini CLI requires expected_cli: gemini plus "
                "legacy_execution_cli_override_reason"
            )
        elif exp_cli == "gemini" and not legacy_reason:
            metadata_problems.append(
                "legacy-gemini-without-override: expected_cli: gemini under "
                "manifest_version >= 1.10.1 requires non-empty "
                "legacy_execution_cli_override_reason"
            )
    model_policy, model_policy_problems = merge_model_restrictions(intent, d, fam)
    metadata_problems.extend(f"model_restrictions: {p}" for p in model_policy_problems)
    # v1.10.0 Slice 5: parse + validate the AGY -> Gemini intent
    # fallback policy. Shape errors surface as metadata_problems so
    # malformed intents fail early; valid absent policies preserve
    # pre-Slice-5 exact-check semantics on the cross-check below.
    fallback_policy, fallback_policy_problems = parse_execution_cli_fallback_policy(d)
    metadata_problems.extend(
        f"execution_cli_fallback: {p}" for p in fallback_policy_problems
    )
    if advisory_mode == "route" and not advisory_only:
        metadata_problems.append("advisory_mode='route' requires advisory_only=true")
    if opencode_route_intent:
        opencode_intent = d.get("opencode") or {}
        if not isinstance(opencode_intent, dict):
            opencode_intent = {}
        opencode_model_ref_intent = (
            d.get("opencode_model_ref")
            or d.get("route_model_ref")
            or opencode_intent.get("model_ref")
            or ""
        )
        opencode_provider_id_intent = (
            d.get("opencode_provider_id")
            or opencode_intent.get("provider_id")
            or (str(opencode_model_ref_intent).split("/", 1)[0] if "/" in str(opencode_model_ref_intent) else "")
        )
        opencode_base_url_env_intent = (
            d.get("opencode_base_url_env")
            or opencode_intent.get("base_url_env")
            or ""
        )
        opencode_api_key_env_intent = (
            d.get("opencode_api_key_env")
            or opencode_intent.get("api_key_env")
            or ""
        )
        opencode_endpoint_label_intent = (
            d.get("endpoint_origin_label")
            or opencode_intent.get("endpoint_origin_label")
            or ""
        )
        if opencode_advisory_route_intent and not advisory_reason:
            metadata_problems.append("OpenCode advisory route requires advisory_reason")
        if opencode_attested_route_intent:
            if advisory_mode:
                metadata_problems.append("S6a attested OpenCode route must not use advisory_mode")
            if exp_model != "glm-5.2":
                metadata_problems.append("S6a attested OpenCode route requires expected_model=glm-5.2")
        if str(d.get("serving_provider") or "").strip() == "":
            metadata_problems.append("OpenCode route requires serving_provider")
        if d.get("wire_protocol") != "openai-compatible":
            metadata_problems.append("OpenCode route requires wire_protocol: openai-compatible")
        expected_trust_tier = "attested-third-party" if opencode_attested_route_intent else "self-asserted-router"
        if d.get("evidence_trust_tier") != expected_trust_tier:
            metadata_problems.append(f"OpenCode route requires evidence_trust_tier: {expected_trust_tier}")
        if opencode_attested_route_intent and str(d.get("route_attestation_profile_id") or "") != "neuralwatt-opencode-glm-5-2-v1":
            metadata_problems.append("S6a attested OpenCode route requires route_attestation_profile_id=neuralwatt-opencode-glm-5-2-v1")
        if str(exp_provider or "").lower() == "opencode":
            metadata_problems.append("OpenCode advisory route expected_provider must be the model family/provider, not opencode")
        if str(exp_provider or "").lower() == "neuralwatt":
            metadata_problems.append("OpenCode advisory route expected_provider must be the model family/provider, not neuralwatt")
        if str(fam or "").lower() == "qwen":
            if str(d.get("serving_provider") or "").lower() != "neuralwatt":
                metadata_problems.append("family=qwen OpenCode advisory route requires serving_provider=neuralwatt")
            if str(opencode_provider_id_intent or "").lower() != "neuralwatt":
                metadata_problems.append("family=qwen OpenCode advisory route requires opencode_provider_id=neuralwatt")
            if opencode_base_url_env_intent != "NEURALWATT_BASE_URL":
                metadata_problems.append("family=qwen OpenCode advisory route requires opencode_base_url_env=NEURALWATT_BASE_URL")
            if opencode_api_key_env_intent != "NEURALWATT_API_KEY":
                metadata_problems.append("family=qwen OpenCode advisory route requires opencode_api_key_env=NEURALWATT_API_KEY")
        glm_neuralwatt_intent = str(fam or "").lower() == "glm" and (
            str(d.get("serving_provider") or "").strip().lower() == "neuralwatt"
            or str(opencode_provider_id_intent or "").strip().lower() == "neuralwatt"
            or str(opencode_base_url_env_intent or "").strip() == "NEURALWATT_BASE_URL"
            or str(opencode_api_key_env_intent or "").strip() == "NEURALWATT_API_KEY"
            or str(opencode_endpoint_label_intent or "").strip().lower() == "neuralwatt"
        )
        if glm_neuralwatt_intent:
            if str(d.get("serving_provider") or "").lower() != "neuralwatt":
                metadata_problems.append("family=glm Neuralwatt OpenCode route requires serving_provider=neuralwatt")
            if str(opencode_provider_id_intent or "").lower() != "neuralwatt":
                metadata_problems.append("family=glm Neuralwatt OpenCode route requires opencode_provider_id=neuralwatt")
            if opencode_base_url_env_intent != "NEURALWATT_BASE_URL":
                metadata_problems.append("family=glm Neuralwatt OpenCode route requires opencode_base_url_env=NEURALWATT_BASE_URL")
            if opencode_api_key_env_intent != "NEURALWATT_API_KEY":
                metadata_problems.append("family=glm Neuralwatt OpenCode route requires opencode_api_key_env=NEURALWATT_API_KEY")
            if str(opencode_endpoint_label_intent or "").lower() != "neuralwatt":
                metadata_problems.append("family=glm Neuralwatt OpenCode route requires endpoint_origin_label=neuralwatt")
        if opencode_attested_route_intent and not glm_neuralwatt_intent:
            metadata_problems.append("S6a attested OpenCode route must match the GLM/Neuralwatt/OpenCode profile tuple")
        if opencode_advisory_route_intent and superseded_by:
            metadata_problems.append("OpenCode advisory route must not use superseded_by_dispatch_id; it is non-gating route evidence")
    elif ccr_advisory_route_intent:
        if not advisory_reason:
            metadata_problems.append("Claude Code Router advisory route requires advisory_reason")
        if str(d.get("serving_provider") or "").strip().lower() != "zai":
            metadata_problems.append("Claude Code Router advisory route requires serving_provider=zai")
        if str(d.get("wire_protocol") or "") != "anthropic-compatible":
            metadata_problems.append("Claude Code Router advisory route requires wire_protocol: anthropic-compatible")
        if str(d.get("evidence_trust_tier") or "") != "self-asserted-router":
            metadata_problems.append("Claude Code Router advisory route requires evidence_trust_tier: self-asserted-router")
        if str(exp_provider or "").lower() == "claude-code-router":
            metadata_problems.append("Claude Code Router advisory route expected_provider must be the model family/provider, not claude-code-router")
        if str(exp_provider or "").lower() == "claude":
            metadata_problems.append("Claude Code Router advisory route expected_provider must be the model family/provider, not claude")
        if str(d.get("endpoint_origin_label") or "").strip() == "":
            metadata_problems.append("Claude Code Router advisory route requires endpoint_origin_label")
        if superseded_by:
            metadata_problems.append("Claude Code Router advisory route must not use superseded_by_dispatch_id; it is non-gating route evidence")
    elif advisory_mode == "route":
        metadata_problems.append(
            "advisory_mode='route' is currently accepted only for family in {glm,qwen} with expected_cli=opencode or family=glm with expected_cli=claude and router_substrate=claude-code-router"
        )
    if advisory_only and advisory_mode != "route":
        if supersession_mode not in SUPERSESSION_MODES:
            metadata_problems.append(
                f"supersession_mode={supersession_mode!r} is not one of {sorted(SUPERSESSION_MODES)!r}"
            )
        if not advisory_reason:
            metadata_problems.append("advisory_only=true requires advisory_reason")
        if not superseded_by:
            metadata_problems.append("advisory_only=true requires superseded_by_dispatch_id")
        elif superseded_by == did:
            metadata_problems.append("superseded_by_dispatch_id must not point at the advisory dispatch itself")
        else:
            superseding_intent = intent_by_id.get(superseded_by)
            superseding_result = results_by_id.get(superseded_by)
            if superseding_intent is None:
                metadata_problems.append(
                    f"superseded_by_dispatch_id {superseded_by!r} has no matching intent entry"
                )
            elif superseding_intent.get("advisory_only") is True:
                metadata_problems.append(
                    f"superseded_by_dispatch_id {superseded_by!r} points at another advisory-only entry"
                )
            else:
                if supersession_mode == "same_family":
                    for relation_field in (
                        "family",
                        "role",
                        "expected_provider",
                        "expected_cli",
                        "expected_model",
                        "evidence_cap",
                        "dispatch_method",
                    ):
                        if superseding_intent.get(relation_field) != d.get(relation_field):
                            metadata_problems.append(
                                f"superseded_by_dispatch_id {superseded_by!r} "
                                f"{relation_field}={superseding_intent.get(relation_field)!r} "
                                f"!= advisory {relation_field}={d.get(relation_field)!r}"
                            )
                elif supersession_mode == "cross_family_substitution":
                    if superseding_intent.get("role") != role:
                        metadata_problems.append(
                            cfs_problem(
                                "SUPERSEDER_ROLE",
                                f"cross_family_substitution superseder {superseded_by!r} "
                                f"role={superseding_intent.get('role')!r} != failed role={role!r}",
                            )
                        )
                    if superseding_intent.get("family") == fam:
                        metadata_problems.append(
                            cfs_problem(
                                "SUPERSEDER_FAMILY",
                                f"cross_family_substitution superseder {superseded_by!r} "
                                f"must change family from failed family {fam!r}",
                            )
                        )
                    if provider_segment(superseding_intent.get("expected_provider")) == provider_segment(exp_provider):
                        metadata_problems.append(
                            cfs_problem(
                                "SUPERSEDER_PROVIDER",
                                f"cross_family_substitution superseder {superseded_by!r} "
                                f"expected_provider={superseding_intent.get('expected_provider')!r} "
                                f"does not differ from failed expected_provider={exp_provider!r}",
                            )
                        )
                    if superseding_intent.get("expected_model") != "auto":
                        metadata_problems.append(
                            cfs_problem(
                                "SUPERSEDER_MODEL",
                                f"cross_family_substitution superseder {superseded_by!r} "
                                f"expected_model={superseding_intent.get('expected_model')!r}, expected 'auto'",
                            )
                        )
                    if superseding_intent.get("dispatch_method", "external-cli") != "external-cli":
                        metadata_problems.append(
                            cfs_problem(
                                "SUPERSEDER_METHOD",
                                f"cross_family_substitution superseder {superseded_by!r} "
                                "must be wrapper-dispatched external-cli",
                            )
                        )
                    if intent_dispatch_method != "external-cli":
                        metadata_problems.append(
                            cfs_problem(
                                "FAILED_METHOD",
                                "cross_family_substitution failed dispatch must be an external-cli wrapper attempt",
                            )
                        )
                    substituted_for = superseding_intent.get("substituted_for_dispatch_id")
                    failed_ids_raw = superseding_intent.get("failed_dispatch_ids")
                    failed_ids = failed_ids_raw or []
                    if substituted_for not in (None, "", did):
                        metadata_problems.append(
                            cfs_problem(
                                "SUBSTITUTED_FOR",
                                f"cross_family_substitution superseder {superseded_by!r} "
                                f"substituted_for_dispatch_id={substituted_for!r} "
                                f"!= failed dispatch {did!r}",
                            )
                        )
                    if failed_ids_raw is not None and not isinstance(failed_ids_raw, list):
                        metadata_problems.append(
                            cfs_problem(
                                "FAILED_IDS_TYPE",
                                f"cross_family_substitution superseder {superseded_by!r} "
                                f"failed_dispatch_ids must be a list, got {type(failed_ids_raw).__name__}",
                            )
                        )
                        failed_ids = []
                    elif failed_ids_raw is not None and did not in failed_ids:
                        metadata_problems.append(
                            cfs_problem(
                                "FAILED_IDS_INCLUDE",
                                f"cross_family_substitution superseder {superseded_by!r} "
                                f"failed_dispatch_ids={failed_ids!r} does not include failed dispatch {did!r}",
                            )
                        )
                    if substituted_for != did and did not in failed_ids:
                        metadata_problems.append(
                            cfs_problem(
                                "BACKLINK",
                                f"cross_family_substitution superseder {superseded_by!r} must carry "
                                f"substituted_for_dispatch_id={did!r} or failed_dispatch_ids including {did!r}",
                            )
                        )
                    if (
                        role == "adversarial"
                        and not authoring_session_family
                    ):
                        metadata_problems.append(
                            cfs_problem(
                                "ADVERSARIAL_AUTHOR_FAMILY",
                                f"cross_family_substitution superseder {superseded_by!r} requires "
                                "top-level authoring_session_family for adversarial substitutions",
                            )
                        )
                    if (
                        role == "adversarial"
                        and authoring_session_family
                        and provider_segment(superseding_intent.get("expected_provider"))
                        == provider_segment(authoring_session_family)
                    ):
                        metadata_problems.append(
                            cfs_problem(
                                "ADVERSARIAL_PROVIDER_DISTINCT",
                                f"cross_family_substitution superseder {superseded_by!r} "
                                f"provider {superseding_intent.get('expected_provider')!r} violates "
                                f"the adversarial provider-distinct invariant for authoring_session_family "
                                f"{authoring_session_family!r}",
                            )
                        )
                    failed_cap_rank = cap_rank.get(d.get("evidence_cap"), -1)
                    substitute_cap_rank = cap_rank.get(superseding_intent.get("evidence_cap"), -1)
                    if failed_cap_rank < 0 or substitute_cap_rank < 0:
                        metadata_problems.append(
                            cfs_problem(
                                "EVIDENCE_CAP_KNOWN",
                                f"cross_family_substitution superseder {superseded_by!r} "
                                f"uses unknown evidence cap relation "
                                f"failed={d.get('evidence_cap')!r}, substitute={superseding_intent.get('evidence_cap')!r}",
                            )
                        )
                    elif substitute_cap_rank > failed_cap_rank:
                        metadata_problems.append(
                            cfs_problem(
                                "EVIDENCE_CAP_BOUND",
                                f"cross_family_substitution superseder {superseded_by!r} "
                                f"evidence_cap={superseding_intent.get('evidence_cap')!r} "
                                f"exceeds failed evidence_cap={d.get('evidence_cap')!r}",
                            )
                        )
            if superseding_result is None:
                problem = f"superseded_by_dispatch_id {superseded_by!r} has no matching result entry"
                if supersession_mode == "cross_family_substitution":
                    problem = cfs_problem("SUPERSEDER_RESULT_EXISTS", problem)
                metadata_problems.append(
                    problem
                )
            elif superseding_result.get("status") != "completed":
                problem = (
                    f"superseded_by_dispatch_id {superseded_by!r} "
                    f"result.status={superseding_result.get('status')!r}, expected 'completed'"
                )
                if supersession_mode == "cross_family_substitution":
                    problem = cfs_problem("SUPERSEDER_RESULT_COMPLETED", problem)
                metadata_problems.append(
                    problem
                )
            if (
                superseding_intent is not None
                and canonical_repo_path_key(superseding_intent.get("expected_artifact"), rb_lexical)
                == canonical_repo_path_key(d.get("expected_artifact"), rb_lexical)
            ):
                problem = (
                    f"superseded_by_dispatch_id {superseded_by!r} reuses advisory expected_artifact "
                    f"{d.get('expected_artifact')!r}; clean superseders need a new artifact path"
                )
                if supersession_mode == "cross_family_substitution":
                    problem = cfs_problem("EXPECTED_ARTIFACT_DISTINCT", problem)
                metadata_problems.append(
                    problem
                )
            if res is not None and superseding_result is not None:
                for replacement_field in ("artifact_path", "prompt_path", "raw_output_path"):
                    if (
                        superseding_result.get(replacement_field)
                        and canonical_repo_path_key(superseding_result.get(replacement_field), rb_lexical)
                        == canonical_repo_path_key(res.get(replacement_field), rb_lexical)
                    ):
                        problem = (
                            f"superseded_by_dispatch_id {superseded_by!r} reuses advisory "
                            f"{replacement_field}={res.get(replacement_field)!r}; clean superseders need new paths"
                        )
                        if supersession_mode == "cross_family_substitution":
                            problem = cfs_problem("REPLACEMENT_PATH_DISTINCT", problem)
                        metadata_problems.append(
                            problem
                        )
        if supersession_mode == "cross_family_substitution":
            if provider_failure_class not in PROVIDER_FAILURE_CLASSES:
                metadata_problems.append(
                    cfs_problem(
                        "PROVIDER_FAILURE_CLASS",
                        f"cross_family_substitution requires provider_failure_class to be one of "
                        f"{sorted(PROVIDER_FAILURE_CLASSES)!r}, got {provider_failure_class!r}",
                    )
                )
            if not substitution_authority:
                metadata_problems.append(
                    cfs_problem("AUTHORITY_REQUIRED", "cross_family_substitution requires substitution_authority")
                )
            elif str(substitution_authority_raw or "") != substitution_authority or has_control_char(substitution_authority_raw):
                metadata_problems.append(
                    cfs_problem(
                        "AUTHORITY_PRINTABLE",
                        "cross_family_substitution substitution_authority must be trimmed printable text with no control characters",
                    )
                )
            elif not substitution_authority_resolves(substitution_authority, did, superseded_by):
                metadata_problems.append(
                    cfs_problem(
                        "AUTHORITY_RESOLVES",
                        "cross_family_substitution substitution_authority must resolve to a docs/logs or "
                        "docs/decisions path, or recorded decision id, whose file names this failed or substitute dispatch",
                    )
                )
            if not substitution_reason:
                metadata_problems.append(
                    cfs_problem("REASON_REQUIRED", "cross_family_substitution requires substitution_reason")
                )
            elif str(substitution_reason_raw or "") != substitution_reason or has_control_char(substitution_reason_raw):
                metadata_problems.append(
                    cfs_problem(
                        "REASON_PRINTABLE",
                        "cross_family_substitution substitution_reason must be trimmed printable text with no control characters",
                    )
                )
            elif not substitution_reason_is_scoped(substitution_reason, did):
                metadata_problems.append(
                    cfs_problem(
                        "REASON_SCOPED",
                        f"cross_family_substitution substitution_reason must name failed dispatch {did!r}",
                    )
                )
            if substitution_scope != "single_dispatch":
                metadata_problems.append(
                    cfs_problem(
                        "SCOPE_SINGLE",
                        f"cross_family_substitution substitution_scope={substitution_scope!r}; "
                        "expected 'single_dispatch' (blanket provider waivers are refused)",
                    )
                )
            authority_broad_match = broad_substitution_match(substitution_authority)
            reason_broad_match = broad_substitution_match(substitution_reason)
            if authority_broad_match or reason_broad_match:
                offending = (authority_broad_match or reason_broad_match).group(0)
                metadata_problems.append(
                    cfs_problem(
                        "BROAD_WAIVER",
                        "cross_family_substitution must be narrow and named; broad, permanent, provider-wide, "
                        f"or future-deliverable waiver language is refused (matched {offending!r})",
                    )
                )
            if res is not None:
                if res.get("status") != "failed":
                    metadata_problems.append(
                        cfs_problem(
                            "FAILED_STATUS",
                            f"cross_family_substitution failed dispatch result.status={res.get('status')!r}, expected 'failed'",
                        )
                    )
                for evidence_field in ("prompt_path", "prompt_sha256", "raw_output_path", "raw_output_hash"):
                    if not res.get(evidence_field):
                        metadata_problems.append(
                            cfs_problem(
                                "FAILED_EVIDENCE",
                                f"cross_family_substitution failed dispatch missing {evidence_field}",
                            )
                        )
                failed_exit_code = strict_int(res.get("exit_code"))
                if failed_exit_code is None:
                    metadata_problems.append(
                        cfs_problem(
                            "EXIT_CODE_INT",
                            "cross_family_substitution failed dispatch exit_code must be a strict integer",
                        )
                    )
                if provider_failure_class in {"429_exhausted", "fallback_exhausted"}:
                    fallback_reason = str(res.get("fallback_reason") or "")
                    if not (
                        fallback_reason == "429_no_fallback_models"
                        or re.match(r"^429_exhausted_after_[0-2]_fallbacks$", fallback_reason)
                    ):
                        metadata_problems.append(
                            cfs_problem(
                                "FALLBACK_REASON_429",
                                f"cross_family_substitution provider_failure_class={provider_failure_class!r} "
                                f"requires 429 fallback_reason, got {fallback_reason!r}",
                            )
                        )
                    if not has_recorded_429_attempt(res):
                        metadata_problems.append(
                            cfs_problem(
                                "RECORDED_429",
                                f"cross_family_substitution provider_failure_class={provider_failure_class!r} "
                                "requires recorded 429 attempt evidence",
                            )
                        )
                if provider_failure_class == "provider_cli_error":
                    if failed_exit_code in (None, 0):
                        metadata_problems.append(
                            cfs_problem(
                                "PROVIDER_CLI_NONZERO",
                                "cross_family_substitution provider_failure_class='provider_cli_error' "
                                "requires strict nonzero failed dispatch exit_code",
                            )
                        )
                if provider_failure_class == "provider_unavailable" and not has_provider_unavailable_evidence(res, did):
                    metadata_problems.append(
                        cfs_problem(
                            "PROVIDER_UNAVAILABLE_EVIDENCE",
                            "cross_family_substitution provider_failure_class='provider_unavailable' "
                            "requires provider-unavailable evidence in primary stderr or structured provider_failure_evidence",
                        )
                    )
                if provider_failure_class == "non_verdict_stdout" and not has_non_verdict_stdout_evidence(res):
                    metadata_problems.append(
                        cfs_problem(
                            "NON_VERDICT_STDOUT",
                            "cross_family_substitution provider_failure_class='non_verdict_stdout' "
                            "requires exit_code=0 primary attempt with stdout_substantive=false",
                        )
                    )
                if provider_failure_class == "operator_aborted_after_provider_failure":
                    if not has_operator_abort_record(res, did):
                        metadata_problems.append(
                            cfs_problem(
                                "OPERATOR_ABORT_RECORD",
                                "cross_family_substitution provider_failure_class='operator_aborted_after_provider_failure' "
                                "requires operator_abort_record with scoped printable reason",
                            )
                        )
                    if not has_operator_abort_provider_failure_evidence(res, did):
                        metadata_problems.append(
                            cfs_problem(
                                "OPERATOR_ABORT_EVIDENCE",
                                "cross_family_substitution provider_failure_class='operator_aborted_after_provider_failure' "
                                "requires recorded provider failure evidence before the abort",
                            )
                        )
        elif supersession_mode == "same_family":
            for cross_field in (
                "provider_failure_class",
                "substitution_authority",
                "substitution_reason",
                "substitution_scope",
                "substituted_for_dispatch_id",
                "failed_dispatch_ids",
            ):
                if d.get(cross_field) not in (None, "", []):
                    metadata_problems.append(
                        f"same_family advisory must not carry cross-family-only field {cross_field}"
                    )

    # A. Result entry missing.
    if res is None:
        if metadata_problems:
            print(f"FAIL advisory-metadata: {did}", file=sys.stderr)
            for p in metadata_problems:
                print(f"    ↳ {p}", file=sys.stderr)
            fail_count += len(metadata_problems)
            continue
        # A0. An intent entry claiming `status: completed` with no matching
        # result is a provenance lie, even in allow-pending mode — the
        # orchestrator asserted completion but the wrapper never landed an
        # entry. FAIL hard regardless of mode.
        if intent_status == "completed":
            print(
                f"FAIL intent-vs-result: {did} — intent.status=completed but no result entry",
                file=sys.stderr,
            )
            fail_count += 1
            continue
        if mode == "require-complete":
            print(f"FAIL pending:          {did} — no matching result entry", file=sys.stderr)
            fail_count += 1
        else:
            print(f"INFO pending:          {did} — awaiting dispatch")
            info_count += 1
        continue

    # orchestrator-consolidation entries: different schema (no CLI
    # invocation, so no resolved_executable / provider_probe_hash).
    # Still require matching family, role, model, artifact presence + hash.
    res_status = res.get("status", "")
    if res_status != "completed" and res_status != "failed":
        if (
            str(exp_cli or "").lower() == "opencode"
            or str(res.get("execution_cli") or "").lower() == "opencode"
        ):
            failure_class = res.get("opencode_dispatch_failure_class")
            if failure_class not in (None, ""):
                print(
                    f"FAIL non-terminal:     {did} — "
                    "opencode_dispatch_failure_class is only permitted on failed OpenCode route results",
                    file=sys.stderr,
                )
                fail_count += 1
                continue
        if mode == "require-complete":
            print(f"FAIL non-terminal:     {did} — result.status={res_status!r}", file=sys.stderr)
            fail_count += 1
            continue
        else:
            print(f"INFO non-terminal:     {did} — result.status={res_status!r}")
            info_count += 1
            continue

    if res_status == "failed" and not advisory_only:
        if mode == "allow-pending" and did in audit_only_failed_dispatches:
            print(
                f"INFO audit-only failed: {did} — result.status=failed "
                "(non-certifying recommendation-only board; require-complete still fails)"
            )
            info_count += 1
            continue
        print(f"FAIL result-status:    {did} — result.status=failed", file=sys.stderr)
        fail_count += 1
        continue
    if res_status == "failed":
        advisory_notes.append("result.status=failed")

    problems = list(metadata_problems)
    def add_problem(message, advisory_ok=False):
        if advisory_only and advisory_ok:
            advisory_notes.append(message)
        else:
            problems.append(message)

    def add_model_restriction_problem(field, value):
        problem = model_restriction_problem(value, model_policy)
        if problem:
            add_problem(f"{field} {problem}")

    # F3: dispatch_method authority is intent-only. A result that self-labels
    # as orchestrator-consolidation when the intent declared external-cli
    # would otherwise bypass provider/CLI/executable/cap checks. We honor
    # the intent and treat any result.dispatch_method mismatch as a FAIL.
    is_orch_consolidation = (intent_dispatch_method == "orchestrator-consolidation")
    res_method = res.get("dispatch_method", "external-cli")

    # B0. Result dispatch_method must agree with intent (closes laundering path).
    if not is_orch_consolidation and res_method != "external-cli":
        add_problem(
            f"result.dispatch_method {res_method!r} disagrees with intent.dispatch_method='external-cli'"
        )
    if is_orch_consolidation and res_method != "orchestrator-consolidation":
        add_problem(
            f"result.dispatch_method {res_method!r} disagrees with intent.dispatch_method='orchestrator-consolidation'"
        )

    # B0.5 (R-8). test_mode: true marks the result as a --cli-binary
    # overridden fixture run. Production pre-consolidation verification
    # (--require-complete) refuses these — the wrapper was invoked with
    # a synthetic binary path, so the dispatch is not an attested
    # provider run. --allow-pending tolerates test_mode: true so adopter
    # CI fixtures can commit wrapper-produced test results without
    # tripping verify-all.
    if res.get("test_mode") is True and mode == "require-complete":
        add_problem(
            f"test_mode: true (wrapper was invoked with --cli-binary + "
            f"--test-mode); refused under --require-complete. Real "
            f"pre-consolidation dispatches must resolve the CLI via PATH "
            f"+ stem allowlist (framework.md § P14 / R-8)."
        )
    if (
        res.get("test_mode") is not True
        and mode == "require-complete"
        and (
            is_temp_or_mock_exec_path(res.get("resolved_executable"))
            or is_temp_or_mock_exec_path(res.get("resolved_executable_realpath"))
        )
    ):
        add_problem(
            "temporary/mock executable path recorded with test_mode=false; "
            "real require-complete dispatches must not attest /tmp or mock_bin CLIs"
        )

    # R30-B (v1.13.0): writes_files_non_interactively ↔ receipt
    # artifact_source cross-check (opt-in via --manifest). A family
    # declared incapable of writing files non-interactively — or any
    # gemini-via-agy dispatch, whose substrate always captures stdout —
    # must record a wrapper-capture artifact_source, never worker_file
    # (which would claim the family wrote its own file). A `true`/default
    # capability permits either source, so it adds no constraint.
    # The check is NOT gated on `"artifact_source" in res`: artifact_source
    # is an OPTIONAL receipt field, so gating on its presence would let a
    # non-interactive family evade the invariant by simply omitting it. For
    # a must-capture family a MISSING artifact_source is itself a violation
    # (None is not a wrapper-capture value). A true/default capability sets
    # _must_capture False, so the block is inert for ordinary worker_file
    # results regardless of whether the field is present.
    if (
        r30b_capability_matrix
        and not is_orch_consolidation
        and res_status == "completed"
    ):
        _caps = r30b_capability_matrix.get(fam)
        if isinstance(_caps, dict):
            _writes = _caps.get("writes_files_non_interactively", True)
            _exec_caps = (_caps.get("execution_clis") or {}).get(res.get("execution_cli"))
            if isinstance(_exec_caps, dict) and "writes_files_non_interactively" in _exec_caps:
                _writes = _exec_caps.get("writes_files_non_interactively")
            _is_agy = fam == "gemini" and res.get("execution_cli") == "agy"
            _is_opencode = fam in {"glm", "qwen"} and res.get("execution_cli") == "opencode"
            _must_capture = (_writes is False) or _is_agy or _is_opencode
            _src = res.get("artifact_source")
            # F38: opencode_written_file_promoted is a legitimate wrapper
            # capture source for OpenCode advisory routes (the wrapper
            # validated + promoted a verdict-shaped sibling file the CLI
            # wrote). Its own integrity is enforced by the F38 block below.
            _CAPTURE = {
                "raw_stdout",
                "raw_transcript_promoted",
                "opencode_written_file_promoted",
                "agy_transcript_final",
            }
            if _must_capture and _src not in _CAPTURE:
                _why = (
                    "execution_cli=agy (the AGY substrate always captures stdout)"
                    if _is_agy and _writes is not False
                    else "execution_cli=opencode (the S3 advisory substrate captures stdout)"
                    if _is_opencode and _writes is not False
                    else "cli_capability_matrix declares "
                    "writes_files_non_interactively: false"
                )
                _seen = (
                    "omits artifact_source"
                    if _src is None
                    else f"records artifact_source={_src!r}"
                )
                _msg = (
                    f"R30-B capability↔receipt: family {fam!r} — {_why} — so the "
                    f"result artifact_source must be a wrapper capture "
                    f"({sorted(_CAPTURE)}), but the receipt {_seen}. A "
                    f"non-interactive family cannot have produced its own "
                    f"worker_file."
                )
                if mode == "require-complete":
                    add_problem(_msg)
                else:
                    # Advisory under --allow-pending: a pure INFO that must
                    # NOT inflate info_count (the pending-dispatch counter);
                    # this is a completed, otherwise-verified dispatch.
                    print(f"INFO r30b-capability: {did} — {_msg}")

    # F13: wrapper-owned result identity fields MUST agree with intent.
    # A fabricated result would otherwise be able to attach itself to any
    # dispatch_id while claiming a different family/role — which was exactly
    # the provenance class Codex demonstrated could still pass.
    if res.get("family") != fam:
        add_problem(f"result.family {res.get('family')!r} != intent.family {fam!r}")
    if res.get("role") != role:
        add_problem(f"result.role {res.get('role')!r} != intent.role {role!r}")

    # V2-I94 (Move 6, W0-L4): explicit-KEY-PRESENCE route_resolution_sha256
    # consistency (absent / valid / malformed distinguished by PRESENCE, never
    # inferred from a `.get()` value). Absence throughout is accepted (additive/
    # optional; legacy + grandfathered flows unaffected). A pure content-linkage
    # check: NO effect on strict_p3_core, family/provider cardinality, evidence
    # trust tier, route-trust derivation, certification, or capability scoring.
    # Bound by route_resolution_sha256 CONTENT only — never via run_id (L4 §4).
    _int_state = _rrs_state(d)
    if _int_state[0] == "malformed":
        add_problem(
            f"route_resolution_sha256 (intent) {_int_state[1]!r} is present but "
            f"not a valid content address (must be a string matching "
            f"^sha256:[0-9a-f]{{64}}$)")
    if res is not None:
        _res_state = _rrs_state(res)
        if _res_state[0] == "malformed":
            add_problem(
                f"route_resolution_sha256 (result) {_res_state[1]!r} is present "
                f"but not a valid content address (must be a string matching "
                f"^sha256:[0-9a-f]{{64}}$)")
        if _int_state[0] == "absent":
            # intent omits -> result MUST omit; any present value is invention
            if _res_state[0] != "absent":
                add_problem(
                    f"route_resolution_sha256: result declares {_res_state[1]!r} "
                    f"but the bound intent OMITS the field — result-only invention "
                    f"is refused (no frozen producer contract authorizes it)")
        elif _int_state[0] == "valid":
            # intent declares a valid hash -> result MUST carry the exact hash
            if _res_state[0] == "absent":
                add_problem(
                    f"route_resolution_sha256: intent declares {_int_state[1]!r} "
                    f"but the result OMITS it — propagation must be complete "
                    f"(exact verbatim copy)")
            elif _res_state[0] == "valid" and _res_state[1] != _int_state[1]:
                add_problem(
                    f"route_resolution_sha256: result {_res_state[1]!r} != intent "
                    f"{_int_state[1]!r} — the binding must be copied verbatim, "
                    f"never restamped")

    # v1.10.0 Slice 2: explicit `family: agy` rejection. AGY is an
    # execution-CLI substrate for Gemini-family work, NOT a separate
    # review family. The intent must declare `family: gemini` even
    # when `expected_cli: agy`; any committed receipt with
    # `family: agy` is fabricated and refused regardless of whether
    # other fields align. Mirrors docs/specs/v1.10.0-agy-google-
    # dispatch-spec.md §11 and the schema's
    # `cli_capability_matrix.{not: agy}` propertyNames constraint.
    if str(fam).lower() == "agy" or str(res.get("family") or "").lower() == "agy":
        add_problem(
            "family 'agy' is not a review family; AGY is recorded as "
            "family=gemini + execution_cli=agy under the Slice 2 substrate "
            "exception (docs/specs/v1.10.0-agy-google-dispatch-spec.md §11)"
        )
    if str(fam).lower() == "opencode" or str(res.get("family") or "").lower() == "opencode":
        add_problem(
            "family 'opencode' is not a review family; OpenCode is recorded "
            "as execution_cli=opencode under a real model family only for "
            "advisory route substrates"
        )
    if str(fam).lower() == "claude-code-router" or str(res.get("family") or "").lower() == "claude-code-router":
        add_problem(
            "family 'claude-code-router' is not a review family; Claude Code Router "
            "is recorded as router_substrate=claude-code-router metadata under a "
            "real model family only for advisory route substrates"
        )
    if str(fam).lower() == "neuralwatt" or str(res.get("family") or "").lower() == "neuralwatt":
        add_problem(
            "family 'neuralwatt' is not a review family; Neuralwatt is recorded "
            "as serving_provider=neuralwatt metadata under a real model family"
        )

    # B1–B3. Provider / CLI / model match (skip provider/CLI for
    # orchestrator-consolidation entries, which have no CLI).
    #
    # v1.10.0 Slice 5: when the intent declares an
    # execution_cli_fallback policy AND the result records
    # fallback_policy_applied=true, the strict
    # `result.execution_cli == intent.expected_cli` check is replaced
    # with five conditional predicates (allowed_clis membership,
    # allowed_reason_codes membership, preferred_execution_cli +
    # fallback_from_execution_cli mirror the intent, fallback_reason_
    # detail non-empty and control-character-free). Absent policy
    # preserves the original exact check bit-for-bit. See
    # docs/specs/v1.10.0-agy-fallback-contract-spec.md §7.
    result_fallback_applied = res.get("fallback_policy_applied") is True
    result_expected_cli_override_applied = res.get("expected_cli_override_applied") is True
    if not is_orch_consolidation:
        if res.get("execution_provider") != exp_provider:
            add_problem(f"execution_provider {res.get('execution_provider')!r} != expected {exp_provider!r}")
        if result_fallback_applied and fallback_policy is None:
            add_problem(
                "result.fallback_policy_applied=true but intent declares no "
                "execution_cli_fallback policy; receipts may not invoke the "
                "Slice 5 fallback contract without an authorizing intent "
                "(docs/specs/v1.10.0-agy-fallback-contract-spec.md §7)"
            )
        if result_expected_cli_override_applied and result_fallback_applied:
            add_problem(
                "expected_cli_override_applied=true cannot be combined with "
                "fallback_policy_applied=true; the explicit CLI override path "
                "runs the selected CLI directly and must not masquerade as "
                "policy fallback"
            )
        if fallback_policy is not None and result_fallback_applied:
            actual_cli = res.get("execution_cli")
            if actual_cli not in fallback_policy["allowed_clis"]:
                add_problem(
                    f"execution_cli {actual_cli!r} is not in intent.execution_cli_fallback.allowed_clis "
                    f"{fallback_policy['allowed_clis']!r}"
                )
            reason_code = res.get("fallback_reason_code")
            if not isinstance(reason_code, str) or not reason_code:
                add_problem(
                    "fallback_policy_applied=true requires a non-empty fallback_reason_code"
                )
            elif reason_code not in fallback_policy["allowed_reason_codes"]:
                add_problem(
                    f"fallback_reason_code {reason_code!r} is not in intent.execution_cli_fallback.allowed_reason_codes "
                    f"{fallback_policy['allowed_reason_codes']!r}"
                )
            elif reason_code not in ALLOWED_FALLBACK_REASON_CODES:
                add_problem(
                    f"fallback_reason_code {reason_code!r} is not in the closed enum "
                    f"{sorted(ALLOWED_FALLBACK_REASON_CODES)!r}"
                )
            preferred = res.get("preferred_execution_cli")
            if preferred != exp_cli:
                add_problem(
                    f"preferred_execution_cli {preferred!r} does not equal intent.expected_cli {exp_cli!r}"
                )
            fallback_from = res.get("fallback_from_execution_cli")
            if fallback_from != exp_cli:
                add_problem(
                    f"fallback_from_execution_cli {fallback_from!r} does not equal intent.expected_cli {exp_cli!r}"
                )
            detail = res.get("fallback_reason_detail")
            if not isinstance(detail, str) or not detail.strip():
                add_problem(
                    "fallback_policy_applied=true requires a non-empty fallback_reason_detail"
                )
            elif has_control_char(detail):
                add_problem(
                    "fallback_reason_detail contains control characters; only printable text is permitted"
                )
        else:
            # No fallback policy applied OR no intent policy: enforce
            # the pre-Slice-5 exact check unless the wrapper recorded
            # an explicit --expected-cli override. Slice 5 documents
            # --expected-cli as an operator-side override; the receipt
            # has to carry enough wrapper-owned provenance for the
            # verifier to distinguish that path from an undeclared
            # AGY -> Gemini fallback.
            if result_expected_cli_override_applied:
                override_cli = res.get("expected_cli")
                intent_cli = res.get("intent_expected_cli")
                if (
                    gemini_legacy_requires_reason
                    and fam == "gemini"
                    and res.get("execution_cli") == "gemini"
                    and not legacy_reason
                ):
                    add_problem(
                        "legacy-gemini-without-override: "
                        "expected_cli_override_applied=true selected Gemini-direct "
                        "under manifest_version >= 1.10.1 without "
                        "legacy_execution_cli_override_reason"
                    )
                if intent_cli != exp_cli:
                    add_problem(
                        f"intent_expected_cli {intent_cli!r} does not match intent.expected_cli {exp_cli!r}"
                    )
                if override_cli != res.get("execution_cli"):
                    add_problem(
                        f"expected_cli override {override_cli!r} does not match execution_cli {res.get('execution_cli')!r}"
                    )
                if not (
                    fam == "gemini"
                    and exp_cli in ("", "agy")
                    and res.get("execution_cli") == "gemini"
                ):
                    add_problem(
                        "expected_cli_override_applied=true is only accepted "
                        "for the Slice 5 Gemini-direct rollback path "
                        "(intent.expected_cli empty/agy -> execution_cli gemini)"
                    )
            elif res.get("execution_cli") != exp_cli:
                add_problem(f"execution_cli {res.get('execution_cli')!r} != expected {exp_cli!r}")
    route_record = dict(res)
    route_record["_adopter_root"] = str(repo_root)
    route_trust = validate_route_trust_tier(
        family=fam,
        execution_cli=route_record.get("execution_cli"),
        serving_provider=route_record.get("serving_provider"),
        wire_protocol=route_record.get("wire_protocol"),
        stored_tier=route_record.get("evidence_trust_tier"),
        router_substrate=route_record.get("router_substrate"),
        route_attestation_profile_id=route_record.get("route_attestation_profile_id"),
        route_attestation_evidence=route_record.get("route_attestation_evidence"),
        record=route_record,
    )
    for trust_problem in route_trust["problems"]:
        add_problem(
            f"route-trust: {trust_problem}",
            advisory_ok=(
                trust_problem == ATTESTED_THIRD_PARTY_S1_PROBLEM
                or trust_problem.startswith("route-attestation:")
            ),
        )
    if (
        route_trust["explicit_or_route"]
        and not advisory_only
        and route_trust["effective_tier"] not in STRICT_P3_ELIGIBLE_TRUST_TIERS
    ):
        add_problem(
            "route-trust: effective evidence_trust_tier "
            f"{route_trust['effective_tier']!r} is not strict-P3 eligible"
        )
    redaction_scan_in_scope = record_requires_file_scan(res, route_trust)
    for redaction_problem in validate_record_redaction(
        res,
        label=f"dispatch result {did}",
        route_trust=route_trust,
        allowed_high_entropy_tokens=allowed_high_entropy_tokens,
    ):
        add_problem(f"route-redaction: {redaction_problem}")
    result_is_opencode_advisory_route = (
        opencode_advisory_route_intent
        and str(res.get("family") or "").lower() == str(fam or "").lower()
        and str(res.get("execution_provider") or "").lower() == str(fam or "").lower()
        and str(res.get("execution_cli") or "").lower() == "opencode"
        and str(res.get("serving_provider") or "").strip() != ""
        and res.get("wire_protocol") == "openai-compatible"
        and res.get("evidence_trust_tier") == "self-asserted-router"
        and (
            res.get("endpoint_origin_redacted") is True
            or res.get("endpoint_origin_public") is True
        )
        and bool(res.get("endpoint_origin_hash"))
        and bool(res.get("endpoint_origin_label"))
    )
    result_is_opencode_attested_route = (
        opencode_attested_route_intent
        and str(res.get("family") or "").lower() == "glm"
        and str(res.get("execution_provider") or "").lower() == "glm"
        and str(res.get("execution_cli") or "").lower() == "opencode"
        and str(res.get("serving_provider") or "").strip().lower() == "neuralwatt"
        and res.get("wire_protocol") == "openai-compatible"
        and res.get("evidence_trust_tier") == "attested-third-party"
        and str(res.get("route_attestation_profile_id") or "") == "neuralwatt-opencode-glm-5-2-v1"
        and (
            res.get("endpoint_origin_redacted") is True
            or res.get("endpoint_origin_public") is True
        )
        and bool(res.get("endpoint_origin_hash"))
        and str(res.get("endpoint_origin_label") or "").strip().lower() == "neuralwatt"
    )
    result_is_ccr_advisory_route = (
        ccr_advisory_route_intent
        and str(res.get("family") or "").lower() == str(fam or "").lower()
        and str(res.get("execution_provider") or "").lower() == str(fam or "").lower()
        and str(res.get("execution_cli") or "").lower() == "claude"
        and str(res.get("router_substrate") or "").strip().lower() == "claude-code-router"
        and str(res.get("serving_provider") or "").strip().lower() == "zai"
        and res.get("wire_protocol") == "anthropic-compatible"
        and res.get("evidence_trust_tier") == "self-asserted-router"
        and (
            res.get("endpoint_origin_redacted") is True
            or res.get("endpoint_origin_public") is True
        )
        and bool(res.get("endpoint_origin_hash"))
        and bool(res.get("endpoint_origin_label"))
    )
    # F38 promotion-integrity (independent of exp_cli so a NON-OpenCode
    # forgery is still caught). artifact_source=opencode_written_file_
    # promoted is only legitimate on a completed OpenCode advisory route,
    # with well-formed provenance and an adopter-root-contained source
    # path. The promoted artifact's verdict-shape is asserted in the
    # completed-artifact branch below; its hash + secret scan are already
    # covered by the generic artifact re-hash / redaction scan.
    _f38_promoted = res.get("artifact_source") == "opencode_written_file_promoted"
    _f38_has_prov = bool(res.get("opencode_promoted_artifact_path")) or bool(
        res.get("opencode_promoted_artifact_sha256")
    )
    if _f38_promoted:
        if not (
            (result_is_opencode_advisory_route or result_is_opencode_attested_route)
            and res.get("opencode_advisory_route") is True
        ):
            if not result_is_opencode_attested_route:
                add_problem(
                    "F38: artifact_source=opencode_written_file_promoted is only valid "
                    "on a verified OpenCode advisory route or S6a attested route"
                )
        if res_status != "completed":
            add_problem(
                "F38: artifact_source=opencode_written_file_promoted requires status=completed"
            )
        _f38_sha = str(res.get("opencode_promoted_artifact_sha256") or "")
        if not re.match(r"^sha256:[0-9a-f]{64}$", _f38_sha):
            add_problem(
                "F38: opencode_written_file_promoted requires a well-formed "
                "opencode_promoted_artifact_sha256 (sha256:<64-hex>)"
            )
        # The promoted bytes ARE the final artifact (the wrapper copies the
        # validated candidate verbatim to the expected path), so the
        # promoted-artifact digest must equal artifact_sha256 — which is in
        # turn bound to the on-disk bytes by the B5 hash check below. Binding
        # it here stops a forged receipt from pairing a real artifact with an
        # arbitrary well-formed promoted digest.
        elif _f38_sha != str(res.get("artifact_sha256") or ""):
            add_problem(
                "F38: opencode_promoted_artifact_sha256 must equal artifact_sha256 "
                "(the promoted file is the final artifact)"
            )
        _f38_path = str(res.get("opencode_promoted_artifact_path") or "")
        if not _f38_path:
            add_problem(
                "F38: opencode_written_file_promoted requires opencode_promoted_artifact_path"
            )
        else:
            _ar = os.path.abspath(str(repo_root))
            _pn = _f38_path if os.path.isabs(_f38_path) else os.path.join(_ar, _f38_path)
            _pn = os.path.abspath(_pn)
            try:
                if os.path.commonpath([_ar, _pn]) != _ar:
                    add_problem(
                        "F38: opencode_promoted_artifact_path resolves outside the "
                        f"adopter root: {_f38_path}"
                    )
            except ValueError:
                add_problem(
                    "F38: opencode_promoted_artifact_path is not comparable to the "
                    f"adopter root: {_f38_path}"
                )
    elif _f38_has_prov:
        add_problem(
            "F38: opencode_promoted_artifact_* present without "
            "artifact_source=opencode_written_file_promoted"
        )
    if str(exp_cli or "").lower() == "opencode" or str(res.get("execution_cli") or "").lower() == "opencode":
        if not (result_is_opencode_advisory_route or result_is_opencode_attested_route):
            add_problem(
                f"OpenCode route must be family={fam}, execution_provider={fam}, "
                "intent.expected_cli/result.execution_cli=opencode, "
                "wire_protocol=openai-compatible, endpoint audit metadata present, "
                "and either advisory self-asserted-router route metadata or the "
                "named S6a attested profile"
            )
        if res.get("evidence_trust_tier") == "first-party-native":
            add_problem("OpenCode route cannot assert first-party-native trust")
        if result_is_opencode_advisory_route and res.get("opencode_advisory_route") is not True:
            add_problem("OpenCode advisory result missing opencode_advisory_route=true")
        if result_is_opencode_attested_route and res.get("opencode_advisory_route") is True:
            add_problem("S6a attested OpenCode result must not mark opencode_advisory_route=true")
        if result_is_opencode_attested_route and not isinstance(res.get("route_attestation_evidence"), dict):
            add_problem("S6a attested OpenCode result missing route_attestation_evidence")
        if not res.get("opencode_model_ref"):
            add_problem("OpenCode advisory result missing opencode_model_ref")
        opencode_provider_raw = str(res.get("opencode_provider_id") or "").strip()
        opencode_provider_id = opencode_provider_raw.lower()
        if opencode_provider_id in ("", "opencode"):
            add_problem("OpenCode advisory result opencode_provider_id must identify the serving provider, not opencode")
        elif not re.match(r"^[a-z][a-z0-9._-]*$", opencode_provider_raw):
            add_problem("OpenCode advisory result opencode_provider_id must be a lowercase metadata token")
        opencode_serving_provider_raw = str(res.get("serving_provider") or "").strip()
        opencode_serving_provider = opencode_serving_provider_raw.lower()
        if opencode_serving_provider and not re.match(r"^[a-z][a-z0-9._-]*$", opencode_serving_provider_raw):
            add_problem("OpenCode advisory result serving_provider must be a lowercase metadata token")
        if (
            opencode_provider_id
            and opencode_serving_provider
            and opencode_serving_provider != opencode_provider_id
        ):
            add_problem("OpenCode advisory result serving_provider must match opencode_provider_id")
        opencode_model_ref = str(res.get("opencode_model_ref") or "").strip()
        if opencode_model_ref:
            if "/" not in opencode_model_ref:
                add_problem("OpenCode advisory result opencode_model_ref must be provider/model")
            else:
                opencode_ref_provider, opencode_ref_model = opencode_model_ref.split("/", 1)
                if opencode_provider_id and opencode_ref_provider.lower() != opencode_provider_id:
                    add_problem("OpenCode advisory result opencode_model_ref provider must match opencode_provider_id")
                opencode_model_parts = opencode_ref_model.split("/")
                if (
                    not opencode_model_parts
                    or any(not re.match(r"^[A-Za-z0-9][A-Za-z0-9._:-]*$", part or "") for part in opencode_model_parts)
                ):
                    add_problem("OpenCode advisory result opencode_model_ref model segment has invalid characters")
                elif not same_family_model(fam, opencode_ref_model):
                    add_problem(
                        f"OpenCode advisory result opencode_model_ref model segment {opencode_ref_model!r} "
                        f"is not in {str(fam).upper()} lineage"
                    )
        provider_config = res.get("provider_config_redacted")
        if provider_config not in (None, ""):
            if not isinstance(provider_config, dict):
                add_problem("OpenCode advisory result provider_config_redacted must be a mapping")
            else:
                config_model_ref = str(provider_config.get("model_ref") or "").strip()
                config_provider_id = str(provider_config.get("provider_id") or "").strip()
                if config_model_ref and opencode_model_ref and config_model_ref != opencode_model_ref:
                    add_problem("OpenCode advisory result provider_config_redacted.model_ref must match opencode_model_ref")
                elif config_model_ref and "/" in config_model_ref:
                    config_model = config_model_ref.split("/", 1)[1]
                    if not same_family_model(fam, config_model):
                        add_problem("OpenCode advisory result provider_config_redacted.model_ref is not in declared family lineage")
                if (
                    config_provider_id
                    and opencode_provider_id
                    and config_provider_id != opencode_provider_id
                ):
                    add_problem("OpenCode advisory result provider_config_redacted.provider_id must match opencode_provider_id")
                config_options = provider_config.get("options") or {}
                if config_options and not isinstance(config_options, dict):
                    add_problem("OpenCode advisory result provider_config_redacted.options must be a mapping")
                elif isinstance(config_options, dict):
                    expected_base_url_env = str(
                        res.get("opencode_base_url_env") or opencode_base_url_env_intent or ""
                    ).strip()
                    expected_api_key_env = str(
                        res.get("opencode_api_key_env") or opencode_api_key_env_intent or ""
                    ).strip()
                    config_base_url_env = str(config_options.get("baseURL_env") or "").strip()
                    config_api_key_env = str(config_options.get("apiKey_env") or "").strip()
                    if expected_base_url_env and config_base_url_env != expected_base_url_env:
                        add_problem(
                            "OpenCode advisory result provider_config_redacted.options.baseURL_env "
                            "must match opencode_base_url_env"
                        )
                    if expected_api_key_env and config_api_key_env != expected_api_key_env:
                        add_problem(
                            "OpenCode advisory result provider_config_redacted.options.apiKey_env "
                            "must match opencode_api_key_env"
                        )
        if str(fam or "").lower() == "qwen":
            if opencode_provider_id != "neuralwatt":
                add_problem("family=qwen OpenCode advisory result requires opencode_provider_id=neuralwatt")
            if opencode_serving_provider != "neuralwatt":
                add_problem("family=qwen OpenCode advisory result requires serving_provider=neuralwatt")
        expected_base_url_env = str(
            res.get("opencode_base_url_env") or opencode_base_url_env_intent or ""
        ).strip()
        expected_api_key_env = str(
            res.get("opencode_api_key_env") or opencode_api_key_env_intent or ""
        ).strip()
        endpoint_origin_label = str(res.get("endpoint_origin_label") or "").strip().lower()
        glm_neuralwatt_result = str(fam or "").lower() == "glm" and (
            opencode_provider_id == "neuralwatt"
            or opencode_serving_provider == "neuralwatt"
            or expected_base_url_env == "NEURALWATT_BASE_URL"
            or expected_api_key_env == "NEURALWATT_API_KEY"
            or endpoint_origin_label == "neuralwatt"
        )
        if glm_neuralwatt_result:
            if opencode_provider_id != "neuralwatt":
                add_problem("family=glm Neuralwatt OpenCode result requires opencode_provider_id=neuralwatt")
            if opencode_serving_provider != "neuralwatt":
                add_problem("family=glm Neuralwatt OpenCode result requires serving_provider=neuralwatt")
            if expected_base_url_env != "NEURALWATT_BASE_URL":
                add_problem("family=glm Neuralwatt OpenCode result requires opencode_base_url_env=NEURALWATT_BASE_URL")
            if expected_api_key_env != "NEURALWATT_API_KEY":
                add_problem("family=glm Neuralwatt OpenCode result requires opencode_api_key_env=NEURALWATT_API_KEY")
            if endpoint_origin_label != "neuralwatt":
                add_problem("family=glm Neuralwatt OpenCode result requires endpoint_origin_label=neuralwatt")
            if not isinstance(provider_config, dict):
                add_problem("family=glm Neuralwatt OpenCode result requires provider_config_redacted")
        for model_field, model_value in (
            ("expected_model", exp_model),
            ("model_id", res.get("model_id")),
            ("resolved_model", res.get("resolved_model")),
            ("model_used", res.get("model_used")),
            ("primary_model_requested", res.get("primary_model_requested")),
        ):
            model_value_text = str(model_value or "").strip()
            if model_value_text and not same_family_model(fam, model_value_text):
                add_problem(
                    f"OpenCode advisory result {model_field}={model_value_text!r} "
                    f"is not in {str(fam).upper()} lineage"
                )
        model_candidate_list = res.get("model_candidate_list")
        if model_candidate_list is not None:
            if not isinstance(model_candidate_list, list):
                add_problem("OpenCode advisory result model_candidate_list must be a list when present")
            else:
                for idx, candidate in enumerate(model_candidate_list):
                    candidate_text = str(candidate or "").strip()
                    if not candidate_text or not same_family_model(fam, candidate_text):
                        add_problem(
                            f"OpenCode advisory result model_candidate_list[{idx}]={candidate!r} "
                            f"is not in {str(fam).upper()} lineage"
                        )
        # i205 R4.4 / R7 — one of the two DECLARED verifier additions in this
        # slice: the both-or-neither XDG redacted-marker validation. A result
        # presenting EITHER XDG key must present BOTH, each exactly
        # "<redacted>". Pair atomicity and exact values are enforced only when
        # a key is present; a historical row carrying NEITHER key stays
        # compatible, because no age discriminator exists and none is added.
        # The generated runtime root must never appear here. The SAME rule is
        # applied to appended OpenCode RECEIPT rows after this loop.
        for _p in opencode_xdg_marker_problems(
            res.get("command_env_redacted"), "OpenCode result"
        ):
            add_problem(_p)
        failure_class = res.get("opencode_dispatch_failure_class")
        if res_status == "failed":
            if failure_class not in OPENCODE_FAILURE_CLASSES:
                add_problem(
                    "failed OpenCode advisory result requires opencode_dispatch_failure_class "
                    f"in {sorted(OPENCODE_FAILURE_CLASSES)!r}, got {failure_class!r}"
                )
        elif failure_class not in (None, ""):
            add_problem("opencode_dispatch_failure_class is only permitted on failed OpenCode route results")
    if ccr_advisory_route_intent or str(res.get("router_substrate") or "").strip():
        if not result_is_ccr_advisory_route:
            add_problem(
                f"Claude Code Router route must be family={fam}, execution_provider={fam}, "
                "intent.expected_cli/result.execution_cli=claude, advisory_mode=route, "
                "router_substrate=claude-code-router, wire_protocol=anthropic-compatible, "
                "evidence_trust_tier=self-asserted-router, and endpoint audit metadata present"
            )
        if res.get("evidence_trust_tier") == "first-party-native":
            add_problem("Claude Code Router advisory route cannot assert first-party-native trust")
        router_substrate_raw = str(res.get("router_substrate") or "").strip()
        if router_substrate_raw != "claude-code-router":
            add_problem("Claude Code Router advisory result requires router_substrate=claude-code-router")
        ccr_serving_provider_raw = str(res.get("serving_provider") or "").strip()
        if not ccr_serving_provider_raw:
            add_problem("Claude Code Router advisory result requires serving_provider")
        elif not re.match(r"^[a-z][a-z0-9._-]*$", ccr_serving_provider_raw):
            add_problem("Claude Code Router advisory result serving_provider must be a lowercase metadata token")
        elif ccr_serving_provider_raw.lower() != "zai":
            add_problem("Claude Code Router advisory result requires serving_provider=zai")
        if str(res.get("wire_protocol") or "") != "anthropic-compatible":
            add_problem("Claude Code Router advisory result requires wire_protocol=anthropic-compatible")
        ccr_provider_config = res.get("provider_config_redacted")
        if ccr_provider_config not in (None, ""):
            if not isinstance(ccr_provider_config, dict):
                add_problem("Claude Code Router advisory result provider_config_redacted must be a mapping")
            else:
                for config_model_field in ("model_id", "resolved_model"):
                    config_model_value = str(ccr_provider_config.get(config_model_field) or "").strip()
                    if config_model_value and not same_family_model(fam, config_model_value):
                        add_problem(
                            "Claude Code Router advisory result "
                            f"provider_config_redacted.{config_model_field}={config_model_value!r} "
                            f"is not in {str(fam).upper()} lineage"
                        )
                config_model_ref = str(ccr_provider_config.get("model_ref") or "").strip()
                if config_model_ref:
                    config_model_ref_model = (
                        config_model_ref.split("/", 1)[1]
                        if "/" in config_model_ref
                        else config_model_ref
                    )
                    if not same_family_model(fam, config_model_ref_model):
                        add_problem(
                            "Claude Code Router advisory result "
                            f"provider_config_redacted.model_ref={config_model_ref!r} "
                            f"is not in {str(fam).upper()} lineage"
                        )
        for model_field, model_value in (
            ("expected_model", exp_model),
            ("model_id", res.get("model_id")),
            ("resolved_model", res.get("resolved_model")),
            ("model_used", res.get("model_used")),
            ("primary_model_requested", res.get("primary_model_requested")),
        ):
            model_value_text = str(model_value or "").strip()
            if model_value_text and not same_family_model(fam, model_value_text):
                add_problem(
                    f"Claude Code Router advisory result {model_field}={model_value_text!r} "
                    f"is not in {str(fam).upper()} lineage"
                )
        model_candidate_list = res.get("model_candidate_list")
        if model_candidate_list is not None:
            if not isinstance(model_candidate_list, list):
                add_problem("Claude Code Router advisory result model_candidate_list must be a list when present")
            else:
                for idx, candidate in enumerate(model_candidate_list):
                    candidate_text = str(candidate or "").strip()
                    if not candidate_text or not same_family_model(fam, candidate_text):
                        add_problem(
                            f"Claude Code Router advisory result model_candidate_list[{idx}]={candidate!r} "
                            f"is not in {str(fam).upper()} lineage"
                        )
    if res.get("model_id") != exp_model:
        add_problem(f"model_id {res.get('model_id')!r} != expected {exp_model!r}")
    add_model_restriction_problem("model_id", res.get("model_id"))
    add_model_restriction_problem("resolved_model", res.get("resolved_model"))

    result_cli = str(res.get("execution_cli") or "").lower()
    exp_cli_lower = str(exp_cli or "").lower()
    fallback_preferred_cli = str(res.get("preferred_execution_cli") or "").lower()
    fallback_from_cli = str(res.get("fallback_from_execution_cli") or "").lower()
    agy_policy_subject = (
        result_cli == "agy"
        or (
            result_fallback_applied
            and exp_cli_lower == "agy"
            and (fallback_preferred_cli == "agy" or fallback_from_cli == "agy")
        )
    )

    # v1.10.0 Slice 2 + Slice 5: AGY substrate active-restriction checks.
    # When the selected policy subject is AGY (result.execution_cli ==
    # "agy", OR a Slice 5 fallback receipt whose preferred/fallback-from
    # CLI is AGY) AND the merged intent policy is active (non-empty
    # denied_models or non-empty allowed_models), the result must record:
    #   - intent_model_restrictions snapshot (so the receipt commits
    #     to the policy the wrapper enforced, not a side-channel read);
    #   - credential_class != "unknown" (mirrors the schema's
    #     `credential-class-unobservable-under-restrictions` rule from
    #     docs/specs/v1.10.0-agy-cli-capability-schema-spec.md §5).
    # resolved_model: "cli-default-unknown" rejection is already
    # handled by model_restriction_problem above. F11 (model-
    # restrictions) and F16 (credential-provenance) fixtures exercise
    # these paths.
    if (
        not is_orch_consolidation
        and agy_policy_subject
        and (model_policy["denied"] or model_policy["allowed_sets"])
    ):
        if not isinstance(res.get("intent_model_restrictions"), dict):
            add_problem(
                "AGY-preferred receipt missing intent_model_restrictions "
                "snapshot under active model_restrictions; the receipt must "
                "commit to the policy the wrapper enforced "
                "(docs/specs/v1.10.0-agy-google-dispatch-spec.md §7; "
                "docs/specs/v1.10.0-agy-fallback-contract-spec.md §8)"
            )
        cred_class = str(res.get("credential_class") or "").lower()
        if not cred_class or cred_class == "unknown":
            add_problem(
                "credential-class-unobservable-under-restrictions: AGY "
                "receipt records credential_class missing/unknown while "
                "intent declares active model_restrictions for the selected "
                "family.execution_cli (docs/specs/v1.10.0-agy-cli-"
                "capability-schema-spec.md §5)"
            )

    # v1.10.0 Slice 2 (PR #44 round-4 fix): when an AGY receipt records
    # an intent_model_restrictions snapshot, recompute the expected
    # snapshot from the same intent+dispatch the wrapper saw and assert
    # each field matches. Otherwise a forged or stale snapshot could
    # pass through (the previous check only verified the field was a
    # dict). The recomputation reuses the verifier's own
    # merge_model_restrictions so both sides derive from the canonical
    # policy. Scope is AGY-policy-subject-only to avoid pinning the
    # legacy receipt shape for non-AGY families while still covering
    # Slice 5 fallback receipts where actual execution_cli is gemini.
    snapshot = res.get("intent_model_restrictions")
    if (
        not is_orch_consolidation
        and agy_policy_subject
        and isinstance(snapshot, dict)
    ):
        expected_denied = sorted(model_policy["denied"])
        if model_policy["allowed_sets"]:
            expected_allowed = sorted(set.intersection(*model_policy["allowed_sets"]))
        else:
            expected_allowed = []
        expected_active = bool(model_policy["denied"] or model_policy["allowed_sets"])
        # exp_cli (intent.expected_cli) is the canonical execution_cli
        # binding for this dispatch; the wrapper writes the same value
        # into the snapshot. A snapshot whose execution_cli disagrees
        # with the intent is forged or stale.
        if str(snapshot.get("family") or "") != fam:
            add_problem(
                f"intent_model_restrictions.family={snapshot.get('family')!r} "
                f"does not match dispatch family {fam!r} (forged or stale snapshot)"
            )
        if str(snapshot.get("execution_cli") or "") != exp_cli:
            add_problem(
                f"intent_model_restrictions.execution_cli={snapshot.get('execution_cli')!r} "
                f"does not match intent.expected_cli {exp_cli!r} (forged or stale snapshot)"
            )
        actual_denied = snapshot.get("denied_models")
        if actual_denied != expected_denied:
            add_problem(
                f"intent_model_restrictions.denied_models={actual_denied!r} "
                f"does not match recomputed policy {expected_denied!r} "
                "(forged or stale snapshot)"
            )
        actual_allowed = snapshot.get("allowed_models")
        if actual_allowed != expected_allowed:
            add_problem(
                f"intent_model_restrictions.allowed_models={actual_allowed!r} "
                f"does not match recomputed policy {expected_allowed!r} "
                "(forged or stale snapshot)"
            )
        if snapshot.get("active") is not expected_active:
            add_problem(
                f"intent_model_restrictions.active={snapshot.get('active')!r} "
                f"does not match recomputed policy {expected_active!r} "
                "(forged or stale snapshot)"
            )

    # P14 fallback provenance. Wrapper-time rejection is not enough for
    # committed result files: the verifier is the audit boundary for
    # dispatch-result.yaml, so fallback fields must remain same-family
    # and match the intent's pre-authorized chain when present.
    intent_fallback_models = d.get("fallback_models") or []
    fallback_fields_present = any(
        key in res
        for key in (
            "fallback_candidate_chain",
            "fallback_attempts",
            "fallback_reason",
            "primary_model_requested",
            "model_used",
        )
    )
    current_gemini_external_cli = (
        fam == "gemini"
        and not is_orch_consolidation
        and res_method == "external-cli"
        and not is_legacy_gemini_stdout_result(res)
    )
    requires_fallback_provenance = (
        fallback_fields_present
        or intent_fallback_models
        or current_gemini_external_cli
    )
    if not is_orch_consolidation and requires_fallback_provenance:
        result_chain = res.get("fallback_candidate_chain")
        if result_chain is None:
            add_problem("missing fallback_candidate_chain")
            result_chain = []
        if not isinstance(result_chain, list):
            add_problem(f"fallback_candidate_chain must be a list, got {type(result_chain).__name__}")
            result_chain = []
        if result_chain != intent_fallback_models:
            add_problem(
                f"fallback_candidate_chain {result_chain!r} != intent.fallback_models {intent_fallback_models!r}"
            )
        for model_value in result_chain:
            if not same_family_model(fam, model_value):
                add_problem(
                    f"fallback_candidate_chain contains cross-family model {model_value!r} "
                    f"for dispatch family {fam!r}"
                )
            add_model_restriction_problem("fallback_candidate_chain entry", model_value)
        primary_requested = res.get("primary_model_requested")
        add_model_restriction_problem("primary_model_requested", primary_requested)
        attempts = res.get("fallback_attempts")
        if attempts is None:
            add_problem("missing fallback_attempts")
            attempts = []
        if not isinstance(attempts, list):
            add_problem(f"fallback_attempts must be a list, got {type(attempts).__name__}")
            attempts = []
        primary_attempts = []
        successful_fallbacks = []
        fallback_attempt_count = 0
        # i205 R3: a FAILED OpenCode-route result whose bound failure class is a
        # LOCAL substrate class records a suppressed fallback chain — see the
        # per-attempt rule below.
        opencode_local_class_suppressed_fallback = (
            (result_is_opencode_advisory_route or result_is_opencode_attested_route)
            and res_status == "failed"
            and str(res.get("opencode_dispatch_failure_class") or "")
            in {"local-cli-error", "sandbox-filesystem-denied"}
        )
        for attempt in attempts:
            if not isinstance(attempt, dict):
                add_problem(f"fallback_attempts entry must be a mapping, got {type(attempt).__name__}")
                continue
            requested = str(attempt.get("model_requested") or "").strip()
            mode_value = attempt.get("mode")
            add_model_restriction_problem("fallback_attempts model_requested", requested)
            attempt_exit_code = attempt.get("exit_code")
            try:
                attempt_exit_int = int(attempt_exit_code)
            except (TypeError, ValueError):
                add_problem(f"fallback_attempts entry exit_code={attempt_exit_code!r} is not an integer")
                attempt_exit_int = None
            if mode_value == "primary":
                primary_attempts.append(attempt)
                if attempt.get("attempt") != 1:
                    add_problem(f"primary fallback_attempts entry has attempt={attempt.get('attempt')!r}, expected 1")
            elif mode_value == "fallback":
                fallback_attempt_count += 1
                if attempt.get("detected_429") is True and not has_429_evidence(attempt.get("stderr_tail_200")):
                    add_problem(
                        "fallback attempt has detected_429=true but "
                        "stderr_tail_200 has no 429 evidence"
                    )
                if requested not in intent_fallback_models:
                    add_problem(
                        f"fallback attempt model_requested={requested!r} is not in intent.fallback_models "
                        f"{intent_fallback_models!r}"
                    )
                if not same_family_model(fam, requested):
                    add_problem(
                        f"fallback attempt model_requested={requested!r} is not in dispatch family {fam!r}"
                    )
                expected_attempt_number = fallback_attempt_count + 1
                expected_chain_index = fallback_attempt_count - 1
                if expected_chain_index < len(intent_fallback_models):
                    expected_fallback_model = intent_fallback_models[expected_chain_index]
                    if requested != expected_fallback_model:
                        add_problem(
                            f"fallback attempt {expected_attempt_number} model_requested={requested!r} "
                            f"!= intent.fallback_models[{expected_chain_index}] {expected_fallback_model!r}"
                        )
                if attempt.get("attempt") != expected_attempt_number:
                    add_problem(
                        f"fallback attempt model_requested={requested!r} has attempt={attempt.get('attempt')!r}, "
                        f"expected {expected_attempt_number}"
                    )
                if attempt_exit_int == 0:
                    if attempt.get("stdout_substantive") is not True:
                        add_problem(
                            f"successful fallback attempt model_requested={requested!r} "
                            "requires stdout_substantive=true"
                        )
                    elif opencode_local_class_suppressed_fallback:
                        # i205 R3 — EITHER local class suppresses wrapper fallback
                        # PER ATTEMPT. The producer refuses to accept a fallback
                        # attempt whose raw capture bound a LOCAL substrate class
                        # (local-cli-error / sandbox-filesystem-denied), even when
                        # that attempt exited 0 with verdict-shaped stdout, and it
                        # runs no later fallback. Inferring "successful fallback"
                        # from the exit code alone would contradict the producer
                        # and make the suppressed dispatch unverifiable
                        # (split-brain). Scoped to FAILED OpenCode-route results
                        # carrying a bound local class; every other family, route,
                        # and historical row keeps the existing inference.
                        pass
                    else:
                        successful_fallbacks.append(attempt)
            elif mode_value:
                add_problem(f"fallback_attempts entry mode={mode_value!r} is not primary|fallback")
            elif requested and not same_family_or_delegated_model(fam, requested):
                add_problem(
                    f"primary attempt model_requested={requested!r} is not in dispatch family {fam!r}"
                )
        if len(primary_attempts) != 1:
            add_problem(f"fallback_attempts must include exactly one primary attempt, got {len(primary_attempts)}")
        else:
            primary_requested_norm = str(primary_requested or "").strip()
            primary_attempt_requested = str(primary_attempts[0].get("model_requested") or "").strip()
            if primary_attempt_requested != primary_requested_norm:
                add_problem(
                    f"primary attempt model_requested={primary_attempt_requested!r} "
                    f"!= primary_model_requested {primary_requested_norm!r}"
                )
        if fallback_attempt_count > 2:
            add_problem(f"fallback_attempts contains {fallback_attempt_count} fallback attempts; max is 2")
        if fallback_attempt_count > len(intent_fallback_models):
            add_problem(
                f"fallback_attempts contains {fallback_attempt_count} fallback attempts but "
                f"intent.fallback_models declares {len(intent_fallback_models)}"
            )
        fallback_reason = res.get("fallback_reason")
        if fallback_reason is None:
            add_problem("missing fallback_reason")
        elif not (
            fallback_reason == "none"
            or fallback_reason == "429_no_fallback_models"
            or fallback_reason == "429_no_fallback_for_agy_substrate"
            or re.match(r"^429_on_primary_.+$", str(fallback_reason))
            or re.match(r"^429_exhausted_after_[0-2]_fallbacks$", str(fallback_reason))
        ):
            add_problem(
                f"fallback_reason={fallback_reason!r} is not one of the documented fallback reason shapes"
            )
        if primary_requested and not same_family_or_delegated_model(fam, primary_requested):
            add_problem(
                f"primary_model_requested={primary_requested!r} is not in dispatch family {fam!r}"
            )
        model_used = res.get("model_used")
        if model_used and not same_family_or_delegated_model(fam, model_used):
            add_problem(f"model_used={model_used!r} is not in dispatch family {fam!r}")
        add_model_restriction_problem("model_used", model_used)
        if fallback_attempt_count == 0 and str(fallback_reason or "") in {"429_on_primary_", "429_exhausted_after_0_fallbacks"}:
            add_problem(f"fallback_reason={fallback_reason!r} cannot be used without fallback attempts")
        if fallback_attempt_count == 0 and str(fallback_reason or "").startswith("429_on_primary_"):
            add_problem(f"fallback_reason={fallback_reason!r} cannot be used without fallback attempts")
        if fallback_attempt_count > 0 and str(fallback_reason or "") == "none":
            add_problem("fallback_reason='none' is inconsistent with recorded fallback attempts")
        if str(fallback_reason or "") in ("429_no_fallback_models", "429_no_fallback_for_agy_substrate") and fallback_attempt_count > 0:
            add_problem(f"fallback_reason={fallback_reason!r} is inconsistent with recorded fallback attempts")
        if res_status == "completed" and str(fallback_reason or "") in ("429_no_fallback_models", "429_no_fallback_for_agy_substrate"):
            add_problem(f"fallback_reason={fallback_reason!r} is inconsistent with completed result")
        if (
            str(fallback_reason or "") == "429_no_fallback_for_agy_substrate"
            and res.get("gemini_via_agy_substrate") is not True
        ):
            add_problem(
                "fallback_reason='429_no_fallback_for_agy_substrate' requires "
                "result.gemini_via_agy_substrate=true (v1.10.0 Slice 2 AGY refusal scope)"
            )
        if successful_fallbacks and not str(fallback_reason or "").startswith("429_on_primary_"):
            add_problem(
                f"fallback_reason={fallback_reason!r} does not record primary 429 when a fallback succeeded"
            )
        if successful_fallbacks and str(fallback_reason or "").startswith("429_exhausted_after_"):
            add_problem(f"fallback_reason={fallback_reason!r} is inconsistent with successful fallback attempt")
        if fallback_attempt_count > 0 and not successful_fallbacks and str(fallback_reason or "").startswith("429_on_primary_"):
            add_problem(f"fallback_reason={fallback_reason!r} records fallback success but no fallback attempt succeeded")
        if str(fallback_reason or "").startswith("429_exhausted_after_"):
            expected_exhausted = f"429_exhausted_after_{fallback_attempt_count}_fallbacks"
            if fallback_reason != expected_exhausted:
                add_problem(
                    f"fallback_reason={fallback_reason!r} != expected {expected_exhausted!r} "
                    f"from recorded fallback attempts"
                )
        if res_status == "completed":
            resolved_model = str(res.get("resolved_model") or "").strip()
            model_used_norm = str(model_used or "").strip()
            if successful_fallbacks:
                successful_model = str(successful_fallbacks[-1].get("model_requested") or "").strip()
                if model_used_norm != successful_model:
                    add_problem(
                        f"model_used={model_used_norm!r} does not match successful fallback "
                        f"model_requested={successful_model!r}"
                    )
            elif fallback_attempt_count > 0:
                add_problem("completed result records fallback attempts but no successful fallback attempt")
            elif resolved_model and model_used_norm != resolved_model:
                add_problem(
                    f"model_used={model_used_norm!r} != resolved_model {resolved_model!r} "
                    "for primary/no-fallback result"
                )
        if primary_attempts:
            primary_attempt = primary_attempts[0]
            primary_exit = primary_attempt.get("exit_code")
            primary_detected_429 = primary_attempt.get("detected_429") is True
            wrapper_classification = str(res.get("wrapper_429_classification") or "none")
            try:
                primary_exit_int = int(primary_exit)
            except (TypeError, ValueError):
                primary_exit_int = None
            if fallback_attempt_count > 0:
                if not primary_detected_429:
                    add_problem("recorded fallback attempts require primary detected_429=true")
                elif not has_429_evidence(primary_attempt.get("stderr_tail_200")):
                    add_problem(
                        "primary attempt has detected_429=true but "
                        "stderr_tail_200 has no 429 evidence"
                    )
                primary_stdout_substantive = primary_attempt.get("stdout_substantive")
                if primary_exit_int == 0:
                    if fam == "gemini":
                        if primary_stdout_substantive is not False:
                            add_problem(
                                "recorded fallback attempts require primary failure or "
                                "Gemini stdout_substantive=false evidence"
                            )
                    else:
                        add_problem(
                            "recorded fallback attempts require nonzero primary exit for "
                            f"dispatch family {fam!r}"
                        )
                if successful_fallbacks and wrapper_classification != "recovered-by-wrapper-fallback":
                    add_problem(
                        f"wrapper_429_classification={wrapper_classification!r} must be "
                        "'recovered-by-wrapper-fallback' when a fallback attempt succeeds"
                    )
                if not successful_fallbacks and wrapper_classification != "failed-fallback-exhausted":
                    add_problem(
                        f"wrapper_429_classification={wrapper_classification!r} must be "
                        "'failed-fallback-exhausted' when recorded fallback attempts do not succeed"
                    )
            elif res_status == "completed" and primary_exit_int != 0:
                add_problem(
                    f"completed primary/no-fallback result has primary attempt exit_code={primary_exit!r}"
                )
            elif fallback_attempt_count == 0 and current_gemini_external_cli:
                if primary_detected_429:
                    if not has_429_evidence(primary_attempt.get("stderr_tail_200")):
                        add_problem(
                            "primary attempt has detected_429=true but "
                            "stderr_tail_200 has no 429 evidence"
                        )
                    if primary_exit_int == 0 and res_status == "completed":
                        expected_classification = "recovered-internal-retry"
                    elif primary_exit_int == 0:
                        expected_classification = "failed-exit0-non-substantive"
                    elif primary_exit_int is None:
                        expected_classification = None
                    else:
                        expected_classification = "failed-nonzero"
                    if expected_classification and wrapper_classification != expected_classification:
                        add_problem(
                            f"wrapper_429_classification={wrapper_classification!r} must be "
                            f"{expected_classification!r} for primary/no-fallback detected_429 result"
                        )
                elif wrapper_classification != "none":
                    add_problem(
                        f"wrapper_429_classification={wrapper_classification!r} must be 'none' "
                        "when primary detected_429=false and no fallback ran"
                    )
            if (
                fallback_attempt_count == 0
                and primary_detected_429
                and primary_exit_int not in (None, 0)
                and fallback_reason not in ("429_no_fallback_models", "429_no_fallback_for_agy_substrate")
            ):
                add_problem(
                    f"fallback_reason={fallback_reason!r} inconsistent with primary 429 failure "
                    "and no recorded fallback attempts"
                )

    # B3.5 (R-9). Auditable selection evidence. When intent declared
    # expected_model: auto, the result MUST carry the probe provenance
    # fields so a future reviewer can reproduce or audit the selection.
    # Missing fields indicate either a hand-authored result (ownership
    # invariant violation) or a wrapper invocation that pre-dates v1.3
    # R-2. Either case fails the integrity check.
    if exp_model == "auto" and not is_orch_consolidation:
        required_r9_fields = {
            "resolved_model":                 "non-empty model identifier observed post-dispatch",
            "model_probe_command":            "non-empty string naming the probe/resolution mechanism",
            "model_selection_rule":           "non-empty string naming the rule applied",
            "model_selection_rule_version":   "non-empty string pinning the rule version",
        }
        for field, hint in required_r9_fields.items():
            val = res.get(field)
            if not val:
                add_problem(
                    f"R-9 missing/empty {field!r} (intent.expected_model=auto "
                    f"requires {hint}; see templates/02-phase-dispatch-handoff.md "
                    f"§ Dispatch provenance contract)"
                )
        cands = res.get("model_candidate_list")
        if cands is None or not isinstance(cands, list):
            add_problem(
                f"R-9 missing/invalid 'model_candidate_list' (intent.expected_model=auto "
                f"requires a list of observed candidates, possibly ['cli-config-default'])"
            )

    # B4. Expected artifact exists + realpath under review-board/.
    # Also B5: hash matches.
    artifact_path = res.get("artifact_path", exp_artifact)
    if artifact_path != exp_artifact:
        add_problem(f"artifact_path {artifact_path!r} != expected {exp_artifact!r}")

    # Resolve artifact against repo root via shared helper. F4: realpath
    # must live under the configured artifact root — the previous
    # substring check would accept any repo that happened to contain a
    # path segment called "review-board" (including symlinks to
    # external paths).
    resolved_artifact = resolve_artifact_path(bundle, artifact_path, rb_lexical)

    # F26: reject a symlink at ANY component along the lexical path.
    # Without this, a post-parse plant (either a leaf symlink — F25 —
    # or a parent-component symlink that F25 missed) would pass the
    # boundary check and the hash recomputation would hash the symlink
    # target. Use first_symlink_component() which walks review-board
    # → leaf.
    sym_component = first_symlink_component(resolved_artifact, rb_lexical)
    if result_is_opencode_advisory_route and res_status == "failed":
        claimed_hash = res.get("artifact_sha256", "")
        if claimed_hash != "sha256:missing":
            add_problem(
                "failed OpenCode advisory route without a verdict artifact "
                "must record artifact_sha256='sha256:missing'"
            )
    elif sym_component is not None:
        add_problem(
            f"expected_artifact traverses a symlink at {sym_component} → "
            f"{sym_component.resolve()}"
        )
    elif not resolved_artifact.is_file():
        add_problem(f"expected_artifact not on disk: {resolved_artifact}")
    else:
        resolved_real = resolved_artifact.resolve()
        rp = str(resolved_real)
        try:
            resolved_real.relative_to(review_board_root)
        except ValueError:
            add_problem(f"artifact realpath not under {review_board_root}: {rp}")
        if under_invalidated(resolved_real):
            add_problem(f"artifact realpath sits under _invalidated/: {rp}")

        # B5. Hash match.
        actual_hash = sha256_file(resolved_artifact)
        claimed_hash = res.get("artifact_sha256", "")
        if not claimed_hash:
            add_problem("result missing artifact_sha256")
        elif actual_hash != claimed_hash:
            add_problem(f"artifact_sha256 mismatch: on-disk {actual_hash} vs result {claimed_hash}")
        elif redaction_scan_in_scope:
            artifact_text = resolved_artifact.read_text(encoding="utf-8", errors="replace")
            # G1: committed-artifact RE-SCAN → scan_committed_artifact so a
            # hash-pinned at-rest exemption can grandfather §11 historical GLM
            # prose. Repo-relative path (canonical_repo_path_key) is the registry
            # key; repo_root is the bundle root that locates the registry.
            _artifact_rel = canonical_repo_path_key(artifact_path, rb_lexical)
            for redaction_problem in scan_committed_artifact(
                _artifact_rel,
                artifact_text,
                f"{did} artifact",
                bundle_root=repo_root,
                allowed_high_entropy_tokens=allowed_high_entropy_tokens,
            ):
                add_problem(f"route-redaction: {redaction_problem}")

        # F38: a promoted OpenCode sibling file must itself be verdict-
        # shaped on disk (the wrapper validated shape before promotion;
        # this re-asserts it independently so a forged receipt naming a
        # non-verdict artifact is rejected).
        if res.get("artifact_source") == "opencode_written_file_promoted":
            _f38_disk = resolved_artifact.read_text(encoding="utf-8", errors="replace")
            if classify_verdict_shape(_f38_disk).get("shape") != "verdict_shaped":
                add_problem(
                    "F38: promoted OpenCode artifact is not verdict-shaped on disk"
                )

        is_gemini_external_cli = fam == "gemini" and not is_orch_consolidation
        is_legacy_gemini = is_gemini_external_cli and is_legacy_gemini_stdout_result(res)
        if is_gemini_external_cli and not is_legacy_gemini:
            for required_field in (
                "artifact_source",
                "artifact_write_conflict",
                "artifact_prewrite_sha256",
                "wrapper_429_classification",
            ):
                if required_field not in res:
                    add_problem(
                        f"Gemini external-cli result missing {required_field!r} "
                        "(omitted fields require an allowlisted historical result key)"
                    )
            gemini_artifact_source = res.get("artifact_source")
            if gemini_artifact_source not in {"raw_stdout", "agy_transcript_final"}:
                add_problem(
                    f"Gemini wrapper result artifact_source={gemini_artifact_source!r} "
                    "must be 'raw_stdout' or the narrow AGY transcript-final source"
                )
            raw_path_value = res.get("raw_output_path")
            if not raw_path_value:
                add_problem("Gemini raw_stdout artifact result missing raw_output_path")
            else:
                raw_path = resolve_artifact_path(bundle, raw_path_value, rb_lexical)
                try:
                    raw_path.resolve().relative_to((rb_lexical / ".raw").resolve())
                except ValueError:
                    add_problem(
                        f"Gemini raw_output_path not anchored under {(rb_lexical / '.raw').resolve()}: {raw_path}"
                    )
                if not raw_path.is_file():
                    add_problem(f"Gemini raw_output_path file missing: {raw_path}")
                else:
                    artifact_bytes = resolved_artifact.read_bytes()
                    # Preserve the historical raw-stdout mismatch check for
                    # any missing or unknown discriminator as well.  Only a
                    # fully declared Issue #212 sidecar may take the narrow
                    # alternate validation branch.
                    if gemini_artifact_source != "agy_transcript_final":
                        raw_bytes = normalized_gemini_stdout_bytes(raw_path)
                        if artifact_bytes != raw_bytes:
                            add_problem(
                                "Gemini raw_stdout canonical mismatch: artifact bytes do not equal "
                                "normalized raw stdout"
                            )
                        if res_status == "completed" and not is_verdict_shaped_gemini_stdout(raw_path):
                            add_problem(
                                "Gemini completed external-cli result raw stdout is empty or not "
                                "verdict-shaped (requires verdict frontmatter, heading, and body)"
                            )
                    elif gemini_artifact_source == "agy_transcript_final":
                        # Issue #212: accept the structured terminal AGY model
                        # response only with a complete portable evidence chain.
                        if not (
                            str(exp_cli or "").lower() == "agy"
                            and str(res.get("execution_cli") or "").lower() == "agy"
                            and res.get("gemini_via_agy_substrate") is True
                        ):
                            add_problem(
                                "AGY transcript-final source requires Gemini intent/result execution_cli=agy "
                                "and gemini_via_agy_substrate=true"
                            )
                        required_final_fields = (
                            "agy_transcript_final_path",
                            "agy_transcript_final_sha256",
                            "agy_transcript_capture_log_sha256",
                            "agy_transcript_full_sha256",
                            "agy_transcript_conversation_sha256",
                            "agy_transcript_planner_response_count",
                            "agy_transcript_raw_reconstruction_sha256",
                            "agy_transcript_final_protocol",
                            "agy_transcript_final_phase",
                            "agy_transcript_binding_path",
                            "agy_transcript_binding_sha256",
                            "agy_transcript_binding_protocol",
                            "agy_log_file_supported",
                            "agy_log_path",
                            "agy_log_hash",
                        )
                        for field in required_final_fields:
                            if field not in res or res.get(field) in (None, ""):
                                add_problem(
                                    f"AGY transcript-final result missing {field!r}"
                                )
                        for field in (
                            "agy_transcript_final_sha256",
                            "agy_transcript_capture_log_sha256",
                            "agy_transcript_full_sha256",
                            "agy_transcript_conversation_sha256",
                            "agy_transcript_raw_reconstruction_sha256",
                            "agy_transcript_binding_sha256",
                            "agy_log_hash",
                        ):
                            value = res.get(field)
                            if value and not PROBE_HASH_RE.match(str(value)):
                                add_problem(
                                    f"AGY transcript-final {field} must be sha256:<64 hex>"
                                )
                        if res.get("agy_transcript_final_protocol") != AGY_TRANSCRIPT_PROTOCOL:
                            add_problem(
                                "AGY transcript-final protocol is missing or unsupported"
                            )
                        if res.get("agy_transcript_binding_protocol") != AGY_TRANSCRIPT_BINDING_PROTOCOL:
                            add_problem(
                                "AGY transcript-final binding protocol is missing or unsupported"
                            )
                        if res.get("agy_log_file_supported") is not True:
                            add_problem(
                                "AGY transcript-final source requires a wrapper-owned --log-file capture"
                            )
                        if not isinstance(res.get("agy_transcript_planner_response_count"), int) or res.get("agy_transcript_planner_response_count") < 1:
                            add_problem(
                                "AGY transcript-final planner response count must be a positive integer"
                            )
                        if res.get("agy_transcript_raw_reconstruction_sha256") != res.get("raw_output_hash"):
                            add_problem(
                                "AGY transcript-final raw reconstruction hash must equal raw_output_hash"
                            )
                        if res.get("agy_transcript_capture_log_sha256") != res.get("agy_log_hash"):
                            add_problem(
                                "AGY transcript-final capture-time log hash must equal the later binding log hash"
                            )

                        # P1 phase authority: the terminal response must bind
                        # to an explicit phase in the dispatch-intent row. The
                        # result's phase field is evidence to cross-check, not
                        # an authority source; a forged result cannot select
                        # its own F35 phase.
                        intent_phase_raw = d.get("phase")
                        if not isinstance(intent_phase_raw, str) or not intent_phase_raw.strip():
                            intent_phase = ""
                            add_problem(
                                "AGY transcript-final source requires a non-empty dispatch-intent phase"
                            )
                        else:
                            intent_phase = intent_phase_raw.strip()
                        if res.get("agy_transcript_final_phase") != intent_phase:
                            add_problem(
                                "AGY transcript-final phase must equal the independently authored "
                                "dispatch-intent phase"
                            )
                        expected_deliverable = str(intent.get("deliverable_id") or "").strip()
                        if not expected_deliverable:
                            add_problem(
                                "AGY transcript-final source requires a non-empty intent deliverable_id"
                            )

                        # The raw --log-file is portable evidence too. Its
                        # marker-bound conversation hash is recomputed here;
                        # CI never reads HOME or transcript_full.jsonl.
                        agy_log_path_value = res.get("agy_log_path")
                        agy_log_path = None
                        if not isinstance(agy_log_path_value, str) or not agy_log_path_value:
                            add_problem("AGY transcript-final log path is missing or invalid")
                        else:
                            agy_log_path = resolve_artifact_path(bundle, agy_log_path_value, rb_lexical)
                            agy_log_symlink = first_symlink_component(agy_log_path, rb_lexical)
                            agy_log_safe = True
                            try:
                                agy_log_path.resolve().relative_to((rb_lexical / ".raw").resolve())
                            except ValueError:
                                agy_log_safe = False
                                add_problem(
                                    f"AGY transcript-final log path is not anchored under {(rb_lexical / '.raw').resolve()}: {agy_log_path}"
                                )
                            if agy_log_symlink is not None:
                                agy_log_safe = False
                                add_problem(
                                    f"AGY transcript-final log path traverses a symlink at {agy_log_symlink}"
                                )
                            if agy_log_safe and not agy_log_path.is_file():
                                add_problem("AGY transcript-final log file missing")
                                agy_log_path = None
                            elif agy_log_safe:
                                if sha256_file(agy_log_path) != res.get("agy_log_hash"):
                                    add_problem("AGY transcript-final log hash mismatch")
                                conversation_id, conversation_problem = agy_log_conversation_id(agy_log_path)
                                if conversation_problem:
                                    add_problem(
                                        f"AGY transcript-final log replay: {conversation_problem}"
                                    )
                                elif (
                                    "sha256:" + hashlib.sha256(
                                        conversation_id.encode("ascii")
                                    ).hexdigest()
                                    != res.get("agy_transcript_conversation_sha256")
                                ):
                                    add_problem(
                                        "AGY transcript-final conversation hash does not match the wrapper log"
                                    )

                        # The binding is a compact, hash-pinned declaration of
                        # exactly which portable files and intent authority the
                        # dispatcher used. Reject a renamed, partial, unknown,
                        # or result-only binding rather than falling back to a
                        # self-asserted sidecar source.
                        binding_path_value = res.get("agy_transcript_binding_path")
                        binding_doc = None
                        if not isinstance(binding_path_value, str) or not binding_path_value:
                            add_problem("AGY transcript-final binding path is missing or invalid")
                        else:
                            binding_path = resolve_artifact_path(bundle, binding_path_value, rb_lexical)
                            binding_symlink = first_symlink_component(binding_path, rb_lexical)
                            binding_safe = True
                            try:
                                binding_path.resolve().relative_to((rb_lexical / ".raw").resolve())
                            except ValueError:
                                binding_safe = False
                                add_problem(
                                    f"AGY transcript-final binding path is not anchored under {(rb_lexical / '.raw').resolve()}: {binding_path}"
                                )
                            if binding_symlink is not None:
                                binding_safe = False
                                add_problem(
                                    f"AGY transcript-final binding path traverses a symlink at {binding_symlink}"
                                )
                            if binding_safe and not binding_path.is_file():
                                add_problem("AGY transcript-final binding file missing")
                            elif binding_safe:
                                try:
                                    binding_bytes = binding_path.read_bytes()
                                    binding_doc = json.loads(binding_bytes.decode("utf-8"))
                                except (OSError, UnicodeDecodeError, json.JSONDecodeError):
                                    binding_doc = None
                                    add_problem("AGY transcript-final binding is not valid UTF-8 JSON")
                                if sha256_file(binding_path) != res.get("agy_transcript_binding_sha256"):
                                    add_problem("AGY transcript-final binding hash mismatch")

                        if not isinstance(binding_doc, dict):
                            if binding_doc is not None:
                                add_problem("AGY transcript-final binding must be a JSON object")
                        else:
                            required_binding_keys = {
                                "schema_version",
                                "protocol",
                                "capture_source",
                                "capture_id",
                                "dispatch_id",
                                "intent_path",
                                "intent_sha256",
                                "intent_phase",
                                "receipt_phase",
                                "family",
                                "role",
                                "deliverable_id",
                                "prompt_path",
                                "prompt_sha256",
                                "agy_log_path",
                                "agy_log_sha256",
                                "capture_log_sha256",
                                "conversation_sha256",
                                "raw_output_path",
                                "raw_output_sha256",
                                "terminal_sidecar_path",
                                "terminal_sidecar_sha256",
                                "terminal_protocol",
                                "transcript_full_sha256",
                                "planner_response_count",
                                "raw_reconstruction_sha256",
                            }
                            seen_binding_keys = set(binding_doc)
                            if seen_binding_keys != required_binding_keys:
                                missing = sorted(required_binding_keys - seen_binding_keys)
                                extra = sorted(seen_binding_keys - required_binding_keys)
                                add_problem(
                                    "AGY transcript-final binding schema is not exact "
                                    f"(missing={missing!r}, extra={extra!r})"
                                )
                            expected_intent_path = repo_relative_path_or_none(intent_path)
                            if expected_intent_path is None:
                                add_problem(
                                    "AGY transcript-final intent is not portable under the verifier repository root"
                                )
                                expected_intent_hash = ""
                            else:
                                try:
                                    expected_intent_hash = sha256_file(intent_path)
                                except OSError:
                                    expected_intent_hash = ""
                                    add_problem("AGY transcript-final intent file cannot be re-hashed")
                            expected_binding = {
                                "schema_version": 1,
                                "protocol": AGY_TRANSCRIPT_BINDING_PROTOCOL,
                                "capture_source": AGY_TRANSCRIPT_BINDING_SOURCE,
                                "capture_id": res.get("capture_id"),
                                "dispatch_id": did,
                                "intent_path": expected_intent_path,
                                "intent_sha256": expected_intent_hash,
                                "intent_phase": intent_phase,
                                "family": fam,
                                "role": role,
                                "deliverable_id": expected_deliverable,
                                "prompt_path": res.get("prompt_path"),
                                "prompt_sha256": res.get("prompt_sha256"),
                                "agy_log_path": res.get("agy_log_path"),
                                "agy_log_sha256": res.get("agy_log_hash"),
                                "capture_log_sha256": res.get("agy_transcript_capture_log_sha256"),
                                "conversation_sha256": res.get("agy_transcript_conversation_sha256"),
                                "raw_output_path": res.get("raw_output_path"),
                                "raw_output_sha256": res.get("raw_output_hash"),
                                "terminal_sidecar_path": res.get("agy_transcript_final_path"),
                                "terminal_sidecar_sha256": res.get("agy_transcript_final_sha256"),
                                "terminal_protocol": AGY_TRANSCRIPT_PROTOCOL,
                                "transcript_full_sha256": res.get("agy_transcript_full_sha256"),
                                "planner_response_count": res.get("agy_transcript_planner_response_count"),
                                "raw_reconstruction_sha256": res.get("agy_transcript_raw_reconstruction_sha256"),
                            }
                            for field, expected_value in expected_binding.items():
                                if binding_doc.get(field) != expected_value:
                                    add_problem(
                                        f"AGY transcript-final binding {field!r} does not match portable provenance"
                                    )
                            binding_receipt_phase = binding_doc.get("receipt_phase")
                            if (
                                binding_receipt_phase is not None
                                and (
                                    not isinstance(binding_receipt_phase, str)
                                    or binding_receipt_phase != intent_phase
                                )
                            ):
                                add_problem(
                                    "AGY transcript-final binding receipt_phase must be null or equal intent_phase"
                                )

                        final_path_value = res.get("agy_transcript_final_path")
                        if not isinstance(final_path_value, str) or not final_path_value:
                            add_problem("AGY transcript-final path is missing or invalid")
                        else:
                            final_path = resolve_artifact_path(bundle, final_path_value, rb_lexical)
                            final_symlink = first_symlink_component(final_path, rb_lexical)
                            final_path_safe = True
                            try:
                                final_path.resolve().relative_to((rb_lexical / ".raw").resolve())
                            except ValueError:
                                final_path_safe = False
                                add_problem(
                                    f"AGY transcript-final path is not anchored under {(rb_lexical / '.raw').resolve()}: {final_path}"
                                )
                            if final_symlink is not None:
                                final_path_safe = False
                                add_problem(
                                    f"AGY transcript-final path traverses a symlink at {final_symlink}"
                                )
                            if not final_path_safe:
                                pass
                            elif not final_path.is_file():
                                add_problem("AGY transcript-final sidecar file missing")
                            else:
                                final_bytes = final_path.read_bytes()
                                if artifact_bytes != final_bytes:
                                    add_problem(
                                        "AGY transcript-final artifact bytes do not equal the captured terminal sidecar"
                                    )
                                if sha256_file(final_path) != res.get("agy_transcript_final_sha256"):
                                    add_problem(
                                        "AGY transcript-final sidecar hash mismatch"
                                    )
                                for replay_problem in verify_agy_terminal_sidecar(
                                    raw_bytes=raw_path.read_bytes(),
                                    sidecar_bytes=final_bytes,
                                    phase=intent_phase,
                                    role=str(role or ""),
                                    family=str(fam or ""),
                                    deliverable_id=expected_deliverable,
                                ):
                                    add_problem(f"AGY transcript-final replay: {replay_problem}")

        _agy_final_fields = (
            "agy_transcript_final_path",
            "agy_transcript_final_sha256",
            "agy_transcript_capture_log_sha256",
            "agy_transcript_full_sha256",
            "agy_transcript_conversation_sha256",
            "agy_transcript_planner_response_count",
            "agy_transcript_raw_reconstruction_sha256",
            "agy_transcript_final_protocol",
            "agy_transcript_final_phase",
            "agy_transcript_binding_path",
            "agy_transcript_binding_sha256",
            "agy_transcript_binding_protocol",
        )
        if res.get("artifact_source") != "agy_transcript_final" and any(
            field in res for field in _agy_final_fields
        ):
            add_problem(
                "AGY transcript-final provenance fields are present without "
                "artifact_source='agy_transcript_final'"
            )
        if res.get("artifact_source") == "agy_transcript_final" and not is_gemini_external_cli:
            add_problem(
                "AGY transcript-final source is only valid for a Gemini external-cli dispatch"
            )

        # B8. Verdict frontmatter MUST NOT carry execution_provider at all.
        # Doctrine (templates/02 § Ownership invariants): the field is
        # reserved for wrapper-injected provenance in v1.4+; in v1.3 the
        # worker's body + frontmatter must be silent on it. Prior revision
        # WARNed on a matching self-report; that was too lenient because
        # it trained reviewers to write a field the contract says must be
        # absent. Any presence → FAIL.
        fm, body_labels, fm_errors = parse_verdict_frontmatter(resolved_artifact)
        for fm_error in fm_errors:
            add_problem(fm_error)
        if "execution_provider" in fm:
            self_reported = fm["execution_provider"]
            add_problem(
                f"verdict frontmatter carries execution_provider={self_reported!r} "
                f"(worker-owned field; must be absent in v1.3)"
            )
        if fm.get("role") and fm.get("role") != role:
            add_problem(
                f"verdict frontmatter role={fm.get('role')!r} != intent.role {role!r}"
            )

        # B8.5 self-review detection — F34 (v1.7.0, Issue #18) supersedes
        # the legacy R-25 proxy with explicit dispatch identity split.
        #
        # Legacy semantics (≤v1.6.2 intents with only
        # `authoring_session_family`): reviewer family == orchestrator
        # session family is treated as self-review (advisory_ok=True,
        # i.e. downgraded to an advisory note only for advisory_only
        # intent entries; otherwise a normal failure). Tight in
        # the common case where the orchestrator authored the
        # deliverable; loose when the orchestrator session is a
        # substrate routing other-family dispatches.
        #
        # F34 semantics (v1.7.0 intents with explicit
        # `deliverable_author_family[ies]`): true self-review means
        # reviewer family overlaps a deliverable-author family — NOT
        # merely that the orchestrator session family routed the
        # dispatch. Cross-family substrate routing (e.g., Claude-authored
        # artifact reviewed by GPT through Codex) no longer trips
        # B8.5 just because the orchestrator session is GPT-family.
        # When the overlap holds, the verdict MUST carry
        # `self_review: true` and the manifest's
        # `self_review_caveats[]` entry must apply (manifest-level
        # enforcement is verify-p3.sh's job). Failure is hard
        # (not advisory_ok=True) for v1.7.0 intents.
        verdict_family = fm.get("family")
        if (
            verdict_family
            and not is_orch_consolidation
            and not fm.get("self_review")
        ):
            if explicit_identity_intent:
                if verdict_family in deliverable_author_families:
                    add_problem(
                        f"B8.5 self-review (F34, v1.7.0): reviewer family "
                        f"{verdict_family!r} overlaps "
                        f"intent.deliverable_author_families="
                        f"{sorted(deliverable_author_families)!r}; "
                        f"P13 Rule 2 requires `self_review: true` in verdict "
                        f"frontmatter plus a matching manifest "
                        f"`self_review_caveats[]` entry. "
                        f"Identities: reviewer={verdict_family!r}, "
                        f"deliverable_author(s)="
                        f"{sorted(deliverable_author_families)!r}, "
                        f"meta_orchestrator_family="
                        f"{meta_orchestrator_family!r}, "
                        f"authoring_session_family (legacy proxy)="
                        f"{authoring_session_family!r}."
                    )
            elif (
                authoring_session_family
                and verdict_family == authoring_session_family
            ):
                add_problem(
                    f"B8.5 self-review (legacy proxy): verdict family="
                    f"{verdict_family!r} matches "
                    f"intent.authoring_session_family="
                    f"{authoring_session_family!r}; P13 Rule 2 requires "
                    f"`self_review: true` in frontmatter for cross-role "
                    f"self-review. v1.7.0 intents should declare "
                    f"`deliverable_author_family[ies]` for explicit "
                    f"identity-based enforcement (F34 / Issue #18)."
                , advisory_ok=True)

        # B9. Evidence-cap post-scan.
        if intent_cap is not None and not is_orch_consolidation:
            cap_r = cap_rank.get(intent_cap, -1)
            if cap_r < 0:
                add_problem(f"unknown evidence_cap in intent: {intent_cap}")
            else:
                fm_labels = set(fm.get("evidence_labels_used") or [])
                all_labels = fm_labels | body_labels
                over_cap = [l for l in all_labels if cap_rank.get(l, -1) > cap_r]
                if over_cap:
                    add_problem(
                        f"evidence-cap violation: intent.evidence_cap={intent_cap!r} "
                        f"but verdict uses {sorted(over_cap)}"
                    , advisory_ok=True)
                # Also result.evidence_cap_violations must be 0.
                rv = res.get("evidence_cap_violations", 0)
                try:
                    if int(rv) != 0:
                        add_problem(f"result.evidence_cap_violations={rv} (must be 0)", advisory_ok=True)
                except (TypeError, ValueError):
                    add_problem(f"result.evidence_cap_violations invalid: {rv!r}", advisory_ok=True)

        # B9.1 (Issue #87 / i87-lean). Prompt-mode provenance is ADVISORY dispatch
        # metadata that shapes only the ASK sent to the reviewer; it is NEVER an
        # evidence label, trust tier, or certification input. Validate the shape of
        # the three optional result fields when present. Field-presence-gated: a
        # legacy result row without prompt_mode_applied is passed through unchanged
        # (no reinterpretation of historical dispatches).
        pm_applied = res.get("prompt_mode_applied", None)
        if pm_applied is not None:
            if pm_applied not in ("full", "agentic-lean"):
                add_problem(
                    f"result.prompt_mode_applied invalid: {pm_applied!r} "
                    f"(expected full|agentic-lean)"
                )
            pm_req = res.get("prompt_mode", None)
            if pm_req is not None and pm_req not in ("auto", "full", "agentic-lean"):
                add_problem(
                    f"result.prompt_mode invalid: {pm_req!r} "
                    f"(expected auto|full|agentic-lean)"
                )
            pm_reason = res.get("prompt_mode_reason", None)
            _pm_reasons = {
                "auto-gemini-agy-static-inspection", "auto-default-full",
                "override-full", "override-agentic-lean",
            }
            if pm_reason is not None and pm_reason not in _pm_reasons:
                add_problem(f"result.prompt_mode_reason invalid: {pm_reason!r}")
            # Firewall: a prompt_mode value must never be laundered into an evidence
            # label. (The value sets are disjoint by construction; this is a
            # belt-and-suspenders guard against a corrupted / hand-forged row.)
            _pm_vals = {str(v) for v in (pm_applied, pm_req, pm_reason) if v is not None}
            _leaked = _pm_vals & set(fm.get("evidence_labels_used") or [])
            if _leaked:
                add_problem(
                    f"prompt-mode value(s) leaked into evidence_labels_used: {sorted(_leaked)}"
                )

    # B6. Exit code.
    if not is_orch_consolidation:
        ec = res.get("exit_code", None)
        if ec is None:
            add_problem("result missing exit_code", advisory_ok=True)
        else:
            try:
                if int(ec) != 0:
                    add_problem(f"exit_code={ec} (must be 0)", advisory_ok=True)
            except (TypeError, ValueError):
                add_problem(f"exit_code invalid: {ec!r}", advisory_ok=True)

    # B7. resolved_executable_realpath: portable attestation vs optional
    # same-host audit (F15). The realpath is host-local by definition;
    # requiring the file to exist at verification time breaks cross-host
    # verification (CI, other checkouts) even when the committed artifact
    # and hashes are correct. Portable checks (always on):
    #   - realpath basename matches ALLOW_RE, OR the exact Claude Code
    #     version-manager contract is recorded:
    #       ~/.local/bin/claude -> ~/.local/share/claude/versions/<version>
    #   - accepted stem equals execution_provider, with one narrow
    #     exception (v1.6.1): gpt-family review through codex substrate
    #     (see is_gpt_via_codex below).
    # Same-host audit (--host-audit, opt-in):
    #   - file exists as a regular file on this host
    if not is_orch_consolidation:
        re_real = res.get("resolved_executable_realpath", "")
        if not re_real:
            add_problem("result missing resolved_executable_realpath")
        else:
            if host_audit and not Path(re_real).is_file():
                add_problem(
                    f"resolved_executable_realpath does not exist as a regular file on this host: {re_real}"
                )
            real_base = os.path.basename(re_real)
            exec_base = os.path.basename(str(res.get("resolved_executable", "")))
            accepted_stem = None
            accepted_source = None
            if ALLOW_RE.match(real_base):
                accepted_stem = stem_of_basename(real_base)
                accepted_source = "resolved_executable_realpath"
            elif is_known_claude_version_manager_realpath(
                res.get("execution_provider", ""), str(res.get("resolved_executable", "")), exec_base, re_real
            ):
                accepted_stem = "claude"
                accepted_source = "Claude Code version-manager path"
            else:
                add_problem(
                    f"resolved_executable_realpath basename {real_base!r} is not a provider allowlist match, "
                    f"and resolved_executable basename fallback is only allowed for Claude Code version-manager paths "
                    f"(exec basename: {exec_base!r}; allowlist pattern {ALLOW_RE.pattern})"
                )
            if accepted_stem is not None:
                exp_prov = res.get("execution_provider", "")
                if exp_prov and accepted_stem != exp_prov:
                    # F30 (v1.6.1 / Issue #53): narrow allowance for the
                    # gpt review family invoked through the Codex CLI
                    # substrate (ADR 0007 §4 provider-equivalence). The
                    # dispatch must HONESTLY pre-declare the cross-substrate
                    # combination in BOTH the intent (expected_cli=codex)
                    # AND the result (execution_cli=codex), AND the realpath
                    # stem must be codex. Any other stem-vs-provider mismatch
                    # still fails. The wrapper at dispatch-family-review.sh
                    # already enforces the same gate at invocation time
                    # (gpt_via_codex_substrate); the verifier mirrors that
                    # contract so committed receipts cannot launder a bogus
                    # stem through a forged execution_provider.
                    result_execution_cli = str(res.get("execution_cli", "") or "")
                    intent_expected_cli = str(d.get("expected_cli", "") or "")
                    is_gpt_via_codex = (
                        exp_prov == "gpt"
                        and accepted_stem == "codex"
                        and result_execution_cli == "codex"
                        and intent_expected_cli == "codex"
                    )
                    # v1.10.0 Slice 2 (G-scope-1.5): gemini-family
                    # invoked through the AGY execution-CLI substrate.
                    # Mirror shape of is_gpt_via_codex. The dispatch
                    # must HONESTLY pre-declare the cross-substrate
                    # combination in BOTH the intent (family=gemini,
                    # expected_provider=gemini, expected_cli=agy) AND
                    # the result (family=gemini, execution_provider=
                    # gemini, execution_cli=agy), AND the realpath
                    # stem must be exactly agy. Anything else — a
                    # gemini-stem with execution_cli=agy, an agy-stem
                    # with execution_cli=gemini, a forged family/agy
                    # claim — still fails. The wrapper at
                    # dispatch-family-review.sh enforces the same gate
                    # at invocation time (gemini_via_agy_substrate);
                    # the verifier mirrors that contract so committed
                    # receipts cannot launder a bogus stem through a
                    # forged execution_cli. Provider/family cardinality
                    # still resolves to Google/Gemini — AGY and Gemini
                    # CLI do not double-count as separate strict-P3
                    # provider families. See
                    # docs/specs/v1.10.0-agy-google-dispatch-spec.md §8.
                    intent_family = str(d.get("family", "") or "").lower()
                    result_family = str(res.get("family", "") or "").lower()
                    result_execution_provider = str(
                        res.get("execution_provider", "") or ""
                    ).lower()
                    is_gemini_via_agy_substrate = (
                        exp_prov == "gemini"
                        and accepted_stem == "agy"
                        and intent_family == "gemini"
                        and result_family == "gemini"
                        and result_execution_provider == "gemini"
                        and result_execution_cli == "agy"
                        and intent_expected_cli == "agy"
                    )
                    is_opencode_advisory_route = (
                        exp_prov == str(fam or "").lower()
                        and accepted_stem == "opencode"
                        and result_is_opencode_advisory_route
                    )
                    is_opencode_attested_route = (
                        exp_prov == str(fam or "").lower()
                        and accepted_stem == "opencode"
                        and result_is_opencode_attested_route
                    )
                    is_ccr_advisory_route = (
                        exp_prov == str(fam or "").lower()
                        and accepted_stem == "claude"
                        and result_is_ccr_advisory_route
                    )
                    if not (
                        is_gpt_via_codex
                        or is_gemini_via_agy_substrate
                        or is_opencode_advisory_route
                        or is_opencode_attested_route
                        or is_ccr_advisory_route
                    ):
                        add_problem(
                            f"{accepted_source} stem {accepted_stem!r} "
                            f"(realpath basename: {real_base!r}; exec basename: {exec_base!r}) "
                            f"does not match execution_provider {exp_prov!r}"
                            + (
                                f" (execution_cli={result_execution_cli!r}, "
                                f"intent.expected_cli={intent_expected_cli!r})"
                                if result_execution_cli or intent_expected_cli
                                else ""
                            )
                        )

    # B10. provider_probe_hash format sanity. We don't recompute because
    # --version output changes across CLI releases and between hosts; the
    # format check is a cheap sanity gate against fabricated / empty hashes.
    if not is_orch_consolidation:
        pph = res.get("provider_probe_hash", "")
        if not pph:
            add_problem("result missing provider_probe_hash")
        elif not PROBE_HASH_RE.match(pph):
            add_problem(f"provider_probe_hash format invalid: {pph!r} (expected sha256:<64 hex chars>)")

    # B11. F13: recompute sha256 for wrapper-captured paths. A fabricated
    # result would otherwise be able to cite prompt/stdin/raw paths with
    # bogus hashes — the paths either don't exist, or they exist but the
    # hashes don't match. Either case is a provenance failure.
    #
    # F20: additionally anchor each path under its wrapper-canonical
    # sub-directory of review-board/. The wrapper writes prompts to
    # review-board/.prompts/ and raw outputs to review-board/.raw/; a
    # result citing /tmp/... or any other out-of-tree path is not from
    # our wrapper and the hash recomputation would pass trivially for
    # adversary-chosen files. Anchor first, then re-hash.
    # M8 (v1.4+): anchor under the configured root's .prompts / .raw.
    # Legacy (rb_lexical == bundle/review-board) preserves v1.3
    # behavior; deliverable mode anchors under
    # <repo_root>/<artifact_root>/.prompts and .raw.
    prompts_root = (rb_lexical / ".prompts").resolve()
    raw_root = (rb_lexical / ".raw").resolve()
    required_roots = {
        "prompt_path":     prompts_root,
        "stdin_path":      prompts_root,
        "raw_output_path": raw_root,
        "stderr_path":     raw_root,
        "agy_transcript_final_path": raw_root,
        "agy_transcript_binding_path": raw_root,
    }
    if not is_orch_consolidation:
        for field_path, field_hash, label in (
            ("prompt_path",     "prompt_sha256",   "prompt"),
            ("stdin_path",      "stdin_sha256",    "stdin"),
            ("raw_output_path", "raw_output_hash", "raw_output"),
            ("stderr_path",     "stderr_hash",     "stderr"),
            ("agy_transcript_final_path", "agy_transcript_final_sha256", "agy_transcript_final"),
            ("agy_transcript_binding_path", "agy_transcript_binding_sha256", "agy_transcript_binding"),
        ):
            path_val = res.get(field_path)
            hash_val = res.get(field_hash)
            # stdin_path/sha256 are null for non-codex families; skip.
            if not path_val:
                continue
            if not hash_val:
                add_problem(f"result has {field_path} but missing {field_hash}")
                continue
            p = resolve_artifact_path(bundle, path_val, rb_lexical)
            # F20 boundary check: the resolved path must sit under the
            # wrapper's canonical sub-dir. Skip the is_file/hash checks
            # on failure — an out-of-tree path is already disqualified.
            required = required_roots[field_path]
            try:
                p.resolve().relative_to(required)
            except ValueError:
                add_problem(
                    f"{label}_path not anchored under {required}: {p} "
                    f"(wrapper writes prompts to <artifact_root>/.prompts/ and raw to <artifact_root>/.raw/)"
                )
                continue
            sidecar_symlink = first_symlink_component(p, rb_lexical)
            if sidecar_symlink is not None:
                add_problem(
                    f"{label}_path traverses a symlink at {sidecar_symlink} → "
                    f"{sidecar_symlink.resolve()}"
                )
                continue
            if not p.is_file():
                add_problem(f"{label}_path file missing: {p}")
                continue
            actual = sha256_file(p)
            if actual != hash_val:
                add_problem(f"{label}_sha256 mismatch: on-disk {actual} vs result {hash_val}")
            elif redaction_scan_in_scope:
                # Issue #129: a compressed committed capture (raw_output/stderr)
                # is bounded-gunzipped before the scan so compression never
                # blinds the secret scan. Non-gz sidecars (prompt/stdin/plain
                # captures) are read exactly as before. The sha256 bind above
                # already covered the committed (gzip) bytes as stored.
                _sidecar_bytes, _sidecar_err = _ch.load_committed_capture(
                    p, declared_hygiene=None,
                    max_decompressed_bytes=_ch.ABS_MAX_DECOMPRESS_BYTES,
                )
                if _sidecar_err is not None:
                    add_problem(f"route-redaction: {label} capture-hygiene {_sidecar_err}")
                    continue
                text = _sidecar_bytes.decode("utf-8", errors="replace")
                # G1: committed-sidecar RE-SCAN (prompt/stdin/raw_output/stderr)
                # → scan_committed_artifact so a hash-pinned at-rest exemption can
                # grandfather §11 historical GLM stderr/prose. Repo-relative path
                # is the registry key; repo_root locates the registry.
                _sidecar_rel = canonical_repo_path_key(path_val, rb_lexical)
                for redaction_problem in scan_committed_artifact(
                    _sidecar_rel,
                    text,
                    f"{did} {label}",
                    bundle_root=repo_root,
                    allowed_high_entropy_tokens=allowed_high_entropy_tokens,
                ):
                    add_problem(f"route-redaction: {redaction_problem}")

    # AGY print delivery provenance.  AGY 1.1.1+ receives the canonical
    # prompt through `--print @<prompt_path>` with detached stdin.  Bind that
    # portable, redacted reference exactly to prompt_path so a result cannot
    # claim a hash for one prompt while dispatching another.  Historical AGY
    # receipts used bare --print plus stdin; retain that validated shape so
    # old evidence remains verifiable.
    is_agy_gemini = (
        not is_orch_consolidation
        and str(fam or "").lower() == "gemini"
        and str(exp_cli or "").lower() == "agy"
        and str(res.get("execution_cli") or "").lower() == "agy"
    )
    if is_agy_gemini:
        argv = res.get("command_argv_redacted")
        prompt_path_value = res.get("prompt_path")
        if not isinstance(argv, list) or not all(isinstance(token, str) for token in argv):
            add_problem("AGY receipt command_argv_redacted must be a list of strings")
        else:
            print_positions = [idx for idx, token in enumerate(argv) if token == "--print"]
            if len(print_positions) != 1:
                add_problem(
                    "AGY receipt command_argv_redacted must contain exactly one --print flag"
                )
            else:
                print_index = print_positions[0]
                at_refs = [token for token in argv if token.startswith("@")]
                if at_refs:
                    if not agy_version_supports_print_file_reference(res.get("cli_version")):
                        add_problem(
                            "AGY @file receipt requires stable cli_version >= 1.1.1 "
                            f"(got {res.get('cli_version')!r})"
                        )
                    if not isinstance(prompt_path_value, str) or not prompt_path_value:
                        add_problem("AGY @file receipt requires a non-empty prompt_path")
                    else:
                        expected_ref = "@" + prompt_path_value
                        if len(at_refs) != 1:
                            add_problem(
                                "AGY @file receipt must contain exactly one @prompt_path reference"
                            )
                        elif at_refs[0] != expected_ref:
                            add_problem(
                                "AGY @file receipt reference does not equal @prompt_path "
                                f"({at_refs[0]!r} != {expected_ref!r})"
                            )
                        if (
                            print_index + 1 >= len(argv)
                            or argv[print_index + 1] != expected_ref
                        ):
                            add_problem(
                                "AGY @file receipt must place @prompt_path immediately after --print"
                            )
                    if res.get("stdin_path") is not None or res.get("stdin_sha256") is not None:
                        add_problem(
                            "AGY @file receipt must leave stdin_path and stdin_sha256 null"
                        )
                else:
                    # Legacy stdin form: bare --print either ends argv or is
                    # followed by another flag (not an operand), and stdin is
                    # bound to the same canonical prompt sidecar.
                    if (
                        print_index + 1 < len(argv)
                        and not argv[print_index + 1].startswith("-")
                    ):
                        add_problem(
                            "legacy AGY receipt has a non-flag --print operand without @prompt_path"
                        )
                    if res.get("stdin_path") != prompt_path_value:
                        add_problem(
                            "legacy AGY receipt stdin_path must equal prompt_path"
                        )
                    if res.get("stdin_sha256") != res.get("prompt_sha256"):
                        add_problem(
                            "legacy AGY receipt stdin_sha256 must equal prompt_sha256"
                        )

    # Emit per-dispatch result.
    if problems:
        print(f"FAIL {did}:")
        for p in problems:
            print(f"    ↳ {p}")
        fail_count += len(problems)
    elif advisory_only:
        note = "; ".join(advisory_notes) if advisory_notes else "non-gating advisory entry"
        if advisory_mode == "route":
            print(f"PASS advisory route {did}: {fam}/{role} — {note}")
        elif supersession_mode == "cross_family_substitution":
            print(
                f"PASS advisory {did}: {fam}/{role} — superseded by authorized "
                f"cross-family substitution {superseded_by} ({provider_failure_class}; {note})"
            )
        else:
            print(f"PASS advisory {did}: {fam}/{role} — superseded by {superseded_by} ({note})")
    else:
        print(f"PASS {did}: {fam}/{role} — artifact {os.path.basename(exp_artifact)}")

# i205 R4.4 — receipt-row coverage for the both-or-neither XDG redacted-marker
# validation. The contract requires the verifier to enforce pair atomicity and
# exact values on every NEW result OR APPENDED RECEIPT that presents either key;
# result rows are checked in the loop above, and the appended receipts of THIS
# bundle are checked here.
#
# The inventory is read from the manifest-declared lifecycle_receipt_inventory_path
# when --manifest is supplied (the same path verify-lifecycle already binds), so
# the existing strict call path reaches these checks. Without --manifest, or
# without that field, nothing changes.
#
# FAIL CLOSED: once the manifest DECLARES the inventory, this check may not be
# skipped. Failing to resolve the declared path to an existing file, to open or
# parse it, to obtain a mapping root, or to obtain a receipts list is a
# VIOLATION, not a silent SKIP — otherwise a deleted, unreadable, or malformed
# inventory would silently retire the receipt-marker enforcement.
#
# Scope: only receipt rows belonging to THIS intent's dispatch ids, and only
# rows that are OpenCode receipts (execution_cli: opencode / an OpenCode route
# field) or that present an XDG key at all. NO age discriminator is added: a row
# carrying NEITHER key stays valid, and no schema field is introduced.
receipt_inventory_rel = ""
if isinstance(manifest_doc, dict):
    receipt_inventory_rel = str(manifest_doc.get("lifecycle_receipt_inventory_path") or "").strip()
if receipt_inventory_rel:
    _receipt_problems = []
    _inv_candidates = []
    _inv_path = Path(receipt_inventory_rel).expanduser()
    if _inv_path.is_absolute():
        _inv_candidates.append(_inv_path)
    else:
        _inv_candidates.append(Path(repo_root) / _inv_path)
        if manifest_path:
            _inv_candidates.append(Path(manifest_path).resolve().parent / _inv_path)
        _inv_candidates.append(Path.cwd() / _inv_path)
    _inventory_file = next((p for p in _inv_candidates if p.is_file()), None)
    _inventory_doc = None
    _inventory_label = os.path.basename(receipt_inventory_rel) or receipt_inventory_rel
    if _inventory_file is None:
        _receipt_problems.append(
            f"manifest declares lifecycle_receipt_inventory_path={receipt_inventory_rel!r} "
            "but it does not resolve to an existing file "
            f"(searched: {[str(p) for p in _inv_candidates]!r})"
        )
    else:
        _inventory_label = _inventory_file.name
        try:
            with open(_inventory_file) as _rf:
                _inventory_doc = yaml.safe_load(_rf)
        except (OSError, yaml.YAMLError) as _exc:
            _receipt_problems.append(
                f"declared lifecycle receipt inventory {_inventory_file} cannot be "
                f"read or parsed: {_exc}"
            )
            _inventory_doc = None
        else:
            if not isinstance(_inventory_doc, dict):
                _receipt_problems.append(
                    f"declared lifecycle receipt inventory {_inventory_file} does not "
                    f"parse to a mapping (got {type(_inventory_doc).__name__})"
                )
                _inventory_doc = None
    if isinstance(_inventory_doc, dict):
        _receipts = _inventory_doc.get("receipts")
        if not isinstance(_receipts, list):
            _receipt_problems.append(
                f"declared lifecycle receipt inventory {_inventory_file} does not declare "
                f"a receipts list (got {type(_receipts).__name__})"
            )
            _receipts = []
        _bundle_dispatch_ids = {
            str(d.get("dispatch_id") or "") for d in dispatches if isinstance(d, dict)
        }
        for _index, _receipt in enumerate(_receipts):
            if not isinstance(_receipt, dict):
                _receipt_problems.append(
                    f"declared lifecycle receipt inventory {_inventory_file} receipts[{_index}] "
                    f"is not a mapping (got {type(_receipt).__name__})"
                )
                continue
            if str(_receipt.get("dispatch_id") or "") not in _bundle_dispatch_ids:
                continue
            # V2-I94 (Move 6, W0-L4): explicit-KEY-PRESENCE route_resolution_sha256
            # binding on THIS receipt (runs for EVERY bundle receipt, before the
            # OpenCode/XDG early-continues). Bound by dispatch_id + CONTENT hash,
            # NEVER by run_id (legacy receipt run_id and v2 run-state run_id are
            # distinct and never equated; L4 §4).
            _rid = str(_receipt.get("run_id") or _receipt.get("dispatch_id") or "<receipt>")
            _did_r = str(_receipt.get("dispatch_id") or "")
            _rcpt_state = _rrs_state(_receipt)
            _r_int_state = _rrs_state(intent_by_id.get(_did_r))
            _r_res_state = _rrs_state(results_by_id.get(_did_r))
            if _rcpt_state[0] == "malformed":
                _receipt_problems.append(
                    f"receipt {_rid}: route_resolution_sha256 {_rcpt_state[1]!r} is "
                    f"present but not a valid content address (must be a string "
                    f"matching ^sha256:[0-9a-f]{{64}}$)")
            if _r_int_state[0] == "valid":
                # complete propagation: an existing receipt MUST carry the exact hash
                if _rcpt_state[0] == "absent":
                    _receipt_problems.append(
                        f"receipt {_rid}: intent declares route_resolution_sha256 "
                        f"{_r_int_state[1]!r} but this receipt OMITS it — propagation "
                        f"must be complete (exact verbatim copy)")
                elif _rcpt_state[0] == "valid" and _rcpt_state[1] != _r_int_state[1]:
                    _receipt_problems.append(
                        f"receipt {_rid}: route_resolution_sha256 {_rcpt_state[1]!r} "
                        f"!= intent {_r_int_state[1]!r} (binding must be copied verbatim)")
            elif (_r_int_state[0] == "absent" and _r_res_state[0] == "absent"
                  and _rcpt_state[0] == "valid"):
                _receipt_problems.append(
                    f"receipt {_rid}: route_resolution_sha256 {_rcpt_state[1]!r} is "
                    f"invented — neither the bound intent nor result declares it "
                    f"(no frozen producer contract authorizes a receipt-only source)")
            # W0-L4 resolution disposition (genuinely READ-ONLY; NON-GATING) — only
            # for a well-formed receipt hash (malformed already FAILed above).
            if _rcpt_state[0] == "valid":
                if not run_state_store_path:
                    print(
                        f"WARNING route-resolution-binding-unchecked: receipt {_rid} "
                        f"route_resolution_sha256={_rcpt_state[1]} not resolved against "
                        f"L1 run-state (no store supplied). Not a resolution; no "
                        f"strict-P3 verdict changed.")
                else:
                    _rs_status, _rs_found, _rs_note = _rrs_store_lookup(
                        run_state_store_path, _rcpt_state[1])
                    if _rs_status != "available":
                        _extra = f"; {_rs_note}" if _rs_note else ""
                        print(
                            f"WARNING route-resolution-binding-unchecked: receipt "
                            f"{_rid} route_resolution_sha256={_rcpt_state[1]} not "
                            f"resolved against L1 run-state (store unavailable"
                            f"{_extra}). Not a resolution; no strict-P3 verdict "
                            f"changed.")
                    elif not _rs_found:
                        print(
                            f"WARNING route-resolution-binding-dangling: receipt "
                            f"{_rid} route_resolution_sha256={_rcpt_state[1]} resolves "
                            f"to no committed route_resolutions row (dangling; receipt "
                            f"not restamped; no strict-P3 verdict changed).")
                    # resolved => silent (no warning)
            _env = _receipt.get("command_env_redacted")
            if not isinstance(_env, dict):
                continue
            _is_opencode_receipt = (
                str(_receipt.get("execution_cli") or "").strip().lower() == "opencode"
                or bool(str(_receipt.get("opencode_model_ref") or "").strip())
            )
            _presents_key = any(k in _env for k in OPENCODE_XDG_MARKER_KEYS)
            if not (_is_opencode_receipt or _presents_key):
                continue
            _run_id = str(_receipt.get("run_id") or _receipt.get("dispatch_id") or "<receipt>")
            _receipt_problems.extend(
                opencode_xdg_marker_problems(_env, f"OpenCode receipt {_run_id}")
            )
    if _receipt_problems:
        print(f"FAIL receipts ({_inventory_label}):")
        for _p in _receipt_problems:
            print(f"    ↳ {_p}")
        fail_count += len(_receipt_problems)

# Tail.
print("---")
if fail_count > 0:
    print(f"verify-family-dispatch: FAILED — {fail_count} violation(s) across {len(dispatches)} dispatches", file=sys.stderr)
    sys.exit(1)
if mode == "require-complete" and info_count > 0:
    print(f"verify-family-dispatch: FAILED — {info_count} pending entries (require-complete mode)", file=sys.stderr)
    sys.exit(1)
if info_count > 0:
    print(f"verify-family-dispatch: OK — {len(dispatches) - info_count} verified, {info_count} pending (allow-pending)")
else:
    print(f"verify-family-dispatch: OK — {len(dispatches)} dispatches verified")
sys.exit(0)
PY
  if (( rc > rc_overall )); then
    rc_overall=$rc
  fi
done

exit "$rc_overall"
