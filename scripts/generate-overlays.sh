#!/usr/bin/env bash
# Generate non-evidence runtime overlay packages for llm-dev-framework.
#
# Output B overlays are ergonomic only. They must not alter rendered prompt
# bytes, lifecycle receipt hashes, or the strict-P3 evidence path.

set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
default_bundle_root="$(cd "$script_dir/.." && pwd)"

usage() {
  cat <<'USAGE'
usage:
  scripts/generate-overlays.sh --target codex|claude|gemini|agy|all --out <dir> [--force]
                               [--bundle-root <framework-root>]
                               [--agy-import-manifest <path>]

Generate optional runtime overlay packages:
  overlays/shared/skills/<name>/SKILL.md
  overlays/shared/references/
  overlays/shared/scripts/run-gate-artifact.sh
  overlays/codex/.codex-plugin/plugin.json
  overlays/claude/.claude-plugin/plugin.json
  overlays/gemini/gemini-extension.json
  overlays/agy/plugin.json

With --agy-import-manifest, the generator validates an AGY imported-plugin
inventory file before publication. Any override of dispatch prompts, evidence
paths, lifecycle receipt fields, or strict-P3 status language causes a hard
failure (exit 64) before any overlay file is written. The inventory itself
is recorded as non-evidence provenance (evidence_role: none).

The generated overlay is not strict-P3 evidence. Rendered prompt bytes,
dispatch receipts, lifecycle receipts, and verifier outputs remain the
evidence path.
USAGE
}

die() {
  echo "generate-overlays: $*" >&2
  exit 64
}

target=""
out_dir=""
force=0
bundle_root="$default_bundle_root"
agy_import_manifest=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      shift
      target="${1:-}"
      [[ -n "$target" ]] || die "missing value after --target"
      ;;
    --out)
      shift
      out_dir="${1:-}"
      [[ -n "$out_dir" ]] || die "missing value after --out"
      ;;
    --bundle-root)
      shift
      bundle_root="${1:-}"
      [[ -n "$bundle_root" ]] || die "missing value after --bundle-root"
      ;;
    --agy-import-manifest)
      shift
      agy_import_manifest="${1:-}"
      [[ -n "$agy_import_manifest" ]] || die "missing value after --agy-import-manifest"
      ;;
    --force)
      force=1
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      die "unknown argument: $1"
      ;;
  esac
  shift || true
done

[[ -n "$target" ]] || die "--target is required"
[[ -n "$out_dir" ]] || die "--out is required"
case "$target" in
  codex|claude|gemini|agy|all) ;;
  *) die "--target must be codex, claude, gemini, agy, or all" ;;
esac
if [[ -n "$agy_import_manifest" && "$target" != "agy" && "$target" != "all" ]]; then
  die "--agy-import-manifest requires --target agy or --target all"
fi

python3 - "$bundle_root" "$out_dir" "$target" "$force" "$agy_import_manifest" <<'PY'
import atexit
import json
import os
import re
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from textwrap import dedent


def fail(message: str, code: int = 64) -> None:
    print(f"generate-overlays: {message}", file=sys.stderr)
    raise SystemExit(code)


bundle_root = Path(sys.argv[1]).expanduser().resolve()
raw_out_dir = Path(sys.argv[2]).expanduser()
if raw_out_dir.is_symlink():
    fail(f"refusing symlink --out path: {raw_out_dir}")
out_dir = raw_out_dir.resolve()
target_arg = sys.argv[3]
force = sys.argv[4] == "1"
agy_import_manifest_arg = sys.argv[5] if len(sys.argv) > 5 else ""


if not bundle_root.exists():
    fail(f"bundle root does not exist: {bundle_root}")
if not (bundle_root / "framework.md").is_file():
    fail(f"bundle root does not look like llm-dev-framework: {bundle_root}")
if out_dir == Path("/"):
    fail("refusing to use / as --out")
if out_dir.exists() and not out_dir.is_dir():
    fail(f"--out exists but is not a directory: {out_dir}")
if out_dir.exists() and not force:
    fail(f"--out already exists; pass --force to replace overlays: {out_dir}")

targets = ["codex", "claude", "gemini", "agy"] if target_arg == "all" else [target_arg]


# AGY import-inventory boundary (spec § 6).
#
# Imported plugin inventory is non-evidence provenance. Imports that try to
# override framework-owned evidence fields (prompt hashes, evidence paths,
# lifecycle receipt metadata, strict-P3 status language) must be refused
# BEFORE any overlay file is written.
FORBIDDEN_SECRET_KEYS = frozenset({
    "account_id",
    "email",
    "refresh_token",
    "access_token",
    "api_key",
    "client_secret",
})
# Framework-owned evidence/binding key tokens. Refuse any key whose word-
# tokens (split on `_`, `-`, or whitespace) include any of these — that
# means an import is pretending to carry framework dispatch/evidence/
# receipt/hash semantics, which the spec forbids:
#   - rendered/prompt/evidence/receipt/lifecycle/artifact/template:
#     framework dispatch + evidence + receipt vocabulary
#   - sha[0-9]*, md5, hash, digest, checksum, fingerprint, signature:
#     hash/binding suffixes (catch *_sha256, *_hash, etc. without
#     enumerating each prompt/artifact/receipt variant)
# Anchored on a word boundary at the START (^ or `_`/`-`/whitespace) and
# allowed to continue with anything, so `rendered_prompt_sha256`,
# `prompt_hash`, `lifecycle_receipt_sha256`, `evidence_sha256`,
# `evidence_role`, `template_id`, `artifact_hash`, etc. all match a token.
# Imports have no legitimate reason to record any of these; over-rejection
# is safe.
FORBIDDEN_KEY_TOKEN_PATTERN = re.compile(
    r"(?:^|[_\-\s])"
    r"(?:rendered|prompt|evidence|receipt|lifecycle|artifact|template|"
    r"sha[0-9]*|md5|hash|digest|checksum|fingerprint|signature)",
    re.IGNORECASE,
)
# Strict-P3 refusal pattern. Catches both `strict<sep>p3` and the reverse,
# with whitespace, `_`, `-`, or `.` as separators. Applied to BOTH keys and
# string values so loose-phrased status claims (e.g., "strict P3 complete",
# "strict-P3 certified by ...") and key-prefix injections (e.g.,
# "strict_p3_status_text") are refused before publication. Imports have no
# legitimate reason to mention strict-P3 at all; over-rejection is safe.
STRICT_P3_KEY_OR_VALUE_PATTERN = re.compile(
    r"(?:strict[\s_.\-]*p3|p3[\s_.\-]*strict)",
    re.IGNORECASE,
)
HIJACK_PREFIXES = ("framework.md", "templates/", "manifest/", "tokens.md", "playbook.md")


def validate_agy_imports(payload, path_prefix: str = "<root>") -> None:
    if isinstance(payload, dict):
        for key, value in payload.items():
            current = f"{path_prefix}.{key}"
            if key in FORBIDDEN_SECRET_KEYS:
                fail(
                    f"refused agy import override at {current}: key '{key}' would "
                    "leak credential material; inventory must not record secrets"
                )
            if FORBIDDEN_KEY_TOKEN_PATTERN.search(key):
                fail(
                    f"refused agy import override at {current}: key '{key}' "
                    "contains a framework-owned evidence/binding token "
                    "(rendered/prompt/evidence/receipt/lifecycle/artifact/"
                    "template, or a hash/digest/sha/md5/checksum/fingerprint/"
                    "signature suffix); imports are non-evidence provenance only"
                )
            if STRICT_P3_KEY_OR_VALUE_PATTERN.search(key):
                fail(
                    f"refused agy import override at {current}: key '{key}' "
                    "matches strict-P3 status/certification pattern; overlays "
                    "cannot self-certify lifecycle evidence"
                )
            validate_agy_imports(value, current)
    elif isinstance(payload, list):
        for idx, item in enumerate(payload):
            validate_agy_imports(item, f"{path_prefix}[{idx}]")
    elif isinstance(payload, str):
        if STRICT_P3_KEY_OR_VALUE_PATTERN.search(payload):
            fail(
                f"refused agy import override at {path_prefix}: value matches "
                "strict-P3 status/certification pattern; overlays cannot "
                "self-certify lifecycle evidence"
            )
        if "../" in payload:
            fail(
                f"refused agy import override at {path_prefix}: value contains "
                "path traversal '../'; framework paths are protected"
            )
        for prefix in HIJACK_PREFIXES:
            normalized = payload.lstrip("./").lstrip("/")
            if normalized == prefix or normalized.startswith(prefix.rstrip("/") + "/") or normalized.startswith(prefix) and prefix.endswith("/"):
                fail(
                    f"refused agy import override at {path_prefix}: value "
                    f"'{payload}' hijacks framework path prefix '{prefix}'"
                )


def load_agy_import_manifest(path_str: str) -> dict:
    if not path_str:
        return {}
    import_path = Path(path_str).expanduser()
    if not import_path.is_file():
        fail(f"--agy-import-manifest path is not a file: {import_path}")
    text = import_path.read_text(encoding="utf-8")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        fail(f"--agy-import-manifest must be valid JSON: {import_path}: {exc}")
    if not isinstance(data, dict):
        fail(f"--agy-import-manifest top-level must be a JSON object: {import_path}")
    return data


agy_import_data = load_agy_import_manifest(agy_import_manifest_arg)
if "agy" in targets:
    validate_agy_imports(agy_import_data)


overlay_root = out_dir / "overlays"
overlay_sentinel_name = ".llm-dev-overlay-manifest.json"
overlay_sentinel = overlay_root / overlay_sentinel_name

out_parent = out_dir.parent
if not out_parent.exists():
    fail(f"--out parent does not exist: {out_parent}")
if not out_parent.is_dir():
    fail(f"--out parent is not a directory: {out_parent}")
if not os.access(out_parent, os.W_OK):
    fail(f"--out parent is not writable: {out_parent}")
tmp_parent = Path(tempfile.mkdtemp(prefix=f".{out_dir.name}.overlay.", dir=str(out_dir.parent)))
tmp_overlay = tmp_parent / "overlays"


def cleanup_tmp_parent() -> None:
    shutil.rmtree(tmp_parent, ignore_errors=True)


atexit.register(cleanup_tmp_parent)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str, mode=None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dedent(content).lstrip(), encoding="utf-8")
    if mode is not None:
        path.chmod(mode)


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def copytree(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def bundle_version() -> tuple[str, str]:
    changelog = bundle_root / "CHANGELOG.md"
    if changelog.is_file():
        text = read_text(changelog).lstrip("\ufeff")
        match = re.search(r"^## v([0-9]+\.[0-9]+\.[0-9]+)\b", text, re.MULTILINE)
        if match:
            semver = match.group(1)
            return semver, f"llm-dev-v{semver}"
    fail(f"unable to determine bundle version from {changelog}; expected a heading like '## v1.9.0'")


semver, bundle_label = bundle_version()
generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
template_files = sorted((bundle_root / "templates").glob("*.md"))
verify_scripts = sorted((bundle_root / "scripts").glob("verify-*.sh"))


def rel(path: Path) -> str:
    return path.relative_to(bundle_root).as_posix()


def metadata_for(overlay_target: str) -> str:
    overlay_targets_yaml = "".join(f"  - {target}\n" for target in targets)
    return f"""
overlay_target: {overlay_target}
overlay_targets:
{overlay_targets_yaml.rstrip()}
overlay_source_bundle_version: {bundle_label}
generated_at_utc: "{generated_at}"
generator: scripts/generate-overlays.sh
generated_from:
  - framework.md
  - playbook.md
  - tokens.md
  - templates/
  - manifest/generator-spec.md
  - scripts/
evidence_role: none
strict_p3_evidence: false
rendered_prompts_required_for_evidence: true
hook_output_policy: gate-run-artifact-only
"""


template_coverage = "".join(f"- `{rel(path)}`\n" for path in template_files).rstrip()
source_map = f"""
# Overlay Source Map

This directory is generated from the portable llm-dev-framework bundle.
Do not hand-edit generated overlays as a parallel source of doctrine; update
the canonical bundle and regenerate.

## Canonical Sources

- `framework.md`: doctrine, principles, role separation, evidence rules.
- `playbook.md`: phase choreography and operator workflow.
- `tokens.md`: token vocabulary and forbidden substitution patterns.
- `templates/`: 25 templates, currently `00` through `24`.
- `manifest/generator-spec.md`: Output A / Output B generation contract.
- `scripts/`: deterministic verifiers and adopter wrapper commands.

## Current Bundle Facts

- Bundle version: `{bundle_label}`.
- Template count: {len(template_files)}.
- Top-level `verify-*.sh` count: {len(verify_scripts)}.

## Template Coverage

{template_coverage}
"""


evidence_boundary = """
# Evidence Boundary

Generated skills and plugins are convenience overlays. They may help an agent
find context, choose commands, or remember lifecycle boundaries, but they are
not strict-P3 evidence.

Strict-P3 evidence remains:

- rendered prompt bytes with `prompt_path` and `prompt_sha256`;
- dispatch result artifacts and transcripts/logs;
- lifecycle receipts that cite those rendered prompts and artifacts;
- explicit verifier command output;
- D.6 final approval grounded in the receipt inventory.

Hooks may run deterministic gates, but generated hook output belongs in a
separate gate-run artifact. It does not satisfy lifecycle receipt requirements
and must not be written into receipt inventories by this overlay.
"""


command_surface = """
# Command Surface

Prefer the adopter wrapper when operating inside an adopted repo:

- `scripts/llm-dev doctor`
- `scripts/llm-dev new <deliverable-id>`
- `scripts/llm-dev verify <manifest-path>`
- `scripts/llm-dev verify-lifecycle [--mode strict-p3|provider-limited-fallback] <manifest-path>`
- `scripts/llm-dev verify-staging ...`
- `scripts/llm-dev re-adjudication list|verify <manifest-path>`
- `scripts/llm-dev strict-p3-commands <manifest-path>`
- `scripts/llm-dev generate-overlays --target codex|claude|gemini|agy|all --out <dir> [--agy-import-manifest <path>]`
- `scripts/llm-dev update --to latest|vX.Y.Z|<ref>`
- `scripts/llm-dev agents install`

Framework-root scripts remain canonical for direct maintainers:

- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-schema.sh`
- `bash scripts/verify-tokens.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-lifecycle.sh <manifest> --mode strict-p3`

Reserved future interface:

- `scripts/llm-dev run <manifest>`
- `scripts/llm-dev exec ...`
- `scripts/llm-dev generate <manifest> --out <dir>`
- `scripts/llm-dev generate-all <manifest> --out <dir>`

Those commands require Output A prompt generation/execution and are not
implemented by this overlay generator.
"""


runtime_packaging = """
# Runtime Packaging

The shared overlay package contains the skill library, references, and helper
scripts. Runtime directories package the same generated content with the
manifest shape expected by that runtime.

- `codex/.codex-plugin/plugin.json`: Codex plugin manifest.
- `claude/.claude-plugin/plugin.json`: Claude Code plugin manifest.
- `gemini/gemini-extension.json`: Gemini CLI extension manifest.
- `agy/plugin.json`: Antigravity (AGY) plugin manifest at the package root
  (not nested under `.agy-plugin/` — matches AGY's `plugin install`
  discovery contract).

AGY packages additionally carry `agy/references/import-inventory.md`
documenting the imported-plugin provenance boundary; the generator's
`validate_agy_imports()` hard-fails (exit 64) before publication when an
inventory tries to override framework-owned evidence fields. Imported
plugin inventory is non-evidence provenance and MUST NOT be cited as
lifecycle evidence.

Runtime package validation proves that a runtime can load the overlay package.
It does not prove that a lifecycle happened and is not strict-P3 evidence.

The generated skill names are intentionally fixed. If a runtime reports a
collision with a hand-authored skill of the same name, stop and resolve the
runtime install location or naming conflict before enabling the plugin.
"""


import_inventory_doc = """
# AGY Imported Plugin Inventory Boundary

AGY supports importing plugins from other runtimes (gemini, claude, codex).
The llm-dev-framework Output B overlay records this inventory as non-evidence
provenance. Imported plugin presence MUST NOT be cited as dispatch, review,
verifier, D.5, D.6, strict-P3, receipt, or lifecycle evidence.

## Allowed inventory fields

Each imported plugin record may carry the following non-secret fields:

| Field | Type | Meaning |
|---|---|---|
| `plugin_name` | string | Imported plugin's display name |
| `plugin_version` | string | Plugin's declared version |
| `source_runtime` | enum (`gemini`, `claude`, `codex`) | Runtime the plugin was imported from |
| `import_source` | string | Filesystem path or marketplace label |
| `observed_at_utc` | RFC 3339 UTC timestamp | When the inventory was captured |

## Forbidden fields (refused at generation time)

The generator hard-fails (exit 64) BEFORE any overlay file is published
when an inventory carries any of the following.

### Forbidden secret keys (exact match)

`account_id`, `email`, `refresh_token`, `access_token`, `api_key`,
`client_secret`.

### Forbidden evidence/binding key tokens (pattern match)

Any key whose word-tokens (split on `_`, `-`, or whitespace) include any
of the following is refused, anywhere in the inventory at any depth:

- `rendered`, `prompt`, `evidence`, `receipt`, `lifecycle`, `artifact`,
  `template` — framework-owned dispatch / evidence / receipt vocabulary
- `sha`, `sha256` (and other `sha[0-9]+`), `md5`, `hash`, `digest`,
  `checksum`, `fingerprint`, `signature` — hash / binding suffixes

This catches not just the exact framework field names (`prompt_sha256`,
`prompt_path`, `rendered_prompt_path`, `evidence_path`, `evidence_role`,
`artifact_hash`, `template_id`, `template_version`, `lifecycle_receipt`,
`receipt_path`, `receipt_hash`) but also their many adjacent variants
that mean the same thing in spirit (`rendered_prompt_sha256`,
`prompt_hash`, `lifecycle_receipt_sha256`, `evidence_sha256`,
`prompt_signature`, `artifact_digest`, etc.). Plugin inventory has no
legitimate reason to record framework dispatch/evidence/receipt/hash
fields; over-rejection is safe.

### Strict-P3 status injection (key OR value pattern match)

Both KEYS and string VALUES are also refused if they match the
strict-P3 status/certification pattern below (case-insensitive;
separators may be whitespace, `_`, `-`, or `.`; either word order):

```
(?:strict[\\s_.\\-]*p3|p3[\\s_.\\-]*strict)
```

This catches both compact key forms (e.g. `strict_p3_evidence`,
`strict_p3_status`, `strict_p3_certification`, `strict_p3_status_text`)
and loose-phrased values (e.g. `strict P3 complete`,
`strict-P3 certified by plugin import`, `P3-strict approved`,
`strict_p3_review_complete via plugin import`). Imports have no
legitimate reason to mention strict-P3 at any depth, so over-rejection
is safe.

String values are also refused if they contain path traversal (`../`) or
hijack a framework path prefix (`framework.md`, `templates/`, `manifest/`,
`tokens.md`, `playbook.md`).

## Recording

When an inventory passes validation, the generator records the safe-field
subset as `import-inventory.recorded.json` in this directory. The recorded
file carries `evidence_role: none` semantics; it is provenance only and is
not lifecycle evidence.

## Validation invocation

```bash
scripts/generate-overlays.sh --target agy --out <dir> --force \\
                             --agy-import-manifest <inventory.json>
```

The validator implementation is `validate_agy_imports()` inside
`scripts/generate-overlays.sh`. Refusal exits 64 with stderr matching
`generate-overlays: refused agy import override at <jq-path>: <reason>`.
"""


v2_output_a_roadmap = """
# V2 Output A Roadmap

This reference captures future Output A directions raised during PR #30 review.
It is not implemented by this overlay generator.

## Reserved Future Interface

- `scripts/llm-dev run <manifest>`
- `scripts/llm-dev exec ...`

## Future Output A Candidates

- Automated orchestrator execution that compiles rendered prompts, dispatches
  families, captures artifacts, and appends receipt data.
- Direct API substrate for provider execution, with retry and rate-limit
  recovery recorded as execution metadata.
- Cryptographic receipts that sign prompt, artifact, and receipt hashes.
- Tiered lifecycle modes such as Fast/Advisory, Standard-P3, and
  Cryptographically Certified Strict-P3.
- Pre-commit staging sweepers for grep-gate, path-containment, and token
  checks, with hook output persisted outside lifecycle receipt inventories.
- Outage-resilient re-adjudication replay that reuses exact hash-bound prompts
  after provider capacity recovers.
- Spec-diff targeted review prompts that bind the base spec, proposed diff, git
  diff, and affected artifact hashes.

## Guardrails

- Output B metadata stays `evidence_role: none`.
- Overlay loading, plugin validation, skill activation, and hook execution are
  not strict-P3 evidence.
- API execution must preserve provider/family separation and rendered prompt
  hash binding.
- Signed receipts must bind `prompt_path`, `prompt_sha256`, output artifact
  hashes, receipt hash, execution identity, and timestamp.
- Tiered lifecycle modes must be explicit manifest choices and cannot silently
  downgrade strict-P3 evidence.
- Re-adjudication automation must append upgrade evidence and preserve fallback
  history rather than erasing provider-limited receipts.
- Spec-diff review must bind base artifact hash, proposed diff hash, git diff
  hash, and rendered prompt hash.
- Skill-bound worker contracts or signed receipt schemas require a future major
  version decision.
"""


gate_artifact_script = r"""
#!/usr/bin/env bash
# Run a deterministic gate and persist its output as a non-receipt artifact.

set -euo pipefail

usage() {
  cat <<'USAGE'
usage:
  run-gate-artifact.sh --out <artifact.md> -- <command> [args...]

The artifact is evidence_role: gate-run-artifact-only. It is useful verifier
supporting output, but it is not a lifecycle receipt.
USAGE
}

die() {
  echo "run-gate-artifact: $*" >&2
  exit 64
}

out=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --out)
      shift
      out="${1:-}"
      [[ -n "$out" ]] || die "missing value after --out"
      ;;
    --)
      shift
      break
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      die "unknown argument before --: $1"
      ;;
  esac
  shift || true
done

[[ -n "$out" ]] || die "--out is required"
[[ $# -gt 0 ]] || die "command is required after --"
command -v python3 >/dev/null 2>&1 || die "python3 is required"

out_parent="$(dirname "$out")"
mkdir -p "$out_parent"
tmp="$(mktemp "$out_parent/.gate-artifact.XXXXXX")"
output_tmp="$(mktemp "$out_parent/.gate-output.XXXXXX")"
status=0
started_at="$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
trap 'rm -f "$tmp" "$output_tmp"' EXIT

yaml_quote() {
  python3 -c 'import json, sys; print(json.dumps(sys.stdin.read()))'
}

"$@" > "$output_tmp" 2>&1 || status=$?
fence="$(python3 -c 'from pathlib import Path; import re, sys; data = Path(sys.argv[1]).read_bytes(); max_run = max((len(match.group(0)) for match in re.finditer(rb"`+", data)), default=0); print("`" * max(3, max_run + 1))' "$output_tmp")"

{
  echo "---"
  echo "evidence_role: gate-run-artifact-only"
  echo "strict_p3_evidence: false"
  echo "started_at_utc: \"$started_at\""
  echo "command:"
  for arg in "$@"; do
    printf '  - '
    printf '%s' "$arg" | yaml_quote
  done
  echo "---"
  echo
  echo "# Gate Run Artifact"
  echo
  echo "${fence}text"
} > "$tmp"

cat "$output_tmp" >> "$tmp"

{
  printf '\n'
  echo "$fence"
  echo
  echo "exit_status: $status"
  echo "finished_at_utc: \"$(date -u '+%Y-%m-%dT%H:%M:%SZ')\""
} >> "$tmp"

mv "$tmp" "$out"
rm -f "$output_tmp"
trap - EXIT
exit "$status"
"""


skill_entries = [
    (
        "llm-dev-orchestrator",
        "Use when coordinating an llm-dev-framework lifecycle, choosing entry points, loading manifests and trackers, routing phases, or preserving strict-P3 evidence boundaries.",
        """
        # LLM Dev Orchestrator

        ## Workflow

        1. Start from the manifest, tracker, and current lifecycle phase.
        2. Load canonical doctrine from the bundle only as needed; begin with
           `../../references/source-map.md`.
        3. Keep rendered prompt bytes and lifecycle receipts as the evidence
           path. Read `../../references/evidence-boundary.md` before claiming
           strict-P3 closure.
        4. Use `../../references/command-surface.md` for wrapper and verifier
           commands.
        5. Treat this skill as navigation help only. Do not cite skill loading,
           plugin installation, or hook execution as lifecycle evidence.
        """,
    ),
    (
        "llm-dev-dispatch",
        "Use when preparing llm-dev-framework dispatch prompts, selecting templates, checking prompt hashes, or reminding agents where overlay help stops and rendered prompt evidence begins.",
        """
        # LLM Dev Dispatch

        ## Workflow

        1. Compose dispatches from the canonical template stack:
           `02-phase-dispatch-handoff.md`, inlined
           `01-worker-session-contract.md`, and the role template.
        2. Keep `01-worker-session-contract` in rendered prompts for this
           overlay generation. Do not replace it with a skill-bound contract.
        3. Ensure rendered prompts record `prompt_path`, `prompt_sha256`,
           `template_id`, and `template_version` when Output A is available.
        4. Use `../../references/source-map.md` for template coverage.
        5. Do not let overlay files change prompt bytes or receipt hashes.
        """,
    ),
    (
        "llm-dev-review-board",
        "Use when orienting llm-dev-framework peer, alignment, adversarial, product, or consolidation reviewers to roles, boundaries, and strict-P3 review evidence.",
        """
        # LLM Dev Review Board

        ## Workflow

        1. Identify the review lens: peer, alignment, adversarial, product, or
           meta-consolidator.
        2. Load only the matching canonical template and any cited doctrine.
        3. Preserve family and provider separation from the manifest.
        4. Write review artifacts to the paths required by the rendered
           dispatch, not to overlay directories.
        5. Cite rendered dispatch prompts and review artifacts as evidence;
           never cite this skill as evidence.
        """,
    ),
    (
        "llm-dev-verifier",
        "Use when running llm-dev-framework D.5 verification, D.6 final approval preparation, strict-P3 lifecycle checks, or gate artifact commands.",
        """
        # LLM Dev Verifier

        ## Workflow

        1. Prefer explicit verifier commands from the manifest or
           `scripts/llm-dev strict-p3-commands <manifest>`.
        2. Run deterministic gates directly and keep command output.
        3. For hook-style helper runs, use
           `../../scripts/run-gate-artifact.sh --out <artifact.md> -- <command>`.
        4. Gate-run artifacts support verifier reasoning, but lifecycle
           receipts remain separate and mandatory.
        5. Before D.6 closure, read `../../references/evidence-boundary.md`.
        """,
    ),
    (
        "llm-dev-adopter",
        "Use when installing, updating, doctoring, or operating an adopted repository through the llm-dev-framework wrapper and generated overlay packages.",
        """
        # LLM Dev Adopter

        ## Workflow

        1. Resolve framework paths through `.llm-dev/config.yaml` and
           `scripts/llm-dev`; avoid hard-coded maintainer-machine paths.
        2. Start with `scripts/llm-dev doctor`.
        3. Use `scripts/llm-dev new`, `verify`, `verify-lifecycle`,
           `verify-staging`, and `strict-p3-commands` as applicable.
        4. Generate overlays per adopter with
           `scripts/llm-dev generate-overlays --target ... --out ...`.
        5. Keep overlays optional. Existing adopter install and verification
           flows remain valid without them.
        """,
    ),
]

skill_names = [name for name, _, _ in skill_entries]
if len(skill_names) != len(set(skill_names)):
    duplicates = sorted({name for name in skill_names if skill_names.count(name) > 1})
    fail(f"duplicate generated skill name(s): {', '.join(duplicates)}")
skills = {name: (description, body) for name, description, body in skill_entries}


def skill_doc(name: str, description: str, body: str) -> str:
    body = dedent(body).strip()
    return f"""---
name: {name}
description: {description}
---

{body}
"""


shared = tmp_overlay / "shared"
write_text(shared / "overlay-metadata.yaml", metadata_for("shared"))
write_text(shared / "references" / "source-map.md", source_map)
write_text(shared / "references" / "evidence-boundary.md", evidence_boundary)
write_text(shared / "references" / "command-surface.md", command_surface)
write_text(shared / "references" / "runtime-packaging.md", runtime_packaging)
write_text(shared / "references" / "v2-output-a-roadmap.md", v2_output_a_roadmap)
write_text(shared / "scripts" / "run-gate-artifact.sh", gate_artifact_script, 0o755)

for name, (description, body) in skills.items():
    write_text(shared / "skills" / name / "SKILL.md", skill_doc(name, description, body))


def plugin_description(runtime: str) -> str:
    return (
        f"Generated {runtime} runtime overlay for llm-dev-framework. "
        "Provides skills and helper references for operating the portable "
        "bundle without changing strict-P3 evidence requirements."
    )


def copy_shared_payload(runtime_dir: Path) -> None:
    copytree(shared / "skills", runtime_dir / "skills")
    copytree(shared / "references", runtime_dir / "references")
    copytree(shared / "scripts", runtime_dir / "scripts")
    write_text(runtime_dir / "overlay-metadata.yaml", metadata_for(runtime_dir.name))


def make_codex(runtime_dir: Path) -> None:
    copy_shared_payload(runtime_dir)
    write_json(
        runtime_dir / ".codex-plugin" / "plugin.json",
        {
            "name": "llm-dev-framework",
            "version": semver,
            "description": plugin_description("Codex"),
            "author": {"name": "llm-dev-framework"},
            "license": "MIT",
            "keywords": ["llm-dev-framework", "strict-p3", "skills", "runtime-overlay"],
            "skills": "./skills/",
            "interface": {
                "displayName": "LLM Dev Framework",
                "shortDescription": "Operate llm-dev-framework with generated skills",
                "longDescription": (
                    "Generated skills and references for llm-dev-framework lifecycle "
                    "navigation, dispatch preparation, review-board orientation, "
                    "verification, and adopter workflows. The overlay is ergonomic "
                    "only and is not strict-P3 evidence."
                ),
                "developerName": "llm-dev-framework",
                "category": "Coding",
                "capabilities": ["Read"],
                "defaultPrompt": [
                    "Use llm-dev-framework overlays to orient to this lifecycle"
                ],
                "brandColor": "#355C7D",
            },
        },
    )


def make_claude(runtime_dir: Path) -> None:
    copy_shared_payload(runtime_dir)
    write_json(
        runtime_dir / ".claude-plugin" / "plugin.json",
        {
            "name": "llm-dev-framework",
            "version": semver,
            "description": plugin_description("Claude Code"),
            "author": {"name": "llm-dev-framework"},
            "license": "MIT",
            "keywords": ["llm-dev-framework", "strict-p3", "skills", "runtime-overlay"],
            "skills": "./skills/",
        },
    )


def make_gemini(runtime_dir: Path) -> None:
    copy_shared_payload(runtime_dir)
    write_json(
        runtime_dir / "gemini-extension.json",
        {
            "name": "llm-dev-framework",
            "version": semver,
            "description": plugin_description("Gemini CLI"),
            "mcpServers": {},
        },
    )


def make_agy(runtime_dir: Path) -> None:
    copy_shared_payload(runtime_dir)
    # AGY plugin.json lives at the package root (not nested under a
    # .agy-plugin/ directory like codex/claude). Confirmed by the
    # `agy plugin install --help` error message which reports
    # "failed to read plugin.json: open <path>/plugin.json".
    write_json(
        runtime_dir / "plugin.json",
        {
            "name": "llm-dev-framework",
            "version": semver,
            "description": plugin_description("Antigravity"),
            "author": {"name": "llm-dev-framework"},
            "license": "MIT",
            "keywords": [
                "llm-dev-framework",
                "strict-p3",
                "skills",
                "runtime-overlay",
                "antigravity",
            ],
            "skills": [
                {"name": name, "path": f"./skills/{name}/SKILL.md"}
                for name in skill_names
            ],
            "metadata": {
                "overlay_target": "agy",
                "evidence_role": "none",
                "strict_p3_evidence": False,
                "rendered_prompts_required_for_evidence": True,
                "hook_output_policy": "gate-run-artifact-only",
                "overlay_source_bundle_version": bundle_label,
            },
        },
    )
    # AGY-specific import-inventory boundary reference. Documents the
    # allowed/forbidden field contract enforced by validate_agy_imports.
    write_text(runtime_dir / "references" / "import-inventory.md", import_inventory_doc)
    # If a validated import manifest was supplied, record it as non-evidence
    # provenance. Validation has already refused any forbidden keys/values
    # before this point, so the payload is safe to record verbatim.
    if agy_import_data:
        recorded = {
            "evidence_role": "none",
            "strict_p3_evidence": False,
            "recorded_at_utc": generated_at,
            "source": "scripts/generate-overlays.sh --agy-import-manifest",
            "inventory": agy_import_data,
        }
        write_text(
            runtime_dir / "references" / "import-inventory.recorded.json",
            json.dumps(recorded, indent=2, sort_keys=False) + "\n",
        )


for target in targets:
    runtime_dir = tmp_overlay / target
    if target == "codex":
        make_codex(runtime_dir)
    elif target == "claude":
        make_claude(runtime_dir)
    elif target == "gemini":
        make_gemini(runtime_dir)
    elif target == "agy":
        make_agy(runtime_dir)
    else:
        fail(f"internal target error: {target}", 70)

write_json(
    tmp_overlay / overlay_sentinel_name,
    {
        "generated_by": "scripts/generate-overlays.sh",
        "overlay_source_bundle_version": bundle_label,
        "targets": targets,
        "evidence_role": "none",
    },
)

try:
    out_dir.mkdir(exist_ok=True)
    if overlay_root.exists() or overlay_root.is_symlink():
        if overlay_root.is_symlink():
            fail(f"refusing to replace symlinked overlays directory: {overlay_root}")
        if not overlay_root.is_dir():
            fail(f"refusing to replace non-directory overlays path: {overlay_root}")
        if not overlay_sentinel.is_file():
            fail(
                f"refusing to replace existing overlays without {overlay_sentinel_name}; "
                "choose an empty --out directory or remove foreign overlays manually"
            )
        shutil.rmtree(overlay_root)
    shutil.move(str(tmp_overlay), str(overlay_root))
finally:
    cleanup_tmp_parent()

print(f"Generated overlays for {', '.join(targets)} at {overlay_root}")
PY
