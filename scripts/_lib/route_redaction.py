"""S2 route redaction and endpoint-origin audit helpers.

This module is intentionally stdlib-only so the embedded Python in the
shell verifiers can import it beside ``route_trust.py``. It owns the
detectable secret/redaction rules for route metadata without participating
in family cardinality or trust-tier derivation.
"""

import ipaddress
import json
import math
import re
from urllib.parse import parse_qsl, urlsplit


POSITIVE_REDACTION_MARKERS = frozenset({
    "<redacted>",
    "<redacted:env>",
    "<redacted:secret>",
    "<secret-redacted>",
})

SECRET_NAME_EXACT = frozenset({
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
    "ANTHROPIC_AUTH_TOKEN",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "ZAI_API_KEY",
    "OPENAI_BASE_URL",
    "ANTHROPIC_BASE_URL",
})

SECRET_NAME_SUFFIX_RE = re.compile(
    r"(_API_KEY|_AUTH_TOKEN|_ACCESS_TOKEN|_SECRET|_BEARER_TOKEN)$"
)
SHA256_RE = re.compile(r"^(sha256:)?[0-9a-f]{64}$")
TOKEN_LABEL_RE = re.compile(r"^[a-z][a-z0-9_-]*$")
BEARER_RE = re.compile(
    r"(?i)\b(?:authorization\s*:\s*)?bearer\s+[A-Za-z0-9._~+/=-]{8,}"
)
SK_RE = re.compile(r"\bsk-[A-Za-z0-9_-]{8,}\b")
GHO_RE = re.compile(r"\bgho_[A-Za-z0-9_]{8,}\b")
JWT_RE = re.compile(
    r"\b[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"
)
LONG_BASE64ISH_RE = re.compile(r"\b[A-Za-z0-9+/_=-]{40,}\b")
HIGH_ENTROPY_TOKEN_RE = re.compile(r"\b[A-Za-z0-9._~+/=-]{32,}\b")
URL_RE = re.compile(r"https?://[^\s'\"<>()]+")
ENV_ASSIGN_RE = re.compile(
    r"\b([A-Z][A-Z0-9_]*(?:API_KEY|AUTH_TOKEN|ACCESS_TOKEN|SECRET|BEARER_TOKEN|BASE_URL))\b"
    r"\s*[:=]\s*([^\s,;]+)"
)

SECRET_QUERY_KEYS = frozenset({
    "api_key",
    "apikey",
    "key",
    "token",
    "access_token",
    "auth",
    "authorization",
    "signature",
    "sig",
    "secret",
    "client_secret",
    "bearer",
})

ENDPOINT_FIELD_NAMES = frozenset({
    "endpoint_origin",
    "endpoint_url",
    "base_url",
    "openai_base_url",
    "anthropic_base_url",
})
ENDPOINT_FIELD_SUFFIXES = ("_base_url", "_endpoint_url")
S2_METADATA_FIELDS = (
    "command_env_redacted",
    "provider_config_redacted",
    "endpoint_origin_redacted",
    "endpoint_origin_hash",
    "endpoint_origin_label",
    "endpoint_origin_public",
    "endpoint_origin_public_url",
)
INTERNAL_HOST_MARKERS = (
    "localhost",
    ".local",
    ".internal",
    ".corp",
    ".lan",
    ".svc",
    "internal",
)
COARSE_LABEL_FORBIDDEN = (
    "tenant",
    "internal",
    "localhost",
    "127",
    "10-",
    "172-",
    "192-168",
    "us-east",
    "us-west",
    "eu-west",
    "eu-central",
    "ap-south",
    "ap-northeast",
)


def is_redaction_marker(value):
    return isinstance(value, str) and value in POSITIVE_REDACTION_MARKERS


def is_secret_key(key):
    if not isinstance(key, str):
        return False
    name = key.strip().upper().replace("-", "_")
    return name in SECRET_NAME_EXACT or SECRET_NAME_SUFFIX_RE.search(name) is not None


def _entropy(text):
    if not text:
        return 0.0
    counts = {}
    for ch in text:
        counts[ch] = counts.get(ch, 0) + 1
    total = float(len(text))
    return -sum((count / total) * math.log2(count / total) for count in counts.values())


def _looks_like_safe_digest(text):
    s = text.strip()
    return SHA256_RE.match(s) is not None


def _looks_like_slug_token(text):
    s = text.strip()
    if not any(sep in s for sep in "-_."):
        return False
    lowered = s.lower()
    if not re.fullmatch(r"[a-z0-9]+(?:[-_.][a-z0-9]+){2,}", lowered):
        return False
    parts = [part for part in re.split(r"[-_.]+", lowered) if part]
    return any(part.isalpha() and len(part) >= 4 for part in parts)


def _high_entropy_problem(text):
    s = text.strip()
    if len(s) < 32 or _looks_like_safe_digest(s):
        return None
    if _looks_like_slug_token(s):
        return None
    if not re.fullmatch(r"[A-Za-z0-9._~+/=-]+", s):
        return None
    if _entropy(s) >= 4.2:
        return "high-entropy"
    return None


def _url_secret_problem(url):
    parsed = urlsplit(url)
    if parsed.username or parsed.password:
        return "secret-bearing-url credentials"
    for key, value in parse_qsl(parsed.query, keep_blank_values=True):
        lowered = key.lower()
        if lowered in SECRET_QUERY_KEYS or is_secret_key(key):
            return f"secret-bearing-url query param {key!r}"
        if value and _secret_shape_problem(value) is not None:
            return f"secret-bearing-url secret-like query value {key!r}"
    return None


def _embedded_json_value(text):
    s = text.strip()
    if len(s) < 2 or s[0] not in "[{" or s[-1] not in "]}":
        return None
    try:
        parsed = json.loads(s)
    except (TypeError, ValueError):
        return None
    if isinstance(parsed, (dict, list)):
        return parsed
    return None


def _secret_shape_problem(text):
    if not isinstance(text, str) or is_redaction_marker(text):
        return None
    if BEARER_RE.search(text):
        return "bearer token"
    if SK_RE.search(text):
        return "sk-token"
    if GHO_RE.search(text):
        return "github token"
    if JWT_RE.search(text):
        return "jwt"
    for match in URL_RE.finditer(text):
        problem = _url_secret_problem(match.group(0))
        if problem:
            return problem
    high_entropy = _high_entropy_problem(text)
    if high_entropy:
        return high_entropy
    for match in HIGH_ENTROPY_TOKEN_RE.finditer(text):
        token = match.group(0)
        if _looks_like_safe_digest(token) or _looks_like_slug_token(token):
            continue
        threshold = 4.0 if len(token) >= 40 else 4.2
        if _entropy(token) >= threshold:
            return "high-entropy"
    return None


def _is_endpoint_field(key):
    if not isinstance(key, str):
        return False
    lowered = key.strip().lower()
    return lowered in ENDPOINT_FIELD_NAMES or lowered.endswith(ENDPOINT_FIELD_SUFFIXES)


def _walk(value, path):
    yield path, None, value
    if isinstance(value, dict):
        for key, child in value.items():
            child_path = f"{path}.{key}" if path else str(key)
            yield child_path, key, child
            yield from _walk(child, child_path)
    elif isinstance(value, list):
        for idx, child in enumerate(value):
            child_path = f"{path}[{idx}]"
            yield from _walk(child, child_path)


def validate_structured_redaction(value, label):
    """Validate a parsed env/config snapshot or redacted command payload."""
    problems = []
    for path, key, child in _walk(value, label):
        if key is not None and is_secret_key(key):
            if not is_redaction_marker(child):
                problems.append(
                    f"secret-redaction: unredacted secret key {key!r} at {path}; "
                    "expected explicit redaction marker"
                )
            continue
        if key is not None and _is_endpoint_field(key):
            if is_redaction_marker(child):
                continue
            if isinstance(child, str) and URL_RE.search(child):
                problems.append(
                    f"endpoint-origin: unredacted raw endpoint field {path}"
                )
            elif child not in (None, ""):
                problems.append(
                    f"endpoint-origin: unredacted endpoint-origin value at {path}"
                )
        if isinstance(child, str):
            embedded = _embedded_json_value(child)
            if embedded is not None:
                problems.extend(
                    validate_structured_redaction(embedded, f"{path}<json>")
                )
            problem = _secret_shape_problem(child)
            if problem:
                diagnostic = "secret-bearing-url" if "secret-bearing-url" in problem else problem
                problems.append(
                    f"secret-redaction: unredacted {diagnostic} at {path}"
                )
    return problems


def scan_text_for_secrets(text, label):
    problems = []
    if not isinstance(text, str) or not text:
        return problems
    for match in ENV_ASSIGN_RE.finditer(text):
        name = match.group(1)
        value = match.group(2).strip().strip("'\"")
        if is_secret_key(name) and not is_redaction_marker(value):
            problems.append(
                f"secret-redaction: unredacted secret key {name!r} in {label}"
            )
    for match in URL_RE.finditer(text):
        problem = _url_secret_problem(match.group(0))
        if problem:
            problems.append(
                f"secret-redaction: unredacted secret-bearing-url in {label}"
            )
    for regex, diagnostic in (
        (BEARER_RE, "bearer token"),
        (SK_RE, "sk-token"),
        (GHO_RE, "github token"),
        (JWT_RE, "jwt"),
    ):
        if regex.search(text):
            problems.append(f"secret-redaction: unredacted {diagnostic} in {label}")
    for match in HIGH_ENTROPY_TOKEN_RE.finditer(text):
        token = match.group(0)
        if _looks_like_safe_digest(token) or _looks_like_slug_token(token):
            continue
        threshold = 4.0 if len(token) >= 40 else 4.2
        if _entropy(token) >= threshold:
            problems.append(f"secret-redaction: unredacted high-entropy token in {label}")
            break
    return problems


def _safe_endpoint_hash(value):
    return isinstance(value, str) and SHA256_RE.match(value.strip()) is not None


def _safe_coarse_label(value):
    if not isinstance(value, str):
        return False
    label = value.strip()
    if not TOKEN_LABEL_RE.match(label):
        return False
    lowered = label.lower()
    return not any(marker in lowered for marker in COARSE_LABEL_FORBIDDEN)


def _safe_public_url(value):
    if not isinstance(value, str) or not value.strip():
        return False, "missing"
    parsed = urlsplit(value.strip())
    if parsed.scheme != "https" or not parsed.netloc:
        return False, "must be https"
    if parsed.username or parsed.password:
        return False, "userinfo credentials"
    if parsed.query or parsed.fragment:
        return False, "query or fragment"
    host = (parsed.hostname or "").lower()
    if not host or host.startswith((".", "-")):
        return False, "invalid host"
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = None
    if ip is not None and (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_reserved
        or ip.is_unspecified
    ):
        return False, "private host"
    if any(marker in host for marker in INTERNAL_HOST_MARKERS):
        return False, "internal host"
    if re.match(r"^(127\.|10\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[01])\.)", host):
        return False, "private host"
    if _url_secret_problem(value):
        return False, "secret-bearing-url"
    return True, ""


def route_requires_endpoint_audit(route_trust):
    if not isinstance(route_trust, dict):
        return False
    return (
        route_trust.get("explicit_or_route") is True
        and route_trust.get("effective_tier") != "first-party-native"
    )


def record_has_s2_metadata(record):
    if not isinstance(record, dict):
        return False
    for key in S2_METADATA_FIELDS:
        if key in record:
            return True
    return False


def compare_s2_metadata(receipt, dispatch_result, label="receipt/dispatch result"):
    """Require receipt/result S2 metadata copies to stay identical.

    The lifecycle verifier validates both records independently. This
    comparison closes the adjacent laundering path where a receipt claims a
    cleaner S2 snapshot than the wrapper-owned dispatch result, or vice versa.
    """
    problems = []
    if not isinstance(receipt, dict) or not isinstance(dispatch_result, dict):
        return problems
    if not record_has_s2_metadata(receipt) and not record_has_s2_metadata(dispatch_result):
        return problems
    for field in S2_METADATA_FIELDS:
        receipt_has = field in receipt
        dispatch_has = field in dispatch_result
        if receipt_has != dispatch_has:
            side = "receipt" if receipt_has else "dispatch result"
            problems.append(
                f"secret-redaction: {label} S2 metadata field {field!r} "
                f"present only on {side}"
            )
        elif receipt_has and receipt.get(field) != dispatch_result.get(field):
            problems.append(
                f"secret-redaction: {label} S2 metadata field {field!r} "
                "differs between receipt and dispatch result"
            )
    return problems


def record_requires_file_scan(record, route_trust=None):
    return record_has_s2_metadata(record) or route_requires_endpoint_audit(route_trust)


def validate_endpoint_origin(record, require_audit=False, label="record"):
    problems = []
    if not isinstance(record, dict):
        return problems
    redacted_present = "endpoint_origin_redacted" in record
    public_present = "endpoint_origin_public" in record
    redacted = record.get("endpoint_origin_redacted") is True
    public = record.get("endpoint_origin_public") is True

    if redacted_present and not isinstance(record.get("endpoint_origin_redacted"), bool):
        problems.append(f"endpoint-origin: {label}.endpoint_origin_redacted must be boolean")
    if public_present and not isinstance(record.get("endpoint_origin_public"), bool):
        problems.append(f"endpoint-origin: {label}.endpoint_origin_public must be boolean")
    if redacted and public:
        problems.append(
            f"endpoint-origin: {label} cannot be both redacted and public"
        )
    if require_audit and not redacted and not public:
        problems.append(
            f"endpoint-origin: {label} requires endpoint-origin redaction/hash "
            "or explicit public disclosure"
        )
    if redacted or public:
        if not _safe_endpoint_hash(record.get("endpoint_origin_hash")):
            problems.append(
                f"endpoint-origin: {label}.endpoint_origin_hash must be sha256:<64 hex>"
            )
        if not _safe_coarse_label(record.get("endpoint_origin_label")):
            problems.append(
                f"endpoint-origin: {label}.endpoint_origin_label must be a coarse token"
            )
    if redacted and record.get("endpoint_origin_public_url"):
        problems.append(
            f"endpoint-origin: {label} redacted endpoint must not store raw public URL"
        )
    if record.get("endpoint_origin_public_url") and not public:
        problems.append(
            f"endpoint-origin: {label}.endpoint_origin_public_url requires "
            "endpoint_origin_public=true"
        )
    if public:
        ok, reason = _safe_public_url(record.get("endpoint_origin_public_url"))
        if not ok:
            suffix = "secret-bearing-url" if reason == "secret-bearing-url" else reason
            problems.append(
                f"endpoint-origin: {label}.endpoint_origin_public_url unsafe ({suffix})"
            )
    return problems


def validate_record_redaction(record, label="record", route_trust=None):
    problems = []
    if not isinstance(record, dict):
        return problems
    for key in ("command_env_redacted", "provider_config_redacted"):
        if key in record:
            problems.extend(validate_structured_redaction(record.get(key), f"{label}.{key}"))
    problems.extend(
        validate_endpoint_origin(
            record,
            require_audit=route_requires_endpoint_audit(route_trust),
            label=label,
        )
    )
    # Catch raw endpoint/base-url fields accidentally added to result rows.
    for path, key, child in _walk(record, label):
        if key in {
            "endpoint_origin_redacted",
            "endpoint_origin_hash",
            "endpoint_origin_label",
            "endpoint_origin_public",
            "endpoint_origin_public_url",
        }:
            continue
        if key is not None and _is_endpoint_field(key):
            if is_redaction_marker(child):
                continue
            if isinstance(child, str) and URL_RE.search(child):
                problems.append(
                    f"endpoint-origin: unredacted raw endpoint field {path}"
                )
    return problems
