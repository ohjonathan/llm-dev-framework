#!/usr/bin/env bash
# check-handoff.sh — v1.3
#
# Mechanical 0-setup check that catches the two recurring handoff-template
# drift failure modes observed on D4, D5+D6, and D7 (three consecutive
# deliverables; carry-forward from the D4 and D5+D6 retros):
#
#   A. `pydantic` appears in `scope.forbidden_symbols` while Phase C's
#      `smoke_checks` reference pydantic (i.e., Phase C uses it).
#      Handoff-template generator inherited `pydantic` from D2's
#      schema-deliverable forbidden set; every Pydantic-using deliverable
#      since has had to strip it at plan time.
#
#   B. Phase C `implementation-author` family is also assigned to ANY
#      Phase D.2 review role (peer / alignment / adversarial / product /
#      meta-consolidator / verifier). This is stricter than verify-p3's
#      v1.2 provider-level adversarial-family invariant (which compares
#      against Phase A author providers only) — check-handoff enforces
#      **family-level** equality between the C-author and any D.2 review
#      role, catching the codex self-review chain that D4/D5+D6/D7 all
#      hit (FL#0 / FL#0-B / D-2). Widened from adversarial-only by
#      CLAUDE-SF-11 after the D7 recurrence affected multiple D.2 roles,
#      not just adversarial; R-35 / #53 updated the header comment to
#      match the code. The error message lists the actual overlapping
#      roles per family.
#
#   C. (v1.3+ R-7) Cross-provider literal `expected_model` pins in a
#      dispatch-intent file. Under framework.md § P14 the orchestrator
#      may not select model versions for other provider families.
#      Optional: pass `--dispatch-intent <path>` alongside `--manifest`
#      to scan a committed dispatch-intent for P14 violations at
#      handoff-authoring time. WARN in v1.3 (rc=0 so handoff authoring
#      doesn't block) — the runtime verifier (verify-family-dispatch.sh)
#      FAILs the same class under --require-complete. v1.4+ elevates
#      this to FAIL at authoring time too.
#
#   D. (v1.3+ R-30 / R30-D) sibling_deliverable_ids reciprocity.
#      Optional: pass `--sibling-manifest <path>` (repeatable) to enforce
#      that, for each id this manifest declares in sibling_deliverable_ids,
#      a supplied sibling manifest both carries that `id` AND reciprocally
#      lists THIS deliverable's `id`. With no --sibling-manifest, the
#      historical informational NOTE is emitted and exit stays 0
#      (reciprocity remains the orchestrator's manual duty, exactly as
#      v1.3–v1.12). Supplying sibling manifests opts into mechanical
#      enforcement: an unresolvable or one-directional sibling FAILs
#      (rc=1). Version-gated to manifest_version >= 1.3.0 (the field's
#      introduction); pre-v1.3 manifests keep the NOTE.
#
#   E. (V2-I94, template-only) Handoff-preamble section presence.
#      Optional: pass `--handoff-doc <path>` to enforce that a slice
#      dispatch-handoff document (Template 02) carries BOTH of the #94
#      point-fix sections that were silently dropped across handoffs:
#        - the **Sibling-object hardening register**, and
#        - the **Phase-C refinement section**.
#      A handoff missing EITHER section FAILs closed (rc=1). This is the
#      #94 fix: selection state (sibling-object hardening scope + mid-
#      build Phase-C pivots) now has a declared home in the template and
#      a mechanical gate at handoff-authoring time. The route-state
#      carryover half of #94 is Wave 3 and is NOT checked here.
#
# Usage:
#   bash scripts/check-handoff.sh --manifest <path> [--dispatch-intent <path>] \
#       [--sibling-manifest <path> ...] [--handoff-doc <path>]
#
# Exit codes:
#   0  — Checks A/B/D/E pass; Check C WARNs only.
#   1  — Check A, B, D, or E fails (see stderr for details).
#   64 — usage error.

set -u

manifest=""
dispatch_intent=""
sibling_manifests=()
handoff_doc=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --manifest)
      shift
      manifest="${1:-}"
      ;;
    --dispatch-intent)
      shift
      dispatch_intent="${1:-}"
      ;;
    --sibling-manifest)
      shift
      sibling_manifests+=("${1:-}")
      ;;
    --handoff-doc)
      shift
      handoff_doc="${1:-}"
      ;;
    -h|--help)
      sed -n '2,68p' "$0"
      exit 0
      ;;
    *)
      echo "check-handoff: unknown argument: $1" >&2
      echo "usage: bash scripts/check-handoff.sh --manifest <path> [--dispatch-intent <path>] [--sibling-manifest <path> ...] [--handoff-doc <path>]" >&2
      exit 64
      ;;
  esac
  shift || true
done

if [[ -z "$manifest" || ! -r "$manifest" ]]; then
  echo "check-handoff: --manifest <path> is required and must be readable" >&2
  exit 64
fi

for sm in ${sibling_manifests[@]+"${sibling_manifests[@]}"}; do
  if [[ -z "$sm" || ! -r "$sm" ]]; then
    echo "check-handoff: --sibling-manifest <path> must be readable: ${sm:-<empty>}" >&2
    exit 64
  fi
done

if [[ -n "$handoff_doc" && ! -r "$handoff_doc" ]]; then
  echo "check-handoff: --handoff-doc <path> must be readable: $handoff_doc" >&2
  exit 64
fi

python3 - "$manifest" "$dispatch_intent" "$handoff_doc" -- ${sibling_manifests[@]+"${sibling_manifests[@]}"} <<'PY'
import re, sys, yaml, os

path = sys.argv[1]
dispatch_intent_path = sys.argv[2] if len(sys.argv) > 2 else ""
handoff_doc_path = sys.argv[3] if len(sys.argv) > 3 else ""
# argv[4] is the "--" separator that fences the fixed-arity positionals
# from the variadic sibling-manifest list, so a handoff_doc value can
# never be misread as a sibling manifest (and vice versa).
sibling_manifest_paths = sys.argv[5:]
with open(path) as f:
    m = yaml.safe_load(f)

rc = 0

def _version_tuple(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except Exception:
        return (0, 0, 0)

manifest_version = m.get("manifest_version", "1.0.0")
# v1.3+ version gate — Checks A and B are v1.3 rules; pre-v1.3
# manifests (v1.0.0 / v1.1.0 / v1.1.1 / v1.2.0) skip these checks
# silently to preserve the CHANGELOG non-goal "manifest contracts
# preserved." Mirrors the v1.2 adversarial-family-invariant pattern
# in verify-p3.sh. Closes CLAUDE-BLK-2.
if _version_tuple(manifest_version) >= (1, 3, 0):
    # ---------------------------------------------------------------
    # Check A: pydantic in forbidden_symbols while Phase C uses pydantic
    # ---------------------------------------------------------------
    forbidden = set(m.get("scope", {}).get("forbidden_symbols", []) or [])
    # Phase C smoke-check commands — the most reliable signal that the
    # deliverable actually depends on pydantic (smoke-check bodies import
    # or exercise pydantic models).
    smoke_cmds = []
    for phase_block in m.get("smoke_checks", []) or []:
        if phase_block.get("phase") == "C":
            for check in phase_block.get("checks", []) or []:
                smoke_cmds.append(check.get("command", "") or "")

    # CLAUDE-MIN-10: word-boundary match avoids false positives on
    # `pydantic_core`, `pydantic-extra-types`, etc.
    pyd_re = re.compile(r"(?<![A-Za-z0-9_])pydantic(?![A-Za-z0-9_])")

    if "pydantic" in forbidden and any(pyd_re.search(cmd) for cmd in smoke_cmds):
        print(
            f"check-handoff: {path}: `pydantic` is in scope.forbidden_symbols "
            f"but Phase C smoke_checks reference pydantic — Phase C uses "
            f"pydantic as the framework's lightweight-impl default. Drop "
            f"pydantic from forbidden_symbols (keep sqlite3.connect and "
            f"state.db if the deliverable should not touch D1's storage). "
            f"Carry-forward from D4 FL#0-A + D5+D6 FL#0-A + D7 D-1 — three "
            f"consecutive deliverables required this manual correction at "
            f"plan time.",
            file=sys.stderr,
        )
        rc = 1

    # ---------------------------------------------------------------
    # Check B: Phase C implementation-author == any Phase D.2 review role
    # (family-level, stricter than verify-p3's provider-level invariant)
    # CLAUDE-SF-11: widened from adversarial-only to any post-C review role
    # (peer / alignment / adversarial / product / meta-consolidator /
    # verifier). The D4 FL#3 / D7 §5 "codex self-review chain" pattern
    # hit multiple D-phase roles, not just adversarial.
    # ---------------------------------------------------------------
    REVIEW_ROLES = {"peer", "alignment", "adversarial", "product",
                    "meta-consolidator", "verifier"}
    assignments = m.get("model_assignments", []) or []
    c_authors = set()
    d2_reviewers = set()
    for entry in assignments:
        phase = entry.get("phase")
        amap = entry.get("assignments", {}) or {}
        if phase == "C":
            for fam, role in amap.items():
                if role == "implementation-author":
                    c_authors.add(fam)
        if phase == "D.2":
            for fam, role in amap.items():
                if role in REVIEW_ROLES:
                    d2_reviewers.add((fam, role))

    d2_reviewer_families = {f for f, _ in d2_reviewers}
    overlap = c_authors & d2_reviewer_families
    if overlap:
        # Build per-family role list for the error message
        overlap_detail = []
        for fam in sorted(overlap):
            roles = sorted({r for f, r in d2_reviewers if f == fam})
            overlap_detail.append(f"{fam} ({', '.join(roles)})")
        print(
            f"check-handoff: {path}: family(ies) {', '.join(overlap_detail)} "
            f"hold BOTH `implementation-author` on Phase C AND one or more "
            f"review roles on Phase D.2. This is stricter than verify-p3's "
            f"v1.2 provider-level adversarial-family invariant — "
            f"check-handoff enforces family-level equality on every D.2 "
            f"review role to catch the codex self-review chain (D4 "
            f"FL#0-B + D5+D6 FL#0-B + D7 D-2). Swap D.2 review roles to "
            f"non-C-author families at plan time.",
            file=sys.stderr,
        )
        rc = 1

# ---------------------------------------------------------------
# Check C (v1.3+ R-7): P14 model-pin guard at handoff-authoring time
# ---------------------------------------------------------------
# When --dispatch-intent is supplied, scan the intent file for
# cross-provider literal expected_model pins. Emits WARN (not FAIL)
# in v1.3 — the authoritative FAIL gate is verify-family-dispatch.sh
# (R-3), which runs at conformance and pre-consolidation time.
# v1.4+ elevates this to FAIL at authoring time too.
#
# The scan does not attempt to mutate the intent; it reports findings
# so the handoff author can correct the intent before committing.
if dispatch_intent_path:
    if not os.path.isfile(dispatch_intent_path):
        print(
            f"check-handoff: WARN — --dispatch-intent {dispatch_intent_path!r} "
            f"is not a readable file; Check C skipped.",
            file=sys.stderr,
        )
    else:
        try:
            with open(dispatch_intent_path) as f:
                intent = yaml.safe_load(f) or {}
        except yaml.YAMLError as e:
            print(
                f"check-handoff: WARN — cannot parse dispatch-intent "
                f"{dispatch_intent_path!r}: {e}. Check C skipped.",
                file=sys.stderr,
            )
            intent = None

        if intent is not None:
            authoring_fam = (intent.get("authoring_session_family") or "").strip()
            dispatches = intent.get("dispatches") or []
            c_warnings = []
            for d in dispatches:
                did = d.get("dispatch_id", "<unnamed>")
                exp_model = (d.get("expected_model") or "").strip()
                fam = (d.get("family") or "").strip()
                if not exp_model or exp_model == "auto":
                    continue
                if not authoring_fam:
                    c_warnings.append(
                        f"{did}: expected_model={exp_model!r} is a literal but "
                        f"intent lacks `authoring_session_family` (framework.md § P14)"
                    )
                    continue
                if fam != authoring_fam:
                    c_warnings.append(
                        f"{did}: family={fam!r} with literal expected_model="
                        f"{exp_model!r} under authoring_session_family="
                        f"{authoring_fam!r} (framework.md § P14 / R-7 cross-"
                        f"provider pin)"
                    )
            if c_warnings:
                print(
                    f"check-handoff: WARN — Check C (P14 R-7) on "
                    f"{dispatch_intent_path}:",
                    file=sys.stderr,
                )
                for w in c_warnings:
                    print(f"    ↳ {w}", file=sys.stderr)
                print(
                    f"    Resolution: switch expected_model to 'auto' (wrapper "
                    f"delegates via --model auto at dispatch time) or re-author "
                    f"the intent from a same-family orchestrator session. "
                    f"verify-family-dispatch.sh FAILs on the same class; this "
                    f"is the earlier catch. (v1.4 elevates to FAIL here.)",
                    file=sys.stderr,
                )

# ---------------------------------------------------------------
# Check E (V2-I94, template-only): handoff-preamble section presence
# ---------------------------------------------------------------
# When --handoff-doc is supplied, require that the slice dispatch-handoff
# document (Template 02) carries BOTH #94 point-fix sections. This is the
# mechanical half of the #94 fix: the two kinds of state that the handoff
# template used to drop silently — sibling-object hardening scope and
# mid-build Phase-C pivots — now each have a declared section, and a
# handoff missing either fails closed here. Not manifest_version-gated:
# the sections are a template-document contract, independent of the
# manifest schema version. The route-state carryover half of #94 is
# Wave 3 and is intentionally NOT enforced here.
if handoff_doc_path:
    if not os.path.isfile(handoff_doc_path):
        print(
            f"check-handoff: {handoff_doc_path}: --handoff-doc is not a "
            f"readable file; Check E cannot run (fail-closed).",
            file=sys.stderr,
        )
        rc = 1
    else:
        with open(handoff_doc_path, encoding="utf-8") as f:
            doc = f.read()

        # Each required section is a markdown header (## or ###) whose
        # title contains the canonical section name. Match on the header
        # line so a passing mention in prose does not satisfy the gate.
        REQUIRED_SECTIONS = [
            ("Sibling-object hardening register",
             re.compile(r"(?im)^\s{0,3}#{2,4}\s+.*sibling-object hardening register")),
            ("Phase-C refinement section",
             re.compile(r"(?im)^\s{0,3}#{2,4}\s+.*phase-c refinement section")),
        ]
        missing = [name for name, rx in REQUIRED_SECTIONS if not rx.search(doc)]
        if missing:
            print(
                f"check-handoff: {handoff_doc_path}: handoff-preamble is "
                f"missing required V2-I94 section(s): {', '.join(missing)}.",
                file=sys.stderr,
            )
            print(
                "    Resolution: the slice dispatch-handoff (Template 02) MUST "
                "carry BOTH the `### Sibling-object hardening register` and the "
                "`### Phase-C refinement section` headers — the two kinds of "
                "state #94 identified as dropped across handoffs (sibling-object "
                "hardening scope + mid-build Phase-C pivots). See "
                "templates/02-phase-dispatch-handoff.md.",
                file=sys.stderr,
            )
            rc = 1
        elif rc == 0:
            print(
                f"check-handoff: OK — V2-I94 handoff sections present in "
                f"{handoff_doc_path} (sibling-object hardening register + "
                f"Phase-C refinement section)."
            )

siblings = m.get("sibling_deliverable_ids") or []


def _emit_sibling_note():
    # CLAUDE-MIN-11: truncate long lists in the NOTE output — for
    # large sibling lists (hypothetical pre-maxItems schemas or an
    # adopter fork that raised the cap), don't dump 50 IDs on one
    # line. Show first 5 + "... and N more".
    shown = sorted(siblings)
    if len(shown) > 5:
        display = shown[:5] + [f"... and {len(shown) - 5} more"]
    else:
        display = shown
    print(
        f"check-handoff: NOTE — {path} declares "
        f"sibling_deliverable_ids: {display}. "
        f"Reciprocity check (each sibling's manifest reciprocally lists "
        f"this deliverable's `id`) is the orchestrator's manual duty at "
        f"0-setup. See playbook.md § Parallel execution. "
        f"(Pass --sibling-manifest <path> to enforce reciprocity "
        f"mechanically — R-30/R30-D.)",
        file=sys.stderr,
    )


if siblings:
    # R30-D (v1.13.0): mechanical reciprocity enforcement is opt-in via
    # --sibling-manifest. Without it — or for pre-v1.3 manifests — keep
    # the historical informational NOTE + exit 0 verbatim.
    if sibling_manifest_paths and _version_tuple(manifest_version) >= (1, 3, 0):
        this_id = (m.get("id") or "").strip()
        if not this_id:
            print(
                f"check-handoff: {path}: cannot verify sibling reciprocity — "
                f"manifest has no top-level `id`.",
                file=sys.stderr,
            )
            rc = 1
        else:
            # Map each supplied sibling manifest by its declared id.
            # Duplicate ids across supplied manifests are a hard FAIL, not a
            # silent last-wins overwrite: otherwise a forged second manifest
            # declaring the same id (but reciprocating) could shadow a genuine
            # non-reciprocating sibling and the gate would falsely verify.
            by_id = {}
            dup_ids = set()
            for sp in sibling_manifest_paths:
                try:
                    with open(sp) as f:
                        sm = yaml.safe_load(f) or {}
                except (OSError, yaml.YAMLError) as exc:
                    print(
                        f"check-handoff: cannot read --sibling-manifest {sp}: {exc}",
                        file=sys.stderr,
                    )
                    rc = 1
                    continue
                sid = (sm.get("id") or "").strip()
                if sid:
                    if sid in by_id:
                        dup_ids.add(sid)
                    by_id[sid] = (
                        sp,
                        {
                            s
                            for s in (sm.get("sibling_deliverable_ids") or [])
                            if isinstance(s, str)
                        },
                    )
            for sid in sorted(dup_ids):
                print(
                    f"check-handoff: {path}: multiple --sibling-manifest files "
                    f"declare id={sid!r}; refusing to resolve reciprocity "
                    f"ambiguously (a duplicate could shadow a non-reciprocating "
                    f"sibling).",
                    file=sys.stderr,
                )
                rc = 1
            recip_failures = []
            for declared in sorted(set(siblings)):
                if declared not in by_id:
                    recip_failures.append(
                        f"{declared}: no supplied --sibling-manifest carries "
                        f"id={declared!r} (declared sibling unresolvable)"
                    )
                    continue
                sp, sib_sibs = by_id[declared]
                if this_id not in sib_sibs:
                    recip_failures.append(
                        f"{declared}: sibling manifest {sp} (id={declared!r}) "
                        f"does not reciprocally list this deliverable "
                        f"id={this_id!r} (one-directional handoff)"
                    )
            if recip_failures:
                print(
                    f"check-handoff: {path}: sibling_deliverable_ids "
                    f"reciprocity FAILED:",
                    file=sys.stderr,
                )
                for w in recip_failures:
                    print(f"    ↳ {w}", file=sys.stderr)
                print(
                    "    Resolution: each sibling's manifest must list this "
                    "deliverable's `id` in its own sibling_deliverable_ids "
                    "(and you must pass every declared sibling via "
                    "--sibling-manifest). See playbook.md § Parallel execution.",
                    file=sys.stderr,
                )
                rc = 1
            elif rc == 0:
                print(
                    f"check-handoff: OK — sibling_deliverable_ids reciprocity "
                    f"verified for {len(set(siblings))} sibling(s) of "
                    f"id={this_id!r}."
                )
    else:
        _emit_sibling_note()

if rc == 0:
    print(f"check-handoff: OK — handoff checks pass for {path}")
sys.exit(rc)
PY
