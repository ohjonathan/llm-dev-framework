#!/usr/bin/env bash
# verify-p3.sh — confirm each example manifest's `model_assignments`
# satisfies the strict P3 rule:
#   - Phases B.1, D.2, D.5 each have ≥3 distinct non-author families
#     (across all entries for that phase, aggregated).
#   - No family holds two roles in the same assignments map (per-entry
#     check; same family across separate entries is allowed as
#     same-family-separate-session per P10).
#   - Author family (inferred from phase-A spec-author role) never
#     appears as a reviewer on the same phase.
#
# v1.1 user-facing extension: when `user_facing: true`, additionally
# assert that at least one entry for each of B.1, B.2, D.2 has a
# `product` role in its assignments. The Product family may overlap
# an engineering family from another entry on the same phase, provided
# the Product assignment lives in its own list entry.
#
# v1.2 adversarial-family invariant: under manifest_version ≥ 1.2.0,
# the adversarial family at B.1 / B.2 / D.2 must not share a provider
# with the author family (provider = first hyphen-delimited segment of
# the family name). Same-provider adversarial is advisory-only and
# requires a structured `cross_provider_adversarial_passes[]` entry
# whose provider differs from the author's AND whose artifact_path is
# referenced by a `gate_prerequisites` entry of category
# verdict-presence. Pre-v1.2 manifests are grandfathered.
#
# Dependency: `python3` with pyyaml.
#
# Exits 0 on success, non-zero with diagnostics otherwise.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

# v1.2: accept `--manifest <path>` to validate a single adopter manifest.
# Default (no args): validate the two bundled example manifests.
if [[ "${1:-}" == "--manifest" ]]; then
  if [[ -z "${2:-}" || ! -r "$2" ]]; then
    echo "usage: verify-p3.sh [--manifest <path>]" >&2
    exit 1
  fi
  manifests=("$2")
else
  manifests=(
    "$bundle/manifest/example-manifest.yaml"
    "$bundle/manifest/example-user-facing-manifest.yaml"
  )
fi

LLM_DEV_BUNDLE="$bundle" python3 - "${manifests[@]}" <<'PY'
import os, re, sys, yaml
from collections import defaultdict

# v1.12.0 (C1): provider-equivalence + semver primitives live in the
# shared _lib modules — verify-p3 no longer carries its own copies
# (the v1.11.1 R1 board proved per-file copies drift).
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
            "verify-p3: framework _lib module missing: " + _p
            + " — refusing to import from elsewhere (check framework_path)"
        )
    _spec = _ilu.spec_from_file_location("_llmdev_lib_" + _name, _p)
    _mod = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    return _mod


_lib_dir = os.path.join(os.environ["LLM_DEV_BUNDLE"], "scripts", "_lib")
_pe = _load_lib_module(_lib_dir, "provider_equivalence")
_lib_provider_of = _pe.provider_of
_lib_equivalence_class = _pe.equivalence_class
_lib_same_provider = _pe.same_provider
_lib_norm_provider_stem = _pe.norm_provider_stem
_lib_norm_equivalence_class = _pe.norm_equivalence_class
_lib_version_tuple = _load_lib_module(_lib_dir, "semver").version_tuple

paths = sys.argv[1:]
overall_rc = 0


# v1.4 S8 anchor-parity heuristic. Extract anchor-identifier-shaped
# tokens from table rows under a spec's §11 and §18 headings.
# Anchor shapes accepted: pytest-style `test_<ident>`, dashed-ID
# like `AM-001`, or CONSTANT_CASE identifiers ≥5 chars. Scanning
# is restricted to markdown table rows to avoid matching prose;
# separator rows and obvious header tokens are filtered out.
# Heuristic is opt-in (top-level `anchor_parity_strict: true`);
# adopters whose spec shape differs leave it off.
_ANCHOR_PATTERNS = (
    re.compile(r"\b(test_[a-z][a-z0-9_]+)\b"),
    re.compile(r"\b([A-Z]{2,}-\d{2,})\b"),
    re.compile(r"\b([A-Z][A-Z0-9_]{3,}[A-Z0-9])\b"),
)
_HEADER_NOISE = {
    "ANCHOR", "EVIDENCE", "RESOLVED", "FILE", "LINE", "TEST",
    "NAME", "VALUE", "ENUM", "NOTES", "STATUS", "ROW",
}


def extract_spec_section_anchors(spec_text, section_num):
    """Return set of anchor IDs found in spec's `## § <N>` section,
    or None if the section heading is absent."""
    heading_re = re.compile(
        rf"^##\s*(?:§|&sect;|&#167;|&#xa7;)\s*{section_num}\b.*$",
        re.MULTILINE | re.IGNORECASE,
    )
    next_h2_re = re.compile(r"^##\s", re.MULTILINE)
    m1 = heading_re.search(spec_text)
    if not m1:
        return None
    start = m1.end()
    m2 = next_h2_re.search(spec_text, start)
    end = m2.start() if m2 else len(spec_text)
    body = spec_text[start:end]
    anchors = set()
    sep_re = re.compile(r"^\s*\|[\s\-|:]+\|\s*$")
    for line in body.splitlines():
        stripped = line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        if sep_re.match(stripped):
            continue
        for pat in _ANCHOR_PATTERNS:
            for tok in pat.findall(line):
                if tok.upper() in _HEADER_NOISE:
                    continue
                anchors.add(tok)
    return anchors

for path in paths:
    with open(path) as f:
        m = yaml.safe_load(f)

    assignments = m.get("model_assignments", [])
    user_facing = bool(m.get("user_facing", False))

    # Author family(ies) from phase A spec-author role.
    author_families = set()
    for entry in assignments:
        if entry.get("phase") == "A":
            for fam, role in entry.get("assignments", {}).items():
                if role == "spec-author":
                    author_families.add(fam)

    # Aggregate by phase: all family → role mappings across entries.
    # phase_families[phase]      -> set of distinct families across all entries.
    # phase_roles[phase]         -> set of roles across all entries.
    # phase_family_roles[(p, f)] -> list of all roles family f holds on phase p
    #                               across every entry (preserves duplicates).
    phase_families = defaultdict(set)
    phase_roles = defaultdict(set)
    phase_family_roles = defaultdict(list)
    for entry in assignments:
        phase = entry.get("phase")
        amap = entry.get("assignments", {})
        phase_families[phase].update(amap.keys())
        phase_roles[phase].update(amap.values())
        # P10 per-entry: no family appears twice in one assignments map.
        fams_in_entry = list(amap.keys())
        if len(fams_in_entry) != len(set(fams_in_entry)):
            print(f"verify-p3: {path}: phase {phase}: duplicate family in one assignments map (P10 per-session)", file=sys.stderr)
            overall_rc = 1
        for fam, role in amap.items():
            phase_family_roles[(phase, fam)].append(role)

    # P3 per-(phase, family) cross-entry check: a family may hold AT MOST ONE
    # non-Product role per phase. The v1.1 user-facing extension allows a
    # Product role to overlap an engineering role IF dispatched in a separate
    # P10 session (separate model_assignments entry); no other overlaps are
    # allowed. Without this aggregation check, a manifest can split
    # `codex: peer` and `codex: adversarial` into two B.1 entries and pass
    # the per-entry P10 guard while still violating P3.
    for (phase, fam), roles in phase_family_roles.items():
        non_product_roles = [r for r in roles if r != "product"]
        if len(non_product_roles) > 1:
            print(
                f"verify-p3: {path}: phase {phase}: family {fam!r} holds "
                f"{len(non_product_roles)} non-Product roles "
                f"({sorted(non_product_roles)}) across model_assignments "
                f"entries. P3: a family may hold at most one role per phase. "
                f"v1.1 user-facing extension only allows Product (in a "
                f"separate P10 session) to overlap an engineering role; "
                f"multiple non-Product roles for one family on one phase "
                f"is a P3 violation regardless of session count.",
                file=sys.stderr,
            )
            overall_rc = 1

    # v1.0 mandatory review phases (always require ≥3 non-author engineering families).
    # v1.1 adds B.2 to this set when a manifest declares B.2 in model_assignments
    # (B.2 is a review-board phase by playbook §B; v1.0 example happened not to use it).
    # Generator-spec invariant 4 (rev v1.1) names B.1 + B.2 (when declared) + D.2 + D.5.
    review_phases = {"B.1", "D.2", "D.5"}
    if "B.2" in phase_families:
        review_phases = review_phases | {"B.2"}
    for phase in review_phases:
        fams = phase_families.get(phase, set())
        # Engineering-family count: subtract `product` role entries (Product
        # may overlap an engineering family per the v1.1 user-facing extension;
        # the engineering ≥3 floor must be satisfied independently of Product).
        engineering_fams = set()
        for entry in assignments:
            if entry.get("phase") != phase:
                continue
            for fam, role in entry.get("assignments", {}).items():
                if role != "product":
                    engineering_fams.add(fam)
        non_author = engineering_fams - author_families
        if len(non_author) < 3:
            print(
                f"verify-p3: {path}: phase {phase}: {len(non_author)} non-author "
                f"engineering family assignments across all entries (need ≥3; "
                f"Product role doesn't count toward the engineering floor). "
                f"Found engineering families: {sorted(non_author)}; author: "
                f"{sorted(author_families)}",
                file=sys.stderr,
            )
            overall_rc = 1
        overlap = fams & author_families
        if overlap:
            print(
                f"verify-p3: {path}: phase {phase}: author family(ies) {sorted(overlap)} "
                f"also review — P3 violation",
                file=sys.stderr,
            )
            overall_rc = 1

    # v1.2 adversarial-family provider invariant (grandfathered for < 1.2.0).
    _version_tuple = _lib_version_tuple

    manifest_version = m.get("manifest_version", "1.0.0")
    if _version_tuple(manifest_version) >= (1, 2, 0):
        # ADR 0007 §4 — vendor equivalence for cross-provider adversarial.
        # Both predicate tiers now come from scripts/_lib/
        # provider_equivalence.py (single source of truth; v1.12.0 C1).
        _provider_of = _lib_provider_of
        _equivalence_class = _lib_equivalence_class
        _same_provider = _lib_same_provider

        # D.4 round-2 fix for D.2 review ADV-R2-1: the case-sensitive,
        # untrimmed _provider_of() let a schema-valid case variant
        # ("GPT-4: adversarial" against a codex author) bypass the
        # direct v1.2+ adversarial-family invariant and the
        # cross_provider_adversarial_passes provider check. At
        # manifest_version >= 1.11.1 the comparison also runs on
        # normalized stems (strip + lowercase); below 1.11.1 the
        # historical case-sensitive behavior is preserved bit-for-bit
        # (an ungated flip would be a retroactive tightening). The
        # substitute path above carries the same normalization.
        _norm_equivalence_gate = _version_tuple(manifest_version) >= (1, 11, 1)

        # Normalized tier (whitespace collapse per ADV-R3-1; NFKC fold
        # per the v1.12.0 lookalike decision) — shared module.
        _norm_provider_stem = _lib_norm_provider_stem

        def _same_provider_versioned(a, b):
            if _same_provider(a, b):
                return True
            if _norm_equivalence_gate:
                return (
                    _equivalence_class(_norm_provider_stem(a))
                    == _equivalence_class(_norm_provider_stem(b))
                )
            return False

        author_providers = {_provider_of(f) for f in author_families if f}

        # v1.2 escape hatch (structured; replaces the v1.2.0-RC1 gate-id-prefix
        # convention that Codex ALIGN-BLOCKER1 showed was bypassable by a
        # dummy gate prerequisite). The manifest declares
        # `cross_provider_adversarial_passes[]` with
        # {phase, family, provider, artifact_path}; verify-p3 asserts:
        #   1. provider != any author provider (the second pass IS
        #      cross-provider);
        #   2. a `gate_prerequisites` entry of category `verdict-presence`
        #      references `artifact_path` in its `verification.command`
        #      (the second-pass artifact is mechanically checked at D.6).
        # If both conditions hold, the phase is authorized for advisory-only
        # same-provider adversarial.
        xprov_passes = m.get("cross_provider_adversarial_passes") or []
        gate_prereqs = m.get("gate_prerequisites") or []
        escape_phases = set()
        for i, xp in enumerate(xprov_passes):
            xp_phase = xp.get("phase")
            xp_family = xp.get("family")
            xp_provider = xp.get("provider")
            xp_artifact = xp.get("artifact_path")
            ok = True
            # CLAUDE-MIN-12 (v1.3+): cross-check that the declared
            # `provider` actually matches the family's provider segment.
            # An adopter declaring `provider: claude` for family
            # `claude-sonnet` would pass pre-v1.3; now flagged.
            if xp_family and xp_provider and _provider_of(xp_family) != xp_provider:
                print(
                    f"verify-p3: {path}: cross_provider_adversarial_passes[{i}] "
                    f"declares family {xp_family!r} with provider "
                    f"{xp_provider!r}, but `_provider_of({xp_family})` is "
                    f"{_provider_of(xp_family)!r}. Provider must match the "
                    f"family's first-hyphen-segment; correct the provider or "
                    f"the family to match.",
                    file=sys.stderr,
                )
                overall_rc = 1
                ok = False
            # Provider cross-reference: must be different from author providers.
            # ADR 0007 §4 (v1.6+): equivalence-class comparison so a waiver
            # declaring provider=gpt against a codex-author (both vendor=openai)
            # is correctly rejected as same-provider.
            if any(_same_provider_versioned(xp_provider, ap) for ap in author_providers):
                xp_class = _equivalence_class(_provider_of(xp_provider))
                author_classes = sorted({_equivalence_class(ap) for ap in author_providers})
                print(
                    f"verify-p3: {path}: cross_provider_adversarial_passes[{i}] "
                    f"provider {xp_provider!r} resolves to equivalence class "
                    f"{xp_class!r} (via PROVIDER_EQUIVALENCE; ADR 0007 §4) which "
                    f"matches an author equivalence class {author_classes} "
                    f"(authors: {sorted(author_providers)}); the second pass must "
                    f"be a different vendor to act as a v1.2 escape hatch — codex "
                    f"and gpt share provider openai and do not add diversity.",
                    file=sys.stderr,
                )
                overall_rc = 1
                ok = False
            # verdict-presence gate cross-reference: some gate_prerequisites entry
            # of category verdict-presence must reference xp_artifact in its
            # verification.command string. This ties the escape hatch to a
            # mechanically-checkable D.6 gate row.
            artifact_referenced = False
            for gp in gate_prereqs:
                if gp.get("category") != "verdict-presence":
                    continue
                cmd = ((gp.get("verification") or {}).get("command") or "")
                if xp_artifact and xp_artifact in cmd:
                    artifact_referenced = True
                    break
            if not artifact_referenced:
                print(
                    f"verify-p3: {path}: cross_provider_adversarial_passes[{i}] "
                    f"artifact_path {xp_artifact!r} is not referenced by any "
                    f"`gate_prerequisites` entry with category=verdict-presence. "
                    f"The escape hatch requires a mechanical D.6 check that the "
                    f"second-pass artifact exists — add a gate_prerequisite whose "
                    f"verification.command contains this artifact_path.",
                    file=sys.stderr,
                )
                overall_rc = 1
                ok = False
            if ok:
                escape_phases.add(xp_phase)

        adv_check_phases = {"B.1", "B.2", "D.2"}
        for entry in assignments:
            phase = entry.get("phase")
            if phase not in adv_check_phases:
                continue
            for fam, role in entry.get("assignments", {}).items():
                if role != "adversarial":
                    continue
                # ADR 0007 §4 (v1.6+): equivalence-class comparison via
                # _same_provider() so codex and gpt (both vendor=openai)
                # are correctly recognized as same-provider against each
                # other or against any other openai-equivalent author.
                if any(_same_provider_versioned(fam, af) for af in author_families) and phase not in escape_phases:
                    fam_class = _equivalence_class(_provider_of(fam))
                    author_classes = sorted({_equivalence_class(_provider_of(af)) for af in author_families})
                    print(
                        f"verify-p3: {path}: phase {phase}: adversarial family "
                        f"{fam!r} resolves to provider-equivalence class "
                        f"{fam_class!r} (via PROVIDER_EQUIVALENCE; ADR 0007 §4) "
                        f"which matches an author equivalence class "
                        f"{author_classes} (authors: {sorted(author_families)!r}). "
                        f"v1.2 adversarial-family invariant (manifest_version "
                        f"{manifest_version}) requires a different vendor — codex "
                        f"and gpt are distinct families but share provider openai "
                        f"and cannot satisfy cross-provider adversarial diversity "
                        f"against each other. Same-provider adversarial is "
                        f"advisory-only and must be authorized via a "
                        f"`cross_provider_adversarial_passes[]` entry for phase "
                        f"{phase} with a cross-vendor `provider` and an "
                        f"`artifact_path` that a verdict-presence "
                        f"`gate_prerequisites` entry references (see framework.md "
                        f"§ P3 Adversarial-family invariant).",
                        file=sys.stderr,
                    )
                    overall_rc = 1

        # R30-C (v1.13.0): consolidation_mode author-direct-with-external-
        # lens validation. The general adversarial-lens provider-distinct
        # invariant above already runs for ALL consolidation modes; R30-C
        # adds the two narrow, mode-gated guarantees the schema prose
        # promises but nothing enforced: (1) an external adversarial lens
        # must actually exist on B.1/B.2/D.2, and (2) that lens must be a
        # NON-author FAMILY — stricter than the provider-class check above
        # and not defeatable by a cross_provider_adversarial_passes escape
        # hatch, so the author cannot author their own adversarial critique.
        consolidation_mode = m.get("consolidation_mode") or "external"
        if consolidation_mode == "author-direct-with-external-lens":
            # Authorship-aware author set, mirroring verify-lifecycle.sh's
            # precedence (and the schema contract): an explicit
            # authorship.deliverable_author_families / deliverable_author_family
            # REPLACES the structural phase-A spec-author set (it is the
            # authoritative exclusion source when present), minus
            # authorship.structural_orchestrator_families; only when no
            # explicit authorship is declared do we fall back to phase-A
            # spec-author. Computed separately so the existing checks keep
            # their phase-A-only `author_families` unchanged.
            _authorship = m.get("authorship") or {}
            _declared = [f for f in (_authorship.get("deliverable_author_families") or []) if f]
            _single = _authorship.get("deliverable_author_family")
            if _declared:
                r30c_authors = set(_declared)
            elif _single:
                r30c_authors = {_single}
            else:
                r30c_authors = set(author_families)
            r30c_authors -= {
                f for f in (_authorship.get("structural_orchestrator_families") or []) if f
            }

            adversarial_assignments = []
            adv_phases_present = set()
            for entry in assignments:
                p = entry.get("phase")
                if p not in adv_check_phases:
                    continue
                amap = entry.get("assignments", {}) or {}
                if amap:
                    adv_phases_present.add(p)
                for fam, role in amap.items():
                    if role == "adversarial":
                        adversarial_assignments.append((p, fam))

            # (1) Lens-presence is PER PHASE: every author-direct review phase
            # that is actually used (B.1 / B.2 / D.2 present in
            # model_assignments) must carry its own external adversarial lens.
            # Aggregating "at least one anywhere" would let, say, D.2 skip the
            # external adversarial critique while B.1 carries it.
            phases_with_adv = {p for p, _ in adversarial_assignments}
            missing_lens = sorted(adv_phases_present - phases_with_adv)
            if missing_lens:
                print(
                    f"verify-p3: {path}: consolidation_mode="
                    f"author-direct-with-external-lens but review phase(s) "
                    f"{missing_lens} carry no adversarial lens. Each used "
                    f"author-direct review phase (B.1/B.2/D.2) requires its own "
                    f"external adversarial review — author-direct consolidation "
                    f"may skip the meta-consolidator, not the per-phase "
                    f"adversarial lens (schema consolidation_mode doc; "
                    f"R-30/R30-C).",
                    file=sys.stderr,
                )
                overall_rc = 1

            # (2) Family-membership: no adversarial lens, on any phase, may be
            # held by an author family.
            self_adv = sorted(
                f"{phase}:{fam}"
                for phase, fam in adversarial_assignments
                if fam in r30c_authors
            )
            if self_adv:
                print(
                    f"verify-p3: {path}: consolidation_mode="
                    f"author-direct-with-external-lens but the adversarial "
                    f"lens is held by author family(ies) {self_adv} "
                    f"(authors: {sorted(r30c_authors)}). Author-direct "
                    f"consolidation MUST route the adversarial lens to a "
                    f"non-author family — the author may not author their "
                    f"own adversarial critique (schema consolidation_mode "
                    f"doc; R-30/R30-C).",
                    file=sys.stderr,
                )
                overall_rc = 1

    # v1.3 checks — gated on manifest_version >= 1.3.0 to preserve
    # backward-compat with v1.0.0 / v1.1.0 / v1.1.1 / v1.2.0 manifests
    # (CHANGELOG non-goal: "manifest contracts preserved"). Mirrors the
    # v1.2 adversarial-family-invariant pattern. Closes CLAUDE-BLK-1 +
    # CLAUDE-BLK-2 (version-gate) + CLAUDE-SF-6 (reconciles with the
    # framework-default evidence cap doctrine).
    if _version_tuple(manifest_version) >= (1, 3, 0):
        # v1.3 capability × role cross-check. When cli_capability_matrix declares
        # capabilities for a family and those capabilities are insufficient for
        # the family's role assignment on any phase, flag the violation. Silent
        # on families not declared in the matrix (backward compat — v1.0/1.1
        # manifests that omit the matrix continue to pass).
        # Evidence: folio F-055 (gemini CLI in operator env lacks shell + test
        # runner but was assigned D.5 verifier — caught manually at manifest
        # review). Mechanizes that check.
        capability_matrix = m.get("cli_capability_matrix") or {}
        ROLES_REQUIRING_DIRECT_RUN_STRICT = {
            "implementation-author": ["shell", "git", "test_runner"],
            "fix-author":            ["shell", "git", "test_runner"],
        }
        for entry in assignments:
            phase = entry.get("phase")
            for fam, role in entry.get("assignments", {}).items():
                fam_caps = capability_matrix.get(fam)
                if not fam_caps:
                    continue  # silent on undeclared families (backward-compat)
                required_caps = ROLES_REQUIRING_DIRECT_RUN_STRICT.get(role, [])
                missing_strict = [c for c in required_caps if fam_caps.get(c) is False]
                if missing_strict:
                    print(
                        f"verify-p3: {path}: phase {phase}: family {fam!r} "
                        f"role {role!r} requires capabilities {required_caps} "
                        f"but cli_capability_matrix declares missing: "
                        f"{missing_strict}. v1.3 capability × role cross-check "
                        f"(folio F-055): this role cannot run with the declared "
                        f"capability profile.",
                        file=sys.stderr,
                    )
                    overall_rc = 1
                # Verifier advisory-only path: test_runner=false must be paired
                # with evidence_cap: static-inspection (Template 15 halt rule).
                # v1.3+ only. Framework-default evidence cap (framework.md §
                # "Framework-default evidence caps (v1.3+)") says absence
                # defaults to static-inspection when any capability is false —
                # so we accept that as equivalent to an explicit declaration.
                if role == "verifier" and fam_caps.get("test_runner") is False:
                    cap = fam_caps.get("evidence_cap")
                    any_cap_false = any(
                        fam_caps.get(k) is False for k in ("shell", "git", "test_runner")
                    )
                    # Accept explicit static-inspection OR absent + any capability false
                    # (framework-default resolves to static-inspection).
                    if cap != "static-inspection" and not (cap is None and any_cap_false):
                        print(
                            f"verify-p3: {path}: phase {phase}: family {fam!r} "
                            f"assigned as verifier has test_runner=false but no "
                            f"evidence_cap: static-inspection declared. Advisory-"
                            f"only verifiers require evidence_cap: "
                            f"static-inspection so Template 15's halt rule "
                            f"excludes them from the final-approval gate's "
                            f"direct-run verifier count.",
                            file=sys.stderr,
                        )
                        overall_rc = 1

        # v1.3 P13 Self-review caveats detection + enforcement.
        # A family is "self-review" when it holds Phase C
        # `implementation-author` AND one or more *review* roles on
        # D.2 (peer / alignment / adversarial / product), D.3
        # (meta-consolidator), or D.5 (verifier). `fix-author` is
        # deliberately excluded on D.4 only — D.4 is continuation of
        # authoring, not review. Under 4-family composition (claude-opus
        # author + claude-sonnet + codex + gemini), codex frequently
        # serves Phase C + D.2 alignment + D.3 meta + D.5 verifier —
        # this is the D4 FL#3 / D7 §What broke #5 recurrence pattern
        # that P13 codifies.
        # v1.3 CLAUDE-SF-9 expansion: include additional post-C roles
        # (`investigator`, `retro`, `final-approval`) in the detection
        # set so a family can't escape via non-standard role labels.
        post_c_review_roles = {"peer", "alignment", "adversarial", "product",
                               "meta-consolidator", "verifier",
                               "investigator", "retro", "final-approval"}
        # Phase-gate the fix-author exclusion: D.4 fix-author is author
        # continuation; fix-author on ANY other phase counts as a review
        # role (prevents an adversarial manifest from placing fix-author
        # on B or E to mint a synthetic exclusion).
        family_phase_roles_map = defaultdict(lambda: defaultdict(set))
        for entry in assignments:
            ph = entry.get("phase")
            for fam, role in entry.get("assignments", {}).items():
                family_phase_roles_map[fam][ph].add(role)

        detected_self_review = {}  # fam -> set of overlap phases
        for fam, ph_roles in family_phase_roles_map.items():
            has_c_author = "C" in ph_roles and "implementation-author" in ph_roles.get("C", set())
            overlap_phases = set()
            for ph, roles in ph_roles.items():
                if ph in {"D.2", "D.3", "D.5"} and (roles & post_c_review_roles):
                    overlap_phases.add(ph)
                # fix-author on any post-C phase other than D.4 counts as review.
                if "fix-author" in roles and ph not in {"D.4", "C"}:
                    overlap_phases.add(ph)
            if has_c_author and overlap_phases:
                detected_self_review[fam] = overlap_phases

        declared_caveats = m.get("self_review_caveats") or []
        # Build a per-family map of declared phases for content cross-check
        # (CLAUDE-SF-10).
        caveat_map = {}
        for c in declared_caveats:
            fam_c = c.get("family")
            if fam_c:
                caveat_map[fam_c] = {
                    "phases": set(c.get("phases") or []),
                    "rationale": c.get("rationale") or "",
                }

        for fam, overlap_phases in detected_self_review.items():
            caveat = caveat_map.get(fam)
            if caveat is None:
                print(
                    f"verify-p3: {path}: P13 self-review overlap — family "
                    f"{fam!r} holds Phase C `implementation-author` AND one "
                    f"or more non-author roles on {sorted(overlap_phases)} "
                    f"but no `self_review_caveats[]` entry is declared. v1.3+ "
                    f"requires explicit declaration; add an entry with "
                    f"`family`, `phases`, and `rationale`. Evidence: D4 "
                    f"FL#3 + D7 §What broke #5.",
                    file=sys.stderr,
                )
                overall_rc = 1
                continue
            # CLAUDE-SF-10: caveat content cross-check. Declared phases must
            # include the detected overlap phases.
            missing = overlap_phases - caveat["phases"]
            if missing:
                print(
                    f"verify-p3: {path}: P13 self-review caveat for family "
                    f"{fam!r} is declared but its `phases[]` does not include "
                    f"the detected overlap phase(s) {sorted(missing)}. "
                    f"Update the caveat's phases[] to cover the actual "
                    f"overlap (detected: {sorted(overlap_phases)}; "
                    f"declared: {sorted(caveat['phases'])}). v1.3+ "
                    f"CLAUDE-SF-10 cross-check.",
                    file=sys.stderr,
                )
                overall_rc = 1
            # CLAUDE-SF-10: rationale minLength (10 chars) to deter
            # placeholder entries.
            if len(caveat["rationale"].strip()) < 10:
                print(
                    f"verify-p3: {path}: P13 self-review caveat for family "
                    f"{fam!r} has `rationale` shorter than 10 characters "
                    f"({caveat['rationale']!r}). Write a meaningful rationale "
                    f"(why is this family serving multiple roles despite the "
                    f"P13 principle?). v1.3+ CLAUDE-SF-10 cross-check.",
                    file=sys.stderr,
                )
                overall_rc = 1

        # D.5 cross-family verifier requirement when fix-author ∈ D.5 verifiers.
        d4_fix_authors = set()
        d5_verifiers = set()
        for entry in assignments:
            phase = entry.get("phase")
            for fam, role in entry.get("assignments", {}).items():
                if phase == "D.4" and role == "fix-author":
                    d4_fix_authors.add(fam)
                if phase == "D.5" and role == "verifier":
                    d5_verifiers.add(fam)
        overlap_verifier = d4_fix_authors & d5_verifiers
        if overlap_verifier:
            capmat = m.get("cli_capability_matrix") or {}
            other_verifiers = d5_verifiers - d4_fix_authors
            direct_run_capable = [
                v for v in other_verifiers
                if capmat.get(v, {}).get("test_runner") is not False
            ]
            if not direct_run_capable:
                print(
                    f"verify-p3: {path}: P13 self-review — fix-author "
                    f"family(ies) {sorted(overlap_verifier)} also serve "
                    f"D.5 verifier but no non-self-review D.5 verifier with "
                    f"`test_runner: true` is scheduled. v1.3+ P13 requires "
                    f">=1 non-self-review verifier with direct-run capability "
                    f"when the fix-author is a D.5 verifier.",
                    file=sys.stderr,
                )
                overall_rc = 1

    # v1.3 reviewer_family_substitutes validation. Structural checks
    # (primary ≠ substitute, primary referenced in model_assignments) run
    # on any manifest that declares the field. The adversarial-substitute
    # provider-distinct rule is gated on manifest_version ≥ 1.2.0 because
    # the invariant itself is v1.2+. Evidence: folio F-054/F-055 (gemini
    # capacity outages hard-blocking v1.2.0 dispatches).
    substitutes = m.get("reviewer_family_substitutes") or []
    for i, sub in enumerate(substitutes):
        primary = sub.get("primary")
        substitute = sub.get("substitute")
        lens = sub.get("lens")
        if primary and substitute and primary == substitute:
            print(
                f"verify-p3: {path}: reviewer_family_substitutes[{i}] "
                f"primary {primary!r} is identical to substitute; declare "
                f"distinct families (v1.3 reviewer_family_substitutes).",
                file=sys.stderr,
            )
            overall_rc = 1
        # Soft check: warn if primary isn't referenced anywhere in the
        # manifest's assignments — a substitute for an un-assigned primary
        # cannot fire.
        all_assignment_families = set()
        for entry in assignments:
            all_assignment_families.update(entry.get("assignments", {}).keys())
        if primary and primary not in all_assignment_families:
            print(
                f"verify-p3: {path}: reviewer_family_substitutes[{i}] "
                f"primary {primary!r} is not assigned to any phase in "
                f"model_assignments; substitute declaration has no effect "
                f"(v1.3 reviewer_family_substitutes).",
                file=sys.stderr,
            )
            overall_rc = 1
        # Adversarial-substitute provider-distinct rule, v1.2+ only.
        if (
            _version_tuple(manifest_version) >= (1, 2, 0)
            and lens == "adversarial"
            and substitute
        ):
            sub_provider = _provider_of(substitute)
            author_providers = {_provider_of(f) for f in author_families if f}
            # v1.11.1: equivalence-class comparison (ADR 0007 §4) via
            # _same_provider(), mirroring the direct-assignment adversarial
            # check and the cross_provider_adversarial_passes waiver check
            # above. The pre-1.11.1 literal-stem comparison let a substitute
            # like gpt-* slip past a codex-* author (both vendor=openai).
            # Additive-compat: equivalence-only hits FAIL at
            # manifest_version >= 1.11.1 and WARN (non-fatal) below;
            # literal-stem hits keep failing at every version >= 1.2.0
            # exactly as before.
            literal_hit = sub_provider in author_providers
            # D.4 fix for D.2 review ADV-2: normalize stems (strip +
            # lowercase) before the equivalence-table lookup so a
            # case-variant substitute like "GPT-4" cannot bypass the
            # openai class. The literal comparison above deliberately
            # stays case-sensitive — it FAILs at >= 1.2.0 and
            # normalizing it would be an ungated tightening; the
            # normalized comparison lives only on this version-gated
            # equivalence path.
            # Unified in scripts/_lib/provider_equivalence.py (v1.12.0).
            _norm_class = _lib_norm_equivalence_class

            equivalence_hit = any(
                _norm_class(substitute) == _norm_class(af)
                for af in author_families
                if af
            )
            if literal_hit or (
                equivalence_hit
                and _version_tuple(manifest_version) >= (1, 11, 1)
            ):
                sub_class = _norm_class(substitute)
                author_classes = sorted(
                    {_norm_class(af) for af in author_families if af}
                )
                # D.4 fix for D.2 review PEER-2: the message no longer
                # recommends cross_provider_adversarial_passes[] — that
                # waiver is validated for direct adversarial
                # assignments only; this substitute path does not
                # consult it.
                print(
                    f"verify-p3: {path}: reviewer_family_substitutes[{i}] "
                    f"substitute {substitute!r} (provider {sub_provider!r}, "
                    f"equivalence class {sub_class!r}) shares a provider "
                    f"equivalence class with author families "
                    f"{sorted(author_providers)!r} (classes {author_classes}; "
                    f"ADR 0007 §4). v1.2 adversarial-family invariant applies "
                    f"to substitutes too — declare a substitute from a "
                    f"different vendor (the cross_provider_adversarial_passes[] "
                    f"waiver applies to direct adversarial assignments, not "
                    f"substitutes).",
                    file=sys.stderr,
                )
                overall_rc = 1
            elif equivalence_hit:
                sub_class = _norm_class(substitute)
                author_classes = sorted(
                    {_norm_class(af) for af in author_families if af}
                )
                print(
                    f"verify-p3: {path}: WARN: reviewer_family_substitutes[{i}] "
                    f"substitute {substitute!r} (provider {sub_provider!r}) "
                    f"resolves to equivalence class {sub_class!r} which matches "
                    f"an author equivalence class {author_classes} "
                    f"(ADR 0007 §4 — e.g. codex and gpt are both vendor "
                    f"openai). Advisory for manifest_version "
                    f"{manifest_version!r} (< 1.11.1); this becomes a FAIL at "
                    f"manifest_version >= 1.11.1.",
                    file=sys.stderr,
                )

    # v1.4 anchor-parity strict mode (S8).
    # Opt-in mechanical Phase-A anchor-to-file parity check. When
    # top-level `anchor_parity_strict: true`, read `artifacts.spec`
    # and assert anchor-identifier set in spec §11 == set in spec
    # §18. Absent / false = no-op (backward-compat for v1.0-v1.3
    # manifests + v1.4 adopters whose spec shape doesn't follow
    # Template 13 §11 / §18 convention). Evidence: retro §6 S8 +
    # D8 Rec #6 renamed-anchor friction pattern.
    if bool(m.get("anchor_parity_strict", False)):
        artifacts_map = m.get("artifacts") or {}
        spec_path = artifacts_map.get("spec")
        if not spec_path:
            print(
                f"verify-p3: {path}: anchor_parity_strict=true but "
                f"artifacts.spec is missing (v1.4 S8 strict mode requires "
                f"a spec path to read).",
                file=sys.stderr,
            )
            overall_rc = 1
        elif "<" in spec_path:
            # Unresolved path placeholder (e.g. <DELIVERABLE_SLUG>).
            # The strict check runs post-dispatch-substitution at the
            # adopter's manifest; bundle-level validation can't resolve
            # it. Skip with a diagnostic, do not fail.
            print(
                f"verify-p3: {path}: anchor_parity_strict=true + "
                f"artifacts.spec {spec_path!r} contains an unresolved "
                f"placeholder; strict mode resolves after dispatch "
                f"substitution. Skipping at bundle-level validation.",
                file=sys.stderr,
            )
        else:
            if not os.path.exists(spec_path):
                print(
                    f"verify-p3: {path}: anchor_parity_strict=true but "
                    f"spec file {spec_path!r} does not exist "
                    f"(resolved relative to CWD).",
                    file=sys.stderr,
                )
                overall_rc = 1
            else:
                with open(spec_path) as sf:
                    spec_text = sf.read()
                a11 = extract_spec_section_anchors(spec_text, 11)
                a18 = extract_spec_section_anchors(spec_text, 18)
                if a11 is None:
                    print(
                        f"verify-p3: {path}: anchor_parity_strict=true "
                        f"but spec {spec_path!r} has no `^## § 11` "
                        f"heading (S8 heuristic expects Template 13 "
                        f"§11 / §18 convention).",
                        file=sys.stderr,
                    )
                    overall_rc = 1
                if a18 is None:
                    print(
                        f"verify-p3: {path}: anchor_parity_strict=true "
                        f"but spec {spec_path!r} has no `^## § 18` "
                        f"heading (S8 heuristic expects Template 13 "
                        f"§11 / §18 convention).",
                        file=sys.stderr,
                    )
                    overall_rc = 1
                if a11 is not None and a18 is not None:
                    in_11_not_18 = sorted(a11 - a18)
                    in_18_not_11 = sorted(a18 - a11)
                    if in_11_not_18 or in_18_not_11:
                        print(
                            f"verify-p3: {path}: anchor_parity_strict "
                            f"mismatch in {spec_path!r}. Spec §11 "
                            f"(contract-enumeration) and §18 (test-"
                            f"anchor enumeration) must name the same "
                            f"set of anchors at B.3 Approve (retro §6 "
                            f"S8; playbook § Phase A — Anchor-to-file "
                            f"stability).",
                            file=sys.stderr,
                        )
                        if in_11_not_18:
                            print(
                                f"  anchors in §11 but NOT §18: "
                                f"{in_11_not_18}",
                                file=sys.stderr,
                            )
                        if in_18_not_11:
                            print(
                                f"  anchors in §18 but NOT §11: "
                                f"{in_18_not_11}",
                                file=sys.stderr,
                            )
                        overall_rc = 1

    if user_facing:
        # Presence: artifacts.product_verdict must be declared and non-empty
        # (template 06's 4-row intake reads this path verbatim; absence
        # causes a runtime halt at meta-consolidation).
        artifacts = m.get("artifacts", {}) or {}
        pv = artifacts.get("product_verdict")
        if not pv or not isinstance(pv, str) or not pv.strip():
            print(
                f"verify-p3: {path}: user_facing=true but "
                f"artifacts.product_verdict is missing or empty (v1.1 P3 "
                f"extension + generator-spec invariant 15 require a non-empty "
                f"product_verdict path when user_facing: true)",
                file=sys.stderr,
            )
            overall_rc = 1

        # Per-phase role + singular-product checks.
        user_facing_phases = {"B.1", "B.2", "D.2"}
        # Count `product` role occurrences per phase across all entries.
        phase_product_count = defaultdict(int)
        for entry in assignments:
            p = entry.get("phase")
            for role in entry.get("assignments", {}).values():
                if role == "product":
                    phase_product_count[p] += 1
        for phase in user_facing_phases:
            roles = phase_roles.get(phase, set())
            if "product" not in roles:
                print(
                    f"verify-p3: {path}: user_facing=true but phase {phase} has no "
                    f"`product` role in any model_assignments entry (v1.1 P3 "
                    f"extension requires Product reviewer on B.1/B.2/D.2 when "
                    f"user_facing: true)",
                    file=sys.stderr,
                )
                overall_rc = 1
            if phase_product_count.get(phase, 0) > 1:
                print(
                    f"verify-p3: {path}: phase {phase} has "
                    f"{phase_product_count[phase]} `product` role entries; "
                    f"v1.1 singular-product policy (generator-spec invariant "
                    f"15c) allows at most one Product reviewer per phase "
                    f"because template 06's 4-row intake reads a single "
                    f"<PRODUCT_VERDICT_PATH>. Either remove the extra entry, "
                    f"or upgrade template 06 intake to a list first.",
                    file=sys.stderr,
                )
                overall_rc = 1

if overall_rc == 0:
    suffix = f" (user-facing extension checked on {sum(1 for p in paths if yaml.safe_load(open(p)).get('user_facing', False))} of {len(paths)} manifests)"
    print(f"verify-p3: OK — all manifests satisfy strict P3{suffix}")
    # v1.11.0 (issue #64 item 6): review-seat visibility pointer. New
    # lines only — every pre-existing output line above is preserved
    # verbatim (adopter tooling parses them).
    for p in paths:
        m_summary = yaml.safe_load(open(p)) or {}
        if m_summary.get("user_facing", False):
            mid = m_summary.get("id", p)
            print(
                f"verify-p3: {mid}: user_facing=true -> Product seats required on "
                f"B.1 + B.2 + D.2 (BOTH design rounds); run "
                f"scripts/review-seats.sh {p} for the full seat table"
            )
sys.exit(overall_rc)
PY
