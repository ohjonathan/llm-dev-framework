"""route_resolver.py — v2 Wave 3 (V2-RP-3) route-resolution FSM slice.

THREE SEPARATE MECHANISMS (proposal §6.5) — deliberately NOT merged.
============================================================================
This module ships the first two of the three distinct mechanisms the proposal
names; the third (the A/B/C/D/E lifecycle VSM) lives elsewhere and this module
NEVER reaches into it.

  1. THE ROUTE RESOLVER — a DETERMINISTIC PURE FUNCTION, not a long-lived FSM
     (proposal §6.5.1). `resolve_routes(route_plan, catalog, policy, *, now)`
     maps `(route_plan + live catalog + policy) -> ordered candidate routes`,
     evaluated PER DISPATCH. Re-running it with the same inputs yields the same
     ordering (`resolve_routes` holds no state between calls). Switching models
     is just re-running it / advancing to the next candidate — never mutating a
     prior decision.

  2. THE DISPATCH-ATTEMPT STATE MACHINE (proposal §6.5.2). Every attempt is
     TERMINAL: it walks `selected -> submitted -> running` and ends in exactly
     one of `succeeded | failed | cancelled`. There is NO `retrying` state and
     NO re-submission of the same attempt. A retry / fallback mints a NEW
     `attempt_id` with its OWN immutable `route_resolution` (S2 §4.1; L1 §2).

  3. THE LIFECYCLE VSM — owned elsewhere. This module has NO import of, and NO
     write path to, the lifecycle layer. The interface is ONE-DIRECTIONAL: the
     lifecycle CONSUMES an immutable `route_resolution`; it never owns route
     configuration (proposal §6.5; addendum §10). The resolver verifier
     (scripts/verify-route-resolver.py) proves the lifecycle layer has no write
     path to `route_resolutions` with a fail-closed negative fixture, NOT by
     convention.

Merging any two of these three is a `spec-defect` (proposal §6.5 "deliberately
NOT merged").

WHAT ELSE THIS MODULE OWNS (S2 + S3, quoting the frozen specs)
--------------------------------------------------------------
  * S2 §4.1 — the five first-shipping failure policies expressed over the FROZEN
    L1 event vocabulary (NO new event types): hard-fail, timeout,
    retry-same-family, fallback-within-boundary, certifying-fallback.
  * S2 §4.1 writer-side dispatch-chain spine rule — a chain-participating
    `retry_scheduled` / `fallback_selected` MUST carry both `dispatch_id` and
    `attempt_id` (writer-side tightening; NOT a frozen-schema change).
  * S2 §4.2 — watchdog: `estimated_duration` is advisory operator-local input,
    NOT a run-state field; a timeout is `attempt_failed(reason=timeout)`.
  * S2 §4.4 — the certifying-fallback flow: HALT-first, three ordered elements
    (operator_decision BEFORE the replacement attempt on the SAME dispatch_id
    spine; re-issued operator-owned board plan; trust re-derived from the new
    attempt's OWN lineage via route_trust.py). Banked receipts are UNTOUCHED.
  * S2 §4.5 — Q10 resolver-side: a stale / fingerprint-drifted capability
    profile TIGHTENS the recommendation ceiling to a conservative default; it
    does NOT make the route unselectable. Unselectable is reserved for a genuine
    hard block (family/provider harness-blocked -> v1.8).
  * S3 §4.5 — the config->snapshot copy-step (AC-CP-1..4): copy the APPLIED
    (post-Layer-2-clamp) execution_risk into route_resolutions.execution_policy,
    one-shot + one-directional, EXACTLY the five keys, no tier key, preimage
    exactly as L1 §4.1.

SC-2 / SC-9 (proposal §13)
--------------------------
The resolver READS trust via route_trust.derive_route_trust_tier(...); it NEVER
widens it (SC-2). Identity is looked up from the typed registry tuple, never
parsed from a model-id string (SC-9).

STDLIB ONLY plus a READ-ONLY import of the framework's own route_trust,
run_state_store (for the frozen §4.1 content-address), and verify-route-profile
(for the frozen Layer-2 clamp). This module imports NOTHING it mutates.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


# ==========================================================================
# READ-ONLY framework-lib imports (F32 pattern). We CALL these; we never mutate
# them. route_trust.py and the frozen schemas are consumed as-is.
# ==========================================================================
_LIB = Path(__file__).resolve().parent
_SCRIPTS = _LIB.parent

# The frozen framework libs we consume (run_state_store, route_trust,
# verify-route-profile) `from route_redaction import ...` relative to _lib being
# on sys.path. Put _lib on the path so those bare imports resolve — we add ONLY
# the framework's own _lib, never an adopter/caller directory.
if str(_LIB) not in sys.path:
    sys.path.insert(0, str(_LIB))


def _load_lib(name, path):
    if not path.is_file():
        raise SystemExit(
            f"route_resolver: framework module missing: {path} "
            f"— refusing to import from elsewhere")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


_route_trust = _load_lib(
    "_llmdev_rp3_route_trust", _LIB / "route_trust.py")
_run_state_store = _load_lib(
    "_llmdev_rp3_run_state_store", _LIB / "run_state_store.py")
# The frozen Layer-2 semantic clamp (S3 §4.3) and the conservative-route
# predicate live in verify-route-profile.py. We reuse them verbatim so the
# APPLIED policy the copy-step banks matches exactly what the profile verifier
# would accept — no second, drifting clamp.
_verify_route_profile = _load_lib(
    "_llmdev_rp3_verify_route_profile", _SCRIPTS / "verify-route-profile.py")


# ==========================================================================
# Execution-risk vocabulary (S3 §4.1 / §4.2) — the FIVE keys, byte-identical
# between the config block and the run record. Ordering guidance and the
# conservative-default floor.
# ==========================================================================
EXECUTION_RISK_KEYS = (
    "workspace_access",
    "network_access",
    "shell_permissions",
    "secret_path_access",
    "sandbox_policy",
)

# The conservative recommendation-ceiling floor for Q10 (S2 §4.5): a
# stale/drifted profile TIGHTENS the recommendation ceiling to this least-
# privilege default. It is a RECOMMENDATION ceiling, never an
# evidence_trust_tier clamp, and it never makes the route unselectable.
CONSERVATIVE_CEILING = {
    "workspace_access": "read-only",
    "network_access": "provider-egress",
    "shell_permissions": "none",
    "secret_path_access": "none",
    "sandbox_policy": "local-sandbox",
}

# ==========================================================================
# S2 §4.4 certifying-fallback APPROVAL vocabulary (default-deny).
# The §4.4 gate is an OPERATOR-APPROVAL release, NOT an "any decision text"
# release: certification is RETAINED only when the governing operator_decision
# GENUINELY APPROVES the cross-boundary fallback. We adopt a conservative
# DEFAULT-DENY predicate: only an explicit approval token retains certification;
# every other decision — a denial (`deny-*`), `halt`, `reject`, `abort`, or any
# unrecognized free text — leaves the halt UNRELEASED (gate not-ok). This closes
# the CF class where any non-empty `decision` string was read as approval
# (§11.1: visibility/decision-presence alone never keeps certification).
#
# The canonical approval decision named by frozen §4.4 is
# `approve-cross-family-fallback`; we allowlist that plus the boundary-general
# sibling (`approve-cross-boundary-fallback`, since a crossing may be
# family/provider/trust). The predicate is the SOLE authority; a token not on
# this list is DENIED by default.
CERTIFYING_FALLBACK_APPROVAL_DECISIONS = frozenset({
    "approve-cross-family-fallback",
    "approve-cross-boundary-fallback",
})


def is_certifying_fallback_approval(decision):
    """Default-deny approval predicate for the §4.4 certifying-fallback gate.

    Returns True ONLY for an explicit approval token that genuinely approves the
    cross-boundary fallback. A denial (`deny-*`), `halt`, `reject`, empty/absent
    text, or any unrecognized decision returns False — the halt stays unreleased
    and certification is NOT retained. Matching is exact against the
    CERTIFYING_FALLBACK_APPROVAL_DECISIONS allowlist (case-insensitive on the
    token, whitespace-trimmed); we deliberately do NOT accept an arbitrary
    `approve-*` prefix so a typo'd or adjacent token cannot smuggle approval.
    """
    if not isinstance(decision, str):
        return False
    return decision.strip().lower() in CERTIFYING_FALLBACK_APPROVAL_DECISIONS


# Enum orderings (least -> most privilege) used ONLY to compute the tighter of
# {config value, conservative ceiling} for the Q10 recommendation ceiling. These
# mirror manifest/route-profile.schema.yaml `definitions.execution_risk` enums.
_ENUM_ORDER = {
    "workspace_access": ("none", "read-only", "scoped-write", "full-write"),
    "network_access": ("none", "provider-egress", "public-egress", "unrestricted"),
    "shell_permissions": ("none", "read-only", "sandboxed", "unrestricted"),
    "secret_path_access": ("none", "env-refs-only", "secret-store-refs"),
    "sandbox_policy": ("none", "local-sandbox", "external-cli-sandbox", "host-default"),
}


class ResolverHalt(Exception):
    """The resolver HALTED and refuses to auto-select a replacement (S2 §4.4).

    Raised when a certifying attempt's failure would cross a family / provider /
    trust boundary. The halt is released ONLY by a recorded operator_decision on
    the SAME dispatch_id spine, sequence-before the replacement attempt. This is
    NOT an error-exit: callers catch it and convene the operator flow.
    """

    def __init__(self, message, *, dispatch_id=None, crossed=None):
        super().__init__(message)
        self.dispatch_id = dispatch_id
        self.crossed = crossed or ()


class SpecDefect(Exception):
    """A frozen-spec contradiction was hit at runtime (halt, do not improvise).

    Example: an attempt to reuse a terminal attempt_id, or to merge the resolver
    with the lifecycle VSM. The caller surfaces this as a spec-defect halt.
    """


# ==========================================================================
# MECHANISM 1 — the route resolver: a DETERMINISTIC PURE FUNCTION (§6.5.1).
# ==========================================================================

def _identity_from_registry(candidate):
    """SC-9: read the typed identity tuple from the registry-provided candidate.

    Identity is looked up from the typed registry tuple, NEVER parsed from a
    model-id string. `candidate` is the registry row (already looked up by the
    caller); we take its typed fields as given and never split model_id.
    """
    if not isinstance(candidate, dict):
        raise SpecDefect("route candidate must be a typed registry object (SC-9)")
    missing = [
        f for f in ("route_id", "family", "serving_provider",
                    "execution_cli", "wire_protocol", "model_id")
        if not candidate.get(f)
    ]
    if missing:
        raise SpecDefect(
            f"route candidate missing typed registry field(s) {missing!r}: "
            f"identity is looked up from the registry tuple, never parsed from "
            f"a model-id string (SC-9)")
    return {
        "route_id": candidate["route_id"],
        "family": candidate["family"],
        "serving_provider": candidate["serving_provider"],
        "execution_cli": candidate["execution_cli"],
        "wire_protocol": candidate["wire_protocol"],
        "model_id": candidate["model_id"],
    }


def _harness_blocked(candidate, policy):
    """A genuine hard block (S2 §4.3 / §4.5): the candidate's family or provider
    is harness-blocked -> v1.8 provider-limited mode. Only THIS makes a route
    UNSELECTABLE (a stale profile never does — that is Q10, below)."""
    blocked_families = set(policy.get("harness_blocked_families") or ())
    blocked_providers = set(policy.get("harness_blocked_providers") or ())
    return (
        candidate.get("family") in blocked_families
        or candidate.get("serving_provider") in blocked_providers
    )


def resolve_routes(route_plan, catalog, policy, *, now, capability_cache=None):
    """DETERMINISTIC PURE FUNCTION (proposal §6.5.1): return the ordered list of
    eligible candidate routes for THIS dispatch.

    Signature is exactly `route_plan + live catalog + policy -> ordered
    candidate routes`. It is evaluated per dispatch and holds NO state between
    calls: identical inputs yield an identical ordering. This is NOT an FSM.

    Each returned candidate is annotated with:
      * `evidence_trust_tier` — READ from route_trust.derive_route_trust_tier(...)
        (SC-2: read, never widen);
      * `recommendation_ceiling` — the Q10-tightened execution-risk ceiling
        (S2 §4.5): if the candidate's capability profile is a cache MISS
        (stale / fingerprint-drifted), the ceiling is tightened to the
        conservative default; the route stays SELECTABLE. A hard block
        (harness-blocked family/provider) is the ONLY thing that drops a
        candidate from the ordered list (-> v1.8, §4.3).

    `route_plan` is the per-deliverable ordered candidate list for this
    role/phase; `catalog` maps route_id -> the live registry row (typed
    identity + execution_risk config); `policy` carries harness-block sets and
    the active failure_policy boundaries. `capability_cache` is the frozen
    Wave-2 CapabilityCache (read-only); when absent, every profile is treated as
    a MISS (conservative), never a hard block.
    """
    ordered = []
    for route_id in route_plan.get("route_order") or ():
        registry_row = (catalog or {}).get(route_id)
        if registry_row is None:
            # A route named in the plan but absent from the live catalog is not
            # selectable this dispatch (nothing to dispatch to); deterministic
            # skip, not a halt.
            continue
        if _harness_blocked(registry_row, policy):
            # Genuine hard block -> v1.8 provider-limited mode (§4.3). This is
            # the ONLY unselectable condition; a stale profile is NOT this.
            continue
        identity = _identity_from_registry(registry_row)
        tier = _route_trust.derive_route_trust_tier(
            family=identity["family"],
            execution_cli=identity["execution_cli"],
            serving_provider=identity["serving_provider"],
            wire_protocol=identity["wire_protocol"],
            router_substrate=registry_row.get("router_substrate"),
        )
        ceiling, ceiling_reason = _q10_recommendation_ceiling(
            registry_row, policy, now=now, capability_cache=capability_cache)
        ordered.append({
            "route_id": identity["route_id"],
            "identity": identity,
            "execution_risk": dict(registry_row.get("execution_risk") or {}),
            "evidence_trust_tier": tier,
            "recommendation_ceiling": ceiling,
            "recommendation_ceiling_reason": ceiling_reason,
        })
    return ordered


def _tighter(field, a, b):
    """Return the least-privilege (tighter) of two enum values for `field`."""
    order = _ENUM_ORDER[field]
    ia = order.index(a) if a in order else len(order)
    ib = order.index(b) if b in order else len(order)
    return a if ia <= ib else b


def _q10_recommendation_ceiling(registry_row, policy, *, now, capability_cache):
    """S2 §4.5 — resolver-side Q10.

    A stale / fingerprint-drifted capability profile (a capability_cache.lookup
    MISS) TIGHTENS the recommendation ceiling to the conservative default; it
    does NOT make the route unselectable (that is reserved for a genuine hard
    block, handled in resolve_routes). Composes with the FROZEN Wave-2 cache-side
    read-time invalidation: the cache reports the MISS; this function CONSUMES
    it. When the profile is fresh, the ceiling is the config's declared
    execution_risk (no tightening).

    Returns (ceiling_dict, reason_string).
    """
    config = dict(registry_row.get("execution_risk") or {})
    route_key = registry_row.get("route_key")
    fresh = False
    if capability_cache is not None and route_key is not None:
        try:
            hit = capability_cache.lookup(route_key, now=now)
        except Exception:
            hit = None
        fresh = hit is not None
    if fresh:
        # Fresh profile: the ceiling is the config's own declared execution_risk.
        return dict(config), "fresh-profile"
    # Cache MISS (stale / drifted / no cache): TIGHTEN to the conservative floor.
    # Selectable still — this is a recommendation ceiling, not a selectability
    # gate and not an evidence_trust_tier clamp.
    ceiling = {}
    for field in EXECUTION_RISK_KEYS:
        cfg_val = config.get(field, CONSERVATIVE_CEILING[field])
        ceiling[field] = _tighter(field, cfg_val, CONSERVATIVE_CEILING[field])
    return ceiling, "stale-profile-conservative-ceiling"


# ==========================================================================
# S3 §11.9 / AC-CP-2 execution-risk wall — RECURSIVE forbidden-key backstop.
# The frozen five-key vocabulary is the ONLY thing an execution_policy run record
# may carry. `additionalProperties:false` on the frozen schema pre-empts a
# TOP-LEVEL rogue key, but the resolver's OUTPUT boundary (build_execution_policy
# + mint_route_resolution) must ALSO reject any forbidden receipt/run-state/tier
# key nested at ANY depth of the execution_policy object — the run-record hasher
# (run_state_store.compute_route_resolution_sha256) only mirrors
# additionalProperties:false at the TOP level of the route_resolution and does
# NOT recurse into execution_policy, so a nested `evidence_trust_tier` (or
# `route_resolution` / `run_event_log` / `capability_score` / `receipt(s)`) would
# otherwise be accepted and hashed (D5-BLK-01). We REUSE the frozen
# verify-route-profile `walk` + `FORBIDDEN_KEYS` recursion verbatim — the same
# forbidden-key set the profile verifier enforces — so there is no second,
# drifting wall.
# ==========================================================================

def _assert_no_forbidden_state(obj, where):
    """Recursively reject any forbidden receipt/run-state/tier key at ANY depth of
    `obj` (S3 §11.9 / AC-CP-2). Reuses the FROZEN verify-route-profile
    `walk(...)` recursion + `FORBIDDEN_KEYS` set — the exact forbidden-key
    vocabulary (`evidence_trust_tier`, `route_resolution`, `run_event_log`,
    `capability_score`, `receipt(s)`, ...) the route-profile wall enforces. This
    is defense-in-depth AT THE RESOLVER OUTPUT BOUNDARY: `additionalProperties:
    false` on the frozen schema pre-empts a top-level rogue key, but the
    execution_policy object is passed opaquely into the content-address preimage,
    which does not recurse. A hit is a SpecDefect — the resolver never emits a
    run record carrying a forbidden key nested anywhere."""
    for path, key, _child in _verify_route_profile.walk(obj, where):
        if isinstance(key, str) and key in _verify_route_profile.FORBIDDEN_KEYS:
            raise SpecDefect(
                f"{path}: execution_policy carries forbidden receipt/run-state/"
                f"tier key {key!r} at nested depth: the run record is EXACTLY the "
                f"five execution-risk keys with no tier/receipt/run-state key at "
                f"ANY depth (S3 §11.9 / AC-CP-2)")


def _assert_exact_five_key_shape(execution_policy, where):
    """Reject any execution_policy whose TOP-LEVEL key set is not EXACTLY the five
    execution-risk keys (S3 §4.5 AC-CP-2): ALL five required keys present AND NO
    extra key — even a non-forbidden one like `operator_note`.

    The recursive forbidden-key wall (`_assert_no_forbidden_state`) only rejects
    keys drawn from the receipt/run-state/tier vocabulary; it does NOT catch a
    MISSING required key or an EXTRA key that merely isn't on the forbidden list.
    The frozen hasher's additionalProperties:false mirror guards only the TOP
    level of the route_resolution, NOT the shape of the opaque execution_policy
    sub-object — so a mint boundary that skips this check content-addresses a
    run record whose execution_policy is not the exact five-key shape L1 §4.1
    banks (D5-BLK / CP). AC-CP-2: the run record carries EXACTLY the five keys,
    no more and no fewer."""
    if not isinstance(execution_policy, dict):
        raise SpecDefect(
            f"{where}: execution_policy must be a five-key object (AC-CP-2), "
            f"got {type(execution_policy).__name__}")
    keys = set(execution_policy)
    required = set(EXECUTION_RISK_KEYS)
    missing = required - keys
    extra = keys - required
    if missing or extra:
        raise SpecDefect(
            f"{where}: execution_policy is not the exact five-key shape "
            f"(AC-CP-2): missing {sorted(missing)!r}, extra {sorted(extra)!r}. "
            f"The run record carries EXACTLY the five execution-risk keys "
            f"({list(EXECUTION_RISK_KEYS)!r}) — no key added or removed (S3 §4.5).")


# ==========================================================================
# S3 §4.3 Layer-2 semantic clamp reuse + the config->snapshot copy-step (§4.5).
# ==========================================================================

def apply_execution_risk_clamp(route_config):
    """Return the APPLIED (post-Layer-2-clamp) execution_risk for a route.

    Reuses the FROZEN clamp `verify_route_profile.validate_execution_risk`
    (S3 §4.3, 3-of-5-field scope) verbatim — NO second, drifting clamp. A route
    whose execution_cli/serving_provider is conservative MUST NOT declare
    workspace_access:full-write / network_access:unrestricted /
    shell_permissions:unrestricted; for such a route we tighten those three
    dimensions to the conservative default so the APPLIED policy is what the
    profile verifier would accept. (secret_path_access / sandbox_policy are the
    documented OQ-4 3-of-5 gap — NOT clamped here, matching the shipped verifier.)
    """
    config = dict(route_config.get("execution_risk") or {})
    problems = _verify_route_profile.validate_execution_risk(route_config, "route")
    if not problems:
        return config
    # The route declared a too-broad value on a clamped dimension. The APPLIED
    # policy tightens exactly those dimensions to the conservative default so the
    # run record reflects the applied (post-clamp) value (AC-CP-1), never a value
    # broader than the clamp permits.
    applied = dict(config)
    if config.get("workspace_access") == "full-write":
        applied["workspace_access"] = CONSERVATIVE_CEILING["workspace_access"]
    if config.get("network_access") == "unrestricted":
        applied["network_access"] = CONSERVATIVE_CEILING["network_access"]
    if config.get("shell_permissions") == "unrestricted":
        applied["shell_permissions"] = CONSERVATIVE_CEILING["shell_permissions"]
    return applied


def build_execution_policy(route_config, *, recommendation_ceiling=None):
    """S3 §4.5 copy-step — build the route_resolutions.execution_policy run record
    from the operator's execution_risk config, ONE-SHOT and ONE-DIRECTIONAL.

    Satisfies AC-CP-1..4:
      * AC-CP-1: the run record is the APPLIED (post-Layer-2-clamp) value — never
        broader than the config declared. When a Q10 recommendation ceiling is
        supplied, the APPLIED value is additionally the TIGHTER of {clamped
        config, ceiling} per dimension (a stale-profile ceiling only tightens).
      * AC-CP-2: EXACTLY the five execution-risk keys, no tier key, no
        receipt/run-state key (additionalProperties:false over the five-key
        vocabulary). A missing config key is a spec-defect (the schema requires
        all five) — we never invent a silent default here.
      * AC-CP-3: one-directional / one-shot — this function READS config and
        RETURNS a run-record dict; it NEVER writes back to routes.yaml and holds
        no reference that a later config edit could restamp. The immutable
        route_resolution is content-addressed by the caller.
      * AC-CP-4: the returned dict is the exact nested object L1 §4.1 hashes into
        route_resolution_sha256 — five keys, no field added or removed.

    Returns the five-key execution_policy dict.
    """
    applied = apply_execution_risk_clamp(route_config)
    policy = {}
    for field in EXECUTION_RISK_KEYS:
        if field not in applied:
            raise SpecDefect(
                f"execution_risk config missing required field {field!r}: the "
                f"frozen schema requires all five (S3 §4.1); the copy-step never "
                f"invents a silent default (AC-CP-2)")
        value = applied[field]
        if recommendation_ceiling is not None and field in recommendation_ceiling:
            # A Q10 recommendation ceiling only ever TIGHTENS (S2 §4.5).
            value = _tighter(field, value, recommendation_ceiling[field])
        policy[field] = value
    # AC-CP-2 backstop, ONE authoritative shape wall (shared with the mint
    # boundary): the emitted policy is EXACTLY the five keys at the TOP level —
    # all five present, no extra key (even a non-forbidden one). Built here by
    # looping the five keys, but asserted through the shared invariant so the
    # copy-step and mint_route_resolution enforce the identical shape.
    _assert_exact_five_key_shape(policy, "$.execution_policy")
    # ... AND recursively at ANY depth (S3 §11.9): a forbidden receipt/run-state/
    # tier key nested inside a five-key VALUE (e.g. an object-valued
    # sandbox_policy carrying evidence_trust_tier) is rejected too — the
    # additionalProperties:false mirror in the hasher only guards the top level.
    _assert_no_forbidden_state(policy, "$.execution_policy")
    return policy


# ==========================================================================
# MECHANISM 2 — the dispatch-attempt state machine (§6.5.2).
# Every attempt terminal; retry/fallback mints a NEW attempt_id with its OWN
# immutable route_resolution. No `retrying` state; no attempt reuse.
# ==========================================================================

# The five first-shipping S2 §4.1 failure policies, each expressed over the
# FROZEN L1 event vocabulary (NO new event types). This is a data table the
# caller uses to emit the right run_event_log transition; the resolver invents
# no event.
FAILURE_POLICIES = {
    # policy name -> (attempt_failed reason class, follow-on event_type or None)
    "hard-fail": ("hard-fail", "run_aborted"),
    "timeout": ("timeout", "retry_scheduled"),
    "retry-same-family": (None, "retry_scheduled"),
    "fallback-within-boundary": (None, "fallback_selected"),
    "certifying-fallback": (None, "operator_decision"),
}

# Terminal dispatch-attempt statuses (§6.5.2). There is NO `retrying`.
ATTEMPT_TERMINAL_STATUSES = frozenset({"succeeded", "failed", "cancelled"})
ATTEMPT_NONTERMINAL_STATES = ("selected", "submitted", "running")


def attempt_failed_event(dispatch_id, attempt_id, *, reason, occurred_at,
                         sequence, run_id):
    """Emit an `attempt_failed` run_event (frozen vocabulary). MUST name
    dispatch_id + attempt_id (frozen allOf, L1 §3.1). `reason` is free text and
    NEVER carries an evidence_trust_tier (frozen schema guardrail). A timeout is
    `attempt_failed(reason=timeout)` — NOT a bespoke event (S2 §4.2)."""
    if not dispatch_id or not attempt_id:
        raise SpecDefect(
            "attempt_failed MUST name dispatch_id + attempt_id (L1 §3.1 allOf)")
    return {
        "run_id": run_id,
        "sequence": sequence,
        "event_type": "attempt_failed",
        "occurred_at": occurred_at,
        "dispatch_id": dispatch_id,
        "attempt_id": attempt_id,
        "reason": reason,
    }


def chain_event(event_type, *, run_id, sequence, occurred_at,
                dispatch_id, attempt_id):
    """Emit a chain-participating `retry_scheduled` / `fallback_selected` event
    on-spine per the S2 §4.1 WRITER-SIDE dispatch-chain spine rule: BOTH
    dispatch_id AND attempt_id are populated.

    The frozen event matrix PERMITS these two events WITHOUT dispatch_id; this
    writer-side tightening closes that gap so the S1 receipt->attempt-chain
    retrieval reconstructs the complete, correctly-scoped chain. A
    chain-participating event lacking dispatch_id is out-of-contract for this
    writer (the resolver verifier's `chain-fallback-missing-dispatch-id` fixture
    fails closed). This is a writer-side rule ONLY — it does NOT change the
    frozen schema or add an event type.
    """
    if event_type not in ("retry_scheduled", "fallback_selected"):
        raise SpecDefect(
            f"chain_event only emits retry_scheduled / fallback_selected, "
            f"not {event_type!r}")
    if not dispatch_id or not attempt_id:
        raise SpecDefect(
            f"{event_type} participating in a dispatch-attempt chain MUST carry "
            f"both dispatch_id and attempt_id (S2 §4.1 writer-side spine rule)")
    return {
        "run_id": run_id,
        "sequence": sequence,
        "event_type": event_type,
        "occurred_at": occurred_at,
        "dispatch_id": dispatch_id,
        "attempt_id": attempt_id,
    }


def mint_route_resolution(*, route_resolution_id, attempt_id, plan_digest,
                          policy_digest, catalog_snapshot_hash, resolver_version,
                          requested_model_id, selected_catalog_model_id,
                          provider_returned_model_id, execution_policy):
    """Mint a NEW immutable route_resolution for ONE attempt (§6.5.2).

    Content-addresses the record with the FROZEN L1 §4.1 canonical preimage via
    run_state_store.compute_route_resolution_sha256 — we REUSE the frozen hasher,
    never reimplement it, so `execution_policy` stays in the preimage exactly as
    L1 §4.1 (AC-CP-4). The record carries NO evidence_trust_tier (trust is
    verifier-derived on the receipt side; two-ledger wall).

    OUTPUT-BOUNDARY WALL (S3 §11.9 / §4.5 AC-CP-2): a caller-supplied
    `execution_policy` is validated at the mint boundary BEFORE hashing on TWO
    axes:
      * EXACT-SHAPE: the top-level key set is EXACTLY the five execution-risk keys
        — a MISSING required key or an EXTRA key (even a non-forbidden one like
        `operator_note`) is rejected. The frozen hasher's additionalProperties:
        false mirror guards only the TOP level of the route_resolution, NOT the
        shape of the opaque execution_policy sub-object, so a mint that skips this
        would content-address an off-shape run record (CP).
      * NO-FORBIDDEN-STATE (recursive): any forbidden receipt/run-state/tier key
        (`evidence_trust_tier`, `route_resolution`, `run_event_log`,
        `capability_score`, `receipt(s)`, ...) nested at ANY depth is rejected —
        the hasher does not recurse into execution_policy, so a NESTED smuggled
        tier would otherwise be accepted and content-addressed (D5-BLK-01).
    """
    _assert_exact_five_key_shape(execution_policy, "$.execution_policy")
    _assert_no_forbidden_state(execution_policy, "$.execution_policy")
    resolution = {
        "route_resolution_id": route_resolution_id,
        "attempt_id": attempt_id,
        "plan_digest": plan_digest,
        "policy_digest": policy_digest,
        "catalog_snapshot_hash": catalog_snapshot_hash,
        "resolver_version": resolver_version,
        "requested_model_id": requested_model_id,
        "selected_catalog_model_id": selected_catalog_model_id,
        "provider_returned_model_id": provider_returned_model_id,
        "execution_policy": execution_policy,
    }
    resolution["route_resolution_sha256"] = (
        _run_state_store.compute_route_resolution_sha256(resolution))
    return resolution


# ==========================================================================
# S2 §4.4 — the certifying-fallback flow (HALT-first, three ordered elements).
# ==========================================================================

def _derived_boundary_tier(route):
    """Return the DERIVED trust tier for a route's LINEAGE via the pure
    route_trust.derive_route_trust_tier(...) function (element-3 lineage derivation,
    S2 §4.4). This is the SAME pure lineage function the resolver already uses to
    annotate candidates in resolve_routes; calling it here to decide a HALT does
    NOT breach the two-ledger wall — it derives from route identity (family /
    execution_cli / serving_provider / wire_protocol / router_substrate), never
    from receipt evidence, and the resolver NEVER writes this derived tier into
    the run-state / route_resolution as evidence (it is used ONLY to decide
    whether the certifying-fallback halt/operator_decision flow is required).

    router_substrate may live on the identity sub-object or on the route object's
    top level (resolve_routes reads it from the registry row); we look in both.
    """
    ident = route.get("identity") or route
    router_substrate = (
        ident.get("router_substrate")
        if ident.get("router_substrate") is not None
        else route.get("router_substrate"))
    return _route_trust.derive_route_trust_tier(
        family=ident.get("family"),
        execution_cli=ident.get("execution_cli"),
        serving_provider=ident.get("serving_provider"),
        wire_protocol=ident.get("wire_protocol"),
        router_substrate=router_substrate,
    )


def crosses_certifying_boundary(failed_route, replacement_route):
    """Return the set of boundaries a replacement would cross relative to the
    failed route: any of family / provider / trust. Family is the SOLE strict-P3
    cardinality axis (S2 §4.4 constraint); provider/trust are additionally
    boundary-guarded for the halt but never counted toward strict-P3 cardinality.

    The `trust` axis is decided on the DERIVED trust tier of each route's LINEAGE
    (route_trust.derive_route_trust_tier), NOT only on the explicit
    evidence_trust_tier fields (D5-BLK-02 / orchestrator adjudication). An
    identity-only crossing — same explicit fields (both tiers absent) but a
    lineage change (e.g. first-party-native native-Claude -> self-asserted-router
    router-mediated Claude via an execution_cli / router_substrate change) — MUST
    register as a trust crossing so the certifying-fallback halt fires (S2 §4.4
    lists tier as a boundary axis). Deriving the boundary tier from lineage does
    NOT make route data into receipt evidence and never writes/raises a derived
    tier as evidence.
    """
    crossed = set()
    fi = failed_route.get("identity") or failed_route
    ri = replacement_route.get("identity") or replacement_route
    if fi.get("family") != ri.get("family"):
        crossed.add("family")
    if fi.get("serving_provider") != ri.get("serving_provider"):
        crossed.add("provider")
    # DERIVED-trust crossing (lineage), not merely explicit-field difference.
    if _derived_boundary_tier(failed_route) != _derived_boundary_tier(replacement_route):
        crossed.add("trust")
    return crossed


def require_certifying_fallback_halt(failed_route, replacement_route, *,
                                     dispatch_id, is_certifying):
    """S2 §4.4 HALT semantics. On a CERTIFYING attempt's failure that would
    cross a family/provider/tier boundary, HALT — do NOT auto-select a
    cross-boundary replacement. Raises ResolverHalt; the caller convenes the
    operator flow. For a non-certifying (advisory) dispatch, a within/across
    fallback is visible-in-log only and does NOT halt.
    """
    if not is_certifying:
        return None
    crossed = crosses_certifying_boundary(failed_route, replacement_route)
    if crossed:
        raise ResolverHalt(
            f"certifying dispatch {dispatch_id!r} would cross "
            f"{sorted(crossed)!r}; resolver HALTS pending operator_decision "
            f"(S2 §4.4). No auto cross-boundary replacement.",
            dispatch_id=dispatch_id, crossed=tuple(sorted(crossed)))
    return None


def certifying_fallback_release_ok(events, *, dispatch_id, model_assignments,
                                   replacement_attempt_started_sequence,
                                   replacement_identity, decision_author):
    """Return (ok, problems): does the recorded state RELEASE the certifying-
    fallback halt and RETAIN certification? All THREE S2 §4.4 elements, in order:

      (1) an `operator_decision` event on the SAME dispatch_id spine, recorded
          BEFORE (sequence-before) the replacement `attempt_started`; payload
          carries decided_by + decision (optional rationale), NO
          evidence_trust_tier. The §4.4 gate is an operator-APPROVAL release, so
          the `decision` MUST be a genuine approval of the cross-boundary
          fallback (default-deny: `is_certifying_fallback_approval`). A DENIAL
          (`deny-*`), `halt`, `reject`, or any non-approval decision leaves the
          halt UNRELEASED — certification is NOT retained (CF).
      (2) a re-issued board-plan `model_assignments` naming the new family/route
          = an OPERATOR-OWNED pin. An AI-authored cross-family pin WITHOUT a
          governing operator_decision is a P14 violation.
      (3) trust re-derived from the new attempt's OWN lineage (checked by the
          caller via route_trust on the new resolution; here we assert nothing
          carried over — the replacement identity is used, not the failed one).

    `run_event_log` visibility ALONE never keeps certification (S2 §11.1): the
    operator_decision + re-issued plan are NECESSARY, not merely a log entry, and
    the presence of a decision-of-any-text is NOT sufficient — only an APPROVAL
    releases the halt.
    """
    problems = []

    # Element 1 — operator_decision on the SAME dispatch_id spine, sequence-before
    # the replacement attempt_started, whose decision GENUINELY APPROVES the
    # cross-boundary fallback. A non-approval decision (denial / halt / reject)
    # that otherwise matches the spine+sequence is tracked separately so we emit a
    # precise "present-but-not-an-approval" problem rather than a generic "no
    # decision" one.
    governing = None
    non_approval_governing = None
    for ev in events:
        if ev.get("event_type") != "operator_decision":
            continue
        if ev.get("dispatch_id") != dispatch_id:
            # A decision on a DIFFERENT dispatch_id does not release THIS halt
            # (wrong spine). run_event_log visibility alone is not enough.
            continue
        payload = ev.get("operator_decision") or {}
        if "evidence_trust_tier" in payload or "evidence_trust_tier" in ev:
            problems.append(
                "operator_decision carries an evidence_trust_tier: a decision is "
                "an operational record, never strict-P3 evidence (§4.4)")
            continue
        if not payload.get("decided_by") or not payload.get("decision"):
            continue
        if ev.get("sequence") is None:
            continue
        if ev["sequence"] >= replacement_attempt_started_sequence:
            continue
        # Sequence-before + spine + payload present. The §4.4 gate retains
        # certification ONLY when this decision is a genuine APPROVAL of the
        # cross-boundary fallback (default-deny). A denial/halt/reject is a
        # sequence-valid decision that DENIES the release — record it as such and
        # keep looking for an approval (an approval anywhere before the
        # replacement releases; a denial never does).
        if is_certifying_fallback_approval(payload.get("decision")):
            governing = ev
            break
        if non_approval_governing is None:
            non_approval_governing = ev
    if governing is None:
        if non_approval_governing is not None:
            problems.append(
                "the governing operator_decision on this dispatch_id spine is NOT "
                "an approval of the cross-boundary fallback (decision="
                f"{(non_approval_governing.get('operator_decision') or {}).get('decision')!r}): "
                "the §4.4 gate is an operator-APPROVAL release, so a denial / halt "
                "/ reject leaves the halt UNRELEASED and certification is NOT "
                "retained (§4.4 element 1; §11.1 decision-presence-alone-never-"
                "keeps-certification)")
        else:
            problems.append(
                "no governing operator_decision on the same dispatch_id spine, "
                "sequence-before the replacement attempt_started: the certifying-"
                "fallback halt is NOT released and certification is NOT retained "
                "(§4.4 element 1; §11.1 visibility-alone-never-keeps-certification)")

    # Element 2 — re-issued board-plan model_assignments naming the new family,
    # as an OPERATOR-OWNED pin. Absence, or an AI-authored pin without a governing
    # operator_decision, fails.
    reissued_family = None
    if isinstance(model_assignments, dict):
        reissued_family = model_assignments.get("family")
    if reissued_family != replacement_identity.get("family"):
        problems.append(
            "board-plan model_assignments not re-issued to the replacement "
            "family: verify-p3 would adjudicate the planned (wrong) board (§4.4 "
            "element 2)")
    # P14: the cross-family selection is operator-owned; its authority is the
    # operator_decision, never orchestrator authorship. An AI/orchestrator-authored
    # pin with no governing decision is a P14 violation.
    if governing is None and decision_author in ("ai", "orchestrator"):
        problems.append(
            "cross-family pin is AI/orchestrator-authored with NO governing "
            "operator_decision: P14 violation — a cross-family pin is operator-"
            "owned and its authority is the operator_decision payload (§4.4 "
            "element 2, framework.md P14)")

    return (not problems), problems
