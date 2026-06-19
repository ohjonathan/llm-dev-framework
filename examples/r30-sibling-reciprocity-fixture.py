#!/usr/bin/env python3
"""R30-D fixture — sibling_deliverable_ids reciprocity in check-handoff.sh.

Proves the opt-in mechanical reciprocity enforcement:

  * A↔B reciprocal (each lists the other) → pass;
  * A→B one-directional (B omits A) → fail, named in stderr;
  * declared sibling with no supplied manifest → fail (unresolvable);
  * no --sibling-manifest → historical NOTE, exit 0 (back-compat);
  * empty sibling_deliverable_ids → no NOTE, no enforcement;
  * pre-v1.3 manifest_version + --sibling-manifest → NOTE, exit 0
    (version-gated);
  * two reciprocal siblings (maxItems: 2) → pass;
  * unreadable --sibling-manifest → usage error (64).

Self-asserting: exits 0 when all cases hold, 1 otherwise.
"""

import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _fixture_lib as fl  # noqa: E402

BUNDLE = fl.bundle_root()
SCRIPT = str(BUNDLE / "scripts" / "check-handoff.sh")


def _wm(tmp, did, siblings, version="1.12.0"):
    p = Path(tmp) / f"{did}.yaml"
    p.write_text(
        yaml.safe_dump(
            {
                "manifest_version": version,
                "id": did,
                "sibling_deliverable_ids": siblings,
            },
            sort_keys=False,
        )
    )
    return str(p)


def main():
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        # A↔B reciprocal → pass
        a = _wm(tmp, "deliverable-a", ["deliverable-b"])
        b = _wm(tmp, "deliverable-b", ["deliverable-a"])
        fl.run_expect(
            ["bash", SCRIPT, "--manifest", a, "--sibling-manifest", b],
            0,
            "A<->B reciprocal passes",
            failures,
        )

        # A->B one-directional (B omits A) → fail
        b_omit = _wm(tmp, "deliverable-b", [])
        a_to_b = _wm(tmp, "deliverable-a", ["deliverable-b"])
        proc = fl.run_expect(
            ["bash", SCRIPT, "--manifest", a_to_b, "--sibling-manifest", b_omit],
            1,
            "A->B one-directional fails",
            failures,
        )
        if "one-directional" not in proc.stderr:
            print("  FAIL one-directional diagnostic missing")
            failures.append("one-directional diagnostic")
        else:
            print("  PASS one-directional diagnostic present")

        # Declared sibling unresolvable (no matching supplied manifest) → fail
        c = _wm(tmp, "deliverable-c", ["deliverable-a"])
        proc = fl.run_expect(
            ["bash", SCRIPT, "--manifest", a_to_b, "--sibling-manifest", c],
            1,
            "declared sibling with no supplied manifest fails (unresolvable)",
            failures,
        )
        if "unresolvable" not in proc.stderr:
            print("  FAIL unresolvable diagnostic missing")
            failures.append("unresolvable diagnostic")
        else:
            print("  PASS unresolvable diagnostic present")

        # No --sibling-manifest → historical NOTE, exit 0
        proc = fl.run_expect(
            ["bash", SCRIPT, "--manifest", a_to_b],
            0,
            "no --sibling-manifest keeps NOTE + exit 0 (back-compat)",
            failures,
        )
        if "NOTE" not in proc.stderr:
            print("  FAIL no-flag path did not emit the informational NOTE")
            failures.append("no-flag NOTE")
        else:
            print("  PASS no-flag path emits the informational NOTE")

        # Empty sibling_deliverable_ids → no NOTE, no enforcement
        empty = _wm(tmp, "deliverable-solo", [])
        proc = fl.run_expect(
            ["bash", SCRIPT, "--manifest", empty, "--sibling-manifest", b],
            0,
            "empty sibling_deliverable_ids is a no-op",
            failures,
        )
        if "NOTE" in proc.stderr or "reciprocity" in proc.stderr:
            print("  FAIL empty-siblings path emitted sibling output")
            failures.append("empty-siblings no-op")
        else:
            print("  PASS empty-siblings path emits no sibling output")

        # Pre-v1.3 manifest_version + --sibling-manifest → NOTE, exit 0
        a_pre = _wm(tmp, "deliverable-a", ["deliverable-b"], version="1.2.0")
        proc = fl.run_expect(
            ["bash", SCRIPT, "--manifest", a_pre, "--sibling-manifest", b_omit],
            0,
            "pre-v1.3 manifest keeps NOTE despite --sibling-manifest (version-gated)",
            failures,
        )
        if "NOTE" not in proc.stderr:
            print("  FAIL pre-v1.3 path did not fall back to NOTE")
            failures.append("pre-v1.3 NOTE fallback")
        else:
            print("  PASS pre-v1.3 path falls back to NOTE")

        # Two reciprocal siblings (schema maxItems: 2) → pass
        a2 = _wm(tmp, "deliverable-a", ["deliverable-b", "deliverable-c"])
        b2 = _wm(tmp, "deliverable-b", ["deliverable-a"])
        c2 = _wm(tmp, "deliverable-c", ["deliverable-a"])
        fl.run_expect(
            ["bash", SCRIPT, "--manifest", a2,
             "--sibling-manifest", b2, "--sibling-manifest", c2],
            0,
            "two reciprocal siblings pass (maxItems: 2)",
            failures,
        )

        # One of two siblings non-reciprocal → fail
        c2_bad = _wm(tmp, "deliverable-c", [])
        fl.run_expect(
            ["bash", SCRIPT, "--manifest", a2,
             "--sibling-manifest", b2, "--sibling-manifest", c2_bad],
            1,
            "one of two siblings non-reciprocal fails",
            failures,
        )

        # Duplicate sibling id across supplied manifests → FAIL. A forged
        # reciprocating duplicate must not silently shadow a genuine
        # non-reciprocating sibling (last-wins). A lists B; supply two files
        # both id=deliverable-b — one reciprocating, one not.
        def _wm_at(fname, did, sibs):
            p = Path(tmp) / fname
            p.write_text(yaml.safe_dump(
                {"manifest_version": "1.12.0", "id": did, "sibling_deliverable_ids": sibs},
                sort_keys=False))
            return str(p)
        a_dup = _wm_at("a-dup.yaml", "deliverable-a", ["deliverable-b"])
        b_forged = _wm_at("b-forged.yaml", "deliverable-b", [])  # non-reciprocal
        b_recip = _wm_at("b-recip.yaml", "deliverable-b", ["deliverable-a"])
        proc = fl.run_expect(
            ["bash", SCRIPT, "--manifest", a_dup,
             "--sibling-manifest", b_forged, "--sibling-manifest", b_recip],
            1,
            "duplicate sibling id across manifests fails (no shadowing)",
            failures,
        )
        if "multiple --sibling-manifest files" not in proc.stderr:
            print("  FAIL duplicate-id diagnostic missing")
            failures.append("duplicate-id diagnostic")
        else:
            print("  PASS duplicate-id diagnostic present")

        # Unreadable --sibling-manifest → usage error 64
        fl.run_expect(
            ["bash", SCRIPT, "--manifest", a, "--sibling-manifest",
             str(Path(tmp) / "does-not-exist.yaml")],
            64,
            "unreadable --sibling-manifest is a usage error (64)",
            failures,
        )

    if failures:
        print(f"\nr30-sibling-reciprocity-fixture: FAIL ({len(failures)} case(s))")
        return 1
    print(
        "\nr30-sibling-reciprocity-fixture: PASS — sibling_deliverable_ids "
        "reciprocity enforced when --sibling-manifest supplied; NOTE + exit 0 "
        "preserved otherwise; version-gated to manifest_version >= 1.3.0."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
