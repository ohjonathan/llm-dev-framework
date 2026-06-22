#!/usr/bin/env python3
"""Semantic verifier for RPUX-1a route profiles.

The JSON Schema validates shape. This file owns cross-field policy:
operator-owned pins, family lineage boundaries, secret hygiene, endpoint-origin
audit, and the wall between route configuration and evidence/run state.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


def _load_lib(name: str):
    path = ROOT / "scripts" / "_lib" / f"{name}.py"
    if not path.is_file():
        raise SystemExit(f"verify-route-profile: missing helper {path}")
    spec = importlib.util.spec_from_file_location(f"_llmdev_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


route_redaction = _load_lib("route_redaction")


ROUTE_PROFILE_TOKEN_RE = re.compile(r"^[a-z][a-z0-9._-]*$")
ENDPOINT_LABEL_RE = re.compile(r"^[a-z][a-z0-9_-]*$")
SCHEMA_TOKEN_KEYS = frozenset({
    "profile_id",
    "route_id",
    "serving_provider",
    "execution_cli",
    "wire_protocol",
})


def _schema_family_values():
    schema_path = ROOT / "manifest" / "route-profile.schema.yaml"
    try:
        schema = yaml.safe_load(schema_path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise SystemExit(f"verify-route-profile: cannot load schema families: {exc}") from exc
    families = (
        ((schema or {}).get("definitions") or {})
        .get("family", {})
        .get("enum")
    )
    if not isinstance(families, list) or not all(isinstance(item, str) for item in families):
        raise SystemExit("verify-route-profile: schema is missing definitions.family.enum")
    return frozenset(families)


VALID_FAMILIES = _schema_family_values()
FORBIDDEN_FAMILY_TOKENS = frozenset({
    "opencode",
    "neuralwatt",
    "claude-code-router",
    "zai",
    "agy",
})
PIN_OWNER_TYPES = frozenset({"operator", "maintainer"})
CONSERVATIVE_ROUTE_CLIS = frozenset({"opencode", "claude-code-router"})
CONSERVATIVE_SERVING_PROVIDERS = frozenset({"neuralwatt", "zai"})

FORBIDDEN_KEYS = frozenset({
    "artifact_path",
    "artifact_sha256",
    "capability_promotes_strict_p3",
    "capability_recommendation",
    "capability_recommendations",
    "capability_score",
    "capability_scores",
    "counts_toward_strict_p3",
    "dispatch_intent_path",
    "dispatch_result_path",
    "effective_route_capabilities",
    "evidence",
    "evidence_cap",
    "evidence_labels_used",
    "evidence_receipts",
    "evidence_trust_tier",
    "lifecycle_receipts",
    "output_artifact_path",
    "output_artifact_sha256",
    "prompt_sha256",
    "raw_output_hash",
    "receipt",
    "receipts",
    "route_resolution",
    "route_resolution_id",
    "run_event_log",
    "strict_p3_candidate",
    "strict_p3_eligible",
    "transcript_or_log_path",
})


def load_yaml(path: Path):
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise SystemExit(f"verify-route-profile: YAML parse failed: {exc}") from exc


def walk(value, path="$", key=None):
    yield path, key, value
    if isinstance(value, dict):
        for child_key, child in value.items():
            child_path = f"{path}.{child_key}" if path else str(child_key)
            yield from walk(child, child_path, child_key)
    elif isinstance(value, list):
        for idx, child in enumerate(value):
            child_path = f"{path}[{idx}]"
            yield from walk(child, child_path)


def field_claims_route_profile_slug(path, key, value):
    if not isinstance(value, str):
        return False
    if key in SCHEMA_TOKEN_KEYS:
        return ROUTE_PROFILE_TOKEN_RE.fullmatch(value) is not None
    if key == "label" and path.endswith(".endpoint_origin.label"):
        return ENDPOINT_LABEL_RE.fullmatch(value) is not None
    if key is None and re.search(r"\.route_order\[[0-9]+\]$", path):
        return ROUTE_PROFILE_TOKEN_RE.fullmatch(value) is not None
    return False


def scan_for_forbidden_state(profile):
    problems = []
    for path, key, child in walk(profile):
        if isinstance(key, str) and key in FORBIDDEN_KEYS:
            problems.append(
                f"{path}: route profiles are operator config, not evidence/run state; "
                f"field {key!r} is forbidden"
            )
        if isinstance(child, str):
            suppress_high_entropy = route_redaction.field_claims_model_identifier_shape(
                path,
                key,
                child,
                "$",
            ) or field_claims_route_profile_slug(path, key, child)
            for problem in route_redaction.scan_text_for_secrets(
                child,
                path,
                context_key=key,
                suppress_high_entropy=suppress_high_entropy,
            ):
                problems.append(f"{path}: {problem}")
    return problems


def validate_endpoint_origin(route, route_label):
    origin = route.get("endpoint_origin") or {}
    record = {
        "endpoint_origin_hash": origin.get("hash"),
        "endpoint_origin_label": origin.get("label"),
    }
    mode = origin.get("mode")
    if mode == "redacted":
        record["endpoint_origin_redacted"] = True
    elif mode == "public":
        record["endpoint_origin_public"] = True
        record["endpoint_origin_public_url"] = origin.get("public_url")
    else:
        return [f"{route_label}.endpoint_origin.mode must be redacted or public"]
    return route_redaction.validate_endpoint_origin(
        record,
        require_audit=True,
        label=f"{route_label}.endpoint_origin",
    )


def validate_credentials(route, route_label):
    problems = []
    refs = route.get("credential_refs") or {}
    for idx, item in enumerate(refs.get("env") or []):
        name = item.get("name", "")
        if not re.fullmatch(r"[A-Z][A-Z0-9_]*", str(name)):
            problems.append(f"{route_label}.credential_refs.env[{idx}].name must be an env var name")
    for idx, item in enumerate(refs.get("secret_store") or []):
        ref = item.get("ref", "")
        if "://" not in str(ref):
            problems.append(
                f"{route_label}.credential_refs.secret_store[{idx}].ref must be a secret-store reference"
            )
    return problems


def validate_model_policy(route, route_label):
    problems = []
    family = route.get("family")
    policy = route.get("model_policy") or {}
    mode = policy.get("mode")
    pin = policy.get("pin")
    if mode == "auto":
        if pin is not None:
            problems.append(f"{route_label}.model_policy.pin must be absent when mode is auto")
        return problems
    if mode != "pinned":
        problems.append(f"{route_label}.model_policy.mode must be auto or pinned")
        return problems
    if not isinstance(pin, dict):
        problems.append(f"{route_label}.model_policy.pin is required when mode is pinned")
        return problems
    pin_family = pin.get("family")
    if pin_family != family:
        problems.append(
            f"{route_label}.model_policy.pin.family {pin_family!r} must match route family {family!r}"
        )
    owner = pin.get("owned_by") or {}
    actor_type = owner.get("actor_type")
    if actor_type not in PIN_OWNER_TYPES:
        problems.append(
            f"{route_label}.model_policy.pin.owned_by.actor_type must be operator or maintainer; "
            "AI/orchestrator-owned cross-family literal pins are forbidden by P14"
        )
    return problems


def validate_failure_policy(route, route_label):
    problems = []
    policy = route.get("failure_policy") or {}
    if policy.get("mode") == "same-family-fallback" and policy.get("cross_family_boundary") != "forbid":
        problems.append(
            f"{route_label}.failure_policy same-family-fallback must forbid cross-family fallback"
        )
    for key in ("cross_family_boundary", "cross_provider_boundary", "cross_trust_boundary"):
        if policy.get(key) not in {"forbid", "operator-approved-only"}:
            problems.append(
                f"{route_label}.failure_policy.{key} must forbid or require operator approval"
            )
    return problems


def validate_execution_risk(route, route_label):
    problems = []
    risk = route.get("execution_risk") or {}
    conservative_route = (
        route.get("execution_cli") in CONSERVATIVE_ROUTE_CLIS
        or route.get("serving_provider") in CONSERVATIVE_SERVING_PROVIDERS
    )
    if conservative_route:
        if risk.get("workspace_access") == "full-write":
            problems.append(f"{route_label}.execution_risk.workspace_access is too broad for advisory/router route")
        if risk.get("network_access") == "unrestricted":
            problems.append(f"{route_label}.execution_risk.network_access is too broad for advisory/router route")
        if risk.get("shell_permissions") == "unrestricted":
            problems.append(f"{route_label}.execution_risk.shell_permissions is too broad for advisory/router route")
    return problems


def validate_routes(profile):
    problems = []
    enabled = set(profile.get("enabled_families") or [])
    routes = profile.get("routes") or []
    seen_route_ids = set()
    route_by_id = {}
    for idx, route in enumerate(routes):
        route_label = f"routes[{idx}]"
        route_id = route.get("route_id")
        family = route.get("family")
        if route_id in seen_route_ids:
            problems.append(f"{route_label}.route_id {route_id!r} is duplicated")
        seen_route_ids.add(route_id)
        route_by_id[route_id] = route
        if family in FORBIDDEN_FAMILY_TOKENS:
            problems.append(f"{route_label}.family {family!r} is a connector/provider, not a lineage")
        if family not in VALID_FAMILIES:
            problems.append(f"{route_label}.family {family!r} is not a known lineage")
        if family not in enabled:
            problems.append(f"{route_label}.family {family!r} is not listed in enabled_families")
        problems.extend(validate_credentials(route, route_label))
        problems.extend(validate_endpoint_origin(route, route_label))
        problems.extend(validate_model_policy(route, route_label))
        problems.extend(validate_failure_policy(route, route_label))
        problems.extend(validate_execution_risk(route, route_label))
    return problems, route_by_id


def validate_preferences(profile, route_by_id):
    problems = []
    preferences = profile.get("preferences") or {}
    entries = []
    entries.extend(("family_defaults", idx, item) for idx, item in enumerate(preferences.get("family_defaults") or []))
    entries.extend(("role_phase_preferences", idx, item) for idx, item in enumerate(preferences.get("role_phase_preferences") or []))
    for kind, idx, item in entries:
        label = f"preferences.{kind}[{idx}]"
        family = item.get("family")
        for route_id in item.get("route_order") or []:
            route = route_by_id.get(route_id)
            if route is None:
                problems.append(f"{label}.route_order references unknown route_id {route_id!r}")
            elif route.get("family") != family:
                problems.append(
                    f"{label}.route_order references {route_id!r} with family {route.get('family')!r}; "
                    f"expected {family!r}"
                )
    return problems


def main(argv):
    if len(argv) != 2:
        print("usage: verify-route-profile.py <route-profile.yaml>", file=sys.stderr)
        return 64
    path = Path(argv[1])
    profile = load_yaml(path)
    problems = []
    if not isinstance(profile, dict):
        problems.append("$: route profile must be a YAML object")
    else:
        problems.extend(scan_for_forbidden_state(profile))
        route_problems, route_by_id = validate_routes(profile)
        problems.extend(route_problems)
        problems.extend(validate_preferences(profile, route_by_id))
    if problems:
        print("verify-route-profile: FAILED", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    print(f"verify-route-profile: semantic OK ({path})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
