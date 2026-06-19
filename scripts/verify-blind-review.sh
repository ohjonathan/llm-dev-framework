#!/usr/bin/env bash
# verify-blind-review.sh — R-13 (v1.13.0) blind-review structural
# isolation. Prevents "reasoning laundering": an orchestrator authoring
# the analysis, passing it to another family's CLI as "rephrase this",
# and committing the output under that family's name.
#
# Mechanism (declare-and-verify, no wrapper change). A dispatch intent
# MAY declare, per dispatch, a typed `prompt_inputs[]` list that
# separates the artifact under review from any author-supplied text:
#
#   prompt_inputs:
#     - kind: review_input        # the diff/artifact under review — allowed
#       path: docs/spec.md        #   bytes whose sha256 is bound
#       sha256: <sha256 of those bytes>
#     - kind: task_instruction    # the rubric/role prompt — allowed
#       template_id: "05"         #   resolved under templates/<id>-*.md
#       sha256: <sha256 of the template bytes>
#     # kind: author_reasoning is DISALLOWED in a prompt to a NON-author
#     # family; its presence is a hard refuse (exit 64).
#
# For each dispatch to a NON-AUTHOR family that declares prompt_inputs,
# the verifier asserts:
#   1. each declared review_input / task_instruction resolves to bytes
#      whose sha256 matches the declared value (hash binding — a
#      relabelled launder pointing at the wrong bytes fails here);
#   2. each declared block's bytes appear verbatim in the dispatched
#      prompt (the prompt_path the wrapper already hashes as
#      prompt_sha256); and
#   3. after removing every declared block, no residual free-form prose
#      block exceeds --max-residual-bytes — an unlabelled block is
#      possible orchestrator reasoning carried under the reviewer's name.
# Any author_reasoning kind to a non-author family is a hard refuse.
#
# HONEST RESIDUAL: this is STRUCTURAL isolation. SEMANTIC laundering —
# reasoning paraphrased by the orchestrator and genuinely re-expressed
# by the reviewer — evades these checks and remains an open research
# question (cryptographic content attestation). Structural isolation
# raises the bar substantially but is not a complete semantic guarantee.
# Also note: --max-residual-bytes (default 512) is a deliberate allowance
# for legitimate uncovered framing/glue; it therefore PERMITS up to that
# many bytes of undeclared prose per dispatch. Deployments wanting tighter
# isolation should lower it (e.g. --max-residual-bytes 0 to forbid ANY
# uncovered text once the rubric + artifact are declared blocks).
#
# Author family is derived from the intent exactly as B8.5 does:
# deliverable_author_families[] / deliverable_author_family, falling back
# to authoring_session_family. Dispatches to an author family are skipped
# (an author may legitimately carry their own reasoning). Dispatches that
# declare no prompt_inputs are skipped with a NOTE (opt-in, additive).
#
# Exit codes:
#   0  — all non-author dispatches with declared prompt_inputs are clean
#        (or nothing to check).
#   64 — reasoning-laundering finding: unlabelled residual block,
#        author_reasoning to a non-author family, a declared block absent
#        from the prompt, or a hash-binding mismatch. (Matches the
#        P14/R-27 hard-refuse exit-64 convention.)
#   2  — prerequisite unavailable (python3/pyyaml missing, intent
#        unreadable, a referenced prompt/input/template file missing).
#   64 — usage error.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

usage() {
  cat <<'USAGE'
usage: bash scripts/verify-blind-review.sh --intent <path> [--base-dir <dir>]
           [--result <path>] [--max-residual-bytes <n>]

Enforce R-13 blind-review isolation on a dispatch intent's prompt_inputs.
--base-dir resolves review_input paths + prompt_path (default: intent dir).
--result (optional) binds each verified prompt to the receipt prompt_sha256.
--max-residual-bytes is the unlabelled-block threshold (default 512).
USAGE
}

intent=""
base_dir=""
result=""
max_residual="512"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --intent)             shift; intent="${1:-}" ;;
    --base-dir)           shift; base_dir="${1:-}" ;;
    --result)             shift; result="${1:-}" ;;
    --max-residual-bytes) shift; max_residual="${1:-}" ;;
    -h|--help)            usage; exit 0 ;;
    *)                    usage >&2; exit 64 ;;
  esac
  shift || true
done

if [[ -z "$intent" ]]; then
  usage >&2
  exit 64
fi
if [[ ! -r "$intent" ]]; then
  echo "verify-blind-review: --intent not readable: $intent" >&2
  exit 2
fi
if [[ -z "$base_dir" ]]; then
  base_dir="$(cd "$(dirname "$intent")" && pwd)"
fi

if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-blind-review: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

python3 - "$intent" "$base_dir" "$bundle" "$result" "$max_residual" <<'PY'
import glob
import hashlib
import os
import sys

import yaml

intent_path, base_dir, bundle, result_path, max_residual_s = sys.argv[1:6]
max_residual = int(max_residual_s)

LAUNDER = 64
PREREQ = 2

try:
    with open(intent_path) as f:
        intent = yaml.safe_load(f) or {}
except (OSError, yaml.YAMLError) as exc:
    print(f"verify-blind-review: cannot read intent {intent_path}: {exc}", file=sys.stderr)
    sys.exit(PREREQ)


def _strip_sha(v):
    return str(v or "").split(":", 1)[-1].strip().lower()


# Author set (mirrors verify-family-dispatch B8.5 derivation).
author_families = set()
single = (intent.get("deliverable_author_family") or "").strip()
if single:
    author_families.add(single)
for fam in intent.get("deliverable_author_families") or []:
    if isinstance(fam, str) and fam.strip():
        author_families.add(fam.strip())
if not author_families:
    asf = (intent.get("authoring_session_family") or "").strip()
    if asf:
        author_families.add(asf)

# Optional receipt prompt_sha256 binding.
result_prompt_sha = {}
if result_path:
    try:
        with open(result_path) as f:
            rdata = yaml.safe_load(f) or {}
        for r in rdata.get("results") or []:
            did = r.get("dispatch_id")
            if did:
                result_prompt_sha[did] = _strip_sha(r.get("prompt_sha256"))
    except (OSError, yaml.YAMLError) as exc:
        print(f"verify-blind-review: cannot read --result {result_path}: {exc}", file=sys.stderr)
        sys.exit(PREREQ)


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def resolve_template(template_id):
    tid = str(template_id)
    for pat in (f"{tid}-*.md", f"{tid}-*", f"{tid}*.md"):
        hits = sorted(glob.glob(os.path.join(bundle, "templates", pat)))
        if hits:
            return hits[0]
    return None


launder = False
prereq = False
checked = 0

for d in intent.get("dispatches") or []:
    if not isinstance(d, dict):
        print(
            f"verify-blind-review: malformed dispatch entry (not a mapping): {d!r}",
            file=sys.stderr,
        )
        prereq = True
        continue
    did = d.get("dispatch_id", "<unnamed>")
    fam = (d.get("family") or "").strip()
    prompt_inputs = d.get("prompt_inputs")

    if fam in author_families:
        continue  # author may legitimately carry their own reasoning
    if not prompt_inputs:
        print(
            f"verify-blind-review: NOTE — {did} (family {fam!r}) declares no "
            f"prompt_inputs; blind-review isolation is opt-in, skipped."
        )
        continue
    if not isinstance(prompt_inputs, list):
        print(
            f"verify-blind-review: {did}: prompt_inputs must be a list "
            f"(got {type(prompt_inputs).__name__})",
            file=sys.stderr,
        )
        prereq = True
        continue

    prompt_rel = d.get("prompt_path")
    if not prompt_rel:
        print(f"verify-blind-review: {did}: declares prompt_inputs but no prompt_path", file=sys.stderr)
        prereq = True
        continue
    prompt_abs = prompt_rel if os.path.isabs(prompt_rel) else os.path.join(base_dir, prompt_rel)
    try:
        with open(prompt_abs, "rb") as f:
            prompt_bytes = f.read()
    except OSError as exc:
        print(f"verify-blind-review: {did}: cannot read prompt {prompt_abs}: {exc}", file=sys.stderr)
        prereq = True
        continue

    # Optional receipt binding: the prompt we verify must be the one the
    # wrapper hashed. When unavailable, say so loudly — otherwise a clean
    # decoy prompt_path could pass while the real dispatched prompt was
    # laundered (the binding is what ties prompt_path to prompt_sha256).
    if did in result_prompt_sha and result_prompt_sha[did]:
        if sha256_bytes(prompt_bytes) != result_prompt_sha[did]:
            print(
                f"verify-blind-review: {did}: prompt {prompt_abs} sha256 does not "
                f"match result.prompt_sha256 — verifying a different prompt than "
                f"was dispatched.",
                file=sys.stderr,
            )
            launder = True
            continue
    else:
        print(
            f"verify-blind-review: NOTE — {did}: prompt↔receipt binding "
            f"UNVERIFIED (no result.prompt_sha256 for this dispatch); verifying "
            f"the bytes at intent.prompt_path, not necessarily the dispatched "
            f"prompt. Pass --result with a per-dispatch prompt_sha256 for the "
            f"full R-13 guarantee."
        )

    # Coverage is computed at the BYTE level against the ORIGINAL prompt
    # via a per-byte covered map (interval union). Operating on raw bytes —
    # NOT text decoded with errors="replace" — is essential for soundness:
    # lossy decoding collapses distinct invalid byte sequences to the same
    # U+FFFD, which could let a declared input "match" (and a laundered
    # block hide) bytes it does not actually equal. The union (not
    # sequential deletion) also makes a block that is a substring of another
    # declared block harmless (no order-dependent false "does not appear
    # verbatim").
    covered_flags = bytearray(len(prompt_bytes))
    dispatch_ok = True

    for inp in prompt_inputs:
        if not isinstance(inp, dict):
            print(
                f"verify-blind-review: {did}: prompt_input entry is not a "
                f"mapping: {inp!r}",
                file=sys.stderr,
            )
            prereq = True
            dispatch_ok = False
            continue
        kind = (inp.get("kind") or "").strip()
        if kind == "author_reasoning":
            print(
                f"verify-blind-review: {did}: dispatch to non-author family "
                f"{fam!r} declares an author_reasoning input — DISALLOWED "
                f"(reasoning laundering, R-13).",
                file=sys.stderr,
            )
            launder = True
            dispatch_ok = False
            continue
        if kind not in ("review_input", "task_instruction"):
            print(
                f"verify-blind-review: {did}: unknown prompt_input kind {kind!r} "
                f"(allowed: review_input, task_instruction).",
                file=sys.stderr,
            )
            launder = True
            dispatch_ok = False
            continue

        # Resolve the declared block's bytes.
        block_path = None
        if kind == "task_instruction" and inp.get("template_id") is not None and not inp.get("path"):
            block_path = resolve_template(inp.get("template_id"))
            if not block_path:
                print(
                    f"verify-blind-review: {did}: task_instruction template_id "
                    f"{inp.get('template_id')!r} resolves to no templates/ file.",
                    file=sys.stderr,
                )
                prereq = True
                dispatch_ok = False
                continue
        else:
            rel = inp.get("path")
            if not rel:
                print(f"verify-blind-review: {did}: {kind} input missing path/template_id", file=sys.stderr)
                prereq = True
                dispatch_ok = False
                continue
            block_path = rel if os.path.isabs(rel) else os.path.join(base_dir, rel)

        try:
            with open(block_path, "rb") as f:
                block_bytes = f.read()
        except OSError as exc:
            print(f"verify-blind-review: {did}: cannot read {kind} {block_path}: {exc}", file=sys.stderr)
            prereq = True
            dispatch_ok = False
            continue

        declared_sha = _strip_sha(inp.get("sha256"))
        actual_sha = sha256_bytes(block_bytes)
        if not declared_sha:
            print(f"verify-blind-review: {did}: {kind} {block_path} missing declared sha256", file=sys.stderr)
            launder = True
            dispatch_ok = False
            continue
        if actual_sha != declared_sha:
            print(
                f"verify-blind-review: {did}: {kind} sha256 mismatch — declared "
                f"{declared_sha}, actual {actual_sha} for {block_path} (relabelled "
                f"input / hash-binding failure, R-13).",
                file=sys.stderr,
            )
            launder = True
            dispatch_ok = False
            continue

        idx = prompt_bytes.find(block_bytes) if block_bytes else -1
        if idx != -1:
            for _j in range(idx, idx + len(block_bytes)):
                covered_flags[_j] = 1
        else:
            print(
                f"verify-blind-review: {did}: declared {kind} (sha256 {declared_sha}) "
                f"does not appear verbatim in the dispatched prompt — the prompt "
                f"does not match its declared inputs.",
                file=sys.stderr,
            )
            launder = True
            dispatch_ok = False

    uncovered = bytes(b for _j, b in enumerate(prompt_bytes) if not covered_flags[_j])
    residual_bytes = len(uncovered.strip())
    if dispatch_ok and residual_bytes > max_residual:
        print(
            f"verify-blind-review: {did}: dispatch to non-author family {fam!r} "
            f"contains an unlabelled free-form block ({residual_bytes} bytes) not "
            f"covered by any declared review_input/task_instruction — possible "
            f"reasoning laundering (R-13).",
            file=sys.stderr,
        )
        launder = True
        dispatch_ok = False

    checked += 1
    if dispatch_ok:
        print(f"verify-blind-review: OK — {did} (family {fam!r}): prompt covered by declared inputs.")

if prereq:
    sys.exit(PREREQ)
if launder:
    sys.exit(LAUNDER)
print(f"verify-blind-review: OK ({checked} non-author dispatch(es) verified).")
sys.exit(0)
PY
