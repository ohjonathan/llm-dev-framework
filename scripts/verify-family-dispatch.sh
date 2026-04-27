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

while [[ $# -gt 0 ]]; do
  case "$1" in
    --allow-pending)     mode="allow-pending" ;;
    --require-complete)  mode="require-complete" ;;
    --intent)            shift; intent_override="${1:-}" ;;
    --result)            shift; result_override="${1:-}" ;;
    --host-audit)        host_audit="yes" ;;
    -h|--help)
      cat <<'USAGE'
usage: verify-family-dispatch.sh [--allow-pending|--require-complete]
                                 [--intent <path>] [--result <path>]
                                 [--host-audit]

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
  python3 - "$intent_file" "$result_file" "$mode" "$bundle" "$host_audit" <<'PY' || rc=$?
import os, sys, yaml, hashlib, subprocess, re, unicodedata
from pathlib import Path

intent_path, result_path, mode, bundle, host_audit_arg = sys.argv[1:6]
bundle = Path(bundle)
# R-26 (MIN-01): promote repo_root to module scope so under_invalidated
# can take a relative-path check (see below). Previously computed only
# inside resolve_artifact_path.
repo_root = bundle.parent.parent if "frameworks" in str(bundle) else bundle
host_audit = (host_audit_arg == "yes")
cap_rank = {"direct-run": 2, "orchestrator-preflight": 1, "static-inspection": 0}

# F12: mirror the wrapper's basename allowlist exactly. Real CLIs resolve
# to names like `codex-aarch64-apple-darwin` (Homebrew) or `gemini.js`
# (npm entrypoint). The wrapper accepts these; the verifier MUST accept
# the same pattern or real dispatches pass the wrapper and fail at
# --require-complete (split-brain).
ALLOW_RE = re.compile(r"^(codex|gemini|claude)(\.(js|mjs|cjs|py|exe)|-[A-Za-z0-9._-]+)?$")
PROBE_HASH_RE = re.compile(r"^sha256:[a-f0-9]{64}$")
# F18: dispatch_id must be a safe basename — the wrapper interpolates it
# into prompt/raw filenames, so traversal-unsafe values (e.g.,
# '../../playbook') could overwrite repo files. Reject during intent
# parse so malformed committed intents fail fast.
DISPATCH_ID_RE = re.compile(r"^[A-Za-z0-9._-]+$")


def stem_of_basename(basename):
    # Leading stem: everything before the first '.' or '-'.
    #   codex                       -> codex
    #   codex-aarch64-apple-darwin  -> codex
    #   gemini.js                   -> gemini
    for i, c in enumerate(basename):
        if c in ('.', '-'):
            return basename[:i]
    return basename


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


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
    repo_root = bundle.parent.parent if "frameworks" in str(bundle) else bundle
    legacy_rb = bundle / "review-board"
    is_legacy = (rb_lexical is None) or (Path(rb_lexical) == legacy_rb)
    if artifact_path.startswith("frameworks/"):
        return repo_root / artifact_path
    if artifact_path.startswith("review-board/") and is_legacy:
        return bundle / artifact_path
    p = Path(artifact_path)
    if p.is_absolute():
        return p
    return (bundle / artifact_path) if is_legacy else (repo_root / artifact_path)


def parse_verdict_frontmatter(path):
    # Return dict of frontmatter + list of evidence labels in body.
    with open(path) as f:
        text = f.read()
    fm = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end > 0:
            try:
                fm = yaml.safe_load(text[3:end]) or {}
            except yaml.YAMLError:
                fm = {}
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
    return fm, body_labels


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

# R-3 (P14): cross-provider model-pin check. No orchestrator may
# specify a literal model version for another provider family. The
# intent MUST declare its top-level `authoring_session_family` when
# any dispatch carries `expected_model` != "auto". A mismatch between
# the authoring session's family and any dispatch's family (for a
# literal expected_model) is a framework violation — FAIL (no phase-
# in period per framework.md § P14 + R-3).
authoring_session_family = (intent.get("authoring_session_family") or "").strip()
for d in dispatches:
    did = d.get("dispatch_id", "<unnamed>")
    exp_model = (d.get("expected_model") or "").strip()
    fam = (d.get("family") or "").strip()
    if not exp_model:
        print(
            f"FAIL intent-parse: {did} — missing expected_model "
            f"(use 'auto' to delegate selection to the target CLI per P14)",
            file=sys.stderr,
        )
        sys.exit(1)
    if exp_model == "auto":
        continue  # delegation is always safe under P14
    # Literal expected_model. Require authoring_session_family.
    if not authoring_session_family:
        print(
            f"FAIL p14-model-pin: {did} — expected_model={exp_model!r} is a "
            f"literal but intent lacks top-level `authoring_session_family`. "
            f"Under P14 (R-3), literal model pins require explicit "
            f"orchestrator-family attestation at the intent level. "
            f"Set `authoring_session_family: <claude|codex|gemini>` at the "
            f"intent's top level, or switch expected_model to 'auto' to "
            f"delegate selection to the target CLI.",
            file=sys.stderr,
        )
        sys.exit(1)
    if fam != authoring_session_family:
        print(
            f"FAIL p14-model-pin: {did} — family={fam!r} with literal "
            f"expected_model={exp_model!r}, but intent "
            f"authoring_session_family={authoring_session_family!r}. "
            f"Framework P14 (R-3): the orchestrator may not specify model "
            f"versions for another provider family. Use `expected_model: "
            f"auto` (wrapper delegates to the target CLI) or re-author this "
            f"intent from a same-family orchestrator session.",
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
    _candidate = (repo_root / _intent_artifact_root).resolve()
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
    rb_lexical = repo_root / _intent_artifact_root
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
    for r in (result.get("results") or []):
        rid = r.get("dispatch_id", "")
        if not DISPATCH_ID_RE.match(rid):
            print(
                f"FAIL invalid-dispatch-id in result: {rid!r} "
                f"— must match {DISPATCH_ID_RE.pattern}",
                file=sys.stderr,
            )
            sys.exit(1)
        if rid in results_by_id:
            print(f"FAIL duplicate-dispatch-id in result: {rid}", file=sys.stderr)
            sys.exit(1)
        results_by_id[rid] = r
    # Orphan detection: every result.dispatch_id must exist in intent.
    for rid in results_by_id:
        if rid not in seen_ids:
            print(f"FAIL orphan-result: dispatch_id '{rid}' not in intent", file=sys.stderr)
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
    advisory_reason = str(d.get("advisory_reason") or "").strip()
    superseded_by = str(d.get("superseded_by_dispatch_id") or "").strip()
    advisory_notes = []

    res = results_by_id.get(did)
    metadata_problems = []
    if advisory_only:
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
            if superseding_result is None:
                metadata_problems.append(
                    f"superseded_by_dispatch_id {superseded_by!r} has no matching result entry"
                )
            elif superseding_result.get("status") != "completed":
                metadata_problems.append(
                    f"superseded_by_dispatch_id {superseded_by!r} result.status={superseding_result.get('status')!r}, expected 'completed'"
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
        if mode == "require-complete":
            print(f"FAIL non-terminal:     {did} — result.status={res_status!r}", file=sys.stderr)
            fail_count += 1
            continue
        else:
            print(f"INFO non-terminal:     {did} — result.status={res_status!r}")
            info_count += 1
            continue

    if res_status == "failed" and not advisory_only:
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

    # F13: wrapper-owned result identity fields MUST agree with intent.
    # A fabricated result would otherwise be able to attach itself to any
    # dispatch_id while claiming a different family/role — which was exactly
    # the provenance class Codex demonstrated could still pass.
    if res.get("family") != fam:
        add_problem(f"result.family {res.get('family')!r} != intent.family {fam!r}")
    if res.get("role") != role:
        add_problem(f"result.role {res.get('role')!r} != intent.role {role!r}", advisory_ok=True)

    # B1–B3. Provider / CLI / model match (skip provider/CLI for
    # orchestrator-consolidation entries, which have no CLI).
    if not is_orch_consolidation:
        if res.get("execution_provider") != exp_provider:
            add_problem(f"execution_provider {res.get('execution_provider')!r} != expected {exp_provider!r}")
        if res.get("execution_cli") != exp_cli:
            add_problem(f"execution_cli {res.get('execution_cli')!r} != expected {exp_cli!r}")
    if res.get("model_id") != exp_model:
        add_problem(f"model_id {res.get('model_id')!r} != expected {exp_model!r}")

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
    if sym_component is not None:
        add_problem(
            f"expected_artifact traverses a symlink at {sym_component} → "
            f"{sym_component.resolve()}"
        , advisory_ok=True)
    elif not resolved_artifact.is_file():
        add_problem(f"expected_artifact not on disk: {resolved_artifact}", advisory_ok=True)
    else:
        resolved_real = resolved_artifact.resolve()
        rp = str(resolved_real)
        try:
            resolved_real.relative_to(review_board_root)
        except ValueError:
            add_problem(f"artifact realpath not under {review_board_root}: {rp}", advisory_ok=True)
        if under_invalidated(resolved_real):
            add_problem(f"artifact realpath sits under _invalidated/: {rp}", advisory_ok=True)

        # B5. Hash match.
        actual_hash = sha256_file(resolved_artifact)
        claimed_hash = res.get("artifact_sha256", "")
        if not claimed_hash:
            add_problem("result missing artifact_sha256", advisory_ok=True)
        elif actual_hash != claimed_hash:
            add_problem(f"artifact_sha256 mismatch: on-disk {actual_hash} vs result {claimed_hash}", advisory_ok=True)

        # B8. Verdict frontmatter MUST NOT carry execution_provider at all.
        # Doctrine (templates/02 § Ownership invariants): the field is
        # reserved for wrapper-injected provenance in v1.4+; in v1.3 the
        # worker's body + frontmatter must be silent on it. Prior revision
        # WARNed on a matching self-report; that was too lenient because
        # it trained reviewers to write a field the contract says must be
        # absent. Any presence → FAIL.
        fm, body_labels = parse_verdict_frontmatter(resolved_artifact)
        if "execution_provider" in fm:
            self_reported = fm["execution_provider"]
            add_problem(
                f"verdict frontmatter carries execution_provider={self_reported!r} "
                f"(worker-owned field; must be absent in v1.3)"
            , advisory_ok=True)

        # B8.5 (R-25 / #44 / Gemini ADV-04): tactical self-review detection.
        # When the verdict's `family` equals the intent's top-level
        # `authoring_session_family`, the verdict MUST carry `self_review:
        # true` in frontmatter (P13 Rule 2). Without a mechanical check,
        # a family can review its own output under the orchestrator
        # without declaring the caveat, poisoning consensus silently.
        # This is a TACTICAL partial closure — it uses `authoring_session_
        # family` as a proxy for deliverable-author family (tight in the
        # common case where orchestrator IS the author). Full mechanical
        # author-family ≠ reviewer-family enforcement (separating
        # `author_family` from `authoring_session_family`) is tracked as
        # R-31 (#37) for v1.4; that work will supersede this check.
        verdict_family = fm.get("family")
        if (
            verdict_family
            and authoring_session_family
            and verdict_family == authoring_session_family
            and not fm.get("self_review")
            and not is_orch_consolidation
        ):
            add_problem(
                f"B8.5 self-review: verdict family={verdict_family!r} matches "
                f"intent.authoring_session_family={authoring_session_family!r}; "
                f"P13 Rule 2 requires `self_review: true` in frontmatter for "
                f"cross-role self-review. Full mechanical author-family ≠ "
                f"reviewer-family enforcement tracked as R-31 (v1.4)."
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
    #   - realpath basename matches ALLOW_RE, OR the provider-named
    #     resolved_executable basename matches ALLOW_RE when a version
    #     manager targets a numeric/versioned realpath (Claude Code)
    #   - accepted stem equals execution_provider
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
            elif ALLOW_RE.match(exec_base):
                accepted_stem = stem_of_basename(exec_base)
                accepted_source = "resolved_executable"
            else:
                add_problem(
                    f"neither resolved_executable_realpath basename {real_base!r} nor resolved_executable basename {exec_base!r} matches allowlist pattern {ALLOW_RE.pattern}"
                )
            if accepted_stem is not None:
                exp_prov = res.get("execution_provider", "")
                if exp_prov and accepted_stem != exp_prov:
                    add_problem(
                        f"{accepted_source} stem {accepted_stem!r} "
                        f"(realpath basename: {real_base!r}; exec basename: {exec_base!r}) "
                        f"does not match execution_provider {exp_prov!r}"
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
    }
    if not is_orch_consolidation:
        for field_path, field_hash, label in (
            ("prompt_path",     "prompt_sha256",   "prompt"),
            ("stdin_path",      "stdin_sha256",    "stdin"),
            ("raw_output_path", "raw_output_hash", "raw_output"),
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
            if not p.is_file():
                add_problem(f"{label}_path file missing: {p}")
                continue
            actual = sha256_file(p)
            if actual != hash_val:
                add_problem(f"{label}_sha256 mismatch: on-disk {actual} vs result {hash_val}")

    # Emit per-dispatch result.
    if problems:
        print(f"FAIL {did}:")
        for p in problems:
            print(f"    ↳ {p}")
        fail_count += len(problems)
    elif advisory_only:
        note = "; ".join(advisory_notes) if advisory_notes else "non-gating advisory entry"
        print(f"PASS advisory {did}: {fam}/{role} — superseded by {superseded_by} ({note})")
    else:
        print(f"PASS {did}: {fam}/{role} — artifact {os.path.basename(exp_artifact)}")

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
