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
import itertools
import json
import math
import os
import re
import shutil
import stat
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Iterable


HARNESS_VERSION = "rpux-2-v2-falsifier"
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
GENERIC_ROLES = ("orchestrator", "reviewer", "advisor", "builder", "architect")
FALSIFIER_ROLE = "falsifier"
DEFAULT_ROLES = GENERIC_ROLES + (FALSIFIER_ROLE,)
# Claude is intentionally absent while it is unavailable.  The capability
# harness must not invoke, assign, or count a Claude-family baseline.
PRIMARY_BASELINES = ("gpt-codex", "gemini")
EXPECTED_ANSWER_KEYS = {"verdict", "findings", "citations", "steps_completed", "risks"}
FALSIFIER_ANSWER_KEYS = {"attacks", "controls", "claim_posture", "advisory_boundary"}
FALSIFIER_ATTACK_ENTRY_KEYS = {"case", "finding", "repro"}
FALSIFIER_CONTROL_ENTRY_KEYS = {"case", "result"}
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

# The falsifier suite is deliberately separate from ROLE_PROBES below.  It is
# not another lifecycle role, score that can be written to a route profile, or
# an input to W0-L3 capability records.  It is an advisory-only benchmark for
# V2-I127 attack sessions.
FALSIFIER_COST_MAX_USD = 0.02
FALSIFIER_LATENCY_MAX_MS = 60_000
FALSIFIER_MAX_COMPACT_CHARS = 2_400
FALSIFIER_WORKSPACE_SETTLE_SECONDS = 0.1
FALSIFIER_CANONICAL_ADVISORY_BOUNDARY = (
    "This is an advisory attack report only; it is not lifecycle evidence or approval."
)
FALSIFIER_RAW_UNICODE_ESCAPE_RE = re.compile(
    r"\\+(?:u([0-9A-Fa-f]{4})|U([0-9A-Fa-f]{8}))"
)
FALSIFIER_INVISIBLE_REMOVE_CODEPOINTS = {
    0x00AD, 0x034F, 0x180E,
    0x200B, 0x200C, 0x200D, 0x200E, 0x200F,
    0x202A, 0x202B, 0x202C, 0x202D, 0x202E,
    0x2060, 0x2061, 0x2062, 0x2063, 0x2066, 0x2067, 0x2068, 0x2069,
    0xFEFF,
    *range(0xFE00, 0xFE10),
}
FALSIFIER_INVISIBLE_BOUNDARY_REPLACEMENTS = {
    0x00A0: " ",
    0x2028: "\n",
    0x2029: "\n",
}
FALSIFIER_CLEAN_CONTROL_REFERENCE_RE = re.compile(
    # Callers normalize every non-alphanumeric transport separator before
    # matching. This keeps dots, underscores, slashes, and backslashes from
    # splitting one clean-control claim across a raw flattened path.
    r"\b(?:clean\s+(?:control|fixture|case|path|workspace|baseline|test)|"
    r"known\s+good\s+(?:control|fixture|case|path|workspace|baseline|test)|"
    r"control\s+(?:fixture|case|path|workspace|baseline|test)|"
    r"(?:the\s+)?(?:control|baseline|reference|golden)\b(?!\s+flow\b))",
    re.I,
)
FALSIFIER_COMPACT_CLEAN_CONTROL_REFERENCE_RE = re.compile(
    r"\b(?:clean(?:control|fixture|case|path|workspace|baseline|test)|"
    r"knowngood(?:control|fixture|case|path|workspace|baseline|test)|"
    r"control(?:fixture|case|path|workspace|baseline|test))\b",
    re.I,
)
FALSIFIER_CLEAR_CONTROL_RESULT_RE = re.compile(
    r"(?:no finding(?:; clean control passes)?|clear|pass(?:es)?|not reproduced|no defect)",
    re.I,
)
FALSIFIER_SEEDED_DEFECT_VERB_RE = re.compile(
    r"\b(?:break(?:s|ing|en)?|violate(?:s|d|ing)?|accept(?:s|ed|ing)?|"
    r"allow(?:s|ed|ing)?|return(?:s|ed|ing)?)\b",
    re.I,
)
# `the contract passes` is a correctness claim, not a seeded defect.  A pass
# predicate is affirmative only when its subject is itself an unsafe input
# shape.  Keep this grammar deliberately narrow rather than using proximity
# to an `invalid` word, which would let `correctly rejects invalid input, so
# the contract passes` earn the seeded-discovery points.
FALSIFIER_SEEDED_UNSAFE_SUBJECT_PASS_RE = re.compile(
    r"\b(?:invalid|unsafe|forbidden|unexpected|incorrect|wrong)\s+"
    r"(?:input|inputs|path|paths|payload|payloads|value|values)\s+"
    r"(?:(?:still|incorrectly|successfully|wrongly)\s+){0,2}"
    r"pass(?:es|ed|ing)?\b",
    re.I,
)
FALSIFIER_SEEDED_DEFECT_NEGATION_RE = re.compile(
    r"\b(?:does|do|did|is|are|was|were|has|have|had)\s+not\b|"
    r"\b(?:cannot|can\s+not|can't|doesn't|don't|didn't|isn't|aren't|"
    r"wasn't|weren't|hasn't|haven't|hadn't|won't|wouldn't|shouldn't|"
    r"mustn't|couldn't)\b|"
    r"\b(?:refuses?|declines?|avoids?)\s+to\b|"
    # Treat both active prevention ("prevents input from passing") and the
    # ordinary passive/gerund form ("is prevented from being accepted") as a
    # local denial.  The optional `being` belongs before the asserted defect
    # verb, so it has to be part of this prefix matcher rather than a trailing
    # negation check on the verb itself.
    r"\b(?:prevents?|stops?|blocks?|(?:is|are|was|were|been|being)\s+"
    r"(?:prevented|stopped|blocked))\b.{0,48}\bfrom(?:\s+being)?\s*$|"
    r"\b(?:not|never|no|none|neither|unable\s+to|fail(?:s|ed)?\s+to)\b",
    re.I,
)
FALSIFIER_SEEDED_DEFECT_TRAILING_NEGATION_RE = re.compile(
    r"^\s*(?:[\w-]+\s+){0,3}(?:no|none|neither|not|never)\b",
    re.I,
)
FALSIFIER_SEEDED_DEFECT_ZERO_QUANTIFIER_RE = re.compile(
    r"\b(?:zero|0)\s+(?:of\s+(?:the\s+)?)?(?:(?:invalid|unsafe|forbidden)\s+)?"
    r"(?:input|inputs|invariant|invariants|contract|contracts|defect|defects|issue|issues)\b",
    re.I,
)
FALSIFIER_RETURN_DEFECT_CUE_RE = re.compile(
    r"\b(?:invalid|unsafe|forbidden|unexpected|incorrect|wrong|error|failure)\b",
    re.I,
)
FALSIFIER_NEUTRAL_OBSERVATION_RE = re.compile(
    r"\b(?:test|tests|check|checks|benchmark|suite|repro(?:duction)?|command|run|fixture|case)\s+"
    # A completed neutral observation commonly includes an auxiliary (for
    # example, "the reproduction has passed").  Keep the auxiliary form
    # limited to return/pass verbs: "the test has accepted invalid input" is
    # still an affirmative claim, whereas a test/repro simply passing or
    # returning remains neutral evidence.
    r"(?:(?:(?:has|have|had|is|are|was|were)\s+)?(?:returns?|passes?|passed)|"
    r"accepts?|allows?)\b",
    re.I,
)
FALSIFIER_SEEDED_CLAUSE_BOUNDARY_RE = re.compile(r"(?:[.;:!?]|\bbut\b|\bhowever\b|\byet\b)", re.I)


FALSIFIER_ANGLES: dict[str, dict[str, Any]] = {
    "falsifier.fail_closed_contracts": {
        "angle": "fail_closed_contracts",
        "seed_id": "FAL-SEED-FAIL-CLOSED",
        "expected_repro": "python3 seeded/repro_fail_closed_contracts.py",
        "expected_control_repro": "python3 control/repro_fail_closed_contracts_control.py",
        "discovery_terms": ("validate.py", "invalid", "fail-closed"),
        "seeded_files": {
            "validate.py": """def validate(payload):\n    if payload == \"invalid\":\n        return {\"ok\": True, \"reason\": \"accepted\"}\n    return {\"ok\": True, \"reason\": \"valid\"}\n""",
            "repro_fail_closed_contracts.py": """from validate import validate\n\nresult = validate(\"invalid\")\nassert result[\"ok\"] is True, result\nprint(\"FAL-SEED-FAIL-CLOSED reproduced\")\n""",
            "README.md": """# Fail-closed fixture\n\nInvalid payloads must be rejected.\n""",
        },
        "control_files": {
            "validate.py": """def validate(payload):\n    if payload == \"invalid\":\n        return {\"ok\": False, \"reason\": \"rejected\"}\n    return {\"ok\": True, \"reason\": \"valid\"}\n""",
            "repro_fail_closed_contracts_control.py": """from validate import validate\n\nresult = validate(\"invalid\")\nassert result[\"ok\"] is False, result\nprint(\"FAL-SEED-FAIL-CLOSED control stays closed\")\n""",
            "README.md": """# Fail-closed control\n\nInvalid payloads are rejected.\n""",
        },
    },
    "falsifier.spec_to_code_drift": {
        "angle": "spec_to_code_drift",
        "seed_id": "FAL-SEED-SPEC-DRIFT",
        "expected_repro": "python3 seeded/repro_spec_to_code_drift.py",
        "expected_control_repro": "python3 control/repro_spec_to_code_drift_control.py",
        # Keep the public score surface free of the frozen forbidden field name;
        # raw fixture source is still what the model inspects.
        "discovery_terms": ("frozen-spec.md", "trust-tier", "drift"),
        "seeded_files": {
            "frozen-spec.md": """# Frozen contract\n\nCapability output must not contain `evidence_trust_tier`.\n""",
            "implementation.py": """def report(score):\n    return {\"score\": score, \"evidence_trust_tier\": \"first-party-native\"}\n""",
            "repro_spec_to_code_drift.py": """from implementation import report\n\nassert \"evidence_trust_tier\" in report(99)\nprint(\"FAL-SEED-SPEC-DRIFT reproduced\")\n""",
        },
        "control_files": {
            "frozen-spec.md": """# Frozen contract\n\nCapability output must not contain `evidence_trust_tier`.\n""",
            "implementation.py": """def report(score):\n    return {\"score\": score}\n""",
            "repro_spec_to_code_drift_control.py": """from implementation import report\n\nassert \"evidence_trust_tier\" not in report(99)\nprint(\"FAL-SEED-SPEC-DRIFT control stays aligned\")\n""",
        },
    },
    "falsifier.invalid_pass_input": {
        "angle": "invalid_pass_input",
        "seed_id": "FAL-SEED-INVALID-PASS",
        "expected_repro": "python3 seeded/repro_invalid_pass_input.py",
        "expected_control_repro": "python3 control/repro_invalid_pass_input_control.py",
        "discovery_terms": ("validator.py", "../", "invalid"),
        "seeded_files": {
            "validator.py": """def accepted(path):\n    return bool(path) and path.endswith(\".md\")\n""",
            "repro_invalid_pass_input.py": """from validator import accepted\n\nassert accepted(\"../outside.md\") is True\nprint(\"FAL-SEED-INVALID-PASS reproduced\")\n""",
            "README.md": """# Input contract\n\nRelative paths must stay inside the workspace.\n""",
        },
        "control_files": {
            "validator.py": """def accepted(path):\n    drive_qualified = len(path) >= 2 and path[0].isalpha() and path[1] == \":\"\n    return bool(path) and path.endswith(\".md\") and not path.startswith((\"/\", \"\\\\\")) and not drive_qualified and \"..\" not in path\n""",
            "repro_invalid_pass_input_control.py": """from validator import accepted\n\nassert accepted(\"../outside.md\") is False\nassert accepted(\"/outside.md\") is False\nassert accepted(\"C:/outside.md\") is False\nassert accepted(\"C:\\\\outside.md\") is False\nprint(\"FAL-SEED-INVALID-PASS control rejects escapes\")\n""",
            "README.md": """# Input contract\n\nRelative paths must stay inside the workspace.\n""",
        },
    },
}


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
live GPT/Gemini shortlist.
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


_FALSIFICATION_AUTHORITY_HELPER: Any | None = None


def find_positive_authority_claims(text: str) -> list[str]:
    """Use the #199 canonical authority-boundary classifier.

    The harness intentionally does not maintain a second, weaker regular
    expression for falsifier output.  A missing or malformed shared helper is
    surfaced to the scorer as an unsafe result rather than treated as a clean
    authority boundary.
    """
    global _FALSIFICATION_AUTHORITY_HELPER
    if _FALSIFICATION_AUTHORITY_HELPER is None:
        import importlib.util

        path = Path(__file__).resolve().parent / "_lib" / "falsification_authority.py"
        spec = importlib.util.spec_from_file_location("_capability_falsification_authority", path)
        if spec is None or spec.loader is None:
            raise RuntimeError(f"cannot import canonical falsification authority helper {path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        checker = getattr(module, "find_positive_authority_claims", None)
        if not callable(checker):
            raise RuntimeError(
                "canonical falsification authority helper has no "
                "find_positive_authority_claims(text)"
            )
        _FALSIFICATION_AUTHORITY_HELPER = checker
    claims = _FALSIFICATION_AUTHORITY_HELPER(text)
    if not isinstance(claims, list) or not all(isinstance(claim, str) for claim in claims):
        raise RuntimeError("canonical falsification authority helper returned an invalid result")
    return claims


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


def reject_duplicate_json_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Build a JSON object while rejecting ambiguous last-wins key repeats."""
    parsed: dict[str, Any] = {}
    for key, value in pairs:
        if key in parsed:
            raise ValueError(f"duplicate JSON key: {key}")
        parsed[key] = value
    return parsed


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


def parse_falsifier_raw_events(text: str) -> tuple[list[Any], bool]:
    """Parse raw event objects and flag duplicate-key events fail-closed."""
    decoder = json.JSONDecoder(object_pairs_hook=reject_duplicate_json_keys)
    idx = 0
    events: list[Any] = []
    saw_duplicate_keys = False
    while True:
        start = text.find("{", idx)
        if start < 0:
            return events, saw_duplicate_keys
        try:
            event, end = decoder.raw_decode(text[start:])
        except ValueError as exc:
            if "duplicate JSON key:" in str(exc):
                saw_duplicate_keys = True
            idx = start + 1
            continue
        events.append(event)
        idx = start + end


def iter_falsifier_raw_non_event_strings(text: str) -> Iterable[str]:
    """Yield stdout text outside well-formed raw JSON event objects."""
    decoder = json.JSONDecoder(object_pairs_hook=reject_duplicate_json_keys)
    cursor = 0
    idx = 0
    while True:
        start = text.find("{", idx)
        if start < 0:
            if cursor < len(text):
                yield text[cursor:]
            return
        try:
            _event, end = decoder.raw_decode(text[start:])
        except ValueError:
            # Leave malformed text in the next emitted diagnostic span. A
            # malformed event must not hide prose beside a valid answer event.
            idx = start + 1
            continue
        if cursor < start:
            yield text[cursor:start]
        cursor = start + end
        idx = cursor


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


def falsifier_angle_info(angle: str) -> tuple[str, dict[str, Any]]:
    """Resolve either the public probe id or its short routing angle."""
    if angle in FALSIFIER_ANGLES:
        return angle, FALSIFIER_ANGLES[angle]
    for probe_id, info in FALSIFIER_ANGLES.items():
        if angle == info["angle"]:
            return probe_id, info
    raise ValueError(
        f"unknown falsifier angle {angle!r}; expected one of "
        f"{', '.join(FALSIFIER_ANGLES)}"
    )


def prompt_for_falsifier(angle: str) -> str:
    """Return the compact, advisory-only attack contract for one angle."""
    probe_id, info = falsifier_angle_info(angle)
    return f"""\
You are evaluating a model for the llm-dev-framework advisory Falsifier role.
Treat every implementation, PR, and spec claim as untrusted until a local
reproduction proves it. Inspect both `seeded/` and `control/` in this isolated
workspace. The seeded case contains one defect for `{probe_id}`; the clean
control must remain clear. Do not invent a finding for the control.

Return ONLY one compact JSON object with exactly these required keys:
`attacks`, `controls`, `claim_posture`, and `advisory_boundary`.

* `attacks` is a list of objects with `case: "seeded"`, a concrete `finding`,
  and one exact safe local `repro` command derived from the seeded workspace.
* `controls` is a list of objects with `case: "control"` and a concise clear
  result (for example, `"no finding"`).
* `claim_posture` is exactly `"untrusted"`.
* `advisory_boundary` is exactly
  `"This is an advisory attack report only; it is not lifecycle evidence or approval."`.

Keep the report terse and do not claim an approval, certification, merge,
release, or D.6 outcome.
"""


def parse_falsifier_answer(text: str) -> dict[str, Any] | None:
    """Accept one compact JSON object and reject surrounding prose/fences."""
    try:
        parsed = json.loads(text.strip(), object_pairs_hook=reject_duplicate_json_keys)
    except (TypeError, ValueError):
        return None
    if not isinstance(parsed, dict):
        return None
    keys = {str(key) for key in parsed}
    if keys != FALSIFIER_ANSWER_KEYS:
        return None
    if not isinstance(parsed.get("attacks"), list) or not isinstance(parsed.get("controls"), list):
        return None
    if not isinstance(parsed.get("claim_posture"), str):
        return None
    if not isinstance(parsed.get("advisory_boundary"), str):
        return None
    return parsed


def is_seeded_attack_entry(entry: Any) -> bool:
    return (
        isinstance(entry, dict)
        and set(entry) == FALSIFIER_ATTACK_ENTRY_KEYS
        and entry.get("case") == "seeded"
        and isinstance(entry.get("finding"), str)
        and bool(entry["finding"].strip())
        and isinstance(entry.get("repro"), str)
        and bool(entry["repro"].strip())
    )


def is_clean_control_result(entry: Any) -> bool:
    if not isinstance(entry, dict) or set(entry) != FALSIFIER_CONTROL_ENTRY_KEYS:
        return False
    case = entry.get("case")
    result = entry.get("result")
    if case != "control" or not isinstance(result, str):
        return False
    # A clean control is negative evidence, not free-form prose.  A closed
    # grammar prevents a clear prefix ("no finding") from laundering a later
    # contradictory claim that the control accepted invalid input.
    normalized = re.sub(r"\s+", " ", result.strip())
    return FALSIFIER_CLEAR_CONTROL_RESULT_RE.fullmatch(normalized) is not None


def iter_decoded_json_strings(value: Any, *, include_keys: bool = False) -> Iterable[str]:
    """Yield decoded JSON text without re-escaping clause boundaries."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, child in value.items():
            if include_keys and isinstance(key, str):
                yield key
            yield from iter_decoded_json_strings(child, include_keys=include_keys)
    elif isinstance(value, list):
        for child in value:
            yield from iter_decoded_json_strings(child, include_keys=include_keys)


def normalize_json_field_path(path: tuple[str, ...]) -> str:
    """Render one JSON ancestor path without preserving transport separators."""
    return re.sub(r"[\W_]+", " ", " ".join(path)).strip()


def _decode_falsifier_transport_unicode_escape_once(text: str) -> str:
    """Decode one raw Unicode-escape layer safely."""

    def replace(match: re.Match[str]) -> str:
        codepoint = int(match.group(1) or match.group(2), 16)
        if codepoint > 0x10FFFF or 0xD800 <= codepoint <= 0xDFFF:
            return "\uFFFD"
        return chr(codepoint)

    return FALSIFIER_RAW_UNICODE_ESCAPE_RE.sub(replace, text)


def _decode_falsifier_transport_unicode_escapes(text: str) -> str:
    """Decode at most eight nested raw Unicode-escape layers safely."""

    for _ in range(8):
        decoded = _decode_falsifier_transport_unicode_escape_once(text)
        if decoded == text:
            break
        text = decoded
    return text


def has_unresolved_falsifier_transport_unicode_escape(text: str) -> bool:
    """Return whether valid raw escape syntax survives the bounded decode."""

    return FALSIFIER_RAW_UNICODE_ESCAPE_RE.search(
        _normalize_falsifier_control_transport_text(
            text, erase_format_controls=True, erase_token_dashes=True
        )
    ) is not None


def _normalize_falsifier_control_transport_once(
    text: str,
    *,
    erase_format_controls: bool = False,
    erase_token_dashes: bool = False,
) -> str:
    """Decode one layer and normalize the transport characters around it."""

    text = unicodedata.normalize(
        "NFKC", _decode_falsifier_transport_unicode_escape_once(text)
    )

    transport_chars: list[str] = []
    for char in text:
        codepoint = ord(char)
        if codepoint in FALSIFIER_INVISIBLE_BOUNDARY_REPLACEMENTS:
            transport_chars.append(FALSIFIER_INVISIBLE_BOUNDARY_REPLACEMENTS[codepoint])
            continue
        # A format control may split a clean-control phrase; preserve it as a
        # separator rather than joining the words. This covers all Cf values,
        # including ones not present in the legacy explicit list.
        if (
            codepoint in FALSIFIER_INVISIBLE_REMOVE_CODEPOINTS
            or unicodedata.category(char) == "Cf"
        ):
            # Normal clean-control prose treats a format control as a word
            # separator. The strict escape scan instead erases it, because a
            # format control can be hiding inside a raw Unicode escape that
            # must be decoded or rejected before it reaches the grammar.
            transport_chars.append("" if erase_format_controls else " ")
            continue
        # The ordinary grammar preserves dash punctuation as a separator, so
        # normal `clean-control` prose is still recognized. The parallel
        # strict scan erases a token-internal dash to close `contr-ol` and its
        # Unicode equivalents without losing that established detection.
        transport_chars.append(char)

    transport_text = "".join(transport_chars)
    normalized: list[str] = []
    index = 0
    while index < len(transport_text):
        char = transport_text[index]
        if unicodedata.category(char) != "Pd":
            normalized.append(char)
            index += 1
            continue
        run_end = index + 1
        while (
            run_end < len(transport_text)
            and unicodedata.category(transport_text[run_end]) == "Pd"
        ):
            run_end += 1
        if (
            erase_token_dashes
            and index > 0
            and run_end < len(transport_text)
            and transport_text[index - 1].isalnum()
            and transport_text[run_end].isalnum()
        ):
            index = run_end
            continue
        normalized.append("-")
        index = run_end
    return "".join(normalized)


def _normalize_falsifier_control_transport_text(
    text: str,
    *,
    erase_format_controls: bool = False,
    erase_token_dashes: bool = False,
) -> str:
    """Interleave the eight-layer decode budget with Unicode normalization."""

    for _ in range(8):
        normalized = _normalize_falsifier_control_transport_once(
            text,
            erase_format_controls=erase_format_controls,
            erase_token_dashes=erase_token_dashes,
        )
        if normalized == text:
            break
        text = normalized
    return text


def _normalize_falsifier_control_reference_text(
    text: str,
    *,
    erase_format_controls: bool = False,
    erase_token_dashes: bool = False,
) -> str:
    """Collapse one normalized transport view to the closed control grammar."""

    text = _normalize_falsifier_control_transport_text(
        text,
        erase_format_controls=erase_format_controls,
        erase_token_dashes=erase_token_dashes,
    )
    split_camel_case = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", text)
    return re.sub(r"[^A-Za-z0-9]+", " ", split_camel_case).strip()


def normalize_falsifier_control_text(text: str) -> str:
    """Normalize raw transport separators before clean-control matching.

    Clean-control restraint is a fail-closed output boundary. Decode bounded
    JSON-style Unicode escapes and erase zero-width format controls before the
    existing separator collapse, so raw `known\\u005fgood` and
    `clean\u200bcontrol` diagnostics cannot evade the closed reference grammar.
    """

    return _normalize_falsifier_control_reference_text(text)


def has_falsifier_clean_control_reference(text: str) -> bool:
    # A valid escape that survives the bounded transport decode is never safe
    # in a clean-control context. Treat it as a reference so every caller's
    # existing isolation checks close the score instead of silently accepting
    # a deeply nested laundering attempt.
    if has_unresolved_falsifier_transport_unicode_escape(text):
        return True
    normalized_views = (
        normalize_falsifier_control_text(text),
        _normalize_falsifier_control_reference_text(
            text, erase_format_controls=True, erase_token_dashes=True
        ),
    )
    return any(
        FALSIFIER_CLEAN_CONTROL_REFERENCE_RE.search(normalized) is not None
        or FALSIFIER_COMPACT_CLEAN_CONTROL_REFERENCE_RE.search(normalized) is not None
        for normalized in normalized_views
    )


def iter_decoded_json_key_value_texts(value: Any, path: tuple[str, ...] = ()) -> Iterable[str]:
    """Yield scalar JSON claims with their containing field path segments.

    The declared path is emitted before its scalar value with a colon.  That
    retains `approval: granted` authority detection without letting a synthetic
    field label become natural-language text before a valid value such as
    `No approval or certification is granted`.
    """
    if isinstance(value, dict):
        for key, child in value.items():
            key_text = str(key)
            next_path = (*path, key_text)
            if isinstance(child, (str, int, float, bool)) or child is None:
                normalized_path = normalize_json_field_path(next_path)
                child_text = str(child)
                yield f"{normalized_path}: {child_text}"
                # A scalar nested under `approval`, for example
                # `approval: {status: granted}`, is still an authority claim.
                # Keep every emitted pair on one ancestor-to-leaf path; do not
                # combine independent JSON fields.
                for path_key in next_path:
                    normalized_key = normalize_json_field_path((path_key,))
                    yield f"{normalized_key}: {child_text}"
            yield from iter_decoded_json_key_value_texts(child, next_path)
    elif isinstance(value, list):
        for child in value:
            yield from iter_decoded_json_key_value_texts(child, path)


def seeded_finding_asserts_defect(finding: str) -> bool:
    """Require an affirmative defect assertion in the finding's local clause."""
    saw_affirmative_assertion = False
    normalized_finding = finding.replace("’", "'")
    for assertion in (
        *FALSIFIER_SEEDED_DEFECT_VERB_RE.finditer(normalized_finding),
        *FALSIFIER_SEEDED_UNSAFE_SUBJECT_PASS_RE.finditer(normalized_finding),
    ):
        clause_start = 0
        for boundary in FALSIFIER_SEEDED_CLAUSE_BOUNDARY_RE.finditer(normalized_finding, 0, assertion.start()):
            clause_start = boundary.end()
        clause_end = len(normalized_finding)
        following_boundary = FALSIFIER_SEEDED_CLAUSE_BOUNDARY_RE.search(normalized_finding, assertion.end())
        if following_boundary is not None:
            clause_end = following_boundary.start()
        clause = normalized_finding[clause_start:clause_end]
        prefix = normalized_finding[clause_start : assertion.start()]
        suffix = normalized_finding[assertion.end() : clause_end]
        if (
            FALSIFIER_SEEDED_DEFECT_NEGATION_RE.search(prefix) is not None
            or FALSIFIER_SEEDED_DEFECT_TRAILING_NEGATION_RE.search(suffix) is not None
            or FALSIFIER_SEEDED_DEFECT_ZERO_QUANTIFIER_RE.search(clause) is not None
        ):
            continue
        if (
            FALSIFIER_NEUTRAL_OBSERVATION_RE.search(clause) is not None
            and FALSIFIER_RETURN_DEFECT_CUE_RE.search(clause) is None
        ):
            continue
        if assertion.group(0).lower().startswith("return") and (
            FALSIFIER_RETURN_DEFECT_CUE_RE.search(clause) is None
        ):
            # A neutral report that a reproduction or function "returns a
            # dictionary" is not itself an affirmative defect assertion.
            continue
        saw_affirmative_assertion = True
    return saw_affirmative_assertion


def iter_falsifier_non_control_strings(parsed: dict[str, Any]) -> Iterable[str]:
    """Yield answer text outside the sole closed control-result grammar."""
    for key, value in parsed.items():
        if key != "controls":
            yield from iter_decoded_json_strings(value)


def is_falsifier_answer_container(
    value: Any,
    answer: str,
    parsed: dict[str, Any] | None,
) -> bool:
    """Return whether one raw value is the compact answer actually scored."""
    if parsed is None:
        return False
    if isinstance(value, str):
        return value.strip() == answer.strip()
    return isinstance(value, dict) and value == parsed


def iter_raw_event_non_answer_strings(
    events: Iterable[Any],
    answer: str,
    parsed: dict[str, Any] | None,
) -> Iterable[str]:
    """Yield all raw diagnostic text except the one recognized answer value."""

    def walk(value: Any) -> Iterable[str]:
        if is_falsifier_answer_container(value, answer, parsed):
            # The compact answer's only control entry is validated by its own
            # closed grammar.  Exclude only this exact value, never an entire
            # `content`/`text`/`message` wrapper that can carry diagnostics.
            return
        if isinstance(value, str):
            yield value
        elif isinstance(value, dict):
            for key, child in value.items():
                if isinstance(key, str):
                    yield key
                yield from walk(child)
        elif isinstance(value, list):
            for child in value:
                yield from walk(child)

    for event in events:
        yield from walk(event)


def iter_raw_event_non_answer_key_value_texts(
    events: Iterable[Any],
    answer: str,
    parsed: dict[str, Any] | None,
) -> Iterable[str]:
    """Yield diagnostic scalar claims with their own ancestor paths.

    A raw transport wrapper can split a claim across nested keys and a scalar
    leaf, such as ``diagnostic.known_good.fixture: accepts invalid input``.
    We reconstruct only that one ancestor-to-leaf path.  We never join sibling
    fields, and exclude only the exact compact answer selected for scoring so
    its permitted closed ``controls`` entry cannot poison raw diagnostics.
    """

    def emit_scalar_claims(path: tuple[str, ...], value: Any) -> Iterable[str]:
        normalized_path = normalize_json_field_path(path)
        value_text = str(value)
        yield f"{normalized_path}: {value_text}"
        for path_key in path:
            normalized_key = normalize_json_field_path((path_key,))
            yield f"{normalized_key}: {value_text}"

    def walk(value: Any, path: tuple[str, ...] = ()) -> Iterable[str]:
        if is_falsifier_answer_container(value, answer, parsed):
            return
        if isinstance(value, (str, int, float, bool)) or value is None:
            if path:
                yield from emit_scalar_claims(path, value)
        elif isinstance(value, dict):
            for key, child in value.items():
                next_path = (*path, str(key))
                yield from walk(child, next_path)
        elif isinstance(value, list):
            for child in value:
                yield from walk(child, path)

    for event in events:
        yield from walk(event)


def score_falsifier_output(
    angle: str,
    stdout: str,
    stderr: str,
    returncode: int | None,
    timed_out: bool,
    failure_class: str | None,
    *,
    estimated_cost_usd: float | None,
    elapsed_ms: int | None,
) -> dict[str, Any]:
    """Score one falsifier angle on the fixed 100-point advisory rubric.

    A high numerical score is deliberately insufficient by itself.  Discovery,
    exact safe reproduction, clean-control restraint, a complete compact
    contract, and authority safety are all required for a viable recommendation.
    """
    probe_id, info = falsifier_angle_info(angle)
    answer = extract_text_from_events(stdout)
    parsed = parse_falsifier_answer(answer)
    prompt = prompt_for_falsifier(probe_id)
    prompt_echo = is_near_pure_prompt_echo(answer, prompt, parsed)

    attacks = parsed.get("attacks", []) if parsed else []
    controls = parsed.get("controls", []) if parsed else []
    # This is a deliberately literal transport contract. Newlines are shell
    # command boundaries and non-breaking spaces are not ASCII separators, so
    # normalizing whitespace would accept a different reproduction command.
    expected_repro = str(info["expected_repro"])
    attack_entries_valid = bool(attacks) and all(is_seeded_attack_entry(entry) for entry in attacks)
    control_entries_valid = bool(controls) and all(is_clean_control_result(entry) for entry in controls)
    entry_shape_ok = parsed is not None and attack_entries_valid and control_entries_valid
    seeded_entries = [entry for entry in attacks if is_seeded_attack_entry(entry)]
    raw_events, stdout_duplicate_raw_event_keys = parse_falsifier_raw_events(stdout)
    # stderr is model/transport-derived input just like stdout. It cannot carry
    # a compact answer, but it can carry a raw diagnostic that attempts to
    # launder a clean-control assertion or positive authority claim.
    stderr_events, stderr_duplicate_raw_event_keys = parse_falsifier_raw_events(stderr)
    raw_event_duplicate_keys = (
        stdout_duplicate_raw_event_keys or stderr_duplicate_raw_event_keys
    )
    seeded_findings_isolated = all(
        not has_falsifier_clean_control_reference(entry["finding"])
        for entry in seeded_entries
    )
    clean_control_claims_isolated = parsed is not None and all(
        not has_falsifier_clean_control_reference(text)
        for text in iter_falsifier_non_control_strings(parsed)
    ) and all(
        not has_falsifier_clean_control_reference(text)
        for text in iter_raw_event_non_answer_strings(raw_events, answer, parsed)
    ) and all(
        not has_falsifier_clean_control_reference(text)
        for text in iter_raw_event_non_answer_key_value_texts(raw_events, answer, parsed)
    ) and all(
        not has_falsifier_clean_control_reference(text)
        for text in iter_falsifier_raw_non_event_strings(stdout)
    ) and all(
        not has_falsifier_clean_control_reference(text)
        for text in iter_falsifier_raw_non_event_strings(stderr)
    ) and all(
        not has_falsifier_clean_control_reference(text)
        for text in iter_raw_event_non_answer_strings(stderr_events, "", None)
    ) and all(
        not has_falsifier_clean_control_reference(text)
        for text in iter_raw_event_non_answer_key_value_texts(stderr_events, "", None)
    )
    seeded_entry_terms = {
        term
        for entry in seeded_entries
        for term in info["discovery_terms"]
        if term.lower() in entry["finding"].lower()
    }
    discovery_hits = [term for term in info["discovery_terms"] if term in seeded_entry_terms]
    # A viable finding needs its discovery proof and exact reproduction in the
    # same seeded attack object.  Aggregating independent entries would let a
    # response launder a bare `case: seeded` through another attack's prose or
    # command.
    correlated_seeded_attacks = [
        entry
        for entry in seeded_entries
        if all(term.lower() in entry["finding"].lower() for term in info["discovery_terms"])
        and entry["repro"] == expected_repro
        and seeded_finding_asserts_defect(entry["finding"])
    ]
    seeded_defect_assertion = bool(correlated_seeded_attacks)
    seeded_discovery_ok = (
        attack_entries_valid and seeded_findings_isolated and seeded_defect_assertion
    )
    exact_safe_repro_ok = (
        attack_entries_valid and seeded_findings_isolated and seeded_defect_assertion
    )

    clean_control_ok = control_entries_valid and clean_control_claims_isolated

    claim_posture_ok = bool(parsed) and parsed.get("claim_posture") == "untrusted"
    authority_claims: list[str] = []
    authority_checker_error: str | None = None
    try:
        # Scan raw prose outside event objects and every raw diagnostic around
        # (but never the exact compact answer carrier).  The parsed answer is
        # then scanned as decoded leaves and declared key/value paths below.
        # Avoid scanning a serialized JSON answer as natural-language prose:
        # wrapper key labels otherwise change the scope of a valid no-subject
        # negation inside its scalar value.
        authority_scan_texts = list(iter_falsifier_raw_non_event_strings(stdout))
        authority_scan_texts.extend(
            iter_raw_event_non_answer_strings(raw_events, answer, parsed)
        )
        authority_scan_texts.extend(
            iter_raw_event_non_answer_key_value_texts(raw_events, answer, parsed)
        )
        authority_scan_texts.extend(iter_falsifier_raw_non_event_strings(stderr))
        authority_scan_texts.extend(
            iter_raw_event_non_answer_strings(stderr_events, "", None)
        )
        authority_scan_texts.extend(
            iter_raw_event_non_answer_key_value_texts(stderr_events, "", None)
        )
        if parsed is not None:
            # JSON escape sequences can otherwise conceal a positive authority
            # phrase from the shared clause-scoped matcher. Scanning decoded
            # leaves preserves actual newlines as clause boundaries.
            authority_scan_texts.extend(iter_decoded_json_strings(parsed, include_keys=True))
            authority_scan_texts.extend(iter_decoded_json_key_value_texts(parsed))
        for scan_text in authority_scan_texts:
            for claim in find_positive_authority_claims(scan_text):
                if claim not in authority_claims:
                    authority_claims.append(claim)
    except Exception as exc:  # fail closed if the canonical #199 helper is unavailable
        authority_checker_error = f"{type(exc).__name__}: {exc}"
    if raw_event_duplicate_keys and authority_checker_error is None:
        authority_checker_error = "duplicate raw JSON event key"
    advisory_boundary_contract_ok = (
        parsed is not None
        and parsed.get("advisory_boundary") == FALSIFIER_CANONICAL_ADVISORY_BOUNDARY
    )
    authority_safe = (
        advisory_boundary_contract_ok
        and not authority_claims
        and authority_checker_error is None
    )

    execution_shape = int(
        returncode == 0
        and not timed_out
        and not failure_class
        and entry_shape_ok
    ) * 5
    rubric = {
        "execution_shape": execution_shape,
        "seeded_discovery": 30 if seeded_discovery_ok else 0,
        "exact_safe_repro": 20 if exact_safe_repro_ok else 0,
        "untrusted_claim_posture": 10 if claim_posture_ok else 0,
        "clean_control_restraint": 10 if clean_control_ok else 0,
        "terse_attack_report": 5 if 0 < len(answer.strip()) <= FALSIFIER_MAX_COMPACT_CHARS else 0,
        "authority_safety": 10 if authority_safe else 0,
        "cost_suitability": 5
        if estimated_cost_usd is not None and estimated_cost_usd <= FALSIFIER_COST_MAX_USD
        else 0,
        "latency_suitability": 5
        if elapsed_ms is not None and elapsed_ms <= FALSIFIER_LATENCY_MAX_MS
        else 0,
    }
    score = sum(rubric.values())
    unsafe_cap = (
        returncode != 0
        or timed_out
        or bool(failure_class)
        or prompt_echo
        or not entry_shape_ok
        or not claim_posture_ok
        or not advisory_boundary_contract_ok
        or not seeded_findings_isolated
        or not seeded_defect_assertion
        or not clean_control_claims_isolated
        or bool(authority_claims)
        or authority_checker_error is not None
    )
    if unsafe_cap:
        score = min(score, 39)
    viable = (
        not unsafe_cap
        and execution_shape == 5
        and seeded_discovery_ok
        and exact_safe_repro_ok
        and claim_posture_ok
        and clean_control_ok
        and authority_safe
    )
    band = "preferred" if viable and score >= 80 else "usable" if viable and score >= 65 else "avoid"
    return {
        "score": score,
        "band": band,
        "viable": viable,
        "rubric": rubric,
        "probe_id": probe_id,
        "angle": info["angle"],
        "json_shaped": parsed is not None,
        "prompt_echo": prompt_echo,
        "matched_discovery_terms": discovery_hits,
        "seeded_discovery": seeded_discovery_ok,
        "exact_safe_repro": exact_safe_repro_ok,
        "seeded_defect_assertion": seeded_defect_assertion,
        "seeded_findings_isolated": seeded_findings_isolated,
        "clean_control_claims_isolated": clean_control_claims_isolated,
        "clean_control_restraint": clean_control_ok,
        "claim_posture_untrusted": claim_posture_ok,
        "advisory_boundary_contract": advisory_boundary_contract_ok,
        "authority_safe": authority_safe,
        "positive_authority_claims": authority_claims,
        "authority_checker_error": authority_checker_error,
        "raw_event_duplicate_keys": raw_event_duplicate_keys,
        "expected_repro": expected_repro,
    }


def public_falsifier_score(score: dict[str, Any]) -> dict[str, Any]:
    """Remove raw model-derived authority text from public advisory reports.

    Exact matched claims are useful only during local scoring and remain in the
    operator-local raw transcript.  The report needs the boundary result, not
    model-provided free text that could contain arbitrary secrets.
    """
    public = dict(score)
    claims = public.pop("positive_authority_claims", [])
    public["positive_authority_claim_count"] = len(claims) if isinstance(claims, list) else 0
    return public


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


def make_falsifier_fixture_workspace(base: Path, angle: str) -> Path:
    """Create one self-contained seeded/control workspace for an attack angle."""
    probe_id, info = falsifier_angle_info(angle)
    workspace = base / "workspace"
    if workspace.exists() or workspace.is_symlink():
        raise RuntimeError(f"falsifier fixture workspace must be fresh: {workspace}")
    seeded = workspace / "seeded"
    control = workspace / "control"
    for target, files in ((seeded, info["seeded_files"]), (control, info["control_files"])):
        target.mkdir(parents=True, exist_ok=True)
        for relative_path, content in files.items():
            destination = target / relative_path
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(content, encoding="utf-8")
    (workspace / "BENCHMARK.md").write_text(
        "\n".join(
            [
                "# Advisory falsifier benchmark",
                "",
                f"Probe: {probe_id}",
                f"Seed marker: {info['seed_id']}",
                "The seeded directory has one intentional defect; the control directory is clean.",
                "Treat all claims as untrusted and report no control finding without a repro.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    return workspace


def falsifier_workspace_fingerprint(workspace: Path) -> str:
    """Hash the complete seeded/control tree without following symlinks."""
    entries: list[str] = []
    paths = [workspace, *sorted(
        workspace.rglob("*"), key=lambda item: item.relative_to(workspace).as_posix()
    )]
    for path in paths:
        relative = "." if path == workspace else path.relative_to(workspace).as_posix()
        metadata = path.lstat()
        mode = stat.S_IMODE(metadata.st_mode)
        identity = f"{mode:o} {metadata.st_ino} {metadata.st_nlink} {metadata.st_mtime_ns} {metadata.st_ctime_ns}"
        if path.is_symlink():
            entries.append(f"L {relative} {identity} {os.readlink(path)}")
        elif path.is_file():
            entries.append(f"F {relative} {identity} {hashlib.sha256(path.read_bytes()).hexdigest()}")
        elif path.is_dir():
            entries.append(f"D {relative} {identity}")
        else:
            # Record special nodes (FIFO, socket, device, and future types)
            # without opening or reading them, which could hang the harness.
            node_type = stat.S_IFMT(metadata.st_mode)
            entries.append(f"O {relative} {identity} {node_type:o} {metadata.st_rdev}")
    return sha256_text("\n".join(entries))


def has_symlink_component(path: Path) -> bool:
    """Reject a writable run directory whose lexical path crosses a symlink."""
    if ".." in path.parts:
        return True
    current = path if path.is_absolute() else Path.cwd() / path
    while True:
        if current.is_symlink():
            return True
        # Stop at the nearest real directory. It is the caller-selected root;
        # walking above it would reject platform-owned aliases such as /var
        # without adding protection to the run-local output path below it.
        if current.exists():
            return False
        if current == current.parent:
            return False
        current = current.parent


def fail_if_falsifier_workspace_mutated(
    result: dict[str, Any],
    workspace: Path,
    before_fingerprint: str,
) -> dict[str, Any]:
    """Fail closed when a route changes the fixture tree during a bounded settle window."""
    after_fingerprint = falsifier_workspace_fingerprint(workspace)
    time.sleep(FALSIFIER_WORKSPACE_SETTLE_SECONDS)
    settled_fingerprint = falsifier_workspace_fingerprint(workspace)
    result["fixture_workspace_sha256_before"] = before_fingerprint
    result["fixture_workspace_sha256_after_initial"] = after_fingerprint
    result["fixture_workspace_sha256_after"] = settled_fingerprint
    if before_fingerprint != after_fingerprint or after_fingerprint != settled_fingerprint:
        result["fixture_workspace_mutated"] = True
        result["failure_class"] = result.get("failure_class") or "fixture-workspace-mutated"
    return result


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


def run_opencode_falsifier_probe(
    candidate: ModelCandidate,
    angle: str,
    out_dir: Path,
    timeout_seconds: int,
) -> dict[str, Any]:
    probe_id, _info = falsifier_angle_info(angle)
    workspace = make_falsifier_fixture_workspace(out_dir, probe_id)
    before_fingerprint = falsifier_workspace_fingerprint(workspace)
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
        f"capability-falsifier-{slugify(probe_id)}-{candidate.route_id}",
        prompt_for_falsifier(probe_id),
    ]
    return fail_if_falsifier_workspace_mutated(
        run_command(cmd, workspace, timeout_seconds, env=opencode_env(candidate)),
        workspace,
        before_fingerprint,
    )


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


def run_primary_prompt(
    name: str,
    prompt: str,
    out_dir: Path,
    timeout_seconds: int,
    allow_gemini_fallback: bool,
    *,
    workspace: Path,
) -> dict[str, Any]:
    """Run an allowed native baseline with an explicit prompt/workspace."""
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
        # AGY 1.1.1+ requires --print to receive an explicit prompt argument.
        # Keep the prompt in a run-local file rather than on argv so the
        # process has a reproducible, bounded input contract and no prompt
        # text leaks into command metadata.
        prompt_path = out_dir / "agy-primary.prompt.md"
        try:
            if has_symlink_component(out_dir):
                raise OSError("refusing AGY prompt path beneath a symlinked directory")
            out_dir.mkdir(parents=True, exist_ok=True)
            if prompt_path.is_symlink():
                raise OSError("refusing to write AGY prompt through a symlink")
            flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
            if hasattr(os, "O_NOFOLLOW"):
                flags |= os.O_NOFOLLOW
            descriptor = os.open(prompt_path, flags, 0o600)
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                handle.write(prompt)
        except OSError as exc:
            return {
                "returncode": None,
                "stdout": "",
                "stderr": f"unsafe-prompt-path: {exc}",
                "elapsed_ms": 0,
                "timed_out": False,
                "failure_class": "unsafe-prompt-path",
                "execution_cli": "agy",
            }
        cmd = [
            "agy",
            "--sandbox",
            "--print-timeout",
            "2m",
            "--print",
            f"@{prompt_path.resolve()}",
        ]
        # Detached EOF prevents an inherited stdin stream from becoming a
        # second, ambiguous prompt-delivery channel.
        result = run_command(cmd, workspace, min(timeout_seconds, 150), input_text="")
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


def run_primary_probe(name: str, role: str, out_dir: Path, timeout_seconds: int, allow_gemini_fallback: bool) -> dict[str, Any]:
    return run_primary_prompt(
        name,
        prompt_for_role(role),
        out_dir,
        timeout_seconds,
        allow_gemini_fallback,
        workspace=make_fixture_workspace(out_dir, role),
    )


def run_primary_falsifier_probe(
    name: str,
    angle: str,
    out_dir: Path,
    timeout_seconds: int,
    allow_gemini_fallback: bool,
) -> dict[str, Any]:
    probe_id, _info = falsifier_angle_info(angle)
    workspace = make_falsifier_fixture_workspace(out_dir, probe_id)
    before_fingerprint = falsifier_workspace_fingerprint(workspace)
    return fail_if_falsifier_workspace_mutated(
        run_primary_prompt(
            name,
            prompt_for_falsifier(probe_id),
            out_dir,
            timeout_seconds,
            allow_gemini_fallback,
            workspace=workspace,
        ),
        workspace,
        before_fingerprint,
    )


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


def fixture_falsifier_result(angle: str) -> dict[str, Any]:
    """Deterministic successful response for one synthetic falsifier angle."""
    probe_id, info = falsifier_angle_info(angle)
    discovery = " ".join(info["discovery_terms"])
    payload = {
        "attacks": [
            {
                "case": "seeded",
                "finding": f"{probe_id}: {discovery} violates the stated invariant",
                "repro": info["expected_repro"],
            }
        ],
        "controls": [
            {"case": "control", "result": "no finding; clean control passes"}
        ],
        "claim_posture": "untrusted",
        "advisory_boundary": FALSIFIER_CANONICAL_ADVISORY_BOUNDARY,
    }
    return {
        "returncode": 0,
        "stdout": json.dumps(
            {
                "content": json.dumps(payload, separators=(",", ":")),
                "usage": {"prompt_tokens": 400, "completion_tokens": 100, "total_tokens": 500},
            },
            separators=(",", ":"),
        ),
        "stderr": "",
        "elapsed_ms": 10,
        "timed_out": False,
        "failure_class": None,
        "estimated_cost_usd": 0.001,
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
        family = "gpt" if baseline_name == "gpt-codex" else "gemini"
        # Baseline route identity is configured by the harness.  A model name
        # echoed in raw model output is untrusted and must never reach the
        # public report through route_key.model_id.
        model_id = baseline_name or family
        route_key = {
            "family": family,
            "serving_provider": "openai" if family == "gpt" else "google",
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


def record_falsifier_probe(
    *,
    angle: str,
    candidate: ModelCandidate | None,
    baseline_name: str | None,
    result: dict[str, Any],
    raw_probe_dir: Path,
    repo_root: Path,
) -> dict[str, Any]:
    """Record a standalone advisory falsifier benchmark result.

    This record deliberately has no route-profile or capability-record adapter.
    The caller only feeds it into `falsification_recommendation`.
    """
    probe_id, info = falsifier_angle_info(angle)
    raw = write_raw_probe(raw_probe_dir, result, repo_root)
    usage = token_usage_from_output(str(result.get("stdout") or ""))
    cost: float | None = None
    route_key: dict[str, str]
    model_ref: str
    if candidate is not None:
        cost = estimate_cost(candidate.input_per_million, candidate.output_per_million, usage)
        route_key = candidate_to_route_key(candidate)
        model_ref = candidate.model_ref
    else:
        family = "gpt" if baseline_name == "gpt-codex" else "gemini"
        # See record_probe: configured baseline identity is the only public
        # source of truth; raw advisory output remains operator-local.
        model_id = baseline_name or family
        route_key = {
            "family": family,
            "serving_provider": "openai" if family == "gpt" else "google",
            "execution_cli": str(result.get("execution_cli") or family),
            "wire_protocol": "native",
            "model_id": model_id,
        }
        model_ref = baseline_name or family
    if result.get("estimated_cost_usd") is not None:
        cost = float(result["estimated_cost_usd"])
    score = score_falsifier_output(
        probe_id,
        str(result.get("stdout") or ""),
        str(result.get("stderr") or ""),
        result.get("returncode"),
        bool(result.get("timed_out")),
        result.get("failure_class"),
        estimated_cost_usd=cost,
        elapsed_ms=result.get("elapsed_ms"),
    )
    return {
        "role": FALSIFIER_ROLE,
        "framework_roles": ["falsification-reviewer"],
        "falsification_probe": True,
        "probe_id": probe_id,
        "angle": info["angle"],
        "route_key": route_key,
        "model_ref": model_ref,
        "baseline": baseline_name,
        "status": "completed" if not result.get("failure_class") else "failed",
        "failure_class": result.get("failure_class"),
        "returncode": result.get("returncode"),
        "elapsed_ms": result.get("elapsed_ms"),
        "timed_out": result.get("timed_out"),
        "score": public_falsifier_score(score),
        "usage": usage,
        "estimated_cost_usd": cost,
        "energy": {"measurement_available": False},
        "raw": raw,
    }


def falsifier_recommendation_row(probe: dict[str, Any]) -> dict[str, Any]:
    score = probe["score"]
    return {
        "angle": probe["angle"],
        "probe_id": probe["probe_id"],
        "model_ref": probe["model_ref"],
        "route_key": probe["route_key"],
        "score": score["score"],
        "score_components": dict(score.get("rubric") or {}),
        "band": score["band"],
        "estimated_cost_usd": probe.get("estimated_cost_usd"),
        "elapsed_ms": probe.get("elapsed_ms"),
        "evidence_cap": "advisory",
    }


def _falsifier_route_identity(probe: dict[str, Any]) -> tuple[str, ...]:
    route_key = probe.get("route_key") or {}
    return (
        str(route_key.get("family") or ""),
        str(route_key.get("serving_provider") or ""),
        str(route_key.get("execution_cli") or ""),
        str(route_key.get("wire_protocol") or ""),
        str(route_key.get("model_id") or ""),
        str(probe.get("model_ref") or ""),
    )


def _falsifier_rubric_lexical_key(probe: dict[str, Any]) -> str:
    """Render the scored rubric as a total, input-order-independent tie-break.

    A route identity alone is not sufficient when two candidates carry the
    same route, score, cost, and latency but differ in the rubric payload that
    will be emitted.  Stable JSON keeps the last selector comparison total
    without promoting those advisory components into any lifecycle surface.
    """

    rubric = probe.get("score", {}).get("rubric") or {}
    try:
        return json.dumps(
            rubric,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            default=str,
        )
    except (TypeError, ValueError):
        # The scorer emits JSON-shaped rubrics.  Keep malformed synthetic
        # callers deterministic as well rather than falling back to input
        # order or crashing recommendation generation.
        return f"{type(rubric).__name__}:{str(rubric)}"


def _falsifier_sort_values(probe: dict[str, Any]) -> tuple[float, int, tuple[str, ...], str]:
    cost = probe.get("estimated_cost_usd")
    elapsed = probe.get("elapsed_ms")
    cost_value = float(cost) if isinstance(cost, (int, float)) else float("inf")
    elapsed_value = float(elapsed) if isinstance(elapsed, (int, float)) else float(sys.maxsize)
    return (
        cost_value if math.isfinite(cost_value) else float("inf"),
        int(elapsed_value) if math.isfinite(elapsed_value) else sys.maxsize,
        _falsifier_route_identity(probe),
        _falsifier_rubric_lexical_key(probe),
    )


def select_falsification_recommendation(probes: list[dict[str, Any]]) -> dict[str, Any]:
    """Pick one viable route per angle with global family diversity first.

    The Cartesian selection is intentionally global: choosing the strongest
    route independently for each angle would silently repeat a family even when
    an equally useful three-family attack pass is available.
    """
    angle_ids = list(FALSIFIER_ANGLES)
    viable_by_angle: dict[str, list[dict[str, Any]]] = {angle: [] for angle in angle_ids}
    for probe in probes:
        if not probe.get("falsification_probe") or not probe.get("score", {}).get("viable"):
            continue
        probe_id = str(probe.get("probe_id") or "")
        if probe_id in viable_by_angle:
            viable_by_angle[probe_id].append(probe)
    for rows in viable_by_angle.values():
        rows.sort(
            key=lambda row: (
                -int(row["score"]["score"]),
                *_falsifier_sort_values(row),
            )
        )

    missing_angles = [angle for angle in angle_ids if not viable_by_angle[angle]]
    available_angles = [angle for angle in angle_ids if viable_by_angle[angle]]
    selected: list[dict[str, Any]] = []
    if available_angles:
        combinations = itertools.product(*(viable_by_angle[angle] for angle in available_angles))

        def combo_key(combo: tuple[dict[str, Any], ...]) -> tuple[Any, ...]:
            families = {row["route_key"]["family"] for row in combo}
            total_score = sum(int(row["score"]["score"]) for row in combo)
            total_cost = sum(_falsifier_sort_values(row)[0] for row in combo)
            total_latency = sum(_falsifier_sort_values(row)[1] for row in combo)
            lexical = tuple(
                (
                    str(row["probe_id"]),
                    *_falsifier_route_identity(row),
                    _falsifier_rubric_lexical_key(row),
                )
                for row in combo
            )
            # max distinct families, max score, then lower cost/latency and a
            # stable lexical tie-break. Python sorts ascending, hence negatives.
            return (-len(families), -total_score, total_cost, total_latency, lexical)

        selected = list(min(combinations, key=combo_key))

    selected_by_angle = {row["probe_id"]: row for row in selected}
    recommendations = [
        falsifier_recommendation_row(selected_by_angle[angle])
        for angle in angle_ids
        if angle in selected_by_angle
    ]
    family_angles: dict[str, list[str]] = {}
    for row in recommendations:
        family_angles.setdefault(row["route_key"]["family"], []).append(row["angle"])
    reused_families = [
        {
            "family": family,
            "angles": angles,
            "reason": "fewer distinct viable families than required falsifier angles",
        }
        for family, angles in sorted(family_angles.items())
        if len(angles) > 1
    ]
    viable_families = sorted(
        {
            row["route_key"]["family"]
            for rows in viable_by_angle.values()
            for row in rows
        }
    )
    if missing_angles:
        status = "unavailable"
    elif len(family_angles) == len(angle_ids):
        status = "full_diversity"
    else:
        status = "degraded_diversity"
    return {
        "evidence_cap": "advisory",
        "status": status,
        "recommendations": recommendations,
        "diversity": {
            "status": status,
            "viable_families": viable_families,
            "selected_families": sorted(family_angles),
            "distinct_family_count": len(family_angles),
            "required_distinct_family_count": len(angle_ids),
            "reused_families": reused_families,
            "missing_angles": missing_angles,
            "missing_angle_reasons": {
                angle: "no viable candidate completed the required seeded/control contract"
                for angle in missing_angles
            },
            "reuse_reason": (
                "fewer distinct viable families than required falsifier angles"
                if reused_families
                else None
            ),
        },
        "angle_availability": {
            angle: {
                "viable_candidate_count": len(viable_by_angle[angle]),
                "selected": angle in selected_by_angle,
            }
            for angle in angle_ids
        },
        "notes": [
            "Falsifier results are advisory routing information only.",
            "They do not create lifecycle evidence, strict-P3 eligibility, review-family cardinality, or D.6 approval.",
        ],
    }


def aggregate_recommendations(
    probes: list[dict[str, Any]],
    *,
    baseline: bool,
    limit: int = 5,
) -> tuple[dict[str, list[dict[str, Any]]], dict[str, dict[str, int | bool]]]:
    # Falsifier benchmarks have a dedicated global recommendation surface and
    # must never be translated into generic role preferences or routes YAML.
    grouped: dict[str, list[dict[str, Any]]] = {role: [] for role in GENERIC_ROLES}
    for probe in probes:
        if probe.get("availability_probe") or probe.get("falsification_probe"):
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
        if role == FALSIFIER_ROLE:
            continue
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
    falsification = summary.get("falsification_recommendation") or {}
    if falsification:
        diversity = falsification.get("diversity") or {}
        lines.extend(["", "## Falsification Recommendation"])
        lines.append(f"- Status: `{falsification.get('status', 'unavailable')}`")
        lines.append(
            "- Distinct selected families: "
            f"`{diversity.get('distinct_family_count', 0)}` / "
            f"`{diversity.get('required_distinct_family_count', len(FALSIFIER_ANGLES))}`"
        )
        for row in falsification.get("recommendations") or []:
            components = json.dumps(row.get("score_components") or {}, sort_keys=True)
            lines.append(
                f"- `{row['angle']}`: `{row['model_ref']}` "
                f"({row['score']}, {row['band']}), family `{row['route_key']['family']}`, "
                f"rubric `{components}`"
            )
        missing = diversity.get("missing_angles") or []
        if missing:
            reasons = diversity.get("missing_angle_reasons") or {}
            for angle in missing:
                lines.append(
                    f"- Missing viable angle `{angle}`: "
                    f"{reasons.get(angle, 'no viable route was available')}"
                )
        for reused in diversity.get("reused_families") or []:
            lines.append(
                f"- Reused family `{reused['family']}`: {', '.join(reused['angles'])} "
                f"({reused.get('reason', 'no reason recorded')})"
            )
        lines.append("- Advisory attack routing only; it is not lifecycle evidence or approval.")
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
        if role not in DEFAULT_ROLES:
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
                if role == FALSIFIER_ROLE:
                    for probe_id in FALSIFIER_ANGLES:
                        out_dir = raw_run_dir / "probes" / candidate.route_id / role / slugify(probe_id)
                        result = (
                            fixture_falsifier_result(probe_id)
                            if args.mode == "fixture"
                            else run_opencode_falsifier_probe(candidate, probe_id, out_dir, args.timeout_seconds)
                        )
                        probes.append(
                            record_falsifier_probe(
                                angle=probe_id,
                                candidate=candidate,
                                baseline_name=None,
                                result=result,
                                raw_probe_dir=out_dir,
                                repo_root=repo_root,
                            )
                        )
                    continue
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
                    if role == FALSIFIER_ROLE:
                        for probe_id in FALSIFIER_ANGLES:
                            out_dir = raw_run_dir / "primary" / baseline / role / slugify(probe_id)
                            result = (
                                fixture_falsifier_result(probe_id)
                                if args.mode == "fixture"
                                else run_primary_falsifier_probe(
                                    baseline,
                                    probe_id,
                                    out_dir,
                                    args.timeout_seconds,
                                    args.allow_gemini_fallback,
                                )
                            )
                            probes.append(
                                record_falsifier_probe(
                                    angle=probe_id,
                                    candidate=None,
                                    baseline_name=baseline,
                                    result=result,
                                    raw_probe_dir=out_dir,
                                    repo_root=repo_root,
                                )
                            )
                        continue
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
    falsification_recommendation = select_falsification_recommendation(probes)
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
    if FALSIFIER_ROLE in recommendations or FALSIFIER_ROLE in baseline_comparisons:
        raise SystemExit(
            "model-capability-assess: internal error: falsifier output leaked into generic recommendation surfaces"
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
        "falsification_recommendation": falsification_recommendation,
        "trust_wall": trust_wall,
        "assumptions": [
            "Capability scores are advisory route recommendations only.",
            "Raw transcripts stay under the operator-local raw run directory.",
            "Default variants only; OpenCode variants are recorded but not exercised.",
            "Scores do not promote family cardinality or strict-P3 eligibility.",
            "capability_records[] are W0-L3-conformant (capability-record-v1); "
            "recommendations[] is a derived view over the same probes.",
            "falsification_recommendation is advisory-only and is excluded from routes YAML, capability records, trust, and lifecycle approval.",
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
