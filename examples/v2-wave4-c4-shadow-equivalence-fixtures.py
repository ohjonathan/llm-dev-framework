#!/usr/bin/env python3
"""v2 Wave-4 C4 (SC-4) shadow-equivalence — runnable test suite (Board E input).

Proves the SC-4 comparator (`scripts/_lib/shadow_equivalence.py`) is a
FALSIFIABLE `shadow == reconstructed` gate under the FROZEN S5 protocol
(docs/v2/specs/v2-wave4-sc4-shadow-equivalence-protocol-spec.md). It asserts
every S5 §6 check and is FAIL-CLOSED: it exits NONZERO if any check fails and
prints a per-check PASS/FAIL summary.

WHAT IT PROVES (S5 §6)
----------------------
CORPUS TESTS
  * all nine §4.2 rows present;
  * recovery-class coverage = all FOUR S1 enum values appear across the corpus,
    asserted via classify_store/classify_run against the exported enum constants
    (the mid-cancel row classifies as recoverable-open, NOT a 5th enum).

UNIT COMPARATOR TESTS
  * different raw JSON key order => PASS (JCS canonicalization);
  * each selected field differs one-at-a-time => FAIL (blocker naming the field);
  * an optional present on one side only => FAIL;
  * a non-selected diagnostic difference => recorded-delta (NOT blocker);
  * any unclassified divergence => FAIL-CLOSED as a blocker.

NEGATIVE NON-VACUITY TESTS (LOAD-BEARING — the RP-3 Falsifier-B lesson)
  * a known-divergent pair differing ONLY in `sequence` => BLOCKS + names it;
  * a known-divergent pair differing ONLY in `route_resolution_id` => BLOCKS +
    names it;
  * a same-source control (both sides from the SAME source) is REJECTED as
    NON-DISCHARGING — a passing same-source comparison proves nothing;
  * a before==after identical-input control is REJECTED as NON-DISCHARGING.
  The comparator is ALSO shown to fail a KNOWN-DIVERGENT pair (it can fail),
  before the same-source/no-op controls are rejected as non-discharging.

COVERAGE / HARNESS-OWNERSHIP / FAIL-CLOSED TESTS (pre-board findings)
  * route_resolution_id is EXERCISED on the shadow side of a PASSING fixture: a
    hypothetical shadow_projection that DROPPED it BLOCKS that fixture;
  * compare_projections with recovery_states=None RAISES (mandatory, fail-closed
    — a forgetful caller cannot pass a corrupt/partial store);
  * compare_run(store, run_id, reconstruction) DERIVES the shadow side and the
    recovery class ITSELF (harness owns both): a terminal-unrecoverable store via
    compare_run BLOCKS and a partial store reports partial=True;
  * a mutated retry/fallback SPINE field (dispatch_id / attempt_id) BLOCKS + names
    it (S5 §4.2 "missing or mismatched spine fields block");
  * a duplicate (run_id, sequence) ordering slot yields a BLOCKED report (not a
    traceback).

RECONSTRUCTION GOLDENS ARE HAND-AUTHORED LITERALS (S5 §4.5 bullets 1 & 3). Each
matching fixture's `reconstruction_input` is an explicit list of projection
objects typed out by hand as the EXPECTED shadow_projection output — NOT derived
from the store-seed events by a shared transform. Because the golden is an
independent literal oracle, a real projection bug (dropped field, renamed key,
off-by-one sequence, mangled timestamp) DIVERGES from it and BLOCKS; a
same-source echo would mirror the bug on both sides and hide it.

REPORT-CONTENT ASSERTIONS
  * every divergence is classified blocker or recorded-delta (never
    unclassified);
  * NO report field claims receipt evidence, trust-tier promotion, or C5
    approval;
  * reconstruction is named scheduling-authoritative until C4 pass + separate C5.

The SHADOW side always flows through the REAL `shadow_projection(run_id)` over a
gated-writer-seeded store, so the occurred_at->emitted_at rename, optional
omission, and ordering are EXERCISED (never hand-retyped). This suite edits NO
engine file and touches NO frozen contract: it imports run_state_store,
run_state_recovery, and shadow_equivalence READ-ONLY and ASSERTS.
"""

import json
import sys
from pathlib import Path

# Bundle-root discovery (same idiom as the C1 fixture / _fixture_lib).
_HERE = Path(__file__).resolve().parent
_ROOT = None
for _cand in [_HERE] + list(_HERE.parents):
    if (_cand / "scripts" / "verify-all.sh").is_file():
        _ROOT = _cand
        break
if _ROOT is None:
    raise SystemExit("c4-fixtures: bundle root not found (scripts/verify-all.sh)")

sys.path.insert(0, str(_ROOT / "scripts" / "_lib"))
sys.path.insert(0, str(_HERE / "v2-wave4-c4-shadow-equivalence-fixtures"))

from run_state_store import RunStateStore  # noqa: E402
from run_state_recovery import (  # noqa: E402
    classify_store,
    classify_run,
    RECOVERY_STATES,
    CLEAN_TERMINAL,
    RECOVERABLE_OPEN,
    RECOVERABLE_INTERRUPTED_ATTEMPT,
    TERMINAL_UNRECOVERABLE,
)
from shadow_equivalence import (  # noqa: E402
    compare_projections,
    compare_run,
    recovery_class_blocker,
    normalize_reconstruction,
    normalize_shadow,
    canonical_bytes,
    recorded_delta,
    ShadowEquivalenceError,
    BLOCKER,
    RECORDED_DELTA,
    SELECTED_FIELDS,
    SCHEDULING_AUTHORITY_STATEMENT,
)
import corpus  # noqa: E402


# The 4 frozen S1 recovery-enum values (S5 corpus coverage assertion).
S1_RECOVERY_ENUM = frozenset({
    CLEAN_TERMINAL,
    RECOVERABLE_OPEN,
    RECOVERABLE_INTERRUPTED_ATTEMPT,
    TERMINAL_UNRECOVERABLE,
})


# --------------------------------------------------------------------------
# House-style check harness: each check appends its label to `FAILURES` on
# failure and prints a PASS/FAIL line. Fail-closed: the suite exits nonzero
# iff FAILURES is non-empty.
# --------------------------------------------------------------------------
FAILURES = []


def check(cond, label):
    if cond:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        FAILURES.append(label)
    return bool(cond)


def check_raises(fn, exc_types, label):
    """PASS iff fn() raises one of exc_types (used for fail-closed guards)."""
    try:
        fn()
    except exc_types:
        print(f"  PASS {label}")
        return True
    except Exception as e:  # noqa: BLE001 — wrong type is NOT the expected raise
        print(f"  FAIL {label} (raised {type(e).__name__}, wanted {exc_types})")
        FAILURES.append(label)
        return False
    print(f"  FAIL {label} (did not raise)")
    FAILURES.append(label)
    return False


# --------------------------------------------------------------------------
# Helpers: seed a store for a fixture and take the REAL shadow projection.
# --------------------------------------------------------------------------
def _store_factory():
    return RunStateStore(":memory:")


def _seed_and_project(fx):
    """Seed a store from the fixture's store-seed via the gated writer and
    return (store, real_shadow_projection). The shadow side is NEVER
    hand-retyped — it is the frozen shadow_projection(run_id) output."""
    store = corpus.seed_store(fx["store_seed"], _store_factory)
    shadow = store.shadow_projection(fx["run_id"])
    return store, shadow


def _compare_fixture(fx):
    """Run the comparator for a fixture (real shadow vs its reconstruction-
    input) and return the ComparisonReport.

    The `partial` flag is NOT passed: it is DERIVED inside the harness from the
    per-run recovery class (S5 §4.2 partial-store row). Leaving it to the
    harness exercises the derivation path — a partial store cannot look
    identical to a complete one even though the suite never hands the harness a
    partial boolean."""
    store, shadow = _seed_and_project(fx)
    recovery = classify_run(store, fx["run_id"])
    report = compare_projections(
        shadow_projection=shadow,
        reconstruction_input=fx["reconstruction_input"],
        label=fx["class"],
        recovery_states={fx["run_id"]: recovery},
    )
    return store, shadow, recovery, report


def _cmp(shadow, recon, label="", **kw):
    """compare_projections shim for the pure-unit / vacuity tests that exercise
    the FIELD comparison in isolation (not the recovery disposition). It supplies
    a recovery map COVERING every run in the compared projections, defaulting each
    to clean-terminal (a benign, non-blocking, non-partial class), so the field
    comparison is exercised without tripping the §4.2 recovery-coverage guard —
    and WITHOUT teaching the unsafe `recovery_states={}`-over-real-runs pattern
    (PR #168 review residual). Tests that exercise the recovery disposition itself
    pass recovery_states explicitly."""
    if "recovery_states" not in kw:
        run_ids = ({ev.get("run_id") for ev in shadow if isinstance(ev, dict)}
                   | {ev.get("run_id") for ev in recon if isinstance(ev, dict)})
        run_ids.discard(None)
        kw["recovery_states"] = {rid: CLEAN_TERMINAL for rid in run_ids}
    return compare_projections(shadow, recon, label=label, **kw)


# ==========================================================================
# 1. CORPUS TESTS (S5 §6 corpus block + §4.2 nine rows).
# ==========================================================================
def test_corpus_rows_present():
    print("[corpus] all nine S5 §4.2 fixture rows present")
    fixtures = corpus.all_fixtures()
    present = {fx["class"] for fx in fixtures}
    for row in corpus.FIXTURE_CLASSES:
        check(row in present, f"corpus contains row {row!r}")
    check(len(fixtures) == 9, "corpus has exactly nine fixtures")
    check(len(present) == 9, "all nine fixture classes are distinct")


def test_recovery_class_coverage():
    print("[corpus] recovery-class coverage = all FOUR S1 enum values appear")
    observed = set()
    for fx in corpus.all_fixtures():
        store = corpus.seed_store(fx["store_seed"], _store_factory)
        # classify_store enumerates every run; classify_run classifies one run.
        by_run = classify_store(store)
        check(
            by_run.get(fx["run_id"]) == fx["expected_recovery"],
            f"classify_store({fx['class']}) -> {fx['expected_recovery']!r}")
        single = classify_run(store, fx["run_id"])
        check(
            single == fx["expected_recovery"],
            f"classify_run({fx['class']}) -> {fx['expected_recovery']!r}")
        # Every classification must be a member of the frozen S1 enum (never a
        # 5th value — mid-cancel folds into recoverable-open).
        check(single in RECOVERY_STATES,
              f"{fx['class']} recovery {single!r} is a frozen S1 enum value")
        observed.add(single)
    # All FOUR S1 enum values must be exercised across the corpus.
    for enum_val in S1_RECOVERY_ENUM:
        check(enum_val in observed,
              f"S1 recovery enum {enum_val!r} appears in the corpus")
    # And the mid-cancel row is recoverable-open, NOT a 5th enum.
    mid = corpus.fixture(corpus.RECOVERABLE_OPEN_MID_CANCEL)
    mid_store = corpus.seed_store(mid["store_seed"], _store_factory)
    check(classify_run(mid_store, mid["run_id"]) == RECOVERABLE_OPEN,
          "mid-cancel classifies as recoverable-open (not a 5th enum)")


def test_matching_fixtures_pass():
    print("[corpus] matching fixtures pass; terminal-unrecoverable BLOCKS")
    for fx in corpus.all_fixtures():
        _store, _shadow, recovery, report = _compare_fixture(fx)
        if fx["class"] == corpus.KNOWN_DIVERGENT_PAIR:
            check(not report.passed,
                  "known-divergent-pair BLOCKS (does not pass)")
            continue
        if fx["class"] == corpus.TERMINAL_UNRECOVERABLE:
            # The projections match (byte-equal), but the HARNESS itself — via
            # the recovery-class it was handed — must surface the corrupt store
            # as a BLOCKER, never a recorded-delta. There is NO test-side
            # divergence injection here: the assertions read the harness's OWN
            # ComparisonReport (S5 §4.2 / §4.5 non-vacuity — the disposition is
            # produced by the code under test, not by the test).
            check(recovery == TERMINAL_UNRECOVERABLE,
                  "terminal-unrecoverable fixture classifies "
                  "terminal-unrecoverable")
            check(report.equal,
                  "terminal-unrecoverable projections are byte-equal "
                  "(both sides encode the same corrupt history)")
            check(not report.passed,
                  "terminal-unrecoverable is BLOCKED by the harness despite "
                  "byte-equality")
            check(any(d.disposition == BLOCKER and d.field == "recovery_class"
                      for d in report.divergences),
                  "harness's own report has a recovery_class BLOCKER")
            check(report.names_field("recovery_class"),
                  "the harness report NAMES recovery_class as the blocker")
            check(not any(d.disposition == RECORDED_DELTA and
                          d.field == "recovery_class"
                          for d in report.divergences),
                  "terminal-unrecoverable is NEVER a recorded-delta")
            continue
        check(report.passed, f"{fx['class']} projections match and PASS")
        check(report.equal, f"{fx['class']} canonical bytes are equal")


def test_recovery_class_blocker_is_the_harness_and_discriminates():
    print("[corpus] recovery-class blocker is PRODUCED BY THE HARNESS and "
          "DISCRIMINATES (non-vacuity for the terminal-unrecoverable row)")
    # NON-VACUITY (S5 §4.2 / §4.5): the terminal-unrecoverable blocker must be
    # (a) produced by the code under test — proven by calling the library's own
    # `recovery_class_blocker` and the full `compare_projections` — and (b) NOT
    # a constant: a clean / recoverable class must NOT fire the blocker. A gate
    # that blocked EVERY store would be as vacuous as one that blocked none.

    # (a) The library function itself blocks terminal-unrecoverable and NAMES
    # recovery_class; it returns None (no blocker) for the other three classes.
    tu = recovery_class_blocker("run.x", TERMINAL_UNRECOVERABLE)
    check(tu is not None and tu.disposition == BLOCKER
          and tu.field == "recovery_class",
          "recovery_class_blocker(terminal-unrecoverable) is a "
          "recovery_class BLOCKER")
    for ok_class in (CLEAN_TERMINAL, RECOVERABLE_OPEN,
                     RECOVERABLE_INTERRUPTED_ATTEMPT):
        check(recovery_class_blocker("run.x", ok_class) is None,
              f"recovery_class_blocker({ok_class!r}) does NOT fire "
              "(gate discriminates)")
    # An unrecognized 5th class fails closed to a blocker (S5 §4.3).
    bogus = recovery_class_blocker("run.x", "not-a-real-class")
    check(bogus is not None and bogus.disposition == BLOCKER,
          "an unrecognized recovery class FAILS CLOSED to a blocker")

    # (b) Full comparator: byte-EQUAL projections + a terminal-unrecoverable
    # recovery class => report.passed is False (byte-equality does NOT rescue a
    # corrupt store). This is the exact defect the pre-review flagged: the block
    # now lives in the harness, so passing byte-equal sides through
    # compare_projections with the corrupt class BLOCKS.
    tu_fx = corpus.fixture(corpus.TERMINAL_UNRECOVERABLE)
    store, shadow = _seed_and_project(tu_fx)
    recovery = classify_run(store, tu_fx["run_id"])
    report = compare_projections(
        shadow_projection=shadow,
        reconstruction_input=tu_fx["reconstruction_input"],
        label="tu-harness-blocks",
        recovery_states={tu_fx["run_id"]: recovery})
    check(report.equal,
          "the terminal-unrecoverable projections are byte-equal")
    check(not report.passed,
          "compare_projections BLOCKS the byte-equal corrupt store (the "
          "corrupt store CANNOT pass SC-4 through the harness)")
    # And the SAME comparator, handed a CLEAN recovery class over byte-equal
    # sides, PASSES — proving the block is attributable to the recovery class,
    # not a blanket fail.
    clean_fx = corpus.fixture(corpus.CLEAN_TERMINAL)
    cstore, cshadow = _seed_and_project(clean_fx)
    crecovery = classify_run(cstore, clean_fx["run_id"])
    creport = compare_projections(
        shadow_projection=cshadow,
        reconstruction_input=clean_fx["reconstruction_input"],
        label="clean-harness-passes",
        recovery_states={clean_fx["run_id"]: crecovery})
    check(creport.passed,
          "a byte-equal CLEAN store still PASSES (block is attributable to the "
          "terminal-unrecoverable recovery class, not a blanket fail)")


# ==========================================================================
# 2. UNIT COMPARATOR TESTS (S5 §6 unit block).
# ==========================================================================
def _clean_pair():
    """Return (real_shadow, matching_reconstruction) for the clean-terminal
    fixture — the base for the single-field mutation tests."""
    fx = corpus.fixture(corpus.CLEAN_TERMINAL)
    _store, shadow = _seed_and_project(fx)
    return shadow, [dict(o) for o in fx["reconstruction_input"]]


def test_unit_key_order_passes():
    print("[unit] different raw JSON key order => PASS (JCS canonicalization)")
    shadow, recon = _clean_pair()
    # Re-author the reconstruction objects with a DELIBERATELY shuffled key
    # order (Python dicts preserve insertion order); JCS sort_keys must make the
    # canonical bytes identical regardless.
    shuffled = []
    for o in recon:
        items = list(o.items())
        items.reverse()  # reverse insertion order
        shuffled.append(dict(items))
    report = _cmp(shadow, shuffled, label="key-order")
    check(report.passed, "reversed-key-order reconstruction still PASSES")
    check(report.equal, "reversed-key-order canonical bytes are equal")
    # And prove the canonicalizer itself is order-insensitive at the bytes level.
    a = canonical_bytes(normalize_reconstruction(recon))
    b = canonical_bytes(normalize_reconstruction(shuffled))
    check(a == b, "canonical_bytes identical under key reordering")


def test_unit_each_selected_field_fails():
    print("[unit] each selected field differs one-at-a-time => FAIL (blocker)")
    shadow, base = _clean_pair()
    # Choose a target event index per field that actually carries the field.
    # clean-terminal events: 0 dispatch_created(dispatch_id),
    # 1 attempt_started(dispatch_id, attempt_id),
    # 2 route_resolved(dispatch_id, attempt_id, route_resolution_id),
    # 3 attempt_succeeded(dispatch_id, attempt_id), 4 run_completed.
    field_targets = {
        "run_id": 0,
        "sequence": 1,
        "event_type": 4,
        "emitted_at": 3,
        "dispatch_id": 0,
        "attempt_id": 1,
        "route_resolution_id": 2,
    }
    for field, idx in field_targets.items():
        recon = [dict(o) for o in base]
        original = recon[idx].get(field)
        if field == "sequence":
            recon[idx][field] = original + 100  # break ordering slot
        elif field == "run_id":
            recon[idx][field] = original + ".TAMPERED"
        else:
            recon[idx][field] = str(original) + ".TAMPERED"
        report = _cmp(shadow, recon, label=f"diff-{field}")
        check(not report.passed,
              f"reconstruction differing in {field!r} FAILS (blocker)")
        check(report.names_field(field),
              f"report NAMES the differing field {field!r}")


def test_unit_optional_present_one_side_fails():
    print("[unit] an optional present on one side only => FAIL")
    shadow, base = _clean_pair()
    # Shadow event 0 (dispatch_created) has dispatch_id but NO attempt_id.
    # Author a reconstruction that ADDS attempt_id on that event only.
    recon = [dict(o) for o in base]
    recon[0]["attempt_id"] = "a0"  # optional present on reconstruction only
    report = _cmp(shadow, recon, label="optional-extra")
    check(not report.passed,
          "optional present on reconstruction side only FAILS")
    check(report.names_field("attempt_id"),
          "report names the optional field attempt_id")
    # And the mirror: drop an optional the shadow carries (attempt_id on event 1).
    recon2 = [dict(o) for o in base]
    del recon2[1]["attempt_id"]  # present on shadow only now
    report2 = _cmp(shadow, recon2, label="optional-missing")
    check(not report2.passed,
          "optional present on shadow side only FAILS")
    check(report2.names_field("attempt_id"),
          "report names the optional field attempt_id (mirror)")


def test_unit_nonselected_diff_is_recorded_delta():
    print("[unit] a non-selected diagnostic difference => recorded-delta")
    shadow, base = _clean_pair()
    # A genuinely OUT-OF-PROJECTION difference: harness runtime / file path /
    # diagnostic prose. It is attached as a recorded-delta and must NOT block.
    delta = recorded_delta("harness_runtime_ms",
                           "shadow=12ms reconstruction=15ms (diagnostic only)")
    report = _cmp(shadow, base, label="nonselected-delta",
                  extra_deltas=[delta])
    check(report.passed,
          "a non-selected diagnostic difference does NOT block (recorded-delta)")
    check(any(d.disposition == RECORDED_DELTA for d in report.divergences),
          "the diagnostic difference is recorded as a recorded-delta")
    check(not any(d.disposition == BLOCKER for d in report.divergences),
          "no blocker fired for the non-selected difference")
    # Fail-closed guard: a SELECTED field can NEVER be a recorded-delta.
    check_raises(lambda: recorded_delta("route_resolution_id", "x"),
                 ShadowEquivalenceError,
                 "recorded_delta REJECTS a selected field (never a delta)")


def test_unit_unclassified_fails_closed():
    print("[unit] any unclassified divergence => FAIL-CLOSED as blocker")
    # An extra event on the reconstruction side (a novel structural divergence)
    # must fail closed to a blocker, not slip through unclassified.
    shadow, base = _clean_pair()
    recon = [dict(o) for o in base]
    recon.append({
        "run_id": base[0]["run_id"], "sequence": 99,
        "event_type": "run_aborted", "emitted_at": "2026-07-01T09:99:99Z",
    })
    report = _cmp(shadow, recon, label="extra-event")
    check(not report.passed, "an extra reconstruction event FAILS closed")
    check(all(d.disposition in (BLOCKER, RECORDED_DELTA)
              for d in report.divergences),
          "every divergence is blocker or recorded-delta (never unclassified)")
    check(any(d.disposition == BLOCKER for d in report.divergences),
          "the extra event is classified as a blocker")
    # A malformed projection (a null optional, an extra non-selected key) is a
    # fail-closed error, never a silent pass.
    check_raises(
        lambda: normalize_reconstruction([{
            "run_id": "r", "sequence": 0, "event_type": "x",
            "emitted_at": "t", "dispatch_id": None}]),
        ShadowEquivalenceError,
        "null optional in reconstruction is rejected (never null-serialized)")
    check_raises(
        lambda: normalize_reconstruction([{
            "run_id": "r", "sequence": 0, "event_type": "x",
            "emitted_at": "t", "occurred_at": "t"}]),
        ShadowEquivalenceError,
        "reconstruction carrying source key occurred_at is rejected")
    check_raises(
        lambda: normalize_reconstruction([{
            "run_id": "r", "sequence": 0, "event_type": "x",
            "emitted_at": "t", "bogus": "y"}]),
        ShadowEquivalenceError,
        "reconstruction carrying a non-selected key is rejected")


# ==========================================================================
# 3. NEGATIVE NON-VACUITY TESTS (S5 §4.5 / §6 — the RP-3 Falsifier-B lesson).
#
# These are LOAD-BEARING: they prove the comparator CAN FAIL a known-divergent
# pair, and they REJECT the same-source / before==after controls as
# non-discharging (a passing same-source comparison proves nothing).
# ==========================================================================
def test_vacuity_known_divergent_sequence():
    print("[vacuity] known-divergent pair differing ONLY in `sequence` BLOCKS")
    fx = corpus.fixture(corpus.CLEAN_TERMINAL)
    _store, shadow = _seed_and_project(fx)
    recon = [dict(o) for o in fx["reconstruction_input"]]
    # Differ in EXACTLY ONE selected field: sequence on a middle event. Every
    # other field is held harmless.
    recon[2]["sequence"] = 42
    report = _cmp(shadow, recon, label="divergent-sequence")
    check(not report.passed,
          "pair differing only in sequence is BLOCKED")
    check(report.names_field("sequence"),
          "the report NAMES the field `sequence`")


def test_vacuity_known_divergent_route_resolution_id():
    print("[vacuity] known-divergent pair differing ONLY in "
          "`route_resolution_id` BLOCKS")
    # Use the dedicated live negative-control fixture: reconstruction differs in
    # exactly one selected field (route_resolution_id) on the route_resolved
    # event. The SHADOW side is the real projection over the clean store.
    fx = corpus.fixture(corpus.KNOWN_DIVERGENT_PAIR)
    _store, shadow = _seed_and_project(fx)
    report = _cmp(shadow, fx["reconstruction_input"],
                  label="divergent-route-resolution-id")
    check(not report.passed,
          "pair differing only in route_resolution_id is BLOCKED")
    check(report.names_field("route_resolution_id"),
          "the report NAMES the field `route_resolution_id`")
    # Confirm the divergence is the ONLY selected-field blocker (all metadata
    # held harmless): the sole blocker names route_resolution_id.
    named = {d.field for d in report.blockers}
    check(named == {"route_resolution_id"},
          "route_resolution_id is the SOLE differing selected field")


def test_vacuity_same_source_rejected_as_non_discharging():
    print("[vacuity] a same-source control is REJECTED as NON-DISCHARGING")
    # A same-source comparison: derive BOTH sides from the SAME shadow
    # projection. It will trivially pass — but a passing same-source comparison
    # PROVES NOTHING (S5 §4.5). The suite must FLAG reliance on it as
    # non-discharging, NOT treat the pass as a discharge.
    fx = corpus.fixture(corpus.CLEAN_TERMINAL)
    _store, shadow = _seed_and_project(fx)
    # Build the reconstruction side from the SAME source (the shadow projection),
    # not an independent input.
    same_source_recon = normalize_shadow(shadow)
    report = _cmp(shadow, same_source_recon,
                  label="same-source-control")
    # It passes (identical bytes) — but that pass is meaningless.
    same_source_passes = report.passed
    check(same_source_passes,
          "same-source comparison trivially passes (as expected)")
    # NON-DISCHARGING assertion: a same-source pass does NOT discharge SC-4. We
    # prove non-vacuity ONLY because the comparator ALSO blocks a genuinely
    # divergent pair over the SAME shadow. If it did not, the same-source pass
    # would be worthless.
    divergent = [dict(o) for o in same_source_recon]
    divergent[1]["route_resolution_id"] = "rr-INJECTED"
    divergent_report = _cmp(shadow, divergent,
                            label="same-source-divergent-probe")
    comparator_can_fail = not divergent_report.passed
    check(comparator_can_fail,
          "the comparator BLOCKS a divergent pair over the same shadow "
          "(proves the same-source pass is not vacuous)")
    # EXPLICITLY reject reliance on the same-source pass as a discharge: a
    # same-source pass is discharging ONLY IF the comparator cannot fail — which
    # we just disproved. So relying on the same-source pass alone is rejected.
    same_source_is_discharging = same_source_passes and not comparator_can_fail
    check(not same_source_is_discharging,
          "same-source pass is REJECTED as non-discharging (it is not a "
          "discharge because the comparator demonstrably CAN fail)")


def test_vacuity_before_equals_after_rejected():
    print("[vacuity] a before==after identical-input control is REJECTED as "
          "NON-DISCHARGING")
    # before==after: compare a projection to ITSELF (identical input, no
    # divergence). Trivially equal — but it discharges nothing (S5 §4.5).
    fx = corpus.fixture(corpus.CLEAN_TERMINAL)
    _store, shadow = _seed_and_project(fx)
    before = normalize_shadow(shadow)
    after = normalize_shadow(shadow)  # identical input
    check(canonical_bytes(before) == canonical_bytes(after),
          "before==after inputs are byte-identical (trivial equality)")
    report = _cmp(shadow, [dict(o) for o in after],
                  label="before-equals-after")
    trivial_pass = report.passed
    check(trivial_pass, "before==after trivially passes (as expected)")
    # NON-DISCHARGING: the same comparator must fail a real one-field mutation of
    # the SAME `after`. If it did not, the trivial pass would be vacuous.
    mutated = [dict(o) for o in after]
    mutated[0]["emitted_at"] = "2026-07-01T00:00:99Z"
    mutated_report = _cmp(shadow, mutated,
                          label="before-equals-after-mutated")
    can_fail = not mutated_report.passed
    check(can_fail,
          "the comparator fails a one-field mutation of the same input "
          "(before==after pass is not vacuous)")
    before_after_is_discharging = trivial_pass and not can_fail
    check(not before_after_is_discharging,
          "before==after pass is REJECTED as non-discharging")


def test_vacuity_comparator_fails_a_known_divergent_pair():
    print("[vacuity] the comparator is PROVEN to fail a known-divergent pair")
    # A direct proof the comparator can fail: two hand-built projections that
    # differ in one selected field. This is the anchor S5 §4.5 requires.
    a = [{"run_id": "r", "sequence": 0, "event_type": "attempt_started",
          "emitted_at": "t", "dispatch_id": "d", "attempt_id": "a"}]
    b = [{"run_id": "r", "sequence": 0, "event_type": "attempt_started",
          "emitted_at": "t", "dispatch_id": "d", "attempt_id": "a-DIFFERENT"}]
    # Feed `a` as if it were a shadow projection and `b` as reconstruction.
    report = _cmp(a, b, label="known-divergent-anchor")
    check(not report.passed, "known-divergent anchor pair BLOCKS")
    check(report.names_field("attempt_id"),
          "the anchor report names the differing field attempt_id")
    check(canonical_bytes(normalize_shadow(a)) !=
          canonical_bytes(normalize_reconstruction(b)),
          "the anchor pair's canonical bytes genuinely differ")


# ==========================================================================
# 3b. COVERAGE / HARNESS-OWNERSHIP / FAIL-CLOSED tests (pre-board findings).
# ==========================================================================
def test_route_resolution_id_exercised_on_passing_shadow():
    print("[coverage] route_resolution_id is exercised on the SHADOW side of a "
          "PASSING fixture (a silent drop would BLOCK it)")
    # BLOCKER-V2: at least one PASSING fixture must carry a route_resolved event
    # so route_resolution_id flows through the REAL shadow_projection on a green
    # case. The clean-terminal fixture now carries one. Prove (a) the real shadow
    # projection carries route_resolution_id, (b) the passing report is green,
    # and (c) a HYPOTHETICAL shadow_projection that DROPPED route_resolution_id
    # would BLOCK that passing fixture (optional-presence-mismatch).
    fx = corpus.fixture(corpus.CLEAN_TERMINAL)
    store, shadow = _seed_and_project(fx)
    carriers = [e for e in shadow if "route_resolution_id" in e]
    check(len(carriers) >= 1,
          "the clean-terminal shadow projection carries route_resolution_id "
          "(exercised on a passing fixture)")
    recovery = classify_run(store, fx["run_id"])
    green = compare_projections(
        shadow_projection=shadow,
        reconstruction_input=fx["reconstruction_input"],
        label="rr-coverage-green",
        recovery_states={fx["run_id"]: recovery})
    check(green.passed,
          "the clean-terminal fixture (now carrying route_resolved) still PASSES")
    check(green.names_field("route_resolution_id") is False,
          "no route_resolution_id blocker on the correct passing projection")
    # (c) Simulate a shadow_projection BUG that DROPPED route_resolution_id from
    # every event. The hand-authored golden still carries it, so the comparison
    # must BLOCK and NAME route_resolution_id (optional present on reconstruction
    # only). This is the exact silent-drop the coverage hole would have hidden.
    buggy_shadow = [
        {k: v for k, v in e.items() if k != "route_resolution_id"}
        for e in shadow]
    buggy = compare_projections(
        shadow_projection=buggy_shadow,
        reconstruction_input=fx["reconstruction_input"],
        label="rr-coverage-dropped",
        recovery_states={fx["run_id"]: recovery})
    check(not buggy.passed,
          "a shadow_projection that DROPPED route_resolution_id BLOCKS the "
          "passing fixture (the coverage hole is closed)")
    check(buggy.names_field("route_resolution_id"),
          "the block NAMES route_resolution_id (optional-presence-mismatch)")


def test_recovery_states_mandatory_fail_closed():
    print("[fail-closed] compare_projections requires recovery coverage for "
          "every compared run (None OR an uncovering map RAISES)")
    # BLOCKER/MAJOR-C1(a): recovery_states is MANDATORY. Omitting it (None) must
    # RAISE, never silently treat "no recovery info" as passable — otherwise a
    # byte-equal terminal-unrecoverable store would PASS and a partial store
    # would report partial=False.
    fx = corpus.fixture(corpus.CLEAN_TERMINAL)
    _store, shadow = _seed_and_project(fx)
    check_raises(
        lambda: compare_projections(
            shadow, fx["reconstruction_input"], label="no-recovery",
            recovery_states=None),
        ShadowEquivalenceError,
        "compare_projections(recovery_states=None) RAISES (fail-closed)")
    # BLOCKER/MAJOR-C1(a) RESIDUAL (PR #168 review): `{}` is falsy, so a bare
    # `if recovery_states:` would silently skip coverage. An EMPTY map must NOT be
    # accepted when the comparison names real runs, and a map that omits a
    # compared run must also RAISE — otherwise the `{}`/omission path bypasses the
    # terminal-unrecoverable blocker and the partial derivation for real runs.
    check_raises(
        lambda: compare_projections(
            shadow, fx["reconstruction_input"], label="empty-over-nonempty",
            recovery_states={}),
        ShadowEquivalenceError,
        "recovery_states={} over a NON-EMPTY projection RAISES (coverage, fail-closed)")
    check_raises(
        lambda: compare_projections(
            shadow, fx["reconstruction_input"], label="missing-run",
            recovery_states={"run.some-other": CLEAN_TERMINAL}),
        ShadowEquivalenceError,
        "recovery_states omitting a compared run RAISES (coverage, fail-closed)")
    # `{}` is permitted ONLY for a comparison that names no runs at all.
    empty_ok = compare_projections([], [], label="empty-empty", recovery_states={})
    check(empty_ok.passed,
          "recovery_states={} is permitted for an EMPTY comparison (no runs to classify)")
    # Regression: the `{}` bypass cannot slip a corrupt or partial store through.
    tu_fx = corpus.fixture(corpus.TERMINAL_UNRECOVERABLE)
    _tu_store, tu_shadow = _seed_and_project(tu_fx)
    check_raises(
        lambda: compare_projections(
            tu_shadow, tu_fx["reconstruction_input"], label="tu-empty",
            recovery_states={}),
        ShadowEquivalenceError,
        "terminal-unrecoverable via recovery_states={} RAISES (cannot bypass the blocker)")
    pt_fx = corpus.fixture(corpus.PARTIAL_STORE)
    _pt_store, pt_shadow = _seed_and_project(pt_fx)
    check_raises(
        lambda: compare_projections(
            pt_shadow, pt_fx["reconstruction_input"], label="partial-empty",
            recovery_states={}),
        ShadowEquivalenceError,
        "partial-store via recovery_states={} RAISES (cannot mask partial as complete)")


def test_compare_run_harness_owns_shadow_and_recovery():
    print("[harness-ownership] compare_run DERIVES the shadow side and the "
          "recovery class itself (S5 §4.2 strong posture)")
    # BLOCKER/MAJOR-C1(b): compare_run takes (store, run_id, reconstruction) and
    # calls the REAL shadow_projection + the REAL classify_run itself, so the
    # HARNESS — not the caller — owns both. Prove:
    #   * a clean store via compare_run PASSES;
    #   * a terminal-unrecoverable store via compare_run BLOCKS (the harness
    #     classified it itself — the caller never supplied a recovery class);
    #   * a partial store via compare_run reports partial=True (derived by the
    #     harness).
    clean_fx = corpus.fixture(corpus.CLEAN_TERMINAL)
    clean_store = corpus.seed_store(clean_fx["store_seed"], _store_factory)
    clean_report = compare_run(
        clean_store, clean_fx["run_id"], clean_fx["reconstruction_input"],
        label="compare_run-clean")
    check(clean_report.passed,
          "compare_run over a clean store PASSES (harness derived both sides)")
    check(clean_report.recovery_states.get(clean_fx["run_id"]) ==
          CLEAN_TERMINAL,
          "compare_run recorded the harness-derived recovery class (clean)")

    tu_fx = corpus.fixture(corpus.TERMINAL_UNRECOVERABLE)
    tu_store = corpus.seed_store(tu_fx["store_seed"], _store_factory)
    tu_report = compare_run(
        tu_store, tu_fx["run_id"], tu_fx["reconstruction_input"],
        label="compare_run-terminal-unrecoverable")
    check(tu_report.equal,
          "compare_run: the terminal-unrecoverable projections are byte-equal")
    check(not tu_report.passed,
          "compare_run BLOCKS a terminal-unrecoverable store — the HARNESS "
          "classified it itself (caller supplied NO recovery class)")
    check(tu_report.names_field("recovery_class"),
          "compare_run names recovery_class as the blocker")

    partial_fx = corpus.fixture(corpus.PARTIAL_STORE)
    partial_store = corpus.seed_store(partial_fx["store_seed"], _store_factory)
    partial_report = compare_run(
        partial_store, partial_fx["run_id"],
        partial_fx["reconstruction_input"], label="compare_run-partial")
    check(partial_report.partial,
          "compare_run reports partial=True for a partial store (harness "
          "derived the partial flag from the recovery class)")
    check(partial_report.passed,
          "compare_run: the partial store still PASSES as partial-state "
          "equivalence (partial != blocked)")


def test_retry_fallback_spine_mismatch_blocks():
    print("[spine] a mutated retry/fallback spine field (dispatch_id / "
          "attempt_id) BLOCKS and NAMES the field (S5 §4.2 spine rows)")
    # MINOR-C3: S5 §4.2 requires the retry/fallback rows to prove "missing or
    # mismatched spine fields block." Mutate dispatch_id and attempt_id on the
    # retry_scheduled event (and on the fallback_selected event) between shadow
    # and reconstruction, and assert the report BLOCKS + NAMES the field.
    for cls, chain_event in ((corpus.RETRY_CHAIN_SPINE, "retry_scheduled"),
                             (corpus.FALLBACK_CHAIN_SPINE, "fallback_selected")):
        fx = corpus.fixture(cls)
        _store, shadow = _seed_and_project(fx)
        for spine_field in ("dispatch_id", "attempt_id"):
            recon = [dict(o) for o in fx["reconstruction_input"]]
            target = None
            for o in recon:
                if o["event_type"] == chain_event:
                    target = o
                    break
            check(target is not None and spine_field in target,
                  f"{cls}: {chain_event} carries the spine field "
                  f"{spine_field!r} to mutate")
            target[spine_field] = str(target[spine_field]) + ".SPINE-MISMATCH"
            report = _cmp(shadow, recon, label=f"{cls}-{spine_field}-mismatch")
            check(not report.passed,
                  f"{cls}: a mismatched {spine_field!r} on {chain_event} BLOCKS")
            check(report.names_field(spine_field),
                  f"{cls}: the report NAMES the mismatched spine field "
                  f"{spine_field!r}")


def test_duplicate_ordering_slot_fails_closed_to_report():
    print("[fail-closed] a duplicate (run_id, sequence) ordering slot yields a "
          "BLOCKED report (not a traceback)")
    # MINOR-C4: a duplicate ordering slot is structural corruption. It must
    # produce a passed=False REPORT (kind=duplicate-ordering-slot, field=
    # sequence), consistent with the fail-closed report model — NOT abort the
    # comparator with a traceback.
    fx = corpus.fixture(corpus.CLEAN_TERMINAL)
    _store, shadow = _seed_and_project(fx)
    # Duplicate the ordering slot on the RECONSTRUCTION side: two events both at
    # sequence 0 for the same run_id.
    recon = [dict(o) for o in fx["reconstruction_input"]]
    dup = dict(recon[0])
    dup["event_type"] = "run_aborted"  # a distinct event at the SAME slot
    recon.append(dup)
    report = _cmp(shadow, recon, label="duplicate-ordering-slot")
    check(not report.passed,
          "a duplicate ordering slot yields a BLOCKED report (fail-closed)")
    check(any(d.kind == "duplicate-ordering-slot" and d.field == "sequence"
              and d.disposition == BLOCKER for d in report.divergences),
          "the report carries a duplicate-ordering-slot BLOCKER naming sequence")
    check(report.equal is False,
          "a duplicated ordering slot forces equal=False (not trusted equal)")
    # And the mirror: a duplicate on the SHADOW side is equally fail-closed.
    dshadow = [dict(o) for o in normalize_shadow(shadow)]
    sdup = dict(dshadow[0])
    sdup["event_type"] = "run_aborted"
    dshadow.append(sdup)
    report2 = _cmp(dshadow, fx["reconstruction_input"],
                   label="duplicate-ordering-slot-shadow")
    check(not report2.passed,
          "a duplicate ordering slot on the shadow side also BLOCKS (report)")


# ==========================================================================
# 4. REPORT-CONTENT ASSERTIONS (S5 §6 report block + §4.4 wall).
# ==========================================================================
_FORBIDDEN_REPORT_TOKENS = (
    "evidence_trust_tier", "evidencetrusttier", "trust_tier", "trusttier",
    "receipt", "strict_p3", "strictp3", "c5_approved", "c5-approved",
    "c5 approval", "c5approved", "trust-tier", "scheduling-authority-flip",
    "authoritative-flip",
)


def _report_text_has_forbidden(report):
    """Scan a report's full serialized surface (dict JSON + markdown) for any
    evidence/trust/C5-approval token. The scheduling-authority STATEMENT names
    'C5 is separately approved' and 'not a C5 approval' — that is the REQUIRED
    non-claim wording, so we scan only the divergence/label/notes surfaces plus
    assert the authority statement is the fixed non-claiming text."""
    blob = json.dumps({
        "label": report.label,
        "divergences": [d.as_dict() for d in report.divergences],
        "notes": report.notes,
        "recovery_states": report.recovery_states,
        "partial": report.partial,
        "equal": report.equal,
        "passed": report.passed,
    }).lower()
    for tok in _FORBIDDEN_REPORT_TOKENS:
        if tok in blob:
            return tok
    return None


def test_report_no_evidence_or_trust_or_c5():
    print("[report] no report field claims receipt evidence, trust-tier, or C5")
    for fx in corpus.all_fixtures():
        _store, _shadow, _recovery, report = _compare_fixture(fx)
        bad = _report_text_has_forbidden(report)
        check(bad is None,
              f"{fx['class']} report carries no evidence/trust/C5 token"
              + (f" (found {bad!r})" if bad else ""))
        # The report dict must have NO evidence_trust_tier / receipt / trust key.
        d = report.as_dict()
        check("evidence_trust_tier" not in d,
              f"{fx['class']} report dict has no evidence_trust_tier key")
        check("kind" in d and d["kind"] == "shadow-equivalence-comparison-report",
              f"{fx['class']} report is a plain comparison report (not a receipt)")
        check("receipt" not in json.dumps(d).lower(),
              f"{fx['class']} report is not receipt-inventory format")


def test_report_every_divergence_classified():
    print("[report] every divergence is classified blocker or recorded-delta")
    # Build a report that contains BOTH a blocker and a recorded-delta so the
    # assertion is meaningful.
    fx = corpus.fixture(corpus.KNOWN_DIVERGENT_PAIR)
    _store, shadow = _seed_and_project(fx)
    delta = recorded_delta("fixture_label", "a diagnostic label difference")
    report = _cmp(shadow, fx["reconstruction_input"],
                  label="mixed", extra_deltas=[delta])
    check(len(report.divergences) >= 2,
          "report carries both a blocker and a recorded-delta")
    check(all(d.disposition in (BLOCKER, RECORDED_DELTA)
              for d in report.divergences),
          "every divergence is blocker or recorded-delta (never unclassified)")
    check(len(report.blockers) >= 1, "at least one blocker is present")
    check(len(report.recorded_deltas) >= 1,
          "at least one recorded-delta is present")


def test_report_names_reconstruction_scheduling_authoritative():
    print("[report] reconstruction named scheduling-authoritative until C4 + "
          "separate C5")
    fx = corpus.fixture(corpus.CLEAN_TERMINAL)
    _store, _shadow, _recovery, report = _compare_fixture(fx)
    stmt = report.scheduling_authority.lower()
    check(stmt == SCHEDULING_AUTHORITY_STATEMENT.lower(),
          "report carries the fixed scheduling-authority statement")
    check("reconstruction remains scheduling-authoritative" in stmt,
          "statement names reconstruction as scheduling-authoritative")
    check("c4 passes" in stmt and "c5 is separately approved" in stmt,
          "statement conditions authority on C4 pass AND separate C5 approval")
    check("not a c5 approval" in stmt,
          "statement explicitly disclaims being a C5 approval")
    # And it must appear in the markdown rendering too (a reviewer reads it).
    md = report.to_markdown().lower()
    check("scheduling authority:" in md,
          "markdown report names the scheduling authority")


def test_report_partial_named():
    print("[report] a partial store is NAMED partial (never identical to "
          "complete)")
    partial_fx = corpus.fixture(corpus.PARTIAL_STORE)
    _s, _sh, _rc, partial_report = _compare_fixture(partial_fx)
    check(partial_report.partial,
          "partial-store report is marked partial")
    check("partial: true" in partial_report.to_markdown().lower(),
          "partial-store markdown names it partial")
    # A complete store must NOT be marked partial (no-silent-green analogue).
    clean_fx = corpus.fixture(corpus.CLEAN_TERMINAL)
    _s2, _sh2, _rc2, clean_report = _compare_fixture(clean_fx)
    check(not clean_report.partial,
          "clean-terminal report is NOT marked partial")
    check(partial_report.partial != clean_report.partial,
          "partial and complete reports have different partial disposition")


def test_partial_is_derived_by_the_harness():
    print("[report] partial is DERIVED by the harness from the recovery class "
          "(a forgetful caller cannot mislabel it complete)")
    # LOAD-BEARING (S5 §4.2 partial-store row): the harness must not be able to
    # render a partial store identical to a complete one. Prove the derivation
    # is the HARNESS's, not the caller's: seed a partial store, take the real
    # shadow projection, and call the comparator (a) with NO partial flag and
    # (b) with an explicit partial=False. In BOTH cases the report must still be
    # partial, because the recovery class (recoverable-open) drives it.
    partial_fx = corpus.fixture(corpus.PARTIAL_STORE)
    store, shadow = _seed_and_project(partial_fx)
    recovery = classify_run(store, partial_fx["run_id"])
    check(recovery == RECOVERABLE_OPEN,
          "partial-store fixture classifies recoverable-open (partial class)")

    # (a) NO partial flag supplied — the harness DERIVES partial from recovery.
    report_derived = compare_projections(
        shadow_projection=shadow,
        reconstruction_input=partial_fx["reconstruction_input"],
        label="partial-derived",
        recovery_states={partial_fx["run_id"]: recovery})
    check(report_derived.partial,
          "harness DERIVES partial from the recovery class (no caller flag)")

    # (b) Caller LIES that the store is complete (partial=False). The harness
    # must OVERRIDE that with the recovery-derived partial (fail-safe against an
    # under-claiming caller) so a partial store cannot look complete.
    report_forgetful = compare_projections(
        shadow_projection=shadow,
        reconstruction_input=partial_fx["reconstruction_input"],
        label="partial-forgetful-caller",
        partial=False,
        recovery_states={partial_fx["run_id"]: recovery})
    check(report_forgetful.partial,
          "an explicit partial=False CANNOT mask a recovery-derived partial "
          "store as complete (S5 §4.2)")

    # And a genuinely complete store stays complete under the SAME derivation
    # (the derivation is not a constant-True: it discriminates).
    clean_fx = corpus.fixture(corpus.CLEAN_TERMINAL)
    clean_store, clean_shadow = _seed_and_project(clean_fx)
    clean_recovery = classify_run(clean_store, clean_fx["run_id"])
    clean_report = compare_projections(
        shadow_projection=clean_shadow,
        reconstruction_input=clean_fx["reconstruction_input"],
        label="complete-not-partial",
        recovery_states={clean_fx["run_id"]: clean_recovery})
    check(not clean_report.partial,
          "a complete (clean-terminal) store is NOT derived partial")


# ==========================================================================
# 5. SC-2 WALL — read-only over both sources (S5 §4.4).
# ==========================================================================
def test_wall_read_only():
    print("[wall] the harness is read-only over both sources (no mutation)")
    fx = corpus.fixture(corpus.CLEAN_TERMINAL)
    store = corpus.seed_store(fx["store_seed"], _store_factory)
    before = store.shadow_projection(fx["run_id"])
    before_events = store.events(fx["run_id"])
    recon_before = json.dumps(fx["reconstruction_input"], sort_keys=True)
    # Run the comparator.
    report = _cmp(
        before, fx["reconstruction_input"], label="wall")
    after = store.shadow_projection(fx["run_id"])
    after_events = store.events(fx["run_id"])
    recon_after = json.dumps(fx["reconstruction_input"], sort_keys=True)
    check(before == after,
          "shadow projection is unchanged after comparison (store not mutated)")
    check(before_events == after_events,
          "run_event_log is unchanged after comparison (no append)")
    check(recon_before == recon_after,
          "reconstruction-input is unchanged after comparison (not mutated)")
    check(report.passed, "the clean fixture still passes (sanity)")


# ==========================================================================
# main
# ==========================================================================
def main():
    print("=" * 72)
    print("v2 Wave-4 C4 (SC-4) shadow-equivalence — test suite")
    print("=" * 72)

    test_corpus_rows_present()
    test_recovery_class_coverage()
    test_matching_fixtures_pass()
    test_recovery_class_blocker_is_the_harness_and_discriminates()

    test_unit_key_order_passes()
    test_unit_each_selected_field_fails()
    test_unit_optional_present_one_side_fails()
    test_unit_nonselected_diff_is_recorded_delta()
    test_unit_unclassified_fails_closed()

    test_vacuity_known_divergent_sequence()
    test_vacuity_known_divergent_route_resolution_id()
    test_vacuity_same_source_rejected_as_non_discharging()
    test_vacuity_before_equals_after_rejected()
    test_vacuity_comparator_fails_a_known_divergent_pair()

    test_route_resolution_id_exercised_on_passing_shadow()
    test_recovery_states_mandatory_fail_closed()
    test_compare_run_harness_owns_shadow_and_recovery()
    test_retry_fallback_spine_mismatch_blocks()
    test_duplicate_ordering_slot_fails_closed_to_report()

    test_report_no_evidence_or_trust_or_c5()
    test_report_every_divergence_classified()
    test_report_names_reconstruction_scheduling_authoritative()
    test_report_partial_named()
    test_partial_is_derived_by_the_harness()

    test_wall_read_only()

    print("-" * 72)
    if FAILURES:
        print(f"RESULT: FAIL ({len(FAILURES)} check(s) failed)")
        for f in FAILURES:
            print(f"  - {f}")
        return 1
    print("RESULT: PASS (all checks green)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
