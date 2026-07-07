"""shadow_equivalence.py — v2 Wave-4 C4 (SC-4) shadow-equivalence comparator.

WHAT THIS IS
------------
The C4 comparison harness LIBRARY. It proves the phrase `shadow ==
reconstructed` for one run (or a batch of runs) is a FALSIFIABLE gate, under the
exact reading frozen by S5 (docs/v2/specs/v2-wave4-sc4-shadow-equivalence-
protocol-spec.md).

`==` means **FIELD-EQUAL OVER A CANONICAL PROJECTION** (S5 §4.1). NOT byte-equal
over raw serialized outputs (too brittle: object-key order, whitespace, report
labels). NOT verdict-equal-as-sufficient (necessary for the v2 invariant but
insufficient for scheduling state — two runs can both accept while disagreeing
about attempt order, fallback path, dispatch spine, or route-resolution
identity; S5 §4.1 rationale, OQ-3).

THE TWO SIDES (S5 §4.1)
-----------------------
For each run the harness obtains two projections of the SAME selected field
subset:

  * SHADOW side — the real read-only `run_state_store.shadow_projection(run_id)`
    over a committed store seeded from the fixture's store-seed. The shadow side
    is NEVER hand-retyped: it flows through the frozen projection so the
    `occurred_at` -> `emitted_at` rename, absent-optional omission, and
    sequence ordering are all EXERCISED, not assumed.
  * RECONSTRUCTION side — the fixture's INDEPENDENT reconstruction-input (the
    "artifact view"), passed through `normalize_reconstruction()` in this
    module. The normalizer maps it into the same event-object shape and emits
    the key `emitted_at` (NEVER `occurred_at`).

COMPARED FIELD SUBSET (S5 §4.1)
-------------------------------
Per event: `run_id`, `sequence`, `event_type`, `emitted_at` (all REQUIRED),
plus `dispatch_id`, `attempt_id`, `route_resolution_id` (OPTIONAL). An optional
field is OMITTED when absent — never serialized as `null`. Optional rule: "if
present on EITHER side, it must be present with the SAME value on BOTH sides".

CANONICALIZATION (S5 §4.1 / L1 §4.1 JCS idiom, RE-IMPLEMENTED here)
-------------------------------------------------------------------
Each side's array is sorted by `(run_id, sequence)`, then serialized to
RFC-8785 / JCS canonical UTF-8 bytes:
    json.dumps(obj, sort_keys=True, separators=(",", ":"),
               ensure_ascii=False).encode("utf-8")
— sorted object keys at every level, no insignificant whitespace, no BOM, no
trailing newline. `sequence` is the ONLY integer; there are no floats, so JCS
number canonicalization is not exercised. Equality holds IFF the two canonical
byte strings are identical. No raw delimiter concatenation is used anywhere; the
only auxiliary (non-JSON) preimage — the per-side sort key — is a tuple of typed
Python values, never a delimiter-joined string (S5 §4.1 injectivity).

SC-2 WALL (S5 §4.4)
-------------------
This module is an OBSERVER. It never appends to `run_event_log`, mutates
`route_resolutions`, rewrites receipts, creates receipt evidence, or raises
`evidence_trust_tier`. Its only output is a plain `ComparisonReport` — NOT in
receipt-inventory format and carrying NO `evidence_trust_tier` field. The report
names reconstruction as scheduling-authoritative until C4 passes AND a separate
C5 approval exists; it NEVER claims C5 approval or trust-tier promotion.

RECOVERY OWNERSHIP (S5 §4.2). The recovery class is NOT a projection field, but
S5 §4.2 gives it two harness-level dispositions the COMPARATOR itself must
produce: terminal-unrecoverable -> BLOCKER, recoverable-* -> partial. There are
two entry points, differing in WHO produces the shadow side and the recovery
class:

  * `compare_projections(...)` — the low-level comparator. The caller passes the
    already-taken shadow projection AND the per-run recovery class in.
    `recovery_states` is MANDATORY here (fail-closed): a caller that omits it
    would let a byte-equal terminal-unrecoverable store PASS and a partial store
    report partial=False, exactly the "forgetful caller" S5 §4.2 says the harness
    must defend against. Omitting it RAISES `ShadowEquivalenceError`.
  * `compare_run(store, run_id, reconstruction_input, ...)` — the harness-owned
    end-to-end entry. It derives the shadow side by calling the REAL
    `store.shadow_projection(run_id)` and the recovery class by calling the REAL
    `run_state_recovery.classify_run(store, run_id)` ITSELF, then delegates to
    `compare_projections`. This is the strong S5 §4.2 posture: the HARNESS — not
    the caller — owns both the shadow production and the recovery
    classification, so no caller can forget either.

STDLIB ONLY for the core (json). `compare_run` imports `run_state_recovery`
READ-ONLY (a `classify_*` call is a pure read over the store's public read
surface — no write path, no engine mutation); the module otherwise never mounts
an engine write path and never shells to a provider — pure local computation.
"""

import json
from collections.abc import Mapping


# --------------------------------------------------------------------------
# The frozen selected field subset (S5 §4.1). REQUIRED fields must be present
# on both sides; OPTIONAL fields are omitted when absent and, when present on
# either side, must be present with the same value on both.
# --------------------------------------------------------------------------
REQUIRED_FIELDS = ("run_id", "sequence", "event_type", "emitted_at")
OPTIONAL_FIELDS = ("dispatch_id", "attempt_id", "route_resolution_id")
SELECTED_FIELDS = REQUIRED_FIELDS + OPTIONAL_FIELDS

# Divergence dispositions (S5 §4.3). `unclassified` is never emitted as a final
# disposition: it FAILS CLOSED to `blocker` (S5 §4.3, OQ-4).
BLOCKER = "blocker"
RECORDED_DELTA = "recorded-delta"
UNCLASSIFIED = "unclassified"

# --------------------------------------------------------------------------
# S1 recovery-class -> SC-4 disposition mapping (S5 §4.2). The recovery class
# is NOT a projection field, but S5 §4.2 gives it TWO harness-level dispositions
# the COMPARATOR itself must produce (not the caller, not the test):
#
#   * `terminal-unrecoverable` (structural corruption / S1 internal
#     inconsistency) -> the harness MUST classify the case as a BLOCKER; it
#     "cannot be recorded-delta" (S5 §4.2 terminal-unrecoverable row, §4.3).
#     Byte-equality does NOT rescue it: a corrupt store cannot pass SC-4 even
#     when both sides encode the same corrupt history.
#   * `recoverable-open` / `recoverable-interrupted-attempt` (a structurally
#     valid but operationally incomplete store) -> the store is PARTIAL, and
#     "cannot look identical to a complete store" (S5 §4.2 partial-store row).
#     The harness DERIVES `partial` from this class so a forgetful caller (or a
#     future C4 slice that omits the flag) can never mislabel a partial store as
#     complete.
#
# The recovery-class strings are mirrored here as module constants (matching the
# frozen S1 `run_state_recovery` enum) so the comparator names them symbolically
# and never hard-codes a bare string. This module does NOT import
# run_state_recovery to classify — the caller passes the already-computed
# per-run recovery class in; the comparator maps it to the S5 §4.2 disposition.
# --------------------------------------------------------------------------
RC_CLEAN_TERMINAL = "clean-terminal"
RC_RECOVERABLE_OPEN = "recoverable-open"
RC_RECOVERABLE_INTERRUPTED_ATTEMPT = "recoverable-interrupted-attempt"
RC_TERMINAL_UNRECOVERABLE = "terminal-unrecoverable"

# The frozen S1 recovery enum (all four values). A recovery class outside this
# set is itself a corruption signal and FAILS CLOSED to a blocker below.
RECOVERY_CLASSES = frozenset({
    RC_CLEAN_TERMINAL,
    RC_RECOVERABLE_OPEN,
    RC_RECOVERABLE_INTERRUPTED_ATTEMPT,
    RC_TERMINAL_UNRECOVERABLE,
})

# Recovery classes that make the store PARTIAL (S5 §4.2 partial-store row). The
# mid-cancel window folds into `recoverable-open` in S1, so it is covered here.
_PARTIAL_RECOVERY_CLASSES = frozenset({
    RC_RECOVERABLE_OPEN,
    RC_RECOVERABLE_INTERRUPTED_ATTEMPT,
})

# The scheduling-authority statement the report always carries (S5 §4.4). It is
# fixed text: reconstruction stays authoritative until BOTH C4 pass and a
# separate C5 approval. The harness never sets this to any "C5-approved" value.
SCHEDULING_AUTHORITY_STATEMENT = (
    "reconstruction remains scheduling-authoritative until C4 passes Board E "
    "under this protocol AND C5 is separately approved; this report is a "
    "precondition check only and is not a C5 approval"
)


class ShadowEquivalenceError(Exception):
    """Raised on a malformed comparator input (fail-closed; a caller decides
    disposition — the library never bare-exits)."""


class _DuplicateOrderingSlot(Exception):
    """Internal signal: a projection array has two events at the SAME
    (run_id, sequence) ordering slot. Caught inside `compare_projections` and
    turned into a `duplicate-ordering-slot` BLOCKER divergence so the corrupt
    input yields a passed=False REPORT (the fail-closed report model) rather than
    aborting the comparator with a traceback. Carries the offending key + side."""

    def __init__(self, key, side):
        self.key = key
        self.side = side
        super().__init__(
            f"duplicate (run_id, sequence) key {key!r} in the {side} projection "
            f"array (ordering slot claimed twice)")


def _type_name(value):
    return type(value).__name__


def _require_str(value, label):
    if not isinstance(value, str):
        raise ShadowEquivalenceError(
            f"{label} must be a str, got {value!r} ({_type_name(value)})")


def _validate_projection_array(projection, side):
    if not isinstance(projection, list):
        raise ShadowEquivalenceError(
            f"{side} projection must be a list of event objects")
    for i, event in enumerate(projection):
        _validate_event_shape(event, f"{side} projection event #{i}")


def _validate_recovery_states(recovery_states):
    if not isinstance(recovery_states, Mapping):
        raise ShadowEquivalenceError(
            "recovery_states must be a mapping of {run_id: recovery_class}, "
            f"got {_type_name(recovery_states)}")
    for run_id, recovery_class in recovery_states.items():
        _require_str(run_id, "recovery_states key")
        _require_str(recovery_class,
                     f"recovery_states[{run_id!r}] value")


def _validate_extra_deltas(extra_deltas):
    if extra_deltas is None:
        return ()
    if not isinstance(extra_deltas, (list, tuple)):
        raise ShadowEquivalenceError(
            "extra_deltas must be a list/tuple of recorded-delta Divergence "
            f"entries, got {_type_name(extra_deltas)}")
    out = []
    for i, delta in enumerate(extra_deltas):
        if type(delta) is not Divergence:
            raise ShadowEquivalenceError(
                f"extra_deltas[{i}] must be a Divergence, got "
                f"{_type_name(delta)}")
        if delta.disposition != RECORDED_DELTA:
            raise ShadowEquivalenceError(
                "extra_deltas may carry only recorded-delta divergences; a "
                "blocker must arise from the projection comparison, not be "
                "injected as a caller-supplied delta")
        if delta.field in SELECTED_FIELDS:
            raise ShadowEquivalenceError(
                f"extra_deltas[{i}] names selected field {delta.field!r}; a "
                "selected-field difference is ALWAYS a blocker and can never "
                "be a recorded-delta (S5 §4.3)")
        out.append(delta)
    return tuple(out)


def _require_callable_attr(obj, attr, label):
    try:
        value = getattr(obj, attr)
    except Exception as exc:  # noqa: BLE001 - fail-closed on descriptor bugs.
        raise ShadowEquivalenceError(
            f"{label} must expose callable {attr}(...); reading the attribute "
            f"failed with {_type_name(exc)}: {exc}") from exc
    if not callable(value):
        raise ShadowEquivalenceError(
            f"{label} must expose callable {attr}(...), got "
            f"{_type_name(value)}")
    return value


def _validate_compare_run_store(store):
    if store is None:
        raise ShadowEquivalenceError(
            "compare_run store must expose the read-only run-state store "
            "surface, got None")
    shadow_projection = _require_callable_attr(
        store, "shadow_projection", "compare_run store")
    _require_callable_attr(store, "events", "compare_run store")
    _require_callable_attr(store, "read_only_query", "compare_run store")
    return shadow_projection


# ==========================================================================
# Divergence — one classified difference between the two projections.
# ==========================================================================
class Divergence:
    """One observed divergence with EXACTLY ONE disposition (S5 §4.3).

    `field` names the selected field for a selected-field mismatch / optional
    presence divergence, or the out-of-projection key for a recorded-delta.
    `disposition` is BLOCKER or RECORDED_DELTA — `unclassified` is never a final
    value (it fails closed to BLOCKER in `classify`).
    """

    __slots__ = ("kind", "disposition", "field", "detail")

    def __init__(self, kind, disposition, field=None, detail=""):
        if disposition not in (BLOCKER, RECORDED_DELTA):
            # Fail closed: any non-explicit disposition is a blocker (S5 §4.3).
            disposition = BLOCKER
        self.kind = kind
        self.disposition = disposition
        self.field = field
        self.detail = detail

    def as_dict(self):
        d = {"kind": self.kind, "disposition": self.disposition}
        if self.field is not None:
            d["field"] = self.field
        if self.detail:
            d["detail"] = self.detail
        return d

    def __repr__(self):
        return (f"Divergence(kind={self.kind!r}, "
                f"disposition={self.disposition!r}, field={self.field!r})")


# ==========================================================================
# ComparisonReport — the ONLY output. A plain report object (S5 §4.4). It is
# NOT a receipt, carries NO evidence_trust_tier, and never claims C5 approval.
# ==========================================================================
class ComparisonReport:
    """The C4 comparison report for one comparison (one run, or a batch).

    Fields:
      * `equal` — the canonical-bytes equality result (necessary, not the whole
        gate — a blocker below overrides a bare `equal=True`).
      * `passed` — the SC-4 disposition: True iff `equal` AND there is no
        blocker divergence. A blocker forces `passed=False` even when the
        canonical bytes happen to match (defense-in-depth: a comparator that
        "passed" a known-divergent pair is itself a blocker).
      * `divergences` — every observed divergence, each BLOCKER or
        RECORDED_DELTA (never unclassified: unclassified fails closed to
        blocker).
      * `partial` — True iff the report names this comparison as partial
        (S5 §4.2 partial-store row).
      * `recovery_states` — {run_id: recovery_state} the harness recorded for
        the compared runs. The recovery class is out of the FIELD projection,
        but S5 §4.2 gives it two HARNESS dispositions the comparator produces
        from it: a `terminal-unrecoverable` (or unrecognized) class forces a
        BLOCKER (`recovery-class-blocker`), and a `recoverable-open` /
        `recoverable-interrupted-attempt` class DERIVES `partial`. The remaining
        recovery information is diagnostic.
      * `scheduling_authority` — the fixed SCHEDULING_AUTHORITY_STATEMENT.

    WALL (S5 §4.4): there is deliberately NO `evidence_trust_tier`,
    `receipt`, `trust`, or `c5_approved` field on this object; a consumer that
    inspects `as_dict()` finds no evidence/trust/authority-flip surface.
    """

    __slots__ = ("label", "equal", "divergences", "partial",
                 "recovery_states", "scheduling_authority", "notes")

    def __init__(self, label=""):
        self.label = label
        self.equal = None
        self.divergences = []
        self.partial = False
        self.recovery_states = {}
        self.scheduling_authority = SCHEDULING_AUTHORITY_STATEMENT
        self.notes = []

    # ---- disposition ----------------------------------------------------
    @property
    def blockers(self):
        return [d for d in self.divergences if d.disposition == BLOCKER]

    @property
    def recorded_deltas(self):
        return [d for d in self.divergences if d.disposition == RECORDED_DELTA]

    @property
    def passed(self):
        """SC-4 pass iff canonical bytes are equal AND no blocker fired. A
        blocker overrides `equal=True` (verdict/equality subordinate to the
        blocker set — S5 §4.4)."""
        return bool(self.equal) and not self.blockers

    def names_field(self, field):
        """True iff SOME blocker divergence names `field` (used by the vacuity
        tests: a known-divergent pair must have the report NAME the differing
        selected field — S5 §4.5)."""
        return any(d.field == field for d in self.blockers)

    # ---- serialization (report only; NO evidence/trust surface) ---------
    def as_dict(self):
        return {
            "label": self.label,
            "kind": "shadow-equivalence-comparison-report",
            "equal": self.equal,
            "passed": self.passed,
            "partial": self.partial,
            "divergences": [d.as_dict() for d in self.divergences],
            "recovery_states": dict(self.recovery_states),
            "scheduling_authority": self.scheduling_authority,
            "notes": list(self.notes),
        }

    def to_markdown(self):
        """Render the report as plain markdown (NOT receipt-inventory format).
        Deterministic; carries no evidence/trust wording."""
        lines = [f"# Shadow-equivalence comparison report: {self.label}", ""]
        lines.append(f"- result: {'PASS' if self.passed else 'BLOCKED'}")
        lines.append(f"- canonical-bytes equal: {self.equal}")
        lines.append(f"- partial: {self.partial}")
        if self.recovery_states:
            rs = ", ".join(f"{k}={v}" for k, v in
                           sorted(self.recovery_states.items()))
            lines.append(f"- recovery states: {rs}")
        lines.append(f"- scheduling authority: {self.scheduling_authority}")
        if self.divergences:
            lines.append("")
            lines.append("## divergences")
            for d in self.divergences:
                fld = f" field=`{d.field}`" if d.field else ""
                dt = f" — {d.detail}" if d.detail else ""
                lines.append(f"- [{d.disposition}] {d.kind}{fld}{dt}")
        for n in self.notes:
            lines.append(f"- note: {n}")
        return "\n".join(lines) + "\n"


# ==========================================================================
# Projection normalization + canonicalization.
# ==========================================================================
def _validate_event_shape(event, side):
    """Reject a malformed projection event (fail-closed). Every REQUIRED field
    must be present; no field outside the selected subset may appear; `sequence`
    must be a real int (not bool); every other selected field must be a string;
    optionals must be non-null when present."""
    if not isinstance(event, dict):
        raise ShadowEquivalenceError(
            f"{side} projection event must be an object, got "
            f"{type(event).__name__}")
    extra = set(event) - set(SELECTED_FIELDS)
    if extra:
        raise ShadowEquivalenceError(
            f"{side} projection event carries non-selected key(s) "
            f"{sorted(extra)!r}: only {list(SELECTED_FIELDS)!r} are permitted "
            f"(the projection object holds ONLY selected fields — S5 §4.1)")
    for req in REQUIRED_FIELDS:
        if req not in event:
            raise ShadowEquivalenceError(
                f"{side} projection event missing required field {req!r}")
    _require_str(event["run_id"], f"{side} projection `run_id`")
    _require_str(event["event_type"], f"{side} projection `event_type`")
    _require_str(event["emitted_at"], f"{side} projection `emitted_at`")
    seq = event["sequence"]
    if isinstance(seq, bool) or not isinstance(seq, int):
        raise ShadowEquivalenceError(
            f"{side} projection `sequence` must be a real int, got {seq!r} "
            f"({type(seq).__name__}); sequence is the only integer field")
    for opt in OPTIONAL_FIELDS:
        if opt in event and event[opt] is None:
            raise ShadowEquivalenceError(
                f"{side} projection optional {opt!r} is present as null; an "
                f"absent optional must be OMITTED, never serialized as null "
                f"(S5 §4.1)")
        if opt in event:
            _require_str(event[opt], f"{side} projection optional {opt!r}")


def _project_selected(event, side):
    """Return a NEW object containing ONLY the selected fields present on
    `event`, with absent optionals omitted (never null). Validates shape first.

    This is the injective projection preimage builder: required fields as-is,
    optionals included only when present and non-null.
    """
    _validate_event_shape(event, side)
    obj = {}
    for req in REQUIRED_FIELDS:
        obj[req] = event[req]
    for opt in OPTIONAL_FIELDS:
        if opt in event:  # already asserted non-null above
            obj[opt] = event[opt]
    return obj


def normalize_reconstruction(reconstruction_input):
    """Normalize a fixture's INDEPENDENT reconstruction-input (the artifact
    view) into the selected-field projection shape (S5 §4.1).

    The reconstruction-input is a list of event objects authored independently
    of the store. Each event MUST express its timestamp under the key
    `emitted_at` (the projection key), NEVER `occurred_at` (the source key): the
    reconstruction side is the ARTIFACT projection, so it speaks the projection
    vocabulary directly. A reconstruction event carrying `occurred_at` is a
    normalizer contract error (fail-closed) — it would silently drop the
    timestamp and mask a real divergence.

    Returns a list of selected-field objects (absent optionals omitted).
    """
    if not isinstance(reconstruction_input, list):
        raise ShadowEquivalenceError(
            "reconstruction-input must be a list of event objects")
    out = []
    for i, ev in enumerate(reconstruction_input):
        if not isinstance(ev, dict):
            raise ShadowEquivalenceError(
                f"reconstruction event #{i} must be an object")
        if "occurred_at" in ev:
            raise ShadowEquivalenceError(
                f"reconstruction event #{i} carries source key 'occurred_at'; "
                f"the reconstruction side must emit the PROJECTION key "
                f"'emitted_at' (never 'occurred_at' — S5 §4.1)")
        out.append(_project_selected(ev, side="reconstruction"))
    return out


def normalize_shadow(shadow_projection):
    """Normalize the REAL `shadow_projection(run_id)` output into the selected-
    field projection shape. The shadow helper already emits `emitted_at` and
    already omits absent optionals; this pass VALIDATES that invariant and
    strips to exactly the selected subset (defense-in-depth). A shadow event
    carrying `occurred_at` would mean the frozen projection changed shape — a
    fail-closed error, not a silent pass."""
    if not isinstance(shadow_projection, list):
        raise ShadowEquivalenceError(
            "shadow projection must be a list of event objects")
    out = []
    for i, ev in enumerate(shadow_projection):
        if isinstance(ev, dict) and "occurred_at" in ev:
            raise ShadowEquivalenceError(
                f"shadow projection event #{i} carries source key "
                f"'occurred_at'; the frozen shadow_projection must emit "
                f"'emitted_at' (S5 §4.1 / SC-6)")
        out.append(_project_selected(ev, side="shadow"))
    return out


def _sort_key(obj):
    """Canonical array order (S5 §4.1): sort by (run_id, sequence). This is a
    TYPED tuple of Python values — NOT a delimiter-joined string — so it cannot
    alias across runs the way a `run_id + ":" + sequence` string could. `run_id`
    is included even for a single-run comparison so the preimage stays stable
    if Board E later batches runs (S5 §4.1)."""
    return (obj["run_id"], obj["sequence"])


def canonical_bytes(projection):
    """Return the RFC-8785 / JCS canonical UTF-8 preimage bytes for a projection
    array (S5 §4.1), RE-IMPLEMENTING the L1 §4.1 idiom:

        json.dumps(sorted-array, sort_keys=True, separators=(",", ":"),
                   ensure_ascii=False).encode("utf-8")

    The array is sorted by (run_id, sequence) BEFORE serialization; object keys
    are sorted recursively by `sort_keys=True`; compact separators remove
    insignificant whitespace; `ensure_ascii=False` keeps canonical UTF-8 bytes
    (no \\uXXXX escaping). No BOM, no trailing newline. `sequence` is the only
    integer; there are no floats. No raw delimiter concatenation is used.

    NOTE (Unicode): this reuses the frozen L1 §4.1 JCS idiom, which does not
    apply RFC-8785 §3.2.2 NFC string normalization. All projection strings today
    are ASCII (`run_id`/`event_type` are lowercase-token shaped, timestamps are
    ISO-8601 `...Z`), so NFC is not exercised. If non-ASCII identifiers are ever
    admitted into the projection, add an `unicodedata.normalize("NFC", ...)` pass
    before serialization so two NFC-equivalent strings cannot compare unequal.
    """
    _validate_projection_array(projection, "canonical")
    ordered = sorted(projection, key=_sort_key)
    text = json.dumps(
        ordered,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return text.encode("utf-8")


# ==========================================================================
# Divergence classification (S5 §4.3).
# ==========================================================================
def _index_by_key(projection, side):
    """Index a projection array by its (run_id, sequence) key. A duplicate key
    is itself corruption (two events claiming the same ordering slot); it raises
    the INTERNAL `_DuplicateOrderingSlot` signal, which `compare_projections`
    catches and turns into a fail-closed `duplicate-ordering-slot` BLOCKER (a
    passed=False report, not a traceback)."""
    idx = {}
    for obj in projection:
        key = _sort_key(obj)
        if key in idx:
            raise _DuplicateOrderingSlot(key, side)
        idx[key] = obj
    return idx


def classify_divergences(shadow, reconstruction):
    """Compare the two selected-field projections event-by-event and return a
    list of `Divergence` objects (S5 §4.3). EVERY difference over the selected
    field subset — a value mismatch, a missing/extra event, or an optional
    present on only one side — is a BLOCKER. There are no unclassified
    selected-field differences: an undefined case fails closed to blocker.

    A `recorded-delta` is NEVER produced here, because both inputs have ALREADY
    been projected to the selected subset (out-of-projection metadata is dropped
    before this point). Recorded-deltas are attached separately by the caller
    for genuinely out-of-projection observations (S5 §4.3).
    """
    _validate_projection_array(shadow, "shadow")
    _validate_projection_array(reconstruction, "reconstruction")
    divergences = []
    shadow_idx = _index_by_key(shadow, side="shadow")
    recon_idx = _index_by_key(reconstruction, side="reconstruction")

    # PHASE 1 — events that align at the SAME (run_id, sequence) key. Compare
    # every selected field pairwise.
    matched_keys = set(shadow_idx) & set(recon_idx)
    for key in sorted(matched_keys):
        divergences.extend(_compare_event_pair(shadow_idx[key], recon_idx[key]))

    # PHASE 2 — leftover events present on exactly one side. Before declaring a
    # bare missing/extra event, try to PAIR leftovers by `sequence` alone: a
    # pure `run_id` divergence (same sequence, different run_id) otherwise splits
    # into a missing + extra pair and would never NAME `run_id` (a compared
    # selected field, S5 §4.1). Pairing by sequence lets the field comparator
    # attribute the divergence to `run_id` (or whatever selected fields differ).
    shadow_left = {k: v for k, v in shadow_idx.items() if k not in matched_keys}
    recon_left = {k: v for k, v in recon_idx.items() if k not in matched_keys}

    # Index the reconstruction leftovers by `sequence` (a sequence may repeat
    # across runs only in a batch; the value lists hold each candidate).
    recon_by_seq = {}
    for k, v in sorted(recon_left.items()):
        recon_by_seq.setdefault(v["sequence"], []).append((k, v))

    for k in sorted(shadow_left):
        s_ev = shadow_left[k]
        seq = s_ev["sequence"]
        candidates = recon_by_seq.get(seq)
        if candidates:
            # Pair with the first reconstruction leftover at this sequence and
            # report the (run_id / field) divergence(s) that separated them.
            rk, r_ev = candidates.pop(0)
            del recon_left[rk]
            divergences.extend(_compare_event_pair(s_ev, r_ev))
        else:
            divergences.append(Divergence(
                kind="missing-event",
                disposition=BLOCKER,
                field="sequence",
                detail=(f"event ({s_ev['run_id']!r}, seq {seq}) present on the "
                        f"shadow side only (no reconstruction event at that "
                        f"sequence)")))

    # Any reconstruction leftovers with no shadow counterpart at all are extra.
    for rk in sorted(recon_left):
        r_ev = recon_left[rk]
        divergences.append(Divergence(
            kind="extra-event",
            disposition=BLOCKER,
            field="sequence",
            detail=(f"event ({r_ev['run_id']!r}, seq {r_ev['sequence']}) "
                    f"present on the reconstruction side only (no shadow event "
                    f"at that sequence)")))
    return divergences


def _compare_event_pair(s_ev, r_ev):
    """Compare two selected-field events pairwise and return the list of
    selected-field / optional-presence divergences (all BLOCKER). Used for both
    same-key matches and sequence-paired leftovers so a `run_id` divergence is
    always NAMED `run_id` (S5 §4.1)."""
    divergences = []
    seq = s_ev.get("sequence")
    for req in REQUIRED_FIELDS:
        if s_ev.get(req) != r_ev.get(req):
            divergences.append(Divergence(
                kind="selected-field-mismatch",
                disposition=BLOCKER,
                field=req,
                detail=(f"at seq {seq}: shadow {s_ev.get(req)!r} != "
                        f"reconstruction {r_ev.get(req)!r}")))
    for opt in OPTIONAL_FIELDS:
        in_s = opt in s_ev
        in_r = opt in r_ev
        if in_s != in_r:
            present, absent = ("shadow", "reconstruction") if in_s \
                else ("reconstruction", "shadow")
            divergences.append(Divergence(
                kind="optional-presence-mismatch",
                disposition=BLOCKER,
                field=opt,
                detail=(f"at seq {seq}: optional {opt!r} present on {present} "
                        f"only (absent on {absent}); if present on either side "
                        f"it must be present with the same value on both "
                        f"(S5 §4.1)")))
        elif in_s and in_r and s_ev[opt] != r_ev[opt]:
            divergences.append(Divergence(
                kind="selected-field-mismatch",
                disposition=BLOCKER,
                field=opt,
                detail=(f"at seq {seq}: shadow {s_ev[opt]!r} != "
                        f"reconstruction {r_ev[opt]!r}")))
    return divergences


# ==========================================================================
# Recorded-delta helper — for genuinely OUT-OF-PROJECTION observations only
# (S5 §4.3). A recorded-delta must NEVER carry a selected field.
# ==========================================================================
def recorded_delta(field, detail=""):
    """Build a recorded-delta divergence for an out-of-projection observation
    (runtime, file path, fixture label, key-order that canonicalizes
    identically, diagnostic prose, duration). Fail-closed: if `field` is a
    SELECTED field, this raises — a selected-field difference can NEVER be a
    recorded-delta (S5 §4.3)."""
    if field in SELECTED_FIELDS:
        raise ShadowEquivalenceError(
            f"{field!r} is a SELECTED projection field; a selected-field "
            f"difference is ALWAYS a blocker and can never be a recorded-delta "
            f"(S5 §4.3)")
    return Divergence(kind="out-of-projection-delta",
                      disposition=RECORDED_DELTA, field=field, detail=detail)


# ==========================================================================
# Recovery-class disposition (S5 §4.2). Maps a per-run S1 recovery class to the
# two harness-level dispositions the COMPARATOR itself must produce: the
# terminal-unrecoverable blocker and the partial flag. Produced by the code
# under test — never by the caller and never by the test scaffold.
# ==========================================================================
def recovery_class_blocker(run_id, recovery_class):
    """Return a BLOCKER `Divergence` iff `recovery_class` is
    `terminal-unrecoverable` OR is not a recognized frozen S1 recovery enum
    value; otherwise return None.

    S5 §4.2 (terminal-unrecoverable row): "Harness must classify the case as
    blocker; it cannot be recorded-delta." The recovery class is out of the
    field projection, so byte-equality does NOT rescue a corrupt store — the
    harness emits an EXPLICIT blocker (`kind='recovery-class-blocker'`,
    `field='recovery_class'`) so `report.passed` is False regardless of
    canonical-byte equality.

    Fail-closed: any recovery class the harness does not recognize (an unknown
    5th value) is ALSO a blocker — a store the classifier cannot place is not a
    store SC-4 may pass (S5 §4.3 fail-closed default).
    """
    _require_str(run_id, "run_id")
    if not isinstance(recovery_class, str):
        return Divergence(
            kind="recovery-class-blocker",
            disposition=BLOCKER,
            field="recovery_class",
            detail=(f"run {run_id!r} carries a non-string recovery class "
                    f"{recovery_class!r} ({_type_name(recovery_class)}); "
                    "fail-closed to blocker (S5 §4.2/§4.3)"))

    if recovery_class == RC_TERMINAL_UNRECOVERABLE:
        return Divergence(
            kind="recovery-class-blocker",
            disposition=BLOCKER,
            field="recovery_class",
            detail=(f"run {run_id!r} classifies terminal-unrecoverable "
                    f"(structural corruption / S1 internal inconsistency); a "
                    f"terminal-unrecoverable store cannot pass SC-4 and cannot "
                    f"be a recorded-delta (S5 §4.2)"))
    if recovery_class not in RECOVERY_CLASSES:
        # An unrecognized recovery class is corruption the harness cannot place:
        # fail closed to a blocker rather than treat it as passable.
        return Divergence(
            kind="recovery-class-blocker",
            disposition=BLOCKER,
            field="recovery_class",
            detail=(f"run {run_id!r} carries an unrecognized recovery class "
                    f"{recovery_class!r} (not a frozen S1 enum value); "
                    f"fail-closed to blocker (S5 §4.2/§4.3)"))
    return None


def _derive_partial(recovery_states):
    """Derive the partial flag from the per-run recovery classes (S5 §4.2
    partial-store row). A store is PARTIAL iff ANY compared run classifies
    `recoverable-open` or `recoverable-interrupted-attempt` (the mid-cancel
    window folds into `recoverable-open` in S1). Deriving it inside the harness
    means a partial store "cannot look identical to a complete store" even if
    the caller forgets to pass a partial flag."""
    if not recovery_states:
        return False
    return any(rc in _PARTIAL_RECOVERY_CLASSES
               for rc in recovery_states.values())


# ==========================================================================
# The comparator entry point.
# ==========================================================================
def compare_projections(shadow_projection, reconstruction_input, label="",
                        partial=None, recovery_states=None,
                        extra_deltas=None):
    """Compare a SHADOW projection (the real `shadow_projection(run_id)` output)
    against a reconstruction-input, and return a `ComparisonReport`.

    `recovery_states` is MANDATORY (`{run_id: recovery_class}`; fail-closed). If
    it is None, OR if it omits a recovery class for any run present on either
    projection, the comparator RAISES `ShadowEquivalenceError` — it NEVER treats
    "no recovery info" as passable, because a byte-equal terminal-unrecoverable
    (corrupt) store would then PASS SC-4 and a partial store would report
    partial=False (the "forgetful caller" S5 §4.2 says the harness must defend
    against). An empty mapping is accepted ONLY for a comparison that names no
    runs. The harness-owned `compare_run(...)` derives this itself; a direct
    caller of `compare_projections` must supply it explicitly.

    This is the falsifiable SC-4 gate for one comparison. It:
      1. normalizes both sides to the selected-field projection shape (the
         reconstruction side must emit `emitted_at`, never `occurred_at`);
      2. computes each side's JCS canonical bytes over the (run_id, sequence)-
         ordered array and records `equal = (bytes match)`;
      3. classifies EVERY selected-field divergence as a blocker (S5 §4.3);
      4. maps the per-run recovery class to its S5 §4.2 harness disposition:
         a `terminal-unrecoverable` (or unrecognized) recovery class appends a
         BLOCKER so a corrupt store CANNOT pass SC-4 even when the projections
         are byte-equal; and `recoverable-open` /
         `recoverable-interrupted-attempt` DERIVE the partial flag so a partial
         store cannot look identical to a complete one;
      5. attaches any caller-supplied out-of-projection recorded-deltas;
      6. returns a report whose `passed` is True IFF the bytes are equal AND no
         blocker fired.

    RECOVERY-CLASS DISPOSITION (S5 §4.2). `recovery_states` is
    `{run_id: recovery_class}` for the compared runs. The comparator — NOT the
    caller and NOT the test — produces the two §4.2 harness dispositions from it:

      * terminal-unrecoverable -> a BLOCKER divergence (kind
        `recovery-class-blocker`, field `recovery_class`). Byte-equality does
        not rescue it: the corrupt store fails SC-4 regardless (S5 §4.2:
        "Harness must classify the case as blocker; it cannot be
        recorded-delta").
      * recoverable-open / recoverable-interrupted-attempt -> `partial` is
        DERIVED True (S5 §4.2 partial-store row: a partial store "cannot look
        identical to a complete store").

    `partial` argument: leave it None (default) to DERIVE the partial flag from
    the recovery classes inside the harness (the safe default — a forgetful
    caller cannot mislabel a partial store as complete). Passing an explicit
    bool OVERRIDES the derivation but can only ever ADD partial-ness: if the
    recovery classes say partial, the report stays partial even if the caller
    passed `partial=False` (fail-safe against an under-claiming caller). The
    recovery-class blocker fires independently of this flag.

    `extra_deltas` are out-of-projection recorded-deltas and never affect
    `passed`. Read-only throughout — no argument is mutated, no store is
    written.
    """
    # FAIL-CLOSED (S5 §4.2): recovery_states is MANDATORY. `None` means the
    # caller supplied no recovery info — the harness MUST NOT treat that as
    # passable (a byte-equal terminal-unrecoverable store would otherwise PASS
    # and a partial store would report partial=False).
    if recovery_states is None:
        raise ShadowEquivalenceError(
            "recovery_states is MANDATORY (fail-closed, S5 §4.2): pass "
            "{run_id: recovery_class} for every compared run so a "
            "terminal-unrecoverable store cannot pass and a partial store "
            "cannot look complete. Use compare_run(...) to have the harness "
            "derive it from the store itself.")
    _validate_recovery_states(recovery_states)
    validated_extra_deltas = _validate_extra_deltas(extra_deltas)

    report = ComparisonReport(label=label)

    shadow = normalize_shadow(shadow_projection)
    reconstruction = normalize_reconstruction(reconstruction_input)

    # FAIL-CLOSED coverage (S5 §4.2): EVERY run present on either projection MUST
    # carry a recovery class. An EMPTY `recovery_states` is permitted ONLY when
    # the comparison names no runs — otherwise a caller could pass `{}` and
    # bypass the terminal-unrecoverable blocker and the partial derivation for
    # real runs. `{}` is falsy, so a bare `if recovery_states:` would silently
    # skip coverage; enforce it explicitly and RAISE (matching the `None`
    # contract) — a missing recovery class is a caller-contract violation, not an
    # equivalence result.
    compared_run_ids = ({ev["run_id"] for ev in shadow}
                        | {ev["run_id"] for ev in reconstruction})
    missing_recovery = compared_run_ids - set(recovery_states or {})
    if missing_recovery:
        raise ShadowEquivalenceError(
            "recovery_states is MANDATORY for every compared run (fail-closed, "
            "S5 §4.2): no recovery class for run(s) %r. An empty mapping is "
            "permitted only when the comparison names no runs. Use "
            "compare_run(...) to derive it from the store."
            % sorted(missing_recovery))

    if recovery_states:
        report.recovery_states = dict(recovery_states)

    # Derive the partial flag from the recovery classes (S5 §4.2 partial-store
    # row). A caller-supplied bool can only ADD partial-ness, never mask a
    # recovery-derived partial store as complete: the report is partial iff the
    # caller asked for partial OR the recovery classes make it partial.
    derived_partial = _derive_partial(report.recovery_states)
    report.partial = bool(partial) or derived_partial

    shadow_bytes = canonical_bytes(shadow)
    recon_bytes = canonical_bytes(reconstruction)
    report.equal = (shadow_bytes == recon_bytes)

    # A duplicate (run_id, sequence) ordering slot on either side is corruption.
    # Fail CLOSED to a `duplicate-ordering-slot` BLOCKER (a passed=False report),
    # not a traceback: the corrupt input yields a report consistent with the
    # fail-closed report model. `equal` is forced False too, since a projection
    # with a duplicated ordering slot cannot be trusted as equivalent.
    try:
        report.divergences.extend(classify_divergences(shadow, reconstruction))
    except _DuplicateOrderingSlot as dup:
        report.equal = False
        report.divergences.append(Divergence(
            kind="duplicate-ordering-slot",
            disposition=BLOCKER,
            field="sequence",
            detail=(f"the {dup.side} projection has two events at the same "
                    f"(run_id, sequence) ordering slot {dup.key!r}; a duplicated "
                    f"ordering slot is structural corruption and fails closed to "
                    f"a blocker (S5 §4.3)")))

    # S5 §4.2 recovery-class disposition (produced by the code under test): a
    # terminal-unrecoverable (or unrecognized) recovery class is a BLOCKER,
    # independent of byte-equality. This is what makes the corrupt store FAIL
    # SC-4 through the harness itself — not through a test scaffold.
    for run_id, recovery_class in sorted(report.recovery_states.items()):
        rc_block = recovery_class_blocker(run_id, recovery_class)
        if rc_block is not None:
            report.divergences.append(rc_block)

    # Defense-in-depth (S5 §4.3 / §4.5): if the canonical bytes DIFFER but the
    # field classifier found no blocker, that is itself an unclassified
    # divergence — fail closed to a blocker so a comparator can never "pass" a
    # byte-divergent pair through an unclassified gap.
    if not report.equal and not report.blockers:
        report.divergences.append(Divergence(
            kind="unclassified-byte-divergence",
            disposition=BLOCKER,  # fail-closed
            field=None,
            detail=("canonical bytes differ but no selected-field divergence "
                    "was classified; fail-closed to blocker (S5 §4.3 OQ-4)")))

    # Symmetric defense: if the bytes are EQUAL yet a blocker somehow fired,
    # `passed` already returns False (blocker overrides equal). A comparator
    # that "passed" a known-divergent pair is thereby a blocker, never a pass.

    for delta in validated_extra_deltas:
        report.divergences.append(delta)

    return report


# ==========================================================================
# Harness-owned end-to-end entry (S5 §4.2 strong posture). The HARNESS — not the
# caller — produces BOTH the shadow projection and the recovery classification.
# ==========================================================================
def compare_run(store, run_id, reconstruction_input, label="",
                extra_deltas=None):
    """Compare one run END-TO-END with the HARNESS owning both derived inputs.

    Unlike `compare_projections` (where the caller passes the shadow projection
    and the recovery class IN), `compare_run` DERIVES both itself:

      * the SHADOW side by calling the REAL `store.shadow_projection(run_id)`;
      * the recovery class by calling the REAL
        `run_state_recovery.classify_run(store, run_id)`.

    It then delegates to `compare_projections` with those derived values. This is
    the strong S5 §4.2 posture: a caller cannot forget the recovery class (which
    would let a byte-equal terminal-unrecoverable store PASS) and cannot
    hand-retype the shadow side (which would defeat the exercised
    occurred_at->emitted_at rename / optional omission / ordering). `label`
    defaults to the run id.

    The `run_state_recovery` import is READ-ONLY: `classify_run` is a pure read
    over the store's public read surface (S1 §4.4), so importing it here adds NO
    write path and keeps the SC-2 wall intact.

    Returns a `ComparisonReport` (never a receipt; no trust/evidence surface).
    """
    _require_str(run_id, "compare_run run_id")
    shadow_projection = _validate_compare_run_store(store)

    from run_state_recovery import classify_run  # read-only classification

    shadow = shadow_projection(run_id)
    recovery = classify_run(store, run_id)
    return compare_projections(
        shadow_projection=shadow,
        reconstruction_input=reconstruction_input,
        label=(label or run_id),
        recovery_states={run_id: recovery},
        extra_deltas=extra_deltas)
