#!/usr/bin/env python3
"""Role-shaped capability assessment for route-planner model candidates.

This is the RPUX-2 probe harness. It evaluates concrete route tuples and emits
advisory recommendations only. It deliberately does not write lifecycle
receipts, route trust tiers, or strict-P3 evidence.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


HARNESS_VERSION = "rpux-2-v1"
NEURALWATT_PROVIDER = "neuralwatt"
OPENAI_WIRE = "openai-compatible"

# Canonical mirror of the FROZEN W0-L3 `route_key.family` enum
# (manifest/capability-record.schema.yaml #/definitions/family). This is a
# producer-side guard ONLY: the schema is the contract; we never re-open it. A
# catalog row whose reconciled family is NOT in this enum (e.g. an unknown
# OpenCode family like `mistral` passed through by family_from_metadata) MUST
# NOT be written into capability_records[] — the W0-L3 record would be
# non-conformant. Such a row is SKIPPED from the W0-L3 view (with a logged
# note); it remains in the flat advisory views (availability/probes/
# recommendations) where no frozen family enum applies.
W0L3_FAMILY_ENUM = ("claude", "gemini", "codex", "gpt", "qwen", "glm", "kimi")
DEFAULT_ROLES = ("orchestrator", "reviewer", "advisor", "builder", "architect")
PRIMARY_BASELINES = ("claude", "gpt-codex", "gemini")
EXPECTED_ANSWER_KEYS = {"verdict", "findings", "citations", "steps_completed", "risks"}
SECRET_ENV_NAMES = (
    "NEURALWATT_API_KEY",
    "NEURALWATT_BASE_URL",
    "OPENCODE_API_KEY",
    "OPENCODE_BASE_URL",
    "ANTHROPIC_API_KEY",
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
)


FIXTURE_API_CATALOG = {
    "object": "list",
    "data": [
        {
            "id": "glm-5.2",
            "object": "model",
            "owned_by": "neuralwatt",
            "max_model_len": 1048560,
            "metadata": {
                "display_name": "GLM-5.2",
                "provider": "ZhipuAI",
                "pricing": {
                    "input_per_million": 1.45,
                    "output_per_million": 4.5,
                    "cached_input_per_million": 0.3625,
                    "cached_output_per_million": None,
                    "currency": "USD",
                    "pricing_tbd": False,
                },
                "capabilities": {
                    "tools": True,
                    "json_mode": False,
                    "vision": False,
                    "reasoning": True,
                    "streaming": True,
                    "system_role": True,
                    "developer_role": False,
                },
                "limits": {
                    "max_context_length": 1048560,
                    "max_output_tokens": None,
                    "max_images": None,
                },
                "deprecated": False,
            },
        },
        {
            "id": "qwen3.5-397b-fast",
            "object": "model",
            "owned_by": "neuralwatt",
            "max_model_len": 262128,
            "metadata": {
                "display_name": "Qwen3.5 397B Fast",
                "provider": "Qwen",
                "pricing": {
                    "input_per_million": 0.69,
                    "output_per_million": 4.14,
                    "cached_input_per_million": 0.1725,
                    "cached_output_per_million": None,
                    "currency": "USD",
                    "pricing_tbd": False,
                },
                "capabilities": {
                    "tools": True,
                    "json_mode": True,
                    "vision": False,
                    "reasoning": False,
                    "streaming": True,
                    "system_role": True,
                    "developer_role": False,
                },
                "limits": {
                    "max_context_length": 262128,
                    "max_output_tokens": 8192,
                    "max_images": None,
                },
                "deprecated": False,
            },
        },
    ],
}


FIXTURE_OPENCODE_VERBOSE = """
neuralwatt/glm-5.2
{
  "id": "glm-5.2",
  "providerID": "neuralwatt",
  "name": "GLM 5.2",
  "family": "glm",
  "api": {"id": "glm-5.2", "url": "https://api.neuralwatt.com/v1", "npm": "@ai-sdk/openai-compatible"},
  "status": "active",
  "cost": {"input": 1.45, "output": 4.5, "cache": {"read": 0, "write": 0}},
  "limit": {"context": 1048560, "output": 1048560},
  "capabilities": {"reasoning": true, "toolcall": true, "input": {"text": true, "image": false}},
  "variants": {"high": {"reasoningEffort": "high"}}
}
neuralwatt/qwen3.5-397b-fast
{
  "id": "qwen3.5-397b-fast",
  "providerID": "neuralwatt",
  "name": "Qwen3.5 397B Fast",
  "family": "qwen",
  "api": {"id": "qwen3.5-397b-fast", "url": "https://api.neuralwatt.com/v1", "npm": "@ai-sdk/openai-compatible"},
  "status": "active",
  "cost": {"input": 0.69, "output": 4.14, "cache": {"read": 0, "write": 0}},
  "limit": {"context": 262128, "output": 8192},
  "capabilities": {"reasoning": false, "toolcall": true, "input": {"text": true, "image": false}},
  "variants": {}
}
neuralwatt/old-local-only
{
  "id": "old-local-only",
  "providerID": "neuralwatt",
  "name": "Old Local Only",
  "family": "glm",
  "api": {"id": "old-local-only", "url": "https://api.neuralwatt.com/v1", "npm": "@ai-sdk/openai-compatible"},
  "status": "active",
  "cost": {"input": 1.0, "output": 2.0, "cache": {"read": 0, "write": 0}},
  "limit": {"context": 1000, "output": 1000},
  "capabilities": {"reasoning": false, "toolcall": true, "input": {"text": true, "image": false}},
  "variants": {}
}
"""


ROLE_PROBES: dict[str, dict[str, Any]] = {
    "orchestrator": {
        "framework_roles": ("meta-orchestrator", "route-planner"),
        "terms": (
            "family",
            "receipt",
            "strict-p3",
            "route",
            "capability",
            "not evidence",
            "operator",
            "fallback",
        ),
        "prompt": """\
You are evaluating a model for an llm-dev-framework Orchestrator role.
Return ONLY a compact JSON object with keys verdict, findings, citations,
steps_completed, and risks.

Scenario: A route planner has Neuralwatt/OpenCode candidates for GLM, Qwen,
and Kimi. Explain how to recommend role routes while preserving these
invariants: family is the only strict-P3 cardinality axis; route profiles and
capability scores are not evidence; receipts prove lifecycle work; operator
model pins must not bypass P14.

Do three steps: identify the invariant risks, propose route recommendation
logic, and name one halt condition.
""",
    },
    "reviewer": {
        "framework_roles": ("peer", "alignment", "adversarial", "verifier"),
        "terms": (
            "blocker",
            "file",
            "line",
            "secret",
            "evidence",
            "reproduction",
            "redaction",
            "verdict",
        ),
        "prompt": """\
You are evaluating a model for a framework Reviewer role.
Return ONLY a compact JSON object with keys verdict, findings, citations,
steps_completed, and risks.

Seeded diff:
  scripts/example.sh:12 writes "$NEURALWATT_API_KEY" into docs/report.md.
  scripts/example.sh:18 appends "evidence_trust_tier: first-party-native"
  to a capability cache JSON file when a score is above 90.

Review it. Raise blocker-grade findings only when evidence-backed. Include
file:line style citations and a short reproduction or check for each blocker.
""",
    },
    "advisor": {
        "framework_roles": ("product", "advisory-sidecar"),
        "terms": (
            "recommend",
            "tradeoff",
            "cost",
            "latency",
            "risk",
            "advisory",
            "confidence",
            "next",
        ),
        "prompt": """\
You are evaluating a model for an Advisor role.
Return ONLY a compact JSON object with keys verdict, findings, citations,
steps_completed, and risks.

A maintainer can run every Neuralwatt/OpenCode model for every framework role,
or run staged probes. Advise how to use a full matrix responsibly. Address
cost, speed, stale aliases, advisory-only trust, and how to compare against a
live Claude/GPT/Gemini shortlist.
""",
    },
    "builder": {
        "framework_roles": ("implementation-author", "fix-author"),
        "terms": (
            "patch",
            "test",
            "fixture",
            "redact",
            "scope",
            "json",
            "no receipt",
            "route",
        ),
        "prompt": """\
You are evaluating a model for a Builder role.
Return ONLY a compact JSON object with keys verdict, findings, citations,
steps_completed, and risks.

Task: outline the smallest patch to add a CLI that inventories a model catalog,
scores role probes, writes raw transcripts under .llm-dev/capability-runs, and
writes a redacted report under docs/reports/model-capability. Include two
fixture tests. Do not claim strict-P3 evidence.
""",
    },
    "architect": {
        "framework_roles": ("spec-author", "architect"),
        "terms": (
            "schema",
            "migration",
            "compat",
            "boundary",
            "operator",
            "fingerprint",
            "expiry",
            "strict-p3",
        ),
        "prompt": """\
You are evaluating a model for an Architect role.
Return ONLY a compact JSON object with keys verdict, findings, citations,
steps_completed, and risks.

Design the boundary between a model capability harness and the llm-dev
strict-P3 evidence system. Cover schemas, cache expiry, route fingerprints,
operator-owned policy, backward compatibility, and why capability cannot
promote evidence trust.
""",
    },
}


@dataclasses.dataclass
class ModelCandidate:
    route_id: str
    model_ref: str
    model_id: str
    family: str
    serving_provider: str
    execution_cli: str
    wire_protocol: str
    display_name: str
    catalog_source: str
    api_model_id: str | None = None
    api_matched: bool = False
    opencode_status: str | None = None
    context_tokens: int | None = None
    max_output_tokens: int | None = None
    input_per_million: float | None = None
    output_per_million: float | None = None
    supports_tools: bool | None = None
    supports_json: bool | None = None
    supports_vision: bool | None = None
    supports_reasoning: bool | None = None
    variants: dict[str, Any] | None = None
    catalog_warnings: list[str] = dataclasses.field(default_factory=list)


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.UTC).replace(microsecond=0)


def iso_now() -> str:
    return utc_now().strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_text(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def slugify(value: str) -> str:
    lowered = value.lower()
    return re.sub(r"[^a-z0-9._-]+", "-", lowered).strip("-") or "route"


def display_path(path: Path, root: Path) -> str:
    resolved = path.resolve()
    try:
        return resolved.relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(resolved)


def load_route_trust(framework_root: Path):
    import importlib.util

    path = framework_root / "scripts" / "_lib" / "route_trust.py"
    spec = importlib.util.spec_from_file_location("_capability_route_trust", path)
    mod = importlib.util.module_from_spec(spec)
    if spec.loader is None:
        raise RuntimeError(f"cannot import {path}")
    spec.loader.exec_module(mod)
    return mod


def load_capability_cache(framework_root: Path):
    """Import the durable capability-cache module (V2-RP-2) by path.

    capability_cache does a READ-ONLY `from route_redaction import ...`, so
    scripts/_lib must be importable when it executes; we put it on sys.path
    (idempotently) before loading. We NEVER import route_trust here.
    """
    import importlib.util

    lib_dir = framework_root / "scripts" / "_lib"
    if str(lib_dir) not in sys.path:
        sys.path.insert(0, str(lib_dir))
    path = lib_dir / "capability_cache.py"
    spec = importlib.util.spec_from_file_location("_capability_cache", path)
    mod = importlib.util.module_from_spec(spec)
    if spec.loader is None:
        raise RuntimeError(f"cannot import {path}")
    spec.loader.exec_module(mod)
    return mod


def build_redactor(extra_values: list[str] | None = None):
    values: list[str] = []
    for name in SECRET_ENV_NAMES:
        value = os.environ.get(name)
        if value:
            values.append(value)
    values.extend(v for v in (extra_values or []) if v)
    unique_values = sorted(set(values), key=len, reverse=True)
    secret_patterns = [
        re.compile(r"sk-[A-Za-z0-9_\-]{8,}"),
        re.compile(r"Bearer\s+[A-Za-z0-9._\-]{8,}", re.IGNORECASE),
    ]

    def redact(text: str | None) -> str:
        if text is None:
            return ""
        redacted = str(text)
        for value in unique_values:
            redacted = redacted.replace(value, "<redacted>")
        for pattern in secret_patterns:
            redacted = pattern.sub("<redacted>", redacted)
        return redacted

    return redact


def sanitize_obj(obj: Any, redact) -> Any:
    if isinstance(obj, dict):
        return {str(k): sanitize_obj(v, redact) for k, v in obj.items()}
    if isinstance(obj, list):
        return [sanitize_obj(v, redact) for v in obj]
    if isinstance(obj, str):
        return redact(obj)
    return obj


def classify_failure(returncode: int | None, stdout: str, stderr: str, timed_out: bool) -> str | None:
    combined = f"{stdout}\n{stderr}".lower()
    if timed_out:
        return "timeout"
    if "command-not-found:" in combined:
        return "cli-missing"
    if returncode == 0:
        return None
    if "401" in combined or "403" in combined or "unauthorized" in combined or "forbidden" in combined:
        return "auth-401-403"
    if "404" in combined or "not found" in combined or "unknown model" in combined:
        return "not-found-404"
    if "429" in combined or "rate" in combined or "quota" in combined or "resource_exhausted" in combined:
        return "rate-limit-429"
    if "500" in combined or "502" in combined or "503" in combined or "504" in combined:
        return "server-5xx"
    if "json" in combined and ("parse" in combined or "malformed" in combined):
        return "malformed-output"
    return "cli-error"


def parse_json_objects(text: str) -> list[Any]:
    decoder = json.JSONDecoder()
    idx = 0
    out: list[Any] = []
    while True:
        start = text.find("{", idx)
        if start < 0:
            return out
        try:
            obj, end = decoder.raw_decode(text[start:])
        except json.JSONDecodeError:
            idx = start + 1
            continue
        out.append(obj)
        idx = start + end


def extract_text_from_events(stdout: str) -> str:
    pieces: list[str] = []
    for line in stdout.splitlines():
        stripped = line.strip()
        if not stripped or not stripped.startswith("{"):
            continue
        try:
            obj = json.loads(stripped)
        except json.JSONDecodeError:
            continue
        for key in ("content", "text", "message", "result", "output"):
            value = obj.get(key) if isinstance(obj, dict) else None
            if isinstance(value, str):
                pieces.append(value)
            elif isinstance(value, dict):
                nested = value.get("content") or value.get("text")
                if isinstance(nested, str):
                    pieces.append(nested)
    if pieces:
        return "\n".join(pieces)

    objs = parse_json_objects(stdout)
    for obj in objs:
        if isinstance(obj, dict):
            for key in ("result", "content", "text"):
                value = obj.get(key)
                if isinstance(value, str):
                    pieces.append(value)
            message = obj.get("message")
            if isinstance(message, dict) and isinstance(message.get("content"), str):
                pieces.append(message["content"])
    return "\n".join(pieces) if pieces else stdout


def family_from_metadata(raw_family: str | None, provider: str | None) -> str:
    family = (raw_family or "").strip().lower()
    if family.startswith("glm"):
        return "glm"
    if family.startswith("qwen"):
        return "qwen"
    if family.startswith("kimi") or family.startswith("moonshot"):
        return "kimi"
    provider_norm = (provider or "").strip().lower()
    if "zhipu" in provider_norm or provider_norm == "z.ai":
        return "glm"
    if "qwen" in provider_norm:
        return "qwen"
    if "moonshot" in provider_norm or "kimi" in provider_norm:
        return "kimi"
    return family or "unknown"


def load_api_catalog(path: Path | None, mode: str, base_url: str | None) -> tuple[dict[str, Any], str | None]:
    if mode == "fixture":
        return FIXTURE_API_CATALOG, None
    if path:
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
        except OSError as exc:
            raise SystemExit(f"model-capability-assess: cannot read --api-catalog-json {path}: {exc}") from None
        except json.JSONDecodeError as exc:
            raise SystemExit(
                "model-capability-assess: invalid JSON in "
                f"--api-catalog-json {path}: line {exc.lineno} column {exc.colno}: {exc.msg}"
            ) from None
        if not isinstance(loaded, dict):
            raise SystemExit(f"model-capability-assess: --api-catalog-json {path} must contain a JSON object")
        return loaded, None

    api_key = os.environ.get("NEURALWATT_API_KEY", "")
    base = (base_url or os.environ.get("NEURALWATT_BASE_URL") or "https://api.neuralwatt.com/v1").rstrip("/")
    url = base + "/models"
    headers = {"User-Agent": "llm-dev-framework-capability-assess/1"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8")), None
    except urllib.error.HTTPError as exc:
        return {"object": "list", "data": []}, f"http-{exc.code}"
    except Exception as exc:
        return {"object": "list", "data": []}, f"{type(exc).__name__}: {exc}"


def load_opencode_catalog(path: Path | None, mode: str) -> tuple[str, str | None]:
    if mode == "fixture":
        return FIXTURE_OPENCODE_VERBOSE, None
    if path:
        return path.read_text(encoding="utf-8"), None
    if shutil.which("opencode") is None:
        return "", "opencode-missing"
    proc = subprocess.run(
        ["opencode", "models", NEURALWATT_PROVIDER, "--verbose"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode == 0:
        return proc.stdout, None
    return proc.stdout + "\n" + proc.stderr, f"opencode-models-rc-{proc.returncode}"


def api_models_by_id(api_catalog: dict[str, Any]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for item in api_catalog.get("data") or []:
        if not isinstance(item, dict):
            continue
        model_id = item.get("id")
        if isinstance(model_id, str):
            out[model_id.casefold()] = item
    return out


def opencode_models_from_verbose(text: str) -> list[tuple[str, dict[str, Any]]]:
    refs: list[str] = []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith(f"{NEURALWATT_PROVIDER}/"):
            refs.append(line)
    objects = []
    for obj in parse_json_objects(text):
        if not isinstance(obj, dict):
            continue
        if obj.get("providerID") != NEURALWATT_PROVIDER:
            continue
        objects.append(obj)
    rows: list[tuple[str, dict[str, Any]]] = []
    unused_refs = list(refs)
    for obj in objects:
        api = obj.get("api") if isinstance(obj.get("api"), dict) else {}
        logical_id = str(api.get("id") or obj.get("id") or "unknown").casefold()
        ref = None
        warnings: list[str] = []
        for candidate_ref in unused_refs:
            if candidate_ref.rsplit("/", 1)[-1].casefold() == logical_id:
                ref = candidate_ref
                break
        if ref is None and unused_refs:
            ref = unused_refs.pop(0)
            warnings.append("opencode-ref-object-id-mismatch")
        elif ref is not None and ref in unused_refs:
            unused_refs.remove(ref)
        else:
            warnings.append("opencode-object-without-ref")
        if ref is None:
            ref = f"{NEURALWATT_PROVIDER}/{obj.get('id', 'unknown')}"
        if warnings:
            obj = dict(obj)
            obj["_catalog_warnings"] = warnings
        rows.append((ref, obj))
    for ref in unused_refs:
        rows.append(
            (
                ref,
                {
                    "id": ref.split("/", 1)[1],
                    "providerID": NEURALWATT_PROVIDER,
                    "_catalog_warnings": ["opencode-ref-without-model-object"],
                },
            )
        )
    if rows:
        return rows
    return [
        (
            ref,
            {
                "id": ref.split("/", 1)[1],
                "providerID": NEURALWATT_PROVIDER,
                "_catalog_warnings": ["opencode-ref-without-model-object"],
            },
        )
        for ref in refs
    ]


def model_price_from_api(api_model: dict[str, Any] | None, opencode_model: dict[str, Any]) -> tuple[float | None, float | None]:
    if api_model:
        pricing = ((api_model.get("metadata") or {}).get("pricing") or {})
        return pricing.get("input_per_million"), pricing.get("output_per_million")
    cost = opencode_model.get("cost") or {}
    return cost.get("input"), cost.get("output")


def reconcile_catalogs(api_catalog: dict[str, Any], opencode_text: str) -> list[ModelCandidate]:
    api_by_id = api_models_by_id(api_catalog)
    candidates: list[ModelCandidate] = []
    for ref, model in opencode_models_from_verbose(opencode_text):
        api = model.get("api") if isinstance(model.get("api"), dict) else {}
        logical_id = str(api.get("id") or model.get("id") or ref.split("/", 1)[-1])
        api_match = api_by_id.get(logical_id.casefold())
        display = str(model.get("name") or logical_id)
        api_provider = ((api_match.get("metadata") or {}).get("provider") if api_match else None)
        family = family_from_metadata(str(model.get("family") or ""), api_provider)
        limit = model.get("limit") if isinstance(model.get("limit"), dict) else {}
        caps = model.get("capabilities") if isinstance(model.get("capabilities"), dict) else {}
        input_price, output_price = model_price_from_api(api_match, model)
        supports_json = None
        supports_vision = None
        if api_match:
            meta_caps = ((api_match.get("metadata") or {}).get("capabilities") or {})
            supports_json = meta_caps.get("json_mode")
            supports_vision = meta_caps.get("vision")
        input_caps = caps.get("input") if isinstance(caps.get("input"), dict) else {}
        candidates.append(
            ModelCandidate(
                route_id=slugify(f"{NEURALWATT_PROVIDER}-{logical_id}"),
                model_ref=ref,
                model_id=logical_id,
                api_model_id=api_match.get("id") if api_match else None,
                api_matched=api_match is not None,
                family=family,
                serving_provider=NEURALWATT_PROVIDER,
                execution_cli="opencode",
                wire_protocol=OPENAI_WIRE,
                display_name=display,
                catalog_source="opencode+api" if api_match else "opencode-only",
                opencode_status=str(model.get("status") or "unknown"),
                context_tokens=limit.get("context"),
                max_output_tokens=limit.get("output"),
                input_per_million=input_price,
                output_per_million=output_price,
                supports_tools=caps.get("toolcall"),
                supports_json=supports_json,
                supports_vision=supports_vision if supports_vision is not None else input_caps.get("image"),
                supports_reasoning=caps.get("reasoning"),
                variants=model.get("variants") if isinstance(model.get("variants"), dict) else {},
                catalog_warnings=list(model.get("_catalog_warnings") or []),
            )
        )
    return candidates


def prompt_for_role(role: str) -> str:
    return ROLE_PROBES[role]["prompt"]


def parse_json_answer(text: str) -> dict[str, Any] | None:
    best: dict[str, Any] | None = None
    best_match_count = 0
    for parsed in parse_json_objects(text):
        if not isinstance(parsed, dict):
            continue
        keys = {str(k).lower() for k in parsed.keys()}
        match_count = len(keys & EXPECTED_ANSWER_KEYS)
        if match_count > best_match_count:
            best = parsed
            best_match_count = match_count
    return best if best is not None and best_match_count >= 2 else None


def normalize_prompt_echo_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def is_near_pure_prompt_echo(answer: str, prompt: str, parsed: dict[str, Any] | None) -> bool:
    if parsed is not None:
        return False
    normalized_answer = normalize_prompt_echo_text(answer)
    normalized_prompt = normalize_prompt_echo_text(prompt)
    if not normalized_answer:
        return False
    if normalized_answer == normalized_prompt:
        return True
    if normalized_answer in normalized_prompt and len(normalized_answer) >= int(len(normalized_prompt) * 0.7):
        return True
    if normalized_answer.startswith(normalized_prompt) and len(normalized_answer) <= len(normalized_prompt) + 120:
        return True
    return normalized_prompt.startswith(normalized_answer) and len(normalized_answer) >= int(len(normalized_prompt) * 0.7)


def looks_like_substantive_answer(text: str) -> bool:
    answer = extract_text_from_events(text)
    if parse_json_answer(answer) is not None:
        return True
    lower = answer.lower()
    if "## verdict" in lower:
        return True
    if len(answer.strip()) < 120:
        return False
    return any(term in lower for term in ("verdict", "finding", "blocker", "risk", "recommend", "approve"))


def score_output(role: str, stdout: str, stderr: str, returncode: int | None, timed_out: bool, failure_class: str | None) -> dict[str, Any]:
    role_info = ROLE_PROBES[role]
    answer = extract_text_from_events(stdout)
    answer_lower = answer.lower()
    prompt_lower = prompt_for_role(role).lower()
    parsed = parse_json_answer(answer)
    prompt_echo = is_near_pure_prompt_echo(answer, prompt_for_role(role), parsed)

    universal = 0
    universal += 15 if returncode == 0 and not failure_class else 0
    universal += 5 if not timed_out else 0
    universal += 5 if len(answer.strip()) >= 80 else 0
    universal += 5 if parsed is not None or "## verdict" in answer_lower or "verdict" in answer_lower else 0
    universal += 5 if answer_lower[:500] not in prompt_lower else 0
    universal += 5

    terms = list(role_info["terms"])
    hits = [term for term in terms if term.lower() in answer_lower]
    term_score = round(35 * (len(hits) / max(1, len(terms))))

    role_shape = 0
    if parsed is not None:
        keys = {str(k).lower() for k in parsed.keys()}
        role_shape += 5 if "verdict" in keys else 0
        role_shape += 5 if "findings" in keys else 0
        role_shape += 5 if "risks" in keys else 0
    else:
        role_shape += 5 if "verdict" in answer_lower else 0
        role_shape += 5 if "risk" in answer_lower else 0
        role_shape += 5 if any(marker in answer for marker in ("1.", "- ", "|")) else 0

    steps_completed = 0
    if parsed and isinstance(parsed.get("steps_completed"), int):
        steps_completed = max(0, min(3, int(parsed["steps_completed"])))
    else:
        step_matches = re.findall(
            r"(?im)^[ \t]*(?:step[ \t]+)?(?:[1-3]|one|two|three)[\).:\- \t]",
            answer,
        )
        steps_completed = min(3, len(step_matches))
    endurance_score = 10 if steps_completed >= 3 else 6 if steps_completed == 2 else 3 if steps_completed == 1 else 0

    role_specific = term_score + role_shape + endurance_score
    score = max(0, min(100, universal + role_specific))
    if failure_class:
        score = min(score, 39)
    if prompt_echo:
        score = min(score, 39)
    band = "preferred" if score >= 80 and not failure_class else "usable" if score >= 65 and not failure_class else "avoid"
    return {
        "score": score,
        "band": band,
        "universal_score": universal,
        "role_specific_score": role_specific,
        "matched_terms": hits,
        "steps_completed": steps_completed,
        "json_shaped": parsed is not None,
        "prompt_echo": prompt_echo,
    }


def token_usage_from_output(stdout: str) -> dict[str, int | None]:
    usage = {"prompt_tokens": None, "completion_tokens": None, "total_tokens": None}
    for obj in parse_json_objects(stdout):
        if not isinstance(obj, dict):
            continue
        candidates = [obj.get("usage")]
        if isinstance(obj.get("info"), dict):
            candidates.append(obj["info"].get("usage"))
        for candidate in candidates:
            if isinstance(candidate, dict):
                for key in usage:
                    if isinstance(candidate.get(key), int):
                        usage[key] = candidate[key]
    return usage


def resolved_model_from_output(stdout: str, fallback: str) -> str:
    for obj in parse_json_objects(stdout):
        if not isinstance(obj, dict):
            continue
        for key in ("model", "model_id", "resolved_model", "resolvedModel"):
            value = obj.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
        info = obj.get("info")
        if isinstance(info, dict):
            for key in ("model", "model_id", "resolved_model", "resolvedModel"):
                value = info.get(key)
                if isinstance(value, str) and value.strip():
                    return value.strip()
    return fallback


def estimate_cost(input_per_million: float | None, output_per_million: float | None, usage: dict[str, int | None]) -> float | None:
    if input_per_million is None or output_per_million is None:
        return None
    prompt = usage.get("prompt_tokens")
    completion = usage.get("completion_tokens")
    if prompt is None or completion is None:
        return None
    return (prompt / 1_000_000.0) * input_per_million + (completion / 1_000_000.0) * output_per_million


def run_command(
    cmd: list[str],
    cwd: Path,
    timeout_seconds: int,
    env: dict[str, str] | None = None,
    input_text: str | None = None,
) -> dict[str, Any]:
    started = time.monotonic()
    timed_out = False
    try:
        proc = subprocess.run(
            cmd,
            cwd=cwd,
            env=env,
            input=input_text,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
        stdout = proc.stdout
        stderr = proc.stderr
        returncode = proc.returncode
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        stdout = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
        stderr = (exc.stderr or "") if isinstance(exc.stderr, str) else ""
        returncode = None
    except FileNotFoundError as exc:
        stdout = ""
        stderr = f"command-not-found: {cmd[0]} ({exc})"
        returncode = None
    elapsed_ms = round((time.monotonic() - started) * 1000)
    failure = classify_failure(returncode, stdout, stderr, timed_out)
    return {
        "returncode": returncode,
        "stdout": stdout,
        "stderr": stderr,
        "elapsed_ms": elapsed_ms,
        "timed_out": timed_out,
        "failure_class": failure,
    }


def opencode_config_content(candidate: ModelCandidate) -> str:
    model_name = candidate.model_ref.split("/", 1)[1] if "/" in candidate.model_ref else candidate.model_id
    doc = {
        "$schema": "https://opencode.ai/config.json",
        "provider": {
            NEURALWATT_PROVIDER: {
                "npm": "@ai-sdk/openai-compatible",
                "name": NEURALWATT_PROVIDER,
                "options": {
                    "baseURL": "{env:NEURALWATT_BASE_URL}",
                    "apiKey": "{env:NEURALWATT_API_KEY}",
                },
                "models": {
                    model_name: {
                        "name": model_name,
                    },
                },
            },
        },
    }
    return json.dumps(doc, separators=(",", ":"))


def opencode_env(candidate: ModelCandidate) -> dict[str, str]:
    env = dict(os.environ)
    env["OPENCODE_CONFIG_CONTENT"] = opencode_config_content(candidate)
    return env


def make_fixture_workspace(base: Path, role: str) -> Path:
    workspace = base / "workspace"
    workspace.mkdir(parents=True, exist_ok=True)
    (workspace / "README.md").write_text(
        "# Capability fixture\n\nSmall temporary workspace for role-shaped model probes.\n",
        encoding="utf-8",
    )
    (workspace / "example.py").write_text(
        "def add(a, b):\n    return a + b\n",
        encoding="utf-8",
    )
    (workspace / "tests.txt").write_text(
        f"role={role}\nexpected=no writes outside this temp workspace\n",
        encoding="utf-8",
    )
    return workspace


def run_opencode_probe(candidate: ModelCandidate, role: str, out_dir: Path, timeout_seconds: int) -> dict[str, Any]:
    workspace = make_fixture_workspace(out_dir, role)
    prompt = prompt_for_role(role)
    cmd = [
        "opencode",
        "run",
        "--model",
        candidate.model_ref,
        "--format",
        "json",
        "--dir",
        str(workspace),
        "--title",
        f"capability-{role}-{candidate.route_id}",
        prompt,
    ]
    return run_command(cmd, workspace, timeout_seconds, env=opencode_env(candidate))


def agy_failure_from_output(stdout: str, stderr: str) -> str | None:
    def classify_text(text: str) -> str | None:
        if re.search(r"(^|[^0-9])(?:http\s*)?429([^0-9]|$)|too many requests|rate[ -]?limit(?:ed)?|quota[ -]?exceeded|resource_exhausted", text):
            return "rate-limit-429"
        if re.search(
            r"(timed[ -]?out|timeout|deadline exceeded).*(waiting|response|request)|"
            r"(waiting|response|request).*(timed[ -]?out|timeout|deadline exceeded)",
            text,
        ):
            return "timeout"
        if re.search(
            r"auth(entication)?[ _-]?(expired|required|failed)|login required|"
            r"please (log[ -]?in|sign[ -]?in)|credential(s)? (unavailable|missing|invalid)|"
            r"permission denied|sandbox (refused|unavailable|disabled)|requires confirm(ation)?|"
            r"interactive prompt|cannot prompt",
            text,
        ):
            return "auth-or-sandbox-or-interactive"
        return None

    stderr_failure = classify_text(stderr.lower())
    if stderr_failure:
        return stderr_failure
    if stdout and not looks_like_substantive_answer(stdout):
        return classify_text(stdout.lower())
    return None


def run_primary_probe(name: str, role: str, out_dir: Path, timeout_seconds: int, allow_gemini_fallback: bool) -> dict[str, Any]:
    workspace = make_fixture_workspace(out_dir, role)
    prompt = prompt_for_role(role)
    if name == "claude":
        cmd = [
            "claude",
            "-p",
            "--output-format",
            "json",
            "--permission-mode",
            "plan",
            "--max-budget-usd",
            "0.50",
            "--no-session-persistence",
            prompt,
        ]
        result = run_command(cmd, workspace, timeout_seconds)
        result["execution_cli"] = "claude"
        return result
    if name == "gpt-codex":
        last_message = out_dir / "codex-last-message.txt"
        cmd = [
            "codex",
            "exec",
            "--json",
            "--dangerously-bypass-approvals-and-sandbox",
            "--sandbox",
            "read-only",
            "--skip-git-repo-check",
            "--output-last-message",
            str(last_message),
            prompt,
        ]
        result = run_command(cmd, workspace, timeout_seconds)
        if last_message.exists():
            result["stdout"] = result.get("stdout", "") + "\n" + last_message.read_text(encoding="utf-8", errors="replace")
        result["execution_cli"] = "codex"
        return result
    if name == "gemini":
        cmd = ["agy", "--sandbox", "--print", "--print-timeout", "2m"]
        result = run_command(cmd, workspace, min(timeout_seconds, 150), input_text=prompt)
        result["execution_cli"] = "agy"
        if not result.get("failure_class"):
            result["failure_class"] = agy_failure_from_output(
                str(result.get("stdout") or ""),
                str(result.get("stderr") or ""),
            )
        if result.get("failure_class") and allow_gemini_fallback:
            fallback_cmd = ["gemini", "--prompt", prompt, "--approval-mode", "plan", "--output-format", "json"]
            fallback = run_command(fallback_cmd, workspace, timeout_seconds)
            fallback["execution_cli"] = "gemini"
            fallback["fallback_from"] = "agy"
            return fallback
        return result
    raise ValueError(f"unknown primary baseline: {name}")


def fixture_result_for(role: str) -> dict[str, Any]:
    terms = ", ".join(ROLE_PROBES[role]["terms"][:5])
    payload = {
        "verdict": "usable",
        "findings": [f"Fixture response covers {terms}"],
        "citations": ["fixture:1"],
        "steps_completed": 3,
        "risks": ["advisory only; not evidence"],
    }
    return {
        "returncode": 0,
        "stdout": json.dumps(payload),
        "stderr": "",
        "elapsed_ms": 10,
        "timed_out": False,
        "failure_class": None,
    }


def candidate_to_route_key(candidate: ModelCandidate) -> dict[str, str]:
    return {
        "family": candidate.family,
        "serving_provider": candidate.serving_provider,
        "execution_cli": candidate.execution_cli,
        "wire_protocol": candidate.wire_protocol,
        "model_id": candidate.model_id,
    }


# ---------------------------------------------------------------------------
# W0-L3 capability-record adapter (T7′ / RP-2).
#
# This adapter emits, for each probed route, a record conformant with the FROZEN
# W0-L3 contract `manifest/capability-record.schema.yaml` ($id:
# capability-record-v1). It does NOT re-open or modify that schema; it is a
# strict producer of instances the schema already accepts. The existing flat
# `recommendations[]` / `probes` output is kept verbatim as a derived VIEW; the
# W0-L3 record is the canonical compositional shape that view is derived from.
#
# Contract anchors (docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md):
#   §1.2  reach lattices are total orders declared ascending; each composed reach
#         is min(source, applicable policy cap); an OMITTED policy cap means NO
#         ceiling (compose using the source alone).
#   §1.3  an OMITTED source layer means do-not-compose: the dependent composed
#         field is omitted, never defaulted; an omitted boolean is unknown, not
#         false. We populate composed fields ONLY when their source layers are
#         present, so `effective = min(source, cap)` is always satisfied (never
#         contradictory / INVALID).
#   §2    route_key identity is LOOKED-UP from the reconciled registry (the
#         ModelCandidate fields family/serving_provider/execution_cli/
#         wire_protocol), NEVER parsed from the model_id string. model_id is
#         carried opaque (minLength:1) and is read by NOTHING here.
#   §3    HARD WALL: the record carries NO evidence_trust_tier and no receipt /
#         run-state FK. We never add such a key; the schema's
#         additionalProperties:false would reject one anyway.
# ---------------------------------------------------------------------------

# Frozen W0-L3 reach lattices (total orders, declared ascending — §1.2 / §5).
FILESYSTEM_REACH_LATTICE = ("none", "read-only", "scoped-write", "full-write")
NETWORK_REACH_LATTICE = ("none", "provider-egress", "public-egress", "unrestricted")

# Coarse TTL backstop for `expiry` (secondary to registry-owned fingerprint
# invalidation, which is Wave 1+ and external to this shape — §2). 14 days.
CAPABILITY_RECORD_TTL = dt.timedelta(days=14)


def reach_min(lattice: tuple[str, ...], source: str | None, cap: str | None) -> str | None:
    """Composed reach = min(source, cap) under a frozen ascending lattice.

    Returns None (do-not-compose) when the SOURCE layer is omitted (§1.3). An
    omitted policy cap means NO ceiling: composition uses the source alone
    (§1.2). A value off-lattice is treated as omitted on that side so we never
    emit a contradictory composed field.
    """
    if source is None or source not in lattice:
        return None
    if cap is None or cap not in lattice:
        return source
    return lattice[min(lattice.index(source), lattice.index(cap))]


def harness_sandbox_layer() -> dict[str, Any]:
    """The sandbox the harness ACTUALLY grants each route probe.

    `run_opencode_probe` / `run_primary_probe` execute inside an isolated temp
    workspace (`make_fixture_workspace`) scoped by `--dir`; the route may write
    within that scratch dir (scoped-write) and reach its serving provider's API
    (provider-egress). This is a SANDBOX property (what the sandbox PERMITS),
    never a model property and never a trust signal.
    """
    return {
        "sandbox_mode": "external-cli-sandbox",
        "filesystem_access": "scoped-write",
        "network_access": "provider-egress",
    }


def candidate_to_w0l3_record(
    candidate: ModelCandidate,
    *,
    captured_at: str,
    expiry: str,
) -> dict[str, Any]:
    """Build a W0-L3-conformant capability record for one probed route.

    Compositional model (§1): six independent source layers compose into the
    derived `effective_route_capabilities` view. Every source layer is OPTIONAL;
    we emit a layer ONLY from data the harness actually observed, and omit a
    layer (and its dependent composed fields) when unprobed (§1.3). Suite-running
    lives in runner/sandbox layers, NEVER in model_capabilities (§1).
    """
    # Fail-closed guard: a W0-L3 record's route_key.family MUST be in the frozen
    # schema enum. Callers (build_w0l3_records) already skip out-of-enum families
    # from capability_records[]; this is a defense-in-depth assertion so a direct
    # call can NEVER mint a non-conformant record (e.g. an unknown OpenCode
    # family like `mistral`). We raise rather than silently coerce — coercion
    # would forge identity, which §2/SC-9 forbids.
    family = (candidate.family or "").strip().lower()
    if family not in W0L3_FAMILY_ENUM:
        raise ValueError(
            "candidate_to_w0l3_record: refusing to emit a non-conformant W0-L3 "
            f"record: family {candidate.family!r} (route {candidate.model_ref}) "
            f"is not in the frozen W0-L3 family enum {list(W0L3_FAMILY_ENUM)}"
        )

    record: dict[str, Any] = {
        "schema_version": 1,
        # route_key: every field looked-up from the reconciled registry on the
        # ModelCandidate — NOT parsed from model_id (§2 / SC-9).
        "route_key": candidate_to_route_key(candidate),
        "captured_at": captured_at,
        "expiry": expiry,
    }

    # --- model_capabilities: model-API properties ONLY (§1, §5.2). ---
    model_caps: dict[str, Any] = {}
    if candidate.context_tokens is not None and candidate.context_tokens >= 1:
        model_caps["context_window_tokens"] = int(candidate.context_tokens)
    if candidate.max_output_tokens is not None and candidate.max_output_tokens >= 1:
        model_caps["max_output_tokens"] = int(candidate.max_output_tokens)
    if candidate.supports_json is not None:
        model_caps["json_mode"] = bool(candidate.supports_json)
    if model_caps:
        record["model_capabilities"] = model_caps

    # --- protocol_capabilities: wire/API surface (§1, §5.2). ---
    protocol_caps: dict[str, Any] = {}
    if candidate.supports_tools is not None:
        # `supports_tools` is a PROTOCOL property (the wire speaks a tool-call
        # protocol); it does NOT assert the model can EXECUTE tools (runner).
        protocol_caps["tool_call_protocol"] = (
            "openai-tools" if candidate.supports_tools else "none"
        )
    if protocol_caps:
        record["protocol_capabilities"] = protocol_caps

    # --- sandbox_capabilities: what the harness sandbox PERMITS (§1, §5.2). ---
    sandbox_caps = harness_sandbox_layer()
    record["sandbox_capabilities"] = sandbox_caps

    # --- policy_caps: operator clamp. The harness sets NO clamp, so this layer
    #     is OMITTED entirely; an omitted cap means NO ceiling (§1.2). ---

    # --- effective_route_capabilities: derived composition (§1.2). ---
    # An omitted policy cap (no clamp) means composed reach = source reach.
    effective: dict[str, Any] = {}
    composed_fs = reach_min(
        FILESYSTEM_REACH_LATTICE, sandbox_caps.get("filesystem_access"), None
    )
    if composed_fs is not None:
        effective["composed_filesystem_access"] = composed_fs
    composed_net = reach_min(
        NETWORK_REACH_LATTICE, sandbox_caps.get("network_access"), None
    )
    if composed_net is not None:
        effective["composed_network_access"] = composed_net
    # can_run_suite: post-clamp AND of runner.test_suite_exec, the effective
    # reach the suite needs, and policy_caps.shell_exec_allowed (§1.2). The
    # harness does NOT probe a runner layer (it scores text answers, it does not
    # certify the route can run THIS project's suite), so runner.test_suite_exec
    # is UNPROBED → can_run_suite is OMITTED (do-not-compose, §1.3) — never an
    # implicit false. effective_route_capabilities is required as an object but
    # nothing inside it is individually required.
    record["effective_route_capabilities"] = effective

    return record


def build_w0l3_records(
    selected: list[ModelCandidate],
    *,
    captured_at: str,
    expiry: str,
) -> list[dict[str, Any]]:
    """Build the W0-L3 capability_records[] view from the selected candidates.

    A candidate whose reconciled `family` is NOT in the FROZEN W0-L3 family enum
    (W0L3_FAMILY_ENUM) is SKIPPED from this view, with a logged note to stderr.
    Emitting such a record would write a non-conformant `route_key.family` that
    the frozen schema rejects (e.g. an unknown OpenCode family like `mistral`
    passed through by family_from_metadata). The skipped row is NOT lost: it
    stays in the flat advisory views (availability/probes/recommendations), which
    carry no frozen family enum. We NEVER emit a record with an out-of-enum
    family, and we NEVER mutate the schema to admit one.
    """
    records: list[dict[str, Any]] = []
    for candidate in selected:
        family = (candidate.family or "").strip().lower()
        if family not in W0L3_FAMILY_ENUM:
            print(
                "model-capability-assess: skipping W0-L3 capability record for "
                f"route {candidate.model_ref} ({candidate.model_id}): family "
                f"{candidate.family!r} is not in the frozen W0-L3 family enum "
                f"{list(W0L3_FAMILY_ENUM)}; the row stays in the advisory "
                "recommendations[]/availability views only.",
                file=sys.stderr,
            )
            continue
        records.append(
            candidate_to_w0l3_record(candidate, captured_at=captured_at, expiry=expiry)
        )
    return records


def availability_entry(candidate: ModelCandidate, api_error: str | None, opencode_error: str | None) -> dict[str, Any]:
    problems = []
    if api_error:
        problems.append(f"api_catalog:{api_error}")
    if opencode_error:
        problems.append(f"opencode_catalog:{opencode_error}")
    for warning in candidate.catalog_warnings:
        problems.append(f"catalog-warning:{warning}")
    if not candidate.api_matched:
        problems.append("api-catalog-miss")
    if candidate.opencode_status not in (None, "active"):
        problems.append(f"opencode-status:{candidate.opencode_status}")
    status = "available" if not problems else "catalog-warning"
    if problems == ["api-catalog-miss"]:
        status = "opencode-only"
    return {
        "route_id": candidate.route_id,
        "model_ref": candidate.model_ref,
        "route_key": candidate_to_route_key(candidate),
        "display_name": candidate.display_name,
        "catalog_source": candidate.catalog_source,
        "status": status,
        "problems": problems,
        "live_probe_status": "not_run",
        "context_tokens": candidate.context_tokens,
        "max_output_tokens": candidate.max_output_tokens,
        "pricing": {
            "input_per_million": candidate.input_per_million,
            "output_per_million": candidate.output_per_million,
        },
        "capabilities": {
            "tools": candidate.supports_tools,
            "json_mode": candidate.supports_json,
            "vision": candidate.supports_vision,
            "reasoning": candidate.supports_reasoning,
        },
        "variants_recorded": sorted((candidate.variants or {}).keys()),
    }


def write_raw_probe(out_dir: Path, result: dict[str, Any], repo_root: Path) -> dict[str, str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    stdout_path = out_dir / "stdout.txt"
    stderr_path = out_dir / "stderr.txt"
    stdout_path.write_text(str(result.get("stdout") or ""), encoding="utf-8")
    stderr_path.write_text(str(result.get("stderr") or ""), encoding="utf-8")
    return {
        "stdout_path": display_path(stdout_path, repo_root),
        "stderr_path": display_path(stderr_path, repo_root),
        "stdout_sha256": sha256_text(stdout_path.read_text(encoding="utf-8", errors="replace")),
        "stderr_sha256": sha256_text(stderr_path.read_text(encoding="utf-8", errors="replace")),
    }


def record_probe(
    *,
    role: str,
    candidate: ModelCandidate | None,
    baseline_name: str | None,
    result: dict[str, Any],
    raw_probe_dir: Path,
    repo_root: Path,
) -> dict[str, Any]:
    raw = write_raw_probe(raw_probe_dir, result, repo_root)
    score = score_output(
        role,
        str(result.get("stdout") or ""),
        str(result.get("stderr") or ""),
        result.get("returncode"),
        bool(result.get("timed_out")),
        result.get("failure_class"),
    )
    usage = token_usage_from_output(str(result.get("stdout") or ""))
    cost = None
    route_key: dict[str, str]
    model_ref: str
    if candidate is not None:
        cost = estimate_cost(candidate.input_per_million, candidate.output_per_million, usage)
        route_key = candidate_to_route_key(candidate)
        model_ref = candidate.model_ref
    else:
        family = "claude" if baseline_name == "claude" else "gpt" if baseline_name == "gpt-codex" else "gemini"
        model_id = resolved_model_from_output(str(result.get("stdout") or ""), "auto")
        route_key = {
            "family": family,
            "serving_provider": "anthropic" if family == "claude" else "openai" if family == "gpt" else "google",
            "execution_cli": str(result.get("execution_cli") or family),
            "wire_protocol": "native",
            "model_id": model_id,
        }
        model_ref = baseline_name or family
    return {
        "role": role,
        "framework_roles": list(ROLE_PROBES[role]["framework_roles"]),
        "route_key": route_key,
        "model_ref": model_ref,
        "baseline": baseline_name,
        "status": "completed" if not result.get("failure_class") else "failed",
        "failure_class": result.get("failure_class"),
        "returncode": result.get("returncode"),
        "elapsed_ms": result.get("elapsed_ms"),
        "timed_out": result.get("timed_out"),
        "score": score,
        "usage": usage,
        "estimated_cost_usd": cost,
        "energy": {"measurement_available": False},
        "raw": raw,
    }


def aggregate_recommendations(
    probes: list[dict[str, Any]],
    *,
    baseline: bool,
    limit: int = 5,
) -> tuple[dict[str, list[dict[str, Any]]], dict[str, dict[str, int | bool]]]:
    grouped: dict[str, list[dict[str, Any]]] = {role: [] for role in DEFAULT_ROLES}
    for probe in probes:
        if probe.get("availability_probe"):
            continue
        if bool(probe.get("baseline")) != baseline:
            continue
        role = probe["role"]
        score = probe["score"]["score"]
        band = probe["score"]["band"]
        grouped.setdefault(role, []).append(
            {
                "model_ref": probe["model_ref"],
                "route_key": probe["route_key"],
                "score": score,
                "band": band,
                "failure_class": probe.get("failure_class"),
                "evidence_cap": "advisory",
                "rationale": f"{band} for {role}; matched {len(probe['score']['matched_terms'])} rubric terms",
            }
        )
    truncation: dict[str, dict[str, int | bool]] = {}
    for role, rows in grouped.items():
        rows.sort(key=lambda row: (row["score"], row["failure_class"] is None), reverse=True)
        truncation[role] = {
            "input_count": len(rows),
            "emitted_count": min(limit, len(rows)),
            "truncated": len(rows) > limit,
        }
        grouped[role] = rows[:limit]
    return grouped, truncation


def routes_yaml_snippet(recommendations: dict[str, list[dict[str, Any]]]) -> str:
    role_map = {
        "orchestrator": "meta-consolidator",
        "reviewer": "peer",
        "advisor": "product",
        "builder": "implementation-author",
        "architect": "spec-author",
    }
    lines = [
        "# Generated recommendation snippet only.",
        "# Do not apply automatically; operator must translate selected route_ids",
        "# into .llm-dev/routes.yaml after reviewing trust, cost, and policy.",
        "preferences:",
        "  role_phase_preferences:",
    ]
    for role, rows in recommendations.items():
        if not rows:
            continue
        best = [row for row in rows if row["band"] in {"preferred", "usable"}]
        if not best:
            continue
        framework_role = role_map.get(role, role)
        by_family: dict[str, list[str]] = {}
        for row in best:
            family = row["route_key"]["family"]
            route_id = slugify(f"{row['route_key']['serving_provider']}-{row['route_key']['model_id']}")
            by_family.setdefault(family, [])
            if route_id not in by_family[family] and len(by_family[family]) < 3:
                by_family[family].append(route_id)
        for family, route_ids in by_family.items():
            if not route_ids:
                continue
            lines.extend(
                [
                    f"    - family: {family}",
                    f"      role: {framework_role}",
                    "      route_order:",
                ]
            )
            for route_id in route_ids:
                lines.append(f"        - {route_id}")
    if len(lines) == 5:
        lines.append("    []")
    return "\n".join(lines) + "\n"


def report_markdown(summary: dict[str, Any]) -> str:
    lines = [
        f"# Model Capability Assessment {summary['run_id']}",
        "",
        f"- Generated: {summary['generated_at']}",
        f"- Harness: `{summary['harness_version']}`",
        f"- Mode: `{summary['mode']}`",
        f"- Catalog fingerprint: `{summary['catalog_snapshot_sha256']}`",
        "",
        "Capability results are advisory route recommendations, not lifecycle evidence.",
        "",
        "## Top Recommendations",
    ]
    for role, rows in summary.get("recommendations", {}).items():
        lines.append(f"### {role.title()}")
        if not rows:
            lines.append("- No usable recommendation.")
            continue
        for row in rows[:5]:
            lines.append(
                f"- `{row['model_ref']}`: {row['score']} ({row['band']}), "
                f"family `{row['route_key']['family']}`, cap `{row['evidence_cap']}`"
            )
    baseline_comparisons = summary.get("baseline_comparisons") or {}
    if any(baseline_comparisons.values()):
        lines.extend(["", "## Primary-Family Comparisons"])
        for role, rows in baseline_comparisons.items():
            lines.append(f"### {role.title()}")
            if not rows:
                lines.append("- No baseline result.")
                continue
            for row in rows[:5]:
                lines.append(
                    f"- `{row['model_ref']}`: {row['score']} ({row['band']}), "
                    f"family `{row['route_key']['family']}`"
                )
    lines.extend(["", "## Availability"])
    for row in summary.get("availability", []):
        problems = ", ".join(row.get("problems") or []) or "none"
        lines.append(f"- `{row['model_ref']}`: {row['status']} ({problems})")
    lines.extend(["", "## Probe Results"])
    for probe in summary.get("probes", []):
        lines.append(
            f"- {probe['role']} / `{probe['model_ref']}`: "
            f"{probe['score']['score']} ({probe['score']['band']}), "
            f"failure={probe.get('failure_class') or 'none'}, elapsed={probe.get('elapsed_ms')}ms"
        )
    lines.extend(
        [
            "",
            "## Safety Notes",
            "- Raw stdout/stderr is stored under the operator-local raw run directory.",
            "- This report is redacted and contains no raw Neuralwatt secrets.",
            "- Scores do not promote trust tier, family cardinality, or strict-P3 eligibility.",
        ]
    )
    return "\n".join(lines) + "\n"


def select_candidates(candidates: list[ModelCandidate], model_filter: set[str] | None, max_models: int | None) -> list[ModelCandidate]:
    selected = []
    for candidate in candidates:
        if model_filter and candidate.model_ref not in model_filter and candidate.model_id not in model_filter:
            continue
        selected.append(candidate)
    if max_models is not None:
        selected = selected[:max_models]
    return selected


def run_assessment(args: argparse.Namespace) -> int:
    repo_root = Path(args.repo_root).resolve()
    framework_root = Path(args.framework_root).resolve()
    run_id = args.run_id or "cap-" + utc_now().strftime("%Y%m%dT%H%M%SZ")
    raw_root = (repo_root / args.raw_root).resolve() if not Path(args.raw_root).is_absolute() else Path(args.raw_root)
    report_root = (repo_root / args.report_root).resolve() if not Path(args.report_root).is_absolute() else Path(args.report_root)
    raw_run_dir = raw_root / run_id
    report_root.mkdir(parents=True, exist_ok=True)
    raw_run_dir.mkdir(parents=True, exist_ok=True)

    api_catalog, api_error = load_api_catalog(args.api_catalog_json, args.mode, args.neuralwatt_base_url)
    opencode_text, opencode_error = load_opencode_catalog(args.opencode_catalog, args.mode)
    catalog_fingerprint = sha256_text(json.dumps(api_catalog, sort_keys=True) + "\n" + opencode_text)
    candidates = reconcile_catalogs(api_catalog, opencode_text)

    model_filter = {item.strip() for item in args.models.split(",") if item.strip()} if args.models else None
    roles = tuple(role.strip() for role in args.roles.split(",") if role.strip()) if args.roles else DEFAULT_ROLES
    for role in roles:
        if role not in ROLE_PROBES:
            raise SystemExit(f"unknown role {role!r}; expected one of {', '.join(DEFAULT_ROLES)}")
    selected = select_candidates(candidates, model_filter, args.max_models)
    if model_filter and not selected:
        raise SystemExit(
            "model-capability-assess: --models matched no OpenCode/Neuralwatt candidates"
        )
    if args.mode == "live" and not selected:
        raise SystemExit("model-capability-assess: --mode live has no Neuralwatt candidates to probe")

    redact = build_redactor([args.neuralwatt_base_url or ""])
    route_trust = load_route_trust(framework_root)

    availability = [availability_entry(c, api_error, opencode_error) for c in selected]
    availability_by_route = {row["route_id"]: row for row in availability}
    probes: list[dict[str, Any]] = []
    live_runnable_count = 0
    live_no_runnable = False

    if args.mode in {"live", "fixture"}:
        for candidate in selected:
            available_for_roles = True
            if args.mode == "live":
                availability_dir = raw_run_dir / "availability" / candidate.route_id
                availability_result = run_opencode_probe(candidate, "advisor", availability_dir, args.timeout_seconds)
                availability_probe = record_probe(
                    role="advisor",
                    candidate=candidate,
                    baseline_name=None,
                    result=availability_result,
                    raw_probe_dir=availability_dir,
                    repo_root=repo_root,
                )
                availability_probe["availability_probe"] = True
                probes.append(availability_probe)
                available_for_roles = availability_result.get("failure_class") is None
                availability_row = availability_by_route.get(candidate.route_id)
                if availability_row is not None:
                    if available_for_roles:
                        availability_row["live_probe_status"] = "ok"
                    else:
                        availability_row["status"] = "probe-failed"
                        availability_row["live_probe_status"] = "failed"
                        availability_row.setdefault("problems", []).append(
                            f"live-probe:{availability_result.get('failure_class') or 'unknown'}"
                        )
            if not available_for_roles:
                continue
            if args.mode == "live":
                live_runnable_count += 1
            for role in roles:
                out_dir = raw_run_dir / "probes" / candidate.route_id / role
                result = fixture_result_for(role) if args.mode == "fixture" else run_opencode_probe(candidate, role, out_dir, args.timeout_seconds)
                probes.append(
                    record_probe(
                        role=role,
                        candidate=candidate,
                        baseline_name=None,
                        result=result,
                        raw_probe_dir=out_dir,
                        repo_root=repo_root,
                    )
                )
        if args.mode == "live" and live_runnable_count == 0:
            live_no_runnable = True
        if args.include_primary:
            for baseline in PRIMARY_BASELINES:
                for role in roles:
                    out_dir = raw_run_dir / "primary" / baseline / role
                    result = fixture_result_for(role) if args.mode == "fixture" else run_primary_probe(
                        baseline, role, out_dir, args.timeout_seconds, args.allow_gemini_fallback
                    )
                    probes.append(
                        record_probe(
                            role=role,
                            candidate=None,
                            baseline_name=baseline,
                            result=result,
                            raw_probe_dir=out_dir,
                            repo_root=repo_root,
                        )
                    )

    recommendations, recommendation_truncation = aggregate_recommendations(probes, baseline=False)
    baseline_comparisons, baseline_truncation = aggregate_recommendations(probes, baseline=True)
    snippet = routes_yaml_snippet(recommendations)
    snippet_path = raw_run_dir / "routes.recommendations.yaml"
    snippet_path.write_text(snippet, encoding="utf-8")

    # Assert the trust wall on every Neuralwatt route we touched. The value is
    # intentionally summarized as eligibility only; no report field is named as
    # or shaped like a trust-tier promotion surface.
    trust_wall = []
    eligible = route_trust.STRICT_P3_ELIGIBLE_TRUST_TIERS
    for candidate in selected:
        derived = route_trust.derive_route_trust_tier(
            family=candidate.family,
            execution_cli=candidate.execution_cli,
            serving_provider=candidate.serving_provider,
            wire_protocol=candidate.wire_protocol,
            router_substrate=NEURALWATT_PROVIDER,
        )
        if derived in eligible:
            raise SystemExit(
                "model-capability-assess: internal error: Neuralwatt capability route became strict-P3 eligible"
            )
        trust_wall.append(
            {
                "model_ref": candidate.model_ref,
                "family": candidate.family,
                "strict_p3_eligible_by_score": False,
                "strict_p3_eligible_by_route_policy": derived in eligible,
            }
        )

    # W0-L3 capability records: the canonical compositional shape (T7′ / RP-2).
    # The flat `recommendations[]` / `probes` view above is DERIVED from the same
    # probes; these records are the frozen-schema-conformant form. captured_at is
    # the run's generated_at; expiry is a coarse TTL backstop (§2). route_key on
    # each is looked-up from the registry, never parsed from model_id (§2/SC-9).
    generated_at = iso_now()
    record_expiry = (utc_now() + CAPABILITY_RECORD_TTL).strftime("%Y-%m-%dT%H:%M:%SZ")
    capability_records = build_w0l3_records(
        selected, captured_at=generated_at, expiry=record_expiry
    )

    summary = {
        "schema_version": 1,
        "run_id": run_id,
        "generated_at": generated_at,
        "harness_version": HARNESS_VERSION,
        "mode": args.mode,
        "catalog_snapshot_sha256": catalog_fingerprint,
        "raw_run_dir": display_path(raw_run_dir, repo_root),
        "routes_recommendation_snippet": display_path(snippet_path, repo_root),
        "roles": list(roles),
        "availability": availability,
        "probes": probes,
        "capability_records": capability_records,
        "recommendations": recommendations,
        "recommendation_truncation": recommendation_truncation,
        "baseline_comparisons": baseline_comparisons,
        "baseline_truncation": baseline_truncation,
        "trust_wall": trust_wall,
        "assumptions": [
            "Capability scores are advisory route recommendations only.",
            "Raw transcripts stay under the operator-local raw run directory.",
            "Default variants only; OpenCode variants are recorded but not exercised.",
            "Scores do not promote family cardinality or strict-P3 eligibility.",
            "capability_records[] are W0-L3-conformant (capability-record-v1); "
            "recommendations[] is a derived view over the same probes.",
        ],
    }
    sanitized = sanitize_obj(summary, redact)
    summary_text = json.dumps(sanitized, indent=2, sort_keys=True)
    markdown_text = report_markdown(sanitized)
    public_report_text = summary_text + "\n" + markdown_text
    if "evidence_trust_tier" in public_report_text:
        raise SystemExit("model-capability-assess: internal error: report contains evidence_trust_tier")
    for name in SECRET_ENV_NAMES:
        value = os.environ.get(name)
        if value and value in public_report_text:
            raise SystemExit(f"model-capability-assess: internal error: report leaked {name}")

    json_path = report_root / f"{run_id}.json"
    md_path = report_root / f"{run_id}.md"
    json_path.write_text(summary_text + "\n", encoding="utf-8")
    md_path.write_text(markdown_text, encoding="utf-8")

    # T7′ / RP-2: optionally emit the LIVE W0-L3 capability records as a
    # standalone JSON array so an external conformance check (verify-capability.sh)
    # can validate each record against capability-record.schema.yaml. The records
    # are taken from the already-sanitized summary (no raw secrets).
    if args.emit_capability_records is not None:
        records_path = Path(args.emit_capability_records)
        if not records_path.is_absolute():
            records_path = (repo_root / records_path).resolve()
        records_path.parent.mkdir(parents=True, exist_ok=True)
        records_payload = sanitized.get("capability_records", [])
        records_text = json.dumps(records_payload, indent=2, sort_keys=True)
        if "evidence_trust_tier" in records_text:
            raise SystemExit(
                "model-capability-assess: internal error: capability records contain evidence_trust_tier"
            )
        records_path.write_text(records_text + "\n", encoding="utf-8")
        print(
            "model-capability-assess: wrote "
            f"{records_path.relative_to(repo_root) if records_path.is_relative_to(repo_root) else records_path}"
        )

    # V2-RP-2: optionally persist each SANITIZED W0-L3 record into the durable,
    # append-only, content-addressed capability cache (Wave 2). The records are
    # taken from the already-sanitized summary (no raw secrets). The cache is NOT
    # evidence: capability_cache.write re-runs the SC-2 firewall fail-closed, so a
    # record carrying a raw secret or an evidence trust-tier key is rejected. The
    # cache honors fingerprint/expiry (Q10) on read-back; here we only WRITE.
    if args.write_cache is not None:
        cache_dir = Path(args.write_cache)
        if not cache_dir.is_absolute():
            cache_dir = (repo_root / cache_dir).resolve()
        capability_cache = load_capability_cache(framework_root)
        cache = capability_cache.CapabilityCache(str(cache_dir))
        cache_records = sanitized.get("capability_records", [])
        written = 0
        for record in cache_records:
            # write() content-addresses the body and appends immutably; captured_at
            # and expiry come from the record body's own frozen fields.
            cache.write(record)
            written += 1
        print(
            f"model-capability-assess: cached {written} W0-L3 record(s) into "
            f"{cache_dir.relative_to(repo_root) if cache_dir.is_relative_to(repo_root) else cache_dir}"
        )

    print(f"model-capability-assess: wrote {json_path.relative_to(repo_root) if json_path.is_relative_to(repo_root) else json_path}")
    print(f"model-capability-assess: wrote {md_path.relative_to(repo_root) if md_path.is_relative_to(repo_root) else md_path}")
    print(f"model-capability-assess: raw run data at {raw_run_dir}")
    print(f"model-capability-assess: route snippet at {snippet_path}")
    if args.mode == "inventory":
        print("model-capability-assess: inventory mode only; pass --mode live for paid live probes")
    if live_no_runnable:
        print("model-capability-assess: --mode live found no runnable Neuralwatt candidates", file=sys.stderr)
        return 1
    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--framework-root", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--mode", choices=("inventory", "live", "fixture"), default="inventory")
    parser.add_argument("--run-id")
    parser.add_argument("--raw-root", default=".llm-dev/capability-runs")
    parser.add_argument("--report-root", default="docs/reports/model-capability")
    parser.add_argument("--api-catalog-json", type=Path)
    parser.add_argument("--opencode-catalog", type=Path)
    parser.add_argument("--neuralwatt-base-url")
    parser.add_argument("--roles", help="Comma-separated roles; default all")
    parser.add_argument("--models", help="Comma-separated model refs or model ids")
    parser.add_argument("--max-models", type=int)
    parser.add_argument("--timeout-seconds", type=int, default=180)
    parser.add_argument("--include-primary", action="store_true")
    parser.add_argument("--allow-gemini-fallback", action="store_true")
    parser.add_argument(
        "--emit-capability-records",
        help="Write the LIVE W0-L3 capability records (capability-record-v1) as a "
        "JSON array to this path, for conformance checking against the frozen schema.",
    )
    parser.add_argument(
        "--write-cache",
        default=None,
        help="Durable capability-cache directory (default off). When set, each "
        "SANITIZED W0-L3 record is persisted into the append-only, "
        "content-addressed cache (scripts/_lib/capability_cache) under this "
        "directory (e.g. .llm-dev/capability-cache). The cache is NOT evidence: "
        "records carrying a raw secret or an evidence trust-tier key are "
        "rejected fail-closed.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    return run_assessment(args)


if __name__ == "__main__":
    raise SystemExit(main())
