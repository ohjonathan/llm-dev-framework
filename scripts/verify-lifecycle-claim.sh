#!/usr/bin/env bash
# verify-lifecycle-claim.sh — mechanical enforcement of P18
# (framework-integrity-remediation amendment, v1.4.1).
#
# Rejects hollow `framework lifecycle` claims, enforces mode-label
# discipline, and asserts non-author attestation for self-authored
# incident reports.
#
# Usage:
#   verify-lifecycle-claim.sh --retro       <path>
#   verify-lifecycle-claim.sh --archive-log <path>
#   verify-lifecycle-claim.sh --postmortem  <path>
#   [optional] --manifest <path>   cross-check author / lifecycle_mode /
#                                  per-board Product cardinality
#   [optional] --allow-warn        transitional WARN-not-FAIL window
#
# Exit codes: 0 PASS · 1 FAIL · 2 SKIP (deps missing) · 64 usage error
# Reference: framework-integrity-remediation-spec-v1.0 §4.9 + §10.2.

set -euo pipefail

mode=""
input_path=""
manifest_path=""
allow_warn=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --retro|--archive-log|--postmortem)
      if [[ -n "$mode" ]]; then
        echo "verify-lifecycle-claim: cannot combine --retro / --archive-log / --postmortem" >&2
        exit 64
      fi
      mode="${1#--}"
      shift
      input_path="${1:-}"
      [[ -n "$input_path" ]] || { echo "verify-lifecycle-claim: missing path after --$mode" >&2; exit 64; }
      ;;
    --manifest)
      shift
      manifest_path="${1:-}"
      [[ -n "$manifest_path" ]] || { echo "verify-lifecycle-claim: missing path after --manifest" >&2; exit 64; }
      ;;
    --allow-warn) allow_warn=1 ;;
    -h|--help)
      cat <<'USAGE'
usage: verify-lifecycle-claim.sh [--allow-warn]
                                 (--retro <path> | --archive-log <path> | --postmortem <path>)
                                 [--manifest <path>]

Validates a Template-08 retrospective, a session-archive log, or a
Template-09 incident postmortem against the framework-integrity-
remediation P18 contract (framework.md § Canonical lifecycle mode
labels + § P18). Exits 0 on PASS, 1 on FAIL, 2 on SKIP (python3 or
pyyaml missing), 64 on usage error.

Reference: framework-integrity-remediation-spec-v1.0 §4.9 / §10.2.
USAGE
      exit 0
      ;;
    *)
      echo "verify-lifecycle-claim: unknown arg: $1" >&2
      echo "run with -h for usage" >&2
      exit 64
      ;;
  esac
  shift || true
done

if [[ -z "$mode" || -z "$input_path" ]]; then
  echo "verify-lifecycle-claim: must supply one of --retro / --archive-log / --postmortem" >&2
  echo "run with -h for usage" >&2
  exit 64
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-lifecycle-claim: SKIP (python3 missing)" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-lifecycle-claim: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

if [[ ! -r "$input_path" ]]; then
  echo "verify-lifecycle-claim: cannot read input: $input_path" >&2
  exit 64
fi
if [[ -n "$manifest_path" && ! -r "$manifest_path" ]]; then
  echo "verify-lifecycle-claim: cannot read manifest: $manifest_path" >&2
  exit 64
fi

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

python3 - "$mode" "$input_path" "$manifest_path" "$allow_warn" "$here" <<'PY'
import os, re, subprocess, sys, unicodedata
from pathlib import Path
import yaml

mode, input_path, manifest_path, allow_warn_str, here = sys.argv[1:6]
allow_warn = (allow_warn_str == "1")
input_path = Path(input_path)
manifest_path = Path(manifest_path) if manifest_path else None
here = Path(here)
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
            "verify-lifecycle-claim: framework _lib module missing: " + _p
            + " — refusing to import from elsewhere (check framework_path)"
        )
    _spec = _ilu.spec_from_file_location("_llmdev_lib_" + _name, _p)
    _mod = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    return _mod


_lib_dir = str((here / "_lib").resolve())
d6_script = here / "verify-d6-gate.sh"

FORBIDDEN_PHRASES = (
    "framework discipline",
    "lightweight framework",
    "shortcut mode",
    "framework-aware build",
    "framework-guided implementation",
    "framework execution discipline",
)
HOLLOW_VALUES = {"", "tbd", "todo", "<todo>", "none", "n/a"}
INVISIBLE_CODEPOINTS = {0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF, 0x00A0, 0x2028, 0x2029}
ENGINEERING_ROLES = {"peer", "alignment", "adversarial"}
NON_ENGINEERING_ROLES = {"verifier", "meta-consolidator", "author", "product"}
OFW_DISCLAIMER = re.compile(
    r"no\s+framework\s+lifecycle\s+was\s+run.*?does\s+not\s+certify\s+closure",
    re.IGNORECASE | re.DOTALL,
)
SHA_OR_PATH = re.compile(r"\b[0-9a-f]{7,40}\b|[A-Za-z0-9_./-]+/[A-Za-z0-9_./-]+")
DISCLAIM_FRAMEWORK = re.compile(
    r"(no\s+framework\s+certification|does\s+not\s+certify\s+framework|disclaims?\s+framework\s+certification|"
    r"framework\s+certification\s+(of\s+the\s+reviewed\s+work\s+)?(is\s+)?disclaim(ed)?)",
    re.IGNORECASE,
)
P3_EXCEPTION_NAME = "provider-limited-review-exception"
P3_EXCEPTION_CERTIFICATION = "warning-only"


def normalize(text):
    text = unicodedata.normalize("NFKC", text)
    return "".join(ch for ch in text if ord(ch) not in INVISIBLE_CODEPOINTS)


def is_hollow(value):
    if value is None:
        return True
    if not isinstance(value, str):
        return False
    return value.strip().lower() in HOLLOW_VALUES


def parse_frontmatter(path):
    text = path.read_text()
    fm = {}
    body = text
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end > 0:
            try:
                fm = yaml.safe_load(text[3:end]) or {}
            except yaml.YAMLError:
                fm = {}
            body = text[end + 4 :].lstrip("\n")
    return fm, body, text


def extract_section(body, header_regex):
    """Return the text between a `## <header>` line and the next `## ` line (or EOF)."""
    pattern = re.compile(rf"(?m)^##\s+{header_regex}\s*$")
    m = pattern.search(body)
    if not m:
        return None
    start = m.end()
    nxt = re.compile(r"(?m)^##\s+").search(body, start)
    end = nxt.start() if nxt else len(body)
    return body[start:end]


def parse_lifecycle_yaml(section_text):
    """Parse the YAML body of a lifecycle section.

    Prefers a fenced ```yaml ... ``` block when present (lets the
    section carry surrounding prose). Falls back to stripping bare
    backtick-fence markers and parsing the remainder as YAML.
    """
    if section_text is None:
        return None
    fenced = re.search(r"```ya?ml\s*\n(.*?)\n```", section_text, re.DOTALL)
    if fenced:
        try:
            return yaml.safe_load(fenced.group(1)) or {}
        except yaml.YAMLError:
            return None
    cleaned_lines = []
    for line in section_text.splitlines():
        s = line.strip()
        if s.startswith("```"):
            continue
        cleaned_lines.append(line)
    cleaned = "\n".join(cleaned_lines)
    try:
        return yaml.safe_load(cleaned) or {}
    except yaml.YAMLError:
        return None


# ADR 0007 §4 vendor equivalence — primitives imported from the shared
# scripts/_lib/provider_equivalence.py (v1.12.0 C1). The literal-stem
# provider() is preserved for back-compat via the module's provider_of.
_pe = _load_lib_module(_lib_dir, "provider_equivalence")  # noqa: E402
PROVIDER_EQUIVALENCE = _pe.PROVIDER_EQUIVALENCE
provider = _pe.provider_of
_equivalence_class = _pe.equivalence_class
same_provider = _pe.same_provider


def resolve_path(value):
    if value is None or not isinstance(value, str) or not value.strip():
        return None
    p = Path(value).expanduser()
    if p.is_absolute():
        return p
    # Resolve relative paths against the directory containing the input
    # file. This is the natural reference frame for both adopter-style
    # retros (cite via `../specs/...`) and bundled fixtures (cite via
    # `lifecycle-claim-fixtures/...`). If the path does not exist there,
    # fall back to cwd-relative resolution (covers historical adopters
    # who cite repo-root-relative paths and invoke the verifier from the
    # repo root).
    candidate = (input_path.parent / p)
    if candidate.exists():
        return candidate
    return p


def scan_forbidden(text, label):
    norm = normalize(text)
    hits = []
    for phrase in FORBIDDEN_PHRASES:
        pattern = re.compile(rf"(?<![A-Za-z0-9-]){re.escape(phrase)}(?![A-Za-z0-9-])", re.IGNORECASE)
        for line_no, line in enumerate(norm.splitlines(), start=1):
            if pattern.search(line):
                hits.append(f"forbidden-phrase {phrase!r} in {label} line {line_no}")
    return hits


def validate_backing_frontmatter(path, field_label, expected_role, expected_phase):
    """CODE-1 (D.4) closure: assert non-Product backing artifact frontmatter
    against the approved (role, phase, status: completed) contract.

    `path` must already be a resolved Path that exists. `expected_phase=None`
    skips the phase check (used by the Phase B engineering-verdict caller,
    where any `B.*` value is permitted)."""
    fm, _, _ = parse_frontmatter(path)
    issues = []
    actual_role = (fm.get("role") or "").strip()
    if expected_role is not None and actual_role != expected_role:
        issues.append(
            f"invalid-backing-frontmatter: {field_label} role={actual_role!r} "
            f"(expected {expected_role!r}); path={path}"
        )
    if expected_phase is not None:
        actual_phase = (fm.get("phase") or "").strip()
        if actual_phase != expected_phase:
            issues.append(
                f"invalid-backing-frontmatter: {field_label} phase={actual_phase!r} "
                f"(expected {expected_phase!r}); path={path}"
            )
    actual_status = (fm.get("status") or "").strip()
    if actual_status != "completed":
        issues.append(
            f"invalid-backing-frontmatter: {field_label} status={actual_status!r} "
            f"(expected 'completed'); path={path}"
        )
    return issues


def fail(msg):
    print(f"verify-lifecycle-claim: FAIL — {msg}", file=sys.stderr)


def emit(diag):
    print(f"  ↳ {diag}", file=sys.stderr)


def is_provider_limited_exception_problem(problem):
    """Return true only for strict-P3 proof gaps that the named transition
    exception may downgrade from FAIL to WARN.

    This intentionally excludes missing lifecycle artifacts, D.6 failures,
    Product verdict gaps, mode-label problems, author-family disagreement,
    and forbidden phrase diagnostics. The exception is a narrow
    provider-limited transition path, not a general warning bypass.
    """
    allowed_prefixes = (
        "author-family-in-review:",
        "duplicate-role:",
        "engineering-cardinality-floor:",
        "missing-role:",
        "same-provider-adversarial:",
        "missing-artifact: phase_b_family_verdicts",
        "hollow-field: phase_b_family_verdicts",
        "invalid-backing-frontmatter: phase_b_family_verdicts entry status=",
    )
    return any(problem.startswith(prefix) for prefix in allowed_prefixes)


def validate_dispatch_bundles(bundles, label):
    errors = []
    if not isinstance(bundles, list) or not bundles:
        errors.append(f"{label} must contain at least one dispatch bundle")
        return errors

    dispatch_script = here / "verify-family-dispatch.sh"
    for i, bundle in enumerate(bundles, start=1):
        item_label = f"{label}[{i}]"
        if not isinstance(bundle, dict):
            errors.append(f"{item_label} must be an object")
            continue
        phase = bundle.get("phase")
        if is_hollow(phase):
            errors.append(f"{item_label}.phase is required")
        intent_value = bundle.get("intent_path")
        result_value = bundle.get("result_path")
        intent_path = resolve_path(intent_value)
        result_path = resolve_path(result_value)
        if intent_path is None or not intent_path.is_file():
            errors.append(f"{item_label}.intent_path does not resolve: {intent_value!r}")
            continue
        if result_path is None or not result_path.is_file():
            errors.append(f"{item_label}.result_path does not resolve: {result_value!r}")
            continue
        try:
            _dispatch_args = [
                "bash",
                str(dispatch_script),
                "--require-complete",
                "--intent",
                str(intent_path),
                "--result",
                str(result_path),
            ]
            # R30-B (v1.13.0): forward the deliverable manifest when supplied
            # so verify-family-dispatch runs the writes_files_non_interactively
            # ↔ receipt artifact_source cross-check on the strict-P3 lifecycle
            # path (not just when an orchestrator passes --manifest by hand).
            if manifest_path:
                _dispatch_args += ["--manifest", str(manifest_path)]
            r = subprocess.run(
                _dispatch_args,
                capture_output=True,
                text=True,
            )
        except FileNotFoundError:
            errors.append(f"{item_label} dispatch verifier unreachable: {dispatch_script}")
            continue
        if r.returncode != 0:
            errors.append(
                f"{item_label} failed verify-family-dispatch.sh --require-complete with exit {r.returncode}"
            )
            detail = "\n".join((r.stderr or r.stdout or "").splitlines()[:8]).strip()
            if detail:
                errors.append(f"dispatch-verifier-output: {detail}")
    return errors


def validate_required_dispatch_bundle_phases(bundles, required_phases, label):
    phases = set()
    if isinstance(bundles, list):
        for bundle in bundles:
            if isinstance(bundle, dict) and not is_hollow(bundle.get("phase")):
                phases.add(str(bundle.get("phase")).strip())
    missing = set(required_phases) - phases
    if not missing:
        return []
    return [
        f"{label} missing required phase bundle(s): {sorted(missing)} "
        f"(present: {sorted(phases)})"
    ]


def validate_provider_limited_exception(lba, problems):
    errors = []
    non_exception_problems = [p for p in problems if not is_provider_limited_exception_problem(p)]
    if non_exception_problems:
        errors.append("p3_exception cannot downgrade non-P3 lifecycle defects")
        for p in non_exception_problems:
            errors.append(f"non-exception-problem: {p}")

    exc = lba.get("p3_exception")
    if not isinstance(exc, dict):
        errors.append("p3_exception missing or not an object")
        return errors

    if exc.get("name") != P3_EXCEPTION_NAME:
        errors.append(f"p3_exception.name must be {P3_EXCEPTION_NAME!r}")
    if exc.get("certification") != P3_EXCEPTION_CERTIFICATION:
        errors.append("p3_exception.certification must be 'warning-only'")
    for field in ("authorization_ref", "strict_p3_gap", "caveat_text"):
        value = exc.get(field)
        if is_hollow(value):
            errors.append(f"p3_exception.{field} is required and non-hollow")
    caveat = exc.get("caveat_text") or ""
    if not isinstance(caveat, str) or "warning-only" not in caveat.lower() or not re.search(r"strict\s+p3", caveat, re.IGNORECASE) or not re.search(r"not\s+certif|uncertif|cannot\s+certif", caveat, re.IGNORECASE):
        errors.append("p3_exception.caveat_text must state that strict P3 is not certified and the exception is warning-only")
    gap = exc.get("strict_p3_gap") or ""
    if isinstance(gap, str) and not re.search(r"provider|family|p3|adversarial|role", gap, re.IGNORECASE):
        errors.append("p3_exception.strict_p3_gap must describe the unresolved strict-P3 provider/family/role gap")

    errors.extend(validate_dispatch_bundles(exc.get("required_dispatch_bundles"), "p3_exception.required_dispatch_bundles"))
    return errors


# Load manifest if supplied.
manifest = None
if manifest_path:
    try:
        manifest = yaml.safe_load(manifest_path.read_text()) or {}
    except yaml.YAMLError as e:
        print(f"verify-lifecycle-claim: FAIL — cannot parse manifest: {e}", file=sys.stderr)
        sys.exit(1)


def validate_postmortem():
    fm, body, _ = parse_frontmatter(input_path)
    problems = []
    section = extract_section(body, r"Self-attestation\s+status")
    schema = parse_lifecycle_yaml(section) if section else None
    auth_family = (schema or {}).get("authoring_family") or fm.get("authoring_family") or ""
    if not auth_family:
        problems.append("postmortem missing authoring_family in `## Self-attestation status` body")
    attestations = (schema or {}).get("non_author_attestations") or []
    if not isinstance(attestations, list):
        attestations = []
    auth_provider = provider(auth_family)
    # ADR 0007 §4 (v1.6+): equivalence-class comparison so codex- and
    # gpt-reviewers (both vendor=openai) don't count as provider-distinct
    # against an openai-equivalent author.
    # v1.12.0 D.4 (D3-4): the shared provider_of() stringifies its
    # input, so a malformed non-string reviewer_family (e.g. a bare
    # number) would silently count as provider-distinct where the old
    # per-file copy crashed. Validate types explicitly instead —
    # fail-closed with a named diagnostic, not an accident.
    for i, a in enumerate(attestations):
        rf = a.get("reviewer_family") if isinstance(a, dict) else None
        if rf is not None and not isinstance(rf, str):
            problems.append(
                f"malformed-reviewer-family: non_author_attestations[{i}].reviewer_family "
                f"must be a string family name (got {type(rf).__name__}: {rf!r})"
            )
    has_distinct = any(
        isinstance(a, dict)
        and isinstance(a.get("reviewer_family"), str)
        and a.get("reviewer_family")
        and not same_provider(a.get("reviewer_family"), auth_family)
        for a in attestations
    )
    governing = bool(fm.get("governing_input"))
    if governing and not has_distinct:
        problems.append("self-authored-without-provider-distinct-attestation: governing_input: true requires ≥1 attestation whose reviewer_family provider differs from authoring_family provider")
    if governing and "/docs/drafts/" in str(input_path).replace(os.sep, "/"):
        problems.append("postmortem declared governing_input: true but is still under docs/drafts/")
    if problems:
        fail("postmortem rejects P18 self-attestation contract")
        for p in problems:
            emit(p)
        sys.exit(1)
    print(f"verify-lifecycle-claim: OK postmortem ({input_path})")
    sys.exit(0)


def validate_archive_or_retro():
    fm, body, raw = parse_frontmatter(input_path)
    section = extract_section(body, r"Lifecycle\s+backing\s+artifacts")
    if section is None:
        fail(f"missing `## Lifecycle backing artifacts` section in {input_path}")
        sys.exit(1)
    lba = parse_lifecycle_yaml(section)
    if lba is None:
        fail(f"could not parse YAML body of `## Lifecycle backing artifacts` in {input_path}")
        sys.exit(1)
    mode_label = (lba.get("mode_label") or "").strip()
    if not mode_label:
        fail("`## Lifecycle backing artifacts` missing mode_label")
        sys.exit(1)

    if manifest is not None:
        m_mode = (manifest.get("lifecycle_mode") or "").strip()
        if m_mode and m_mode != mode_label:
            fail(f"mode_label mismatch: retro/archive says {mode_label!r}, manifest.lifecycle_mode says {m_mode!r}")
            sys.exit(1)

    if mode_label == "outside-framework direct implementation":
        validate_OFW(body, raw, lba)
    elif mode_label == "product-recovery review":
        validate_PRR(body, raw, lba)
    elif mode_label == "framework lifecycle":
        validate_FL(body, raw, lba)
    else:
        fail(f"unknown-mode-label {mode_label!r}")
        sys.exit(1)


def validate_OFW(body, raw, lba):
    problems = list(scan_forbidden(body, "OFW retro/archive body"))
    if not OFW_DISCLAIMER.search(body):
        problems.append('outside-framework retro/archive missing required disclaimer ("no framework lifecycle was run; this retro records observation only and does not certify closure.")')
    if problems:
        fail("OFW retro/archive does not satisfy P18 OFW contract")
        for p in problems:
            emit(p)
        sys.exit(1)
    print(f"verify-lifecycle-claim: OK outside-framework ({input_path})")
    sys.exit(0)


def validate_PRR(body, raw, lba):
    problems = list(scan_forbidden(body, "PRR retro/archive body"))
    if not SHA_OR_PATH.search(body):
        problems.append("product-recovery retro must cite prior commits (SHA-shaped tokens) or artifact paths")
    if not DISCLAIM_FRAMEWORK.search(body):
        problems.append('product-recovery retro must explicitly disclaim framework certification of the reviewed work')
    if problems:
        fail("PRR retro/archive does not satisfy P18 PRR contract")
        for p in problems:
            emit(p)
        sys.exit(1)
    print(f"verify-lifecycle-claim: OK product-recovery ({input_path})")
    sys.exit(0)


def validate_FL(body, raw, lba):
    problems = []
    user_facing = bool(lba.get("user_facing", False))
    author_family = (lba.get("author_family") or "").strip()

    # v1.11.0 (issue #64 item 5): code-first sequencing mirror. When the
    # manifest declares implementation_sequencing.mode:
    # code-first-user-gated under manifest_version >= 1.11.0, the retro
    # backing block must mirror the declaration and carry the auditable
    # user-gate ref (Template 08 § Lifecycle backing artifacts).
    if manifest is not None:
        seq = manifest.get("implementation_sequencing")
        seq_mode = (seq.get("mode") or "").strip() if isinstance(seq, dict) else ""
        try:
            mv_tuple = tuple(int(x) for x in str(manifest.get("manifest_version") or "0").split("."))
        except ValueError:
            mv_tuple = (0,)
        if seq_mode == "code-first-user-gated" and mv_tuple >= (1, 11, 0):
            retro_seq_raw = lba.get("implementation_sequencing")
            retro_seq = (retro_seq_raw or "").strip() if isinstance(retro_seq_raw, str) else ""
            if retro_seq != "code-first-user-gated":
                problems.append(
                    "sequencing-mirror-missing: manifest declares implementation_sequencing.mode="
                    f"'code-first-user-gated' but the retro backing block carries "
                    f"implementation_sequencing={retro_seq_raw!r} (Template 08 mirror required)"
                )
            retro_gate = lba.get("implementation_sequencing_user_gate_ref")
            if is_hollow(retro_gate):
                problems.append(
                    "sequencing-user-gate-unattested: code-first-user-gated requires a non-empty "
                    "implementation_sequencing_user_gate_ref in the retro backing block "
                    "(where the user authorized running the lifecycle on the verified diff)"
                )

    PATH_FIELDS = [
        ("phase_a_spec_path", True),
        ("phase_b_canonical_verdict_path", True),
        ("phase_d3_canonical_verdict_path", True),
        ("phase_d5_verifier_output_path", True),
        ("phase_d6_final_approval_path", True),
    ]
    field_paths = {}
    for field, required in PATH_FIELDS:
        value = lba.get(field)
        if is_hollow(value):
            problems.append(f"hollow-field: {field}={value!r}")
            continue
        p = resolve_path(value)
        if p is None or not p.is_file():
            problems.append(f"missing-artifact: {field}={value!r}")
            continue
        field_paths[field] = p

    # CODE-1 (D.4) closure: enforce the approved (role, phase, status) contract
    # for non-Product lifecycle backing artifacts whose paths resolved above.
    # Skips fields whose path-existence check already failed so each field
    # surfaces at most one root-cause diagnostic per run. Phase B engineering
    # verdicts are validated below inside the parsed_verdicts loop (their
    # phase value isn't fixed to a single literal, so the loop checks
    # status only and lets the role-set walk own role validation).
    BACKING_FRONTMATTER_CONTRACT = (
        ("phase_a_spec_path",               "spec-author",       "A"),
        ("phase_b_canonical_verdict_path",  "meta-consolidator", "B.3"),
        ("phase_d3_canonical_verdict_path", "meta-consolidator", "D.3"),
        ("phase_d5_verifier_output_path",   "verifier",          "D.5"),
    )
    for field, expected_role, expected_phase in BACKING_FRONTMATTER_CONTRACT:
        p = field_paths.get(field)
        if p is None:
            continue
        problems.extend(validate_backing_frontmatter(p, field, expected_role, expected_phase))

    family_verdicts = lba.get("phase_b_family_verdicts") or []
    if not isinstance(family_verdicts, list) or not family_verdicts:
        problems.append("missing-artifact: phase_b_family_verdicts is empty or not a list")
    verdict_files = []
    for entry in family_verdicts or []:
        if is_hollow(entry):
            problems.append(f"hollow-field: phase_b_family_verdicts entry={entry!r}")
            continue
        p = resolve_path(entry if isinstance(entry, str) else None)
        if p is None or not p.is_file():
            problems.append(f"missing-artifact: phase_b_family_verdicts entry={entry!r}")
            continue
        verdict_files.append(p)

    if not author_family:
        problems.append("author-family-unattested: `author_family` missing on FL retro")
    else:
        if manifest is not None:
            for a in (manifest.get("model_assignments") or []):
                if a.get("phase") == "A":
                    for fam in (a.get("assignments") or {}).keys():
                        if fam and fam != author_family:
                            problems.append(f"author-family-disagreement: retro author_family={author_family!r} vs manifest model_assignments[A]={fam!r}")
        spec_path = field_paths.get("phase_a_spec_path")
        if spec_path is not None:
            spec_fm, _, _ = parse_frontmatter(spec_path)
            spec_family = (spec_fm.get("family") or "").strip()
            if spec_family and spec_family != author_family:
                problems.append(f"author-family-disagreement: retro author_family={author_family!r} vs spec frontmatter family={spec_family!r}")

    parsed_verdicts = []
    for vf in verdict_files:
        vfm, _, _ = parse_frontmatter(vf)
        parsed_verdicts.append((vf, vfm))
        v_family = (vfm.get("family") or "").strip()
        if author_family and v_family == author_family:
            problems.append(f"author-family-in-review: verdict {vf} carries family={v_family!r} (== author_family)")
        # CODE-1 (D.4) closure: Phase B engineering verdicts cited as FL
        # backing must carry status: completed. Halted/in-progress verdicts
        # do not constitute valid lifecycle backing.
        v_status = (vfm.get("status") or "").strip()
        if v_status != "completed":
            problems.append(
                f"invalid-backing-frontmatter: phase_b_family_verdicts entry status={v_status!r} "
                f"(expected 'completed'); path={vf}"
            )

    role_to_families = {}
    for vf, vfm in parsed_verdicts:
        v_role = (vfm.get("role") or "").strip()
        v_family = (vfm.get("family") or "").strip()
        if v_role in NON_ENGINEERING_ROLES:
            continue
        if v_role not in ENGINEERING_ROLES:
            problems.append(f"missing-role: verdict {vf} carries role={v_role!r} (not in engineering set {sorted(ENGINEERING_ROLES)})")
            continue
        role_to_families.setdefault(v_role, []).append((v_family, vf))

    missing_required = ENGINEERING_ROLES - set(role_to_families.keys())
    if missing_required:
        problems.append(f"missing-role: required engineering roles absent: {sorted(missing_required)}")
    duplicates = [r for r, fams in role_to_families.items() if len(fams) > 1]
    if not missing_required and duplicates:
        problems.append(f"duplicate-role: required role-set complete but role(s) duplicated: {sorted(duplicates)}")

    if not missing_required:
        adv_families = role_to_families.get("adversarial", [])
        if adv_families and author_family:
            adv_family = adv_families[0][0]
            # ADR 0007 §4 (v1.6+): equivalence-class comparison so codex-
            # adversarial against a gpt-author (or vice versa, both
            # vendor=openai) is correctly flagged as same-provider.
            if same_provider(adv_family, author_family):
                adv_class = _equivalence_class(provider(adv_family))
                problems.append(
                    f"same-provider-adversarial: adversarial family {adv_family!r} "
                    f"shares provider-equivalence class {adv_class!r} with "
                    f"author_family {author_family!r} (via PROVIDER_EQUIVALENCE; "
                    f"ADR 0007 §4 — codex and gpt are distinct families but share "
                    f"the openai provider)"
                )
        engineering_families = {fams[0][0] for fams in role_to_families.values() if fams}
        if len(engineering_families) < 3:
            problems.append(f"engineering-cardinality-floor: {len(engineering_families)} distinct non-author engineering families cited; ≥3 required")

    if user_facing:
        product_paths = lba.get("phase_b_product_verdict_paths") or []
        if not isinstance(product_paths, list) or not product_paths:
            problems.append("missing-product-verdict: user_facing=true requires ≥1 resolvable Phase B Product verdict")
        # CODE-2 (D.4) closure: track Phase B Product verdicts separately
        # from the D.2 verdict so the manifest-backed per-board cardinality
        # cross-check below can compare the right two counts. The
        # Template-19 frontmatter loop still iterates the combined set
        # (Phase B + D.2) so D.2 frontmatter shape is enforced as before.
        phase_b_product_files = []
        for entry in product_paths or []:
            if is_hollow(entry):
                problems.append(f"missing-product-verdict: hollow Phase B Product entry={entry!r}")
                continue
            p = resolve_path(entry if isinstance(entry, str) else None)
            if p is None or not p.is_file():
                problems.append(f"missing-product-verdict: Phase B Product verdict path does not resolve: {entry!r}")
                continue
            phase_b_product_files.append(p)
        product_files = list(phase_b_product_files)
        d2 = lba.get("phase_d2_product_verdict_path")
        if is_hollow(d2):
            problems.append(f"missing-product-verdict: phase_d2_product_verdict_path={d2!r} hollow on user_facing=true retro")
        else:
            p = resolve_path(d2 if isinstance(d2, str) else None)
            if p is None or not p.is_file():
                problems.append(f"missing-product-verdict: phase_d2_product_verdict_path does not resolve: {d2!r}")
            else:
                product_files.append(p)
        for pf in product_files:
            pfm, _, _ = parse_frontmatter(pf)
            if (pfm.get("role") or "").strip() != "product":
                problems.append(f"missing-product-verdict: {pf} frontmatter role={(pfm.get('role') or '').strip()!r} (expected 'product')")
            if (pfm.get("status") or "").strip() != "completed":
                problems.append(f"missing-product-verdict: {pf} frontmatter status={(pfm.get('status') or '').strip()!r} (expected 'completed')")
            p_family = (pfm.get("family") or "").strip()
            if author_family and p_family == author_family:
                problems.append(f"author-family-in-product-review: Product verdict {pf} carries family={p_family!r} (== author_family)")
        # CODE-2 (D.4) closure: per-board cardinality cross-check fires only
        # when --manifest is supplied AND the manifest declares a non-empty
        # `review_rounds[]`. Each entry whose `phase` matches a Phase B
        # engineering review board (^B\.\d+$ AND not B.3 — B.3 is the
        # meta-consolidator round, no Product role) is one expected Phase B
        # Product verdict per spec §4.6 line 565-567 ("one Product verdict
        # per executed user-facing Phase B review board/round (`B.1`, any
        # `B.1-rN` rounds, plus a separate `B.2` board's Product verdict if
        # dispatched)"). The `info-product-verdict-cardinality-skipped`
        # info-line is reserved for the absent-manifest / absent-or-empty
        # review_rounds case.
        manifest_rounds = (manifest or {}).get("review_rounds") or []
        if manifest is None or not manifest_rounds:
            print("verify-lifecycle-claim: info-product-verdict-cardinality-skipped — per-board cardinality cross-check requires --manifest with review_rounds[]", file=sys.stderr)
        else:
            phase_b_engineering_round_re = re.compile(r"^B\.\d+$")
            executed_user_facing_b_rounds = 0
            for entry in manifest_rounds:
                if not isinstance(entry, dict):
                    continue
                phase_value = entry.get("phase")
                if not isinstance(phase_value, str):
                    continue
                phase_value = phase_value.strip()
                if not phase_b_engineering_round_re.match(phase_value):
                    continue
                if phase_value == "B.3":
                    # Meta-consolidator round, not a Phase B review board.
                    continue
                executed_user_facing_b_rounds += 1
            if executed_user_facing_b_rounds > len(phase_b_product_files):
                problems.append(
                    f"missing-product-verdict: manifest declares "
                    f"{executed_user_facing_b_rounds} executed user-facing Phase B "
                    f"board/round(s) in review_rounds[]; only "
                    f"{len(phase_b_product_files)} resolvable Phase B Product "
                    f"verdict(s) cited in phase_b_product_verdict_paths"
                )
    else:
        d2 = lba.get("phase_d2_product_verdict_path")
        if d2 not in (None, "") and not isinstance(d2, str):
            problems.append(f"phase_d2_product_verdict_path has unexpected type: {d2!r}")
        elif isinstance(d2, str) and d2.strip() and d2.strip().lower() not in HOLLOW_VALUES and d2.strip() != "n/a (user_facing: false)":
            p = resolve_path(d2)
            if p is None or not p.is_file():
                pass  # informational on non-user-facing — not an error

    d6_path = field_paths.get("phase_d6_final_approval_path")
    if d6_path is not None:
        try:
            r = subprocess.run(["bash", str(d6_script), str(d6_path)], capture_output=True, text=True)
            if r.returncode != 0:
                problems.append(f"d6-gate-failed: verify-d6-gate.sh {d6_path} exited {r.returncode}")
                for line in (r.stderr or "").splitlines():
                    if line.strip():
                        problems.append(f"d6: {line.strip()}")
        except FileNotFoundError:
            problems.append(f"d6-gate-unreachable: cannot exec {d6_script}")

    strict_dispatch_bundles = lba.get("required_dispatch_bundles")
    if isinstance(strict_dispatch_bundles, list) and strict_dispatch_bundles:
        problems.extend(validate_dispatch_bundles(strict_dispatch_bundles, "required_dispatch_bundles"))
        if manifest is not None and manifest.get("require_lifecycle_dispatch_bundles") is True:
            problems.extend(
                validate_required_dispatch_bundle_phases(
                    strict_dispatch_bundles,
                    {"B.1", "D.2", "D.5"},
                    "required_dispatch_bundles",
                )
            )
    elif (
        manifest is not None
        and manifest.get("require_lifecycle_dispatch_bundles") is True
        and not isinstance(lba.get("p3_exception"), dict)
    ):
        problems.append("missing-dispatch-bundle: required_dispatch_bundles is required by manifest.require_lifecycle_dispatch_bundles")

    problems.extend(scan_forbidden(body, "FL retro body"))

    if problems:
        if allow_warn:
            exception_errors = validate_provider_limited_exception(lba, problems)
            if exception_errors:
                fail("allow-warn rejected; provider-limited-review-exception is missing, incomplete, or trying to downgrade non-exception defects")
                for p in problems:
                    emit(p)
                for e in exception_errors:
                    emit(e)
                sys.exit(1)
            print(f"verify-lifecycle-claim: WARN (provider-limited-review-exception) - {len(problems)} strict-P3 issue(s) on {input_path}", file=sys.stderr)
            for p in problems:
                emit(p)
            sys.exit(0)
        fail(f"FL retro {input_path} fails P18 contract")
        for p in problems:
            emit(p)
        sys.exit(1)
    print(f"verify-lifecycle-claim: OK framework lifecycle ({input_path})")
    sys.exit(0)


if mode == "postmortem":
    validate_postmortem()
else:
    validate_archive_or_retro()
PY
