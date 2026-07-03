"""S6a named route attestation profile validation.

This module owns strict-P3 promotion for third-party routes. It is
deliberately narrow: a stored ``evidence_trust_tier:
attested-third-party`` never promotes a route unless a framework-owned
profile matches the full tuple and same-capture live evidence.
"""

from __future__ import annotations

import importlib.util
import hashlib
import re
import sys
from pathlib import Path


PROFILE_FILE = Path(__file__).resolve().parents[2] / "manifest" / "route-attestation-profiles.yaml"
PROFILE_ID_NEURALWATT_GLM = "neuralwatt-opencode-glm-5-2-v1"
LIVE_PROBE_PRODUCER_NEURALWATT = "dispatch-family-review.sh"
SHA_RE = re.compile(r"^(sha256:)?[0-9a-f]{64}$")
REDACTION_MARKERS = frozenset({
    "<redacted>",
    "<redacted:env>",
    "<redacted:secret>",
    "<secret-redacted>",
})


def _load_yaml_module():
    spec = importlib.util.find_spec("yaml")
    if spec is None:
        sys.exit("route_attestation: python3 pyyaml missing")
    import yaml  # type: ignore

    return yaml


def _load_profiles():
    if not PROFILE_FILE.is_file():
        sys.exit(f"route_attestation: profile file missing: {PROFILE_FILE}")
    yaml = _load_yaml_module()
    with PROFILE_FILE.open(encoding="utf-8") as handle:
        doc = yaml.safe_load(handle) or {}
    profiles = doc.get("profiles") or []
    if not isinstance(profiles, list):
        sys.exit("route_attestation: profiles must be a list")
    by_id = {}
    for profile in profiles:
        if not isinstance(profile, dict):
            sys.exit("route_attestation: each profile must be a mapping")
        profile_id = str(profile.get("profile_id") or "").strip()
        if not profile_id:
            sys.exit("route_attestation: profile missing profile_id")
        by_id[profile_id] = profile
    return by_id


_PROFILES = None


def profiles_by_id():
    global _PROFILES
    if _PROFILES is None:
        _PROFILES = _load_profiles()
    return _PROFILES


def _text(value):
    return str(value or "").strip()


def _lower(value):
    return _text(value).lower()


def _artifact_source(record):
    return _text(record.get("artifact_source") or "worker_file") or "worker_file"


def _record_artifact_sha(record):
    return _text(record.get("artifact_sha256") or record.get("output_artifact_sha256"))


def _sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def _same_hash(a, b):
    aa = _text(a)
    bb = _text(b)
    if not aa or not bb:
        return False
    return aa.removeprefix("sha256:") == bb.removeprefix("sha256:")


def _sha_shaped(value):
    """True iff ``value`` is a str already in sha256:<64-hex> shape.

    Type-strict on purpose: the raw value is matched without ``_text``
    coercion or whitespace stripping, so a non-str (e.g. a YAML scalar
    PyYAML parsed as an int) or a value that only becomes hash-shaped
    after normalization fails closed. ``fullmatch`` (not ``match``) is
    required so ``SHA_RE``'s trailing ``$`` cannot accept a value with a
    trailing newline (e.g. ``<64-hex>\\n``), which ``match`` would allow.
    """
    return isinstance(value, str) and bool(SHA_RE.fullmatch(value))


def _profile(profile_id):
    return profiles_by_id().get(_text(profile_id))


def _provider_options(record):
    config = record.get("provider_config_redacted")
    if not isinstance(config, dict):
        return None, None
    options = config.get("options")
    if not isinstance(options, dict):
        return config, None
    return config, options


def _has_positive_redaction(mapping, key, expected=None):
    if not isinstance(mapping, dict):
        return False
    value = mapping.get(key)
    if expected is not None:
        return value == expected
    return value in REDACTION_MARKERS


def _resolve_evidence_path(record, rel_path, problems):
    root_text = _text(record.get("_adopter_root") or record.get("_evidence_root"))
    if not root_text:
        problems.append("route-attestation: adopter root required to validate live_probe sidecar")
        return None
    if not rel_path:
        problems.append("route-attestation: live_probe.evidence_artifact_path is required")
        return None
    path = Path(rel_path)
    if path.is_absolute():
        problems.append("route-attestation: live_probe.evidence_artifact_path must be adopter-root-relative")
        return None
    if any(part in {"", ".", ".."} for part in path.parts):
        problems.append("route-attestation: live_probe.evidence_artifact_path must not contain traversal")
        return None
    root = Path(root_text).expanduser().resolve()
    candidate = (root / path).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        problems.append("route-attestation: live_probe.evidence_artifact_path escapes adopter root")
        return None
    if not candidate.is_file():
        problems.append("route-attestation: live_probe evidence sidecar is missing")
        return None
    return candidate


def _load_evidence_sidecar(record, live_probe, problems):
    rel_path = _text(live_probe.get("evidence_artifact_path"))
    expected_sha = _text(live_probe.get("evidence_artifact_sha256"))
    if not SHA_RE.match(expected_sha):
        problems.append("route-attestation: live_probe.evidence_artifact_sha256 must be sha256:<64-hex>")
    sidecar_path = _resolve_evidence_path(record, rel_path, problems)
    if sidecar_path is None:
        return None
    actual_sha = _sha256_file(sidecar_path)
    if not _same_hash(actual_sha, expected_sha):
        problems.append("route-attestation: live_probe evidence sidecar sha256 mismatch")
        return None
    yaml = _load_yaml_module()
    try:
        sidecar = yaml.safe_load(sidecar_path.read_text(encoding="utf-8")) or {}
    except Exception as exc:  # noqa: BLE001 - fail closed with a verifier diagnostic
        problems.append(f"route-attestation: live_probe evidence sidecar cannot be parsed: {exc}")
        return None
    if not isinstance(sidecar, dict):
        problems.append("route-attestation: live_probe evidence sidecar must be a mapping")
        return None
    return sidecar


def validate_attestation_record(record):
    """Return (ok, problems, profile) for one dispatch result or receipt."""
    if not isinstance(record, dict):
        return False, ["route-attestation: record must be a mapping"], None

    problems = []
    profile_id = _text(record.get("route_attestation_profile_id"))
    if not profile_id:
        return False, ["route-attestation: missing route_attestation_profile_id"], None

    profile = _profile(profile_id)
    if profile is None:
        return False, [f"route-attestation: unknown profile {profile_id!r}"], None
    if _text(profile.get("status") or "active") != "active":
        problems.append(f"route-attestation: profile {profile_id!r} is not active")

    exact_fields = (
        "family",
        "serving_provider",
        "execution_cli",
        "wire_protocol",
        "evidence_trust_tier",
        "endpoint_origin_label",
        "opencode_provider_id",
        "opencode_model_ref",
        "opencode_base_url_env",
        "opencode_api_key_env",
    )
    for field in exact_fields:
        expected = profile.get(field)
        if expected is not None and _text(record.get(field)) != _text(expected):
            problems.append(
                f"route-attestation: {field} {_text(record.get(field))!r} "
                f"does not match profile {profile_id!r}"
            )

    if profile.get("router_substrate") is None and _text(record.get("router_substrate")):
        problems.append("route-attestation: router_substrate is excluded by profile")

    model_id = _text(record.get("model_id") or record.get("resolved_model") or record.get("model_used"))
    allowed_models = {_text(m) for m in (profile.get("allowed_model_ids") or [])}
    if model_id not in allowed_models:
        problems.append(
            f"route-attestation: model_id {model_id!r} is not allowed by profile {profile_id!r}"
        )

    if "/" in model_id:
        problems.append("route-attestation: model_id must not contain provider/model slash laundering")
    model_ref = _text(record.get("opencode_model_ref"))
    if "/" not in model_ref:
        problems.append("route-attestation: opencode_model_ref must be provider/model")
    elif model_ref.split("/", 1)[1] != model_id:
        problems.append("route-attestation: opencode_model_ref model segment must equal model_id")

    if not (record.get("endpoint_origin_redacted") is True or record.get("endpoint_origin_public") is True):
        problems.append("route-attestation: endpoint origin audit metadata missing")
    if not SHA_RE.match(_text(record.get("endpoint_origin_hash"))):
        problems.append("route-attestation: endpoint_origin_hash must be sha256:<64-hex>")

    command_env = record.get("command_env_redacted")
    for key, expected in (profile.get("required_command_env_redacted") or {}).items():
        if not _has_positive_redaction(command_env, key, expected):
            problems.append(f"route-attestation: command_env_redacted.{key} is not the required redaction marker")

    provider_config, options = _provider_options(record)
    if provider_config is None or options is None:
        problems.append("route-attestation: provider_config_redacted.options is required")
    else:
        required = profile.get("required_provider_config_redacted") or {}
        for key in ("provider_id", "model_ref"):
            if _text(provider_config.get(key)) != _text(required.get(key)):
                problems.append(f"route-attestation: provider_config_redacted.{key} does not match profile")
        required_options = required.get("options") or {}
        for key, expected in required_options.items():
            if options.get(key) != expected:
                problems.append(f"route-attestation: provider_config_redacted.options.{key} does not match profile")

    artifact_source = _artifact_source(record)
    allowed_sources = set(profile.get("allowed_artifact_sources") or [])
    if artifact_source not in allowed_sources:
        problems.append(f"route-attestation: artifact_source {artifact_source!r} is not allowed by profile")

    evidence = record.get("route_attestation_evidence")
    live_probe = evidence.get("live_probe") if isinstance(evidence, dict) else None
    if not isinstance(live_probe, dict):
        problems.append("route-attestation: missing route_attestation_evidence.live_probe")
    else:
        expected_producer = _text(profile.get("live_probe_producer") or LIVE_PROBE_PRODUCER_NEURALWATT)
        if _text(live_probe.get("producer")) != expected_producer:
            problems.append("route-attestation: live_probe.producer does not match profile")
        if live_probe.get("status") != "passed":
            problems.append("route-attestation: live_probe.status must be passed")
        sidecar = _load_evidence_sidecar(record, live_probe, problems)
        expected_capture = _text(record.get("ended_at") or record.get("captured_at"))
        bindings = {
            "producer": expected_producer,
            "status": "passed",
            "profile_id": profile_id,
            "family": _text(record.get("family")),
            "model_id": model_id,
            "artifact_source": artifact_source,
            "captured_at": expected_capture,
            "prompt_sha256": _text(record.get("prompt_sha256")),
            "artifact_sha256": _record_artifact_sha(record),
        }
        # Raw (pre-normalization) record-side hash values so shape
        # enforcement rejects non-str YAML coercions, not just the
        # stringified form.
        raw_record_hash = {
            "prompt_sha256": record.get("prompt_sha256"),
            "artifact_sha256": record.get("artifact_sha256") or record.get("output_artifact_sha256"),
        }
        for key, expected in bindings.items():
            actual = _text(live_probe.get(key))
            if key in {"prompt_sha256", "artifact_sha256"}:
                if not _sha_shaped(raw_record_hash[key]):
                    problems.append(f"route-attestation: {key} must be sha256:<64-hex>")
                if not _sha_shaped(live_probe.get(key)):
                    problems.append(f"route-attestation: live_probe.{key} must be sha256:<64-hex>")
                if not _same_hash(actual, expected):
                    problems.append(f"route-attestation: live_probe.{key} does not bind this capture")
            elif actual != expected:
                problems.append(f"route-attestation: live_probe.{key} does not bind this capture")
            if isinstance(sidecar, dict):
                sidecar_actual = _text(sidecar.get(key))
                if key in {"prompt_sha256", "artifact_sha256"}:
                    if not _sha_shaped(sidecar.get(key)):
                        problems.append(f"route-attestation: live_probe sidecar {key} must be sha256:<64-hex>")
                    if not _same_hash(sidecar_actual, expected):
                        problems.append(f"route-attestation: live_probe sidecar {key} does not bind this capture")
                elif sidecar_actual != expected:
                    problems.append(f"route-attestation: live_probe sidecar {key} does not bind this capture")
        if not expected_capture:
            problems.append("route-attestation: live_probe.captured_at cannot bind a record without ended_at")

    return not problems, problems, profile
