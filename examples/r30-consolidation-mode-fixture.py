#!/usr/bin/env python3
"""R30-C fixture — consolidation_mode author-direct-with-external-lens.

Drives scripts/verify-p3.sh against mutations of the bundled
example-manifest.yaml (which passes verify-p3), so R30-C is the only
variable. Proves the two mode-gated guarantees R30-C adds:

  * author-direct + a non-author external adversarial lens → pass;
  * author-direct + NO adversarial lens on B.1/B.2/D.2 → fail
    (lens-presence — genuinely new);
  * author-direct + adversarial lens held by the author family (declared
    via authorship.* with no phase-A spec-author, so the existing
    author-review check at verify-p3.sh:234 does NOT fire) → fail
    (family-membership — the non-redundant delta);
  * consolidation_mode external / absent → R30-C silent;
  * pre-1.2 manifest_version → grandfathered (R30-C block not entered).

The general adversarial-lens provider-distinct invariant
(verify-p3.sh:366-400) is intentionally NOT re-tested here — it has its
own coverage and runs for all modes.

Self-asserting: exits 0 when all cases hold, 1 otherwise.
"""

import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _fixture_lib as fl  # noqa: E402

BUNDLE = fl.bundle_root()
SCRIPT = str(BUNDLE / "scripts" / "verify-p3.sh")
EXAMPLE = BUNDLE / "manifest" / "example-manifest.yaml"


def _load():
    return yaml.safe_load(EXAMPLE.read_text())


def _write(tmp, name, m):
    p = Path(tmp) / f"{name}.yaml"
    p.write_text(yaml.safe_dump(m, sort_keys=False))
    return str(p)


def _set_mode(m, mode):
    if mode is None:
        m.pop("consolidation_mode", None)
    else:
        m["consolidation_mode"] = mode


def _drop_xprov(m):
    m.pop("cross_provider_adversarial_passes", None)


def _rename_adversarial_to_peer(m):
    for entry in m.get("model_assignments", []):
        if entry.get("phase") in {"B.1", "B.2", "D.2"}:
            amap = entry.get("assignments", {})
            for fam, role in list(amap.items()):
                if role == "adversarial":
                    amap[fam] = "peer"


def main():
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        # 1. author-direct + valid non-author external adversarial → pass.
        # Real purpose: prove R30-C is FAMILY-level, not provider-level — the
        # example manifest's B.1 adversarial is claude-sonnet against a
        # claude-opus phase-A author, which SHARE provider 'claude'; R30-C
        # passes it (distinct family) where a provider-level rule would not.
        # (Exit 0 alone cannot distinguish "R30-C ran and passed" from "R30-C
        # skipped"; cases 2 and 3 prove the block actually fires.)
        m = _load()
        _set_mode(m, "author-direct-with-external-lens")
        fl.run_expect(
            ["bash", SCRIPT, "--manifest", _write(tmp, "clean", m)],
            0,
            "author-direct + non-author external adversarial lens passes",
            failures,
        )

        # 2. author-direct + no adversarial lens at all → fail (lens-presence)
        m = _load()
        _set_mode(m, "author-direct-with-external-lens")
        _rename_adversarial_to_peer(m)
        _drop_xprov(m)
        proc = fl.run_expect(
            ["bash", SCRIPT, "--manifest", _write(tmp, "no-lens", m)],
            1,
            "author-direct with no external adversarial lens fails",
            failures,
        )
        if "carry no adversarial lens" not in proc.stderr:
            print("  FAIL lens-presence diagnostic missing")
            failures.append("lens-presence diagnostic")
        else:
            print("  PASS lens-presence diagnostic present")

        # 3. author-direct + author-family adversarial via authorship.* (no
        #    phase-A spec-author) → fail (family-membership delta). Prove the
        #    existing author-review check at :234 did NOT fire.
        m = _load()
        _set_mode(m, "author-direct-with-external-lens")
        m["model_assignments"] = [
            e for e in m["model_assignments"] if e.get("phase") != "A"
        ]
        m["authorship"] = {"deliverable_author_families": ["gemini"]}
        for entry in m["model_assignments"]:
            if entry.get("phase") == "D.2":
                entry["assignments"] = {
                    "gemini": "adversarial",
                    "claude-sonnet": "alignment",
                    "codex": "peer",
                }
        _drop_xprov(m)
        proc = fl.run_expect(
            ["bash", SCRIPT, "--manifest", _write(tmp, "self-adv", m)],
            1,
            "author-direct + author-family adversarial (via authorship.*) fails",
            failures,
        )
        if "may not author their own adversarial critique" not in proc.stderr:
            print("  FAIL family-membership diagnostic missing")
            failures.append("family-membership diagnostic")
        else:
            print("  PASS family-membership diagnostic present")
        if "also review — P3 violation" in proc.stderr:
            print("  FAIL existing author-review check fired — case not isolated")
            failures.append("self-adv isolation")
        else:
            print("  PASS R30-C is the sole failure (author-review check silent)")

        # 4. consolidation_mode external → R30-C silent (pass)
        m = _load()
        _set_mode(m, "external")
        proc = fl.run_expect(
            ["bash", SCRIPT, "--manifest", _write(tmp, "external", m)],
            0,
            "consolidation_mode external is a no-op for R30-C",
            failures,
        )
        if "R30-C" in proc.stderr or "author-direct" in proc.stderr:
            print("  FAIL external mode emitted R30-C output")
            failures.append("external mode no-op")
        else:
            print("  PASS external mode emits no R30-C output")

        # 5. consolidation_mode absent → no-op (pass)
        m = _load()
        _set_mode(m, None)
        fl.run_expect(
            ["bash", SCRIPT, "--manifest", _write(tmp, "absent", m)],
            0,
            "absent consolidation_mode is a no-op for R30-C",
            failures,
        )

        # 6. pre-1.2 manifest_version → grandfathered (R30-C not entered).
        #    Uses the no-lens manifest, which WOULD fail R30-C at >= 1.2.0.
        m = _load()
        _set_mode(m, "author-direct-with-external-lens")
        _rename_adversarial_to_peer(m)
        _drop_xprov(m)
        m["manifest_version"] = "1.1.0"
        fl.run_expect(
            ["bash", SCRIPT, "--manifest", _write(tmp, "pre12", m)],
            0,
            "pre-1.2 manifest grandfathers R30-C (version-gated)",
            failures,
        )

        # 7. PER-PHASE lens regression: B.1 keeps its adversarial lens but D.2
        # loses it (D.2 still present with peer/alignment). Aggregating "≥1
        # adversarial anywhere" would pass; the per-phase rule must FAIL D.2.
        m = _load()
        _set_mode(m, "author-direct-with-external-lens")
        for entry in m["model_assignments"]:
            if entry.get("phase") == "D.2":
                amap = entry.get("assignments", {})
                for famk, rolev in list(amap.items()):
                    if rolev == "adversarial":
                        amap[famk] = "peer"  # D.2 now has no adversarial lens
        proc = fl.run_expect(
            ["bash", SCRIPT, "--manifest", _write(tmp, "per-phase", m)],
            1,
            "author-direct with B.1 adversarial but no D.2 adversarial fails (per-phase)",
            failures,
        )
        if "D.2" not in proc.stderr:
            print("  FAIL per-phase diagnostic does not name the lens-less phase D.2")
            failures.append("per-phase diagnostic names D.2")
        else:
            print("  PASS per-phase diagnostic names the lens-less phase D.2")

    if failures:
        print(f"\nr30-consolidation-mode-fixture: FAIL ({len(failures)} case(s))")
        return 1
    print(
        "\nr30-consolidation-mode-fixture: PASS — author-direct-with-external-"
        "lens requires a non-author external adversarial lens; external/absent/"
        "pre-1.2 are no-ops; family-membership delta isolated from the existing "
        "author-review check."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
