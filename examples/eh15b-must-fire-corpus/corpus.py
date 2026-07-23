"""EH-15-B shared must-fire negative-controls corpus metadata.

The scope rule is guard-class based: a board exercises the corpus control(s)
for each fail-closed-critical construct the diff adds or modifies. Docs-only
and spec-only slices are exempt by construction when they touch no guard.
"""

SCOPE_RULE = (
    "scope by guard-class touched, not deliverable-class: exercise each corpus "
    "control whose fail-closed-critical construct is added or modified"
)

EXEMPT_BY_CONSTRUCTION = (
    "docs-only/spec-only slices and deliverables that ship none of the listed "
    "guard classes touch no guard and therefore trigger no corpus control"
)

CONTROL_CLASSES = {
    "comparator/equality": {
        "trigger": (
            "an equality or comparison feeds a gate, verifier, verdict, or "
            "certification-adjacent decision"
        ),
        "controls": [
            {
                "kind": "known-divergent-pair",
                "path": "examples/v2-wave4-c4-shadow-equivalence-fixtures.py",
                "needle": "test_vacuity_known_divergent_route_resolution_id",
                "registered_verifier": "verify-c4-shadow-equivalence.sh",
            },
            {
                "kind": "same-source-nondischarging",
                "path": "examples/v2-wave4-c4-shadow-equivalence-fixtures.py",
                "needle": "test_vacuity_same_source_rejected_as_non_discharging",
                "registered_verifier": "verify-c4-shadow-equivalence.sh",
            },
            {
                "kind": "before-after-nondischarging",
                "path": "examples/v2-wave4-c4-shadow-equivalence-fixtures.py",
                "needle": "test_vacuity_before_equals_after_rejected",
                "registered_verifier": "verify-c4-shadow-equivalence.sh",
            },
        ],
    },
    "fail-closed input guard": {
        "trigger": (
            "input validation feeds a hash, sort, set-build, dict-construction, "
            "serialization, gate, or verifier"
        ),
        "controls": [
            {
                "kind": "type-orderability-fail-closed",
                "path": "examples/eh15b-must-fire-corpus/fixture.py",
                "needle": "test_shadow_equivalence_type_orderability_guards",
                "registered_verifier": "verify-eh15b-must-fire-corpus.sh",
            },
            {
                "kind": "selected-field-string-fail-closed",
                "path": "examples/eh15b-must-fire-corpus/fixture.py",
                "needle": "compare_projections rejects non-string selected field",
                "registered_verifier": "verify-eh15b-must-fire-corpus.sh",
            },
            {
                "kind": "extra-delta-shape-fail-closed",
                "path": "examples/eh15b-must-fire-corpus/fixture.py",
                "needle": "compare_projections rejects malformed extra_delta",
                "registered_verifier": "verify-eh15b-must-fire-corpus.sh",
            },
            {
                "kind": "compare-run-store-shape-fail-closed",
                "path": "examples/eh15b-must-fire-corpus/fixture.py",
                "needle": "compare_run rejects store missing shadow_projection",
                "registered_verifier": "verify-eh15b-must-fire-corpus.sh",
            },
        ],
    },
    "verify-* gate vacuity": {
        "trigger": "a verify-* gate is added or modified",
        "controls": [
            {
                "kind": "absent-unrun-fixture-fails",
                "path": "examples/fix-summary-regression-fixtures/"
                        "absent-unrun-D.4-fix-summary.md",
                "needle": "Regression Coverage",
                "registered_verifier": "verify-fix-summary-regressions.sh",
            },
            {
                "kind": "present-but-unregistered-spoof-fails",
                "path": "examples/fix-summary-regression-fixtures/"
                        "present-mentioned-spoof-D.4-fix-summary.md",
                "needle": "Regression Coverage",
                "registered_verifier": "verify-fix-summary-regressions.sh",
            },
        ],
    },
    "reimplemented-unit": {
        "trigger": "a fixture could locally reimplement the logic under test",
        "controls": [
            {
                "kind": "real-path-not-local-copy",
                "path": "examples/v2-wave4-c4-shadow-equivalence-fixtures/"
                        "corpus.py",
                "needle": "There is DELIBERATELY no shared `events -> projection` helper",
                "registered_verifier": "verify-c4-shadow-equivalence.sh",
            },
        ],
    },
    "defense-in-isolation": {
        # V2-I125 / EH-15-C: a declared defense that no test exercises in
        # isolation is treated as absent. A deliverable that declares or relies
        # on a layered/defense-in-depth control, or adds a raw sqlite3
        # connection construction, exercises these controls.
        "trigger": (
            "a deliverable declares or relies on a layered/defense-in-depth "
            "control, or adds a raw sqlite3 connection construction"
        ),
        "controls": [
            {
                "kind": "raw-connect-must-fire",
                "path": "examples/defense-in-isolation/fixture.py",
                "needle": "test_must_fire",
                "registered_verifier": "verify-defense-in-isolation.sh",
            },
            {
                "kind": "guard-non-vacuity-mutation",
                "path": "examples/defense-in-isolation/fixture.py",
                "needle": "test_non_vacuity_mutation",
                "registered_verifier": "verify-defense-in-isolation.sh",
            },
            {
                "kind": "layer-in-isolation",
                "path": "examples/defense-in-isolation/fixture.py",
                "needle": "test_defense_in_isolation",
                "registered_verifier": "verify-defense-in-isolation.sh",
            },
        ],
    },
}


def all_control_classes():
    return dict(CONTROL_CLASSES)
