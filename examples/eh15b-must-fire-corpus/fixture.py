#!/usr/bin/env python3
"""Runnable EH-15-B must-fire corpus fixture."""

from collections.abc import Mapping
import os
from pathlib import Path
import sys


BUNDLE = Path(__file__).resolve().parents[2]
SHADOW_EQUIV_LIB_DIR = os.environ.get(
    "EH15B_SHADOW_EQUIVALENCE_LIB_DIR",
    str(BUNDLE / "scripts" / "_lib"),
)
sys.path.insert(0, str(BUNDLE / "examples" / "eh15b-must-fire-corpus"))
sys.path.insert(0, SHADOW_EQUIV_LIB_DIR)

import corpus  # noqa: E402
from shadow_equivalence import (  # noqa: E402
    BLOCKER,
    Divergence,
    RC_CLEAN_TERMINAL,
    RECORDED_DELTA,
    ShadowEquivalenceError,
    canonical_bytes,
    classify_divergences,
    compare_projections,
    compare_run,
    recorded_delta,
    recovery_class_blocker,
)


failures = []


class PairMapping(Mapping):
    """Tiny mapping that can expose unhashable keys through items()."""

    def __init__(self, pairs):
        self._pairs = list(pairs)

    def __iter__(self):
        for key, _value in self._pairs:
            yield key

    def __len__(self):
        return len(self._pairs)

    def __getitem__(self, wanted):
        for key, value in self._pairs:
            if key is wanted or key == wanted:
                return value
        raise KeyError(wanted)


class ExplodingStore:
    def __init__(self):
        self.touched = False

    def shadow_projection(self, _run_id):
        self.touched = True
        raise AssertionError("compare_run touched store before validating run_id")


class StoreWithExplodingShadowProjectionProperty:
    @property
    def shadow_projection(self):
        raise TypeError("shadow_projection descriptor exploded")

    def events(self, _run_id):
        raise AssertionError("compare_run touched events before store validation")

    def read_only_query(self, *_args):
        raise AssertionError("compare_run touched SQL before store validation")


class StoreWithNonCallableShadowProjection:
    shadow_projection = []

    def events(self, _run_id):
        raise AssertionError("compare_run touched events before store validation")

    def read_only_query(self, *_args):
        raise AssertionError("compare_run touched SQL before store validation")


class StoreMissingEvents:
    def shadow_projection(self, _run_id):
        raise AssertionError("compare_run called shadow before validating events")

    def read_only_query(self, *_args):
        raise AssertionError("compare_run touched SQL before store validation")


class StoreMissingReadOnlyQuery:
    def shadow_projection(self, _run_id):
        raise AssertionError(
            "compare_run called shadow before validating read_only_query")

    def events(self, _run_id):
        raise AssertionError("compare_run touched events before store validation")


def event(**overrides):
    out = {
        "run_id": "run.eh15b",
        "sequence": 0,
        "event_type": "attempt_started",
        "emitted_at": "2026-07-06T00:00:00Z",
        "dispatch_id": "d0",
        "attempt_id": "a0",
    }
    out.update(overrides)
    return out


def check(condition, label):
    if condition:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        failures.append(label)


def expect_error(label, fn):
    try:
        fn()
    except ShadowEquivalenceError as exc:
        print(f"  PASS {label}: {str(exc).splitlines()[0]}")
        return
    except (AttributeError, TypeError) as exc:
        print(f"  FAIL {label}: leaked {type(exc).__name__} {exc}")
        failures.append(label)
        return
    print(f"  FAIL {label}: expected ShadowEquivalenceError")
    failures.append(label)


def test_corpus_metadata():
    print("[metadata] guard-class scope rule and corpus references")
    verify_all = (BUNDLE / "scripts" / "verify-all.sh").read_text(encoding="utf-8")
    expected = {
        "comparator/equality",
        "fail-closed input guard",
        "verify-* gate vacuity",
        "reimplemented-unit",
        "defense-in-isolation",
    }
    controls = corpus.all_control_classes()
    check(set(controls) == expected, "all five guard classes are recorded")
    check(
        "guard-class touched" in corpus.SCOPE_RULE,
        "scope rule is guard-class based",
    )
    check(
        "docs-only/spec-only" in corpus.EXEMPT_BY_CONSTRUCTION,
        "docs/spec-only exemption is by construction",
    )
    for guard, body in controls.items():
        check(bool(body.get("trigger")), f"{guard}: trigger is documented")
        check(bool(body.get("controls")), f"{guard}: at least one control exists")
        for row in body["controls"]:
            path = BUNDLE / row["path"]
            check(path.exists(), f"{guard}: control path exists: {row['path']}")
            if path.is_file():
                text = path.read_text(encoding="utf-8")
                check(
                    row["needle"] in text,
                    f"{guard}: control needle is present: {row['kind']}",
                )
            check(
                row["registered_verifier"] in verify_all,
                f"{guard}: owning verifier registered: {row['registered_verifier']}",
            )


def test_shadow_equivalence_type_orderability_guards():
    print("[c4] malformed type/orderability inputs fail closed")
    valid = [event()]

    clean = compare_projections(
        valid,
        [event()],
        label="eh15b-clean",
        recovery_states={"run.eh15b": RC_CLEAN_TERMINAL},
    )
    check(clean.passed, "valid C4 comparison still passes")

    divergent = compare_projections(
        valid,
        [event(attempt_id="a1")],
        label="eh15b-divergent",
        recovery_states={"run.eh15b": RC_CLEAN_TERMINAL},
    )
    check(not divergent.passed, "known-divergent selected-field pair blocks")
    check(divergent.names_field("attempt_id"), "divergent pair names attempt_id")

    expect_error(
        "compare_projections rejects unhashable-list projection run_id",
        lambda: compare_projections(
            [event(run_id=["run.eh15b"])],
            [event()],
            label="list-run-id",
            recovery_states={"run.eh15b": RC_CLEAN_TERMINAL},
        ),
    )
    expect_error(
        "compare_projections rejects None projection run_id",
        lambda: compare_projections(
            valid,
            [event(run_id=None)],
            label="none-run-id",
            recovery_states={"run.eh15b": RC_CLEAN_TERMINAL},
        ),
    )
    for field in (
        "event_type",
        "emitted_at",
        "dispatch_id",
        "attempt_id",
        "route_resolution_id",
    ):
        expect_error(
            f"compare_projections rejects non-string selected field {field}",
            lambda field=field: compare_projections(
                valid,
                [event(**{field: {"not-json-serializable"}})],
                label=f"bad-selected-field-{field}",
                recovery_states={"run.eh15b": RC_CLEAN_TERMINAL},
            ),
        )
    expect_error(
        "compare_projections rejects unhashable recovery_states key",
        lambda: compare_projections(
            valid,
            [event()],
            label="bad-recovery-key",
            recovery_states=PairMapping([(["run.eh15b"], RC_CLEAN_TERMINAL)]),
        ),
    )
    expect_error(
        "compare_projections rejects non-string recovery_states value",
        lambda: compare_projections(
            valid,
            [event()],
            label="bad-recovery-value",
            recovery_states={"run.eh15b": ["clean-terminal"]},
        ),
    )
    expect_error(
        "compare_projections keeps recovery_states={} fail-closed on real runs",
        lambda: compare_projections(
            valid,
            [event()],
            label="empty-recovery",
            recovery_states={},
        ),
    )
    with_delta = compare_projections(
        valid,
        [event()],
        label="valid-extra-delta",
        recovery_states={"run.eh15b": RC_CLEAN_TERMINAL},
        extra_deltas=[recorded_delta("fixture_label", "diagnostic only")],
    )
    check(with_delta.passed, "valid recorded-delta extra_delta still passes")
    check(
        any(d.disposition == RECORDED_DELTA for d in with_delta.divergences),
        "valid extra_delta is retained as recorded-delta",
    )
    expect_error(
        "compare_projections rejects non-list extra_deltas",
        lambda: compare_projections(
            valid,
            [event()],
            label="bad-extra-deltas-container",
            recovery_states={"run.eh15b": RC_CLEAN_TERMINAL},
            extra_deltas=42,
        ),
    )
    for bad_delta in (42, None, {}, "x"):
        expect_error(
            f"compare_projections rejects malformed extra_delta {bad_delta!r}",
            lambda bad_delta=bad_delta: compare_projections(
                valid,
                [event()],
                label="bad-extra-delta-element",
                recovery_states={"run.eh15b": RC_CLEAN_TERMINAL},
                extra_deltas=[bad_delta],
            ),
        )
    expect_error(
        "compare_projections rejects injected blocker extra_delta",
        lambda: compare_projections(
            valid,
            [event()],
            label="bad-extra-delta-blocker",
            recovery_states={"run.eh15b": RC_CLEAN_TERMINAL},
            extra_deltas=[
                Divergence(
                    kind="caller-injected-blocker",
                    disposition=BLOCKER,
                    field="fixture_label",
                )
            ],
        ),
    )
    expect_error(
        "compare_projections rejects selected-field extra_delta",
        lambda: compare_projections(
            valid,
            [event()],
            label="bad-extra-delta-selected-field",
            recovery_states={"run.eh15b": RC_CLEAN_TERMINAL},
            extra_deltas=[
                Divergence(
                    kind="out-of-projection-delta",
                    disposition=RECORDED_DELTA,
                    field="attempt_id",
                )
            ],
        ),
    )
    expect_error(
        "canonical_bytes rejects mixed-type run_id before sorting",
        lambda: canonical_bytes([event(run_id=["run.eh15b"])]),
    )
    expect_error(
        "classify_divergences rejects mixed-type run_id before indexing",
        lambda: classify_divergences([event(run_id=["run.eh15b"])], [event()]),
    )

    store = ExplodingStore()
    expect_error(
        "compare_run rejects non-string run_id before touching store",
        lambda: compare_run(store, ["run.eh15b"], [event()]),
    )
    check(not store.touched, "compare_run did not touch store after bad run_id")

    expect_error(
        "compare_run rejects store missing shadow_projection",
        lambda: compare_run(object(), "run.eh15b", [event()]),
    )
    expect_error(
        "compare_run rejects exploding shadow_projection attribute",
        lambda: compare_run(
            StoreWithExplodingShadowProjectionProperty(),
            "run.eh15b",
            [event()],
        ),
    )
    expect_error(
        "compare_run rejects non-callable shadow_projection",
        lambda: compare_run(
            StoreWithNonCallableShadowProjection(),
            "run.eh15b",
            [event()],
        ),
    )
    expect_error(
        "compare_run rejects store missing events",
        lambda: compare_run(StoreMissingEvents(), "run.eh15b", [event()]),
    )
    expect_error(
        "compare_run rejects store missing read_only_query",
        lambda: compare_run(
            StoreMissingReadOnlyQuery(),
            "run.eh15b",
            [event()],
        ),
    )

    blocker = recovery_class_blocker("run.eh15b", ["clean-terminal"])
    check(
        blocker is not None
        and blocker.disposition == BLOCKER
        and blocker.field == "recovery_class",
        "recovery_class_blocker returns a blocker for non-string class",
    )
    expect_error(
        "recovery_class_blocker rejects non-string run_id",
        lambda: recovery_class_blocker(["run.eh15b"], RC_CLEAN_TERMINAL),
    )


def main():
    print("EH-15-B must-fire corpus fixture")
    test_corpus_metadata()
    test_shadow_equivalence_type_orderability_guards()
    if failures:
        print(f"eh15b-must-fire-corpus: FAIL ({len(failures)} assertion(s))")
        return 1
    print("eh15b-must-fire-corpus: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
