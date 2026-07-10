"""S2 route redaction and endpoint-origin audit helpers.

This module is intentionally stdlib-only so the embedded Python in the
shell verifiers can import it beside ``route_trust.py``. It owns the
detectable secret/redaction rules for route metadata without participating
in family cardinality or trust-tier derivation.
"""

import base64
import binascii
import hashlib
import ipaddress
import json
import math
import os
import re
import unicodedata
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
    "NEURALWATT_API_KEY",
    "NEURALWATT_BASE_URL",
    "PASSWORD",
    "TOKEN",
    "API_TOKEN",
    "SLACK_TOKEN",
    "REFRESH_TOKEN",
    "SESSION_TOKEN",
    "DB_PASSWORD",
    "DATABASE_PASSWORD",
    "AWS_ACCESS_KEY_ID",
    "AWS_SECRET_ACCESS_KEY",
    "ENCRYPTION_KEY",
    "HMAC_KEY",
    "PRIVATE_KEY",
    "SIGNING_KEY",
})

SECRET_NAME_SUFFIX_RE = re.compile(
    r"(_API_KEY|_AUTH_TOKEN|_ACCESS_TOKEN|_SECRET|_BEARER_TOKEN|"
    r"_PASSWORD)$"
)
NON_SECRET_NAME_EXACT = frozenset({
    "CACHE_KEY",
    "CONTINUATION_TOKEN",
    "CSRF_TOKEN",
    "DEDUP_KEY",
    "IDEMPOTENCY_KEY",
    "NEXT_TOKEN",
    "PAGE_TOKEN",
    "PARTITION_KEY",
    "PRIMARY_KEY",
    "PUBLIC_KEY",
    "PUBLISHABLE_KEY",
    "ROUTING_KEY",
    "SHARD_KEY",
    "SORT_KEY",
})
NON_SECRET_NAME_SUFFIX_RE = re.compile(r"(_PUBLIC_KEY|_PUBLISHABLE_KEY)$")
# RP-4 (Wave 2) zero-width / invisible-format de-obfuscation.
#
# A raw secret can be smuggled past a NAME-shaped detector by splicing a
# zero-width / invisible character INTO the key so the visible glyphs still read
# `api​key:` but the token no longer normalizes to `api_key`
# (`api​key` != `apikey`). These code points render to nothing, so they have
# no legitimate place in a route-profile key name, a run-state free-text field, or
# any scanned scalar. We strip them BEFORE scanning so the de-obfuscated text
# trips the existing detectors exactly like the un-obfuscated form. This is purely
# additive: it can only turn a hidden secret back into a visible one — it never
# removes a byte that a real detector would have flagged. The set is the common
# zero-width run (ZWSP/ZWNJ/ZWJ/BOM/WORD-JOINER/soft-hyphen/…) plus every Unicode
# `Cf` (format) code point, which covers directional-override tricks too.
_ZERO_WIDTH_CHARS = frozenset(
    "​‌‍⁠﻿­᠎‎‏؜"
    "‪‫‬‭‮⁦⁧⁨⁩"
)
# RP-4 (Wave 2, D2-CODEX-001) — default-ignorable code points that are NOT
# category `Cf`, so the `Cf` check below does not catch them, yet they render
# invisibly and can splice a secret key name (e.g. U+034F COMBINING GRAPHEME
# JOINER, category Mn: `api<CGJ>key` renders as `apikey` but the un-stripped token
# never normalizes to a secret name). These are the non-Cf members of the Unicode
# Default_Ignorable_Code_Point property (CGJ, Hangul/halfwidth fillers, Khmer
# inherent vowels, Mongolian free variation selectors, variation selectors 1-16).
# Stripping them is ADDITIVE: it can only reveal a hidden secret, never mask one.
# The COMPLETE non-`Cf` membership of the Unicode Default_Ignorable_Code_Point
# property (the `Cf` members are already stripped by the category check below), so
# NO invisible/default-ignorable splice — assigned OR reserved — can survive
# de-obfuscation (D2-CODEX-001 + D2-CODEX-003: the supplemental variation-selector
# range U+E0100..U+E01EF, and the whole plane-14 tag block, were the gaps).
_DEFAULT_IGNORABLE_EXTRA = frozenset(
    chr(c) for c in (
        0x034F,                          # COMBINING GRAPHEME JOINER (Mn)
        0x115F, 0x1160,                  # Hangul choseong/jungseong filler (Lo)
        0x17B4, 0x17B5,                  # Khmer inherent vowels AQ/AA (Mn)
        0x180B, 0x180C, 0x180D,          # Mongolian free variation selectors (Mn)
        0x2065,                          # reserved default-ignorable
        0x3164,                          # Hangul filler (Lo)
        0xFFA0,                          # halfwidth Hangul filler (Lo)
        *range(0xFE00, 0xFE10),          # variation selectors 1-16 (Mn)
        *range(0xFFF0, 0xFFF9),          # reserved default-ignorable
        *range(0xE0000, 0xE1000),        # plane-14: tags + var-selectors 17-256 + reserved (all DI)
    )
)


def _strip_zero_width(text):
    """Remove zero-width / invisible-format code points from ``text``.

    De-obfuscates a secret whose key name (or value) was split by an invisible
    character (``api​key`` / ``api<CGJ>key``) so the normalized form matches the
    detectors. Any Unicode ``Cf`` (format) character is dropped in addition to the
    explicit zero-width set, so directional-override and other invisible tricks are
    neutralized; the non-Cf default-ignorable code points (``_DEFAULT_IGNORABLE_EXTRA``,
    D2-CODEX-001) are dropped too, closing the combining-grapheme-joiner / variation-
    selector splice. Returns ``text`` unchanged when it is not a string or contains
    no such characters (the common case, so no allocation on clean input).
    """
    if not isinstance(text, str) or not text:
        return text
    if not any(
        ch in _ZERO_WIDTH_CHARS
        or ch in _DEFAULT_IGNORABLE_EXTRA
        or unicodedata.category(ch) == "Cf"
        for ch in text
    ):
        return text
    return "".join(
        ch
        for ch in text
        if ch not in _ZERO_WIDTH_CHARS
        and ch not in _DEFAULT_IGNORABLE_EXTRA
        and unicodedata.category(ch) != "Cf"
    )


SHA256_RE = re.compile(r"^(sha256:)?[0-9a-f]{64}$")
TOKEN_LABEL_RE = re.compile(r"^[a-z][a-z0-9_-]*$")
DELIVERABLE_ID_RE = re.compile(r"^[a-z][a-z0-9]*([.-][a-z0-9]+)*$")
BEARER_RE = re.compile(
    r"(?i)\b(?:authorization\s*:\s*)?bearer\s+[A-Za-z0-9._~+/=-]{8,}"
)
SK_RE = re.compile(r"\bsk(?:-[A-Za-z0-9_-]{8,}|_(?:live|test)_[A-Za-z0-9]{8,})\b")
GITHUB_RE = re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{8,}\b")
GITLAB_RE = re.compile(r"\bglpat-[A-Za-z0-9_-]{8,}\b")
SLACK_RE = re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{8,}\b")
GOOGLE_OAUTH_RE = re.compile(r"\bya29\.[A-Za-z0-9._-]{8,}\b")
AWS_ACCESS_KEY_RE = re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")
JWT_RE = re.compile(
    r"\b[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"
)
HEX_TOKEN_RE = re.compile(r"^[0-9a-fA-F]{32,}$")
HIGH_ENTROPY_TOKEN_RE = re.compile(r"\b[A-Za-z0-9._~+/=-]{32,}\b")
URL_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9+.-]*://[^\s'\"<>()]+")
EXPLICIT_SHA256_RE = re.compile(r"\bsha256:[0-9a-f]{64}\b")
SRI_RE = re.compile(
    r"(?<![A-Za-z0-9+/=])(sha(?:256|384|512))-"
    r"([A-Za-z0-9+/]+={0,2})(?![A-Za-z0-9+/=])"
)
DATA_URI_BASE64_RE = re.compile(
    r"\bdata:(image/(?:png|jpeg|gif|webp))"
    r"(?:;[A-Za-z0-9.+-]+=[A-Za-z0-9.+-]+)*;base64,"
    r"([A-Za-z0-9+/=]+)",
    re.IGNORECASE,
)
FULL_INDEX_RE = re.compile(
    r"(?m)^index [0-9a-f]{40,64}\.\.[0-9a-f]{40,64}(?: [0-7]{6})?$"
)
ENV_ASSIGN_RE = re.compile(
    r"\b([A-Z][A-Z0-9_]*(?:KEY(?:_ID)?|TOKEN|SECRET|PASSWORD|BASE_URL))\b"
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

# RP-4 route-PROFILE hygiene: profile-shaped secret-bearing key names.
#
# `is_secret_key` / SECRET_NAME_* are tuned for ENV-var-name shapes
# (`*_API_KEY`, `ANTHROPIC_AUTH_TOKEN`) found in command-env / config
# snapshots. Route PROFILES (`.llm-dev/routes.yaml`) are hand-written operator
# YAML where a smuggled credential is more likely keyed by a lowercase,
# config-style name (`api_key:`, `bearer:`, `apiKey:`). Those names are NOT
# caught by `is_secret_key` (deliberately — they are too generic for the
# structured env/config scan), so the profile-text scan adds them here. This is
# additive: it never relaxes the general scanner or the ENV-var-name rules.
PROFILE_SECRET_KEY_NAMES = frozenset({
    "access_token",
    "api_key",
    "apikey",
    "auth",
    "auth_token",
    "authorization",
    "bearer",
    "bearer_token",
    "client_secret",
    "credential",
    "id_token",
    "password",
    "passwd",
    "private_key",
    "refresh_token",
    "secret",
    "secret_key",
    "session_token",
    "signature",
    "token",
})
# Profile values that are credential *references*, not raw secrets, and so are
# allowed after a secret-bearing key: env indirections (`{env:NAME}` /
# `$ENV{NAME}` / `${NAME}`) and the structured redaction markers. A
# secret-store URI ref (`vault://...`, `aws-secretsmanager://...`) is allowed by
# the URL scanner already (no embedded credential), so it is not special-cased
# here.
PROFILE_ENV_REF_RE = re.compile(
    r"^(?:\{env:[A-Z][A-Z0-9_]*\}|\$ENV\{[A-Z][A-Z0-9_]*\}|\$\{[A-Z][A-Z0-9_]*\}|\$[A-Z][A-Z0-9_]*)$"
)
# Separators that ``_is_profile_secret_key`` folds to ``_`` when normalizing a key
# name, and the corresponding regex character class for the key token. These two
# constants are the single source of truth that keeps PROFILE_KV_RE's key capture
# and the normalizer's domain in lock-step: the regex captures EXACTLY the
# characters the normalizer is prepared to fold, so no key-name formatting (bare,
# quoted, hyphenated, dotted, or any mix) can be captured as a different token than
# the one the normalizer matches. ``-`` is placed last in the class so it is a
# literal, not a range.
PROFILE_KEY_NORMALIZE_SEPARATORS = ("-", ".")
PROFILE_KEY_TOKEN_CHARS = r"A-Za-z0-9_.-"
_PROFILE_KEY_TOKEN = r"[A-Za-z_][" + PROFILE_KEY_TOKEN_CHARS + r"]*"
# A `key: value` / `key = value` line in route-profile YAML/text. The key is the
# FULL key token before the delimiter (so list-dash and indentation are tolerated),
# the value is the remainder with surrounding quotes stripped by the caller.
#
# KEY-TOKEN DOMAIN (class fix, RP-4 D.4 r2): the captured key token spans the SAME
# character class (`_PROFILE_KEY_TOKEN` over `PROFILE_KEY_TOKEN_CHARS`) that
# `_is_profile_secret_key` normalizes over — letters, digits, `_`, `-`, `.` — and
# the FULL token is captured (never truncated at a `-`/`.`). This closes the whole
# class of hyphenated/dotted-alias bypasses (`api-key:`, `api.key:`, quoted
# `"api-key":` / `'api-key':`, comment-smuggled `# api-key:`) in ONE fix rather
# than chasing individual variants: each parses to the full token (`api-key` /
# `api.key`), which the normalizer folds to `api_key` and flags identically to the
# bare `api_key:` form. The earlier `[A-Za-z0-9_]`-only capture truncated
# `api-key` at the hyphen (the leading boundary even consumed the `-`), yielding a
# non-secret trailing `key` token — the regex and normalizer disagreed; now they
# agree by construction. `-` is removed from the leading boundary so a hyphenated
# key is never split.
#
# QUOTED keys are matched as well as bare ones: `"api_key": v` / `'api-key': v`
# (and the comment-smuggled `# "api_key": v` variant, since the leading boundary
# tolerates the `#`-comment prefix's whitespace) are captured exactly like the
# bare form. The captured group is always the unquoted key token, so
# `_is_profile_secret_key` and the diagnostic see the same key name regardless of
# quoting. The closing quote is anchored to the opening quote via a backreference
# so a half-quoted shape never swallows the delimiter.
# LEADING BOUNDARY (RP-4 Wave 2, no-space comment-key residual): the key may be
# preceded by an OPTIONAL `#` comment marker (`#?`) that ITSELF sits at a real
# boundary (start-of-line / whitespace / `,` / `{` / `[`), so a secret-bearing key
# glued directly to a comment marker with NO separating space — `#api_key:
# <literal>` — is captured exactly like the space-separated `# api_key: <literal>`
# form. D2-CODEX-002 FIX: the `#` is NOT itself a boundary character (the earlier
# `[\s,{[#]` class made it one), so a `#` GLUED to a preceding non-boundary token —
# a URL fragment like `https://host/docs#api_key:section` — is NOT parsed as a
# comment key (there is no real boundary before that `#`). A comment `#` only
# counts when it follows start-of-line or whitespace, which is what distinguishes a
# comment marker from a URL fragment.
PROFILE_KV_RE = re.compile(
    # Boundary before the optional `#` comment marker includes `"`/`'`
    # (D2-CODEX-RP4-001) so a `#api_key:`-shaped secret smuggled at the START of a
    # JSON/quoted string value — `"reason":"#api_key: <literal>"` in a serialized
    # run-state blob, where the byte before `#` is a quote — is still parsed as a
    # comment key. A `#` glued to a NON-boundary token (URL fragment `docs#api_key`)
    # is still NOT matched (D2-CODEX-002 stays fixed): the char before that `#` is a
    # letter, not in the boundary class.
    r"(?:^|[\s,{[\"'])#?"
    r"(?:"
    r"([\"'])(" + _PROFILE_KEY_TOKEN + r")\1"  # quoted key: "api-key" / 'api.key'
    r"|"
    r"(" + _PROFILE_KEY_TOKEN + r")"           # bare key token (incl. -/.)
    r")"
    r"\s*[:=]\s*(\S.*?)\s*$"
)
# Group indices for PROFILE_KV_RE: 1=opening quote (or None), 2=quoted key name,
# 3=bare key name, 4=value. Exactly one of group 2 / group 3 is populated.
_PROFILE_KV_QUOTED_KEY_GROUP = 2
_PROFILE_KV_BARE_KEY_GROUP = 3
_PROFILE_KV_VALUE_GROUP = 4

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
INTERNAL_HOST_SUFFIXES = (
    ".localhost",
    ".local",
    ".internal",
    ".corp",
    ".lan",
    ".svc",
)
INTERNAL_HOST_LABELS = frozenset({
    "localhost",
    "internal",
})
COARSE_LABEL_FORBIDDEN_TOKENS = frozenset({
    "tenant",
    "customer",
    "client",
    "account",
    "workspace",
    "internal",
    "localhost",
})
AWS_REGION_RE = re.compile(
    r"(?:^|[-_])(?:us-gov|us|eu|ap|sa|ca|af|me|il|mx)-[a-z]+-\d(?:$|[-_])"
)
PRIVATE_LABEL_RE = re.compile(
    r"(?:^|[-_])(?:127|10|192[-_]168|172[-_](?:1[6-9]|2[0-9]|3[01]))(?:$|[-_])"
)
BENIGN_FILE_TOKEN_PARTS = frozenset({
    "adversarial",
    "alignment",
    "artifact",
    "board",
    "capture",
    "claude",
    "clarification",
    "codex",
    "contract",
    "dispatch",
    "family",
    "fixture",
    "framework",
    "gemini",
    "glm",
    "gpt",
    "happy",
    "implementation",
    "issue",
    "lifecycle",
    "live",
    "manifest",
    "meta",
    "model",
    "neuralwatt",
    "opencode",
    "orchestrator",
    "peer",
    "phase",
    "probe",
    "receipt",
    "redaction",
    "review",
    "role",
    "routing",
    "strict",
    "transcript",
    "verifier",
})
MODEL_IDENTIFIER_TOKEN_PARTS = frozenset({
    "a35b",
    "coder",
    "deepseek",
    "devstral",
    "glm",
    "instruct",
    "kimi",
    "llama",
    "mistral",
    "moonshotai",
    "qwen",
    "qwen3",
    "zhipuai",
})
SECRETISH_TOKEN_PARTS = frozenset({
    "api",
    "auth",
    "bearer",
    "key",
    "password",
    "secret",
    "token",
})
# #108: free-text attested-route evidence (a GLM verdict-shaped schema review)
# legitimately contains repo-relative file paths ending in these extensions and
# bare git SHAs. The high-entropy text scan strips these benign shapes before
# the entropy test, analogous to the structured RECORD_PATH_FIELDS suppression,
# WITHOUT relaxing detection of secrets glued onto a path/hash prefix.
BENIGN_PATH_EXTENSIONS = frozenset({
    ".json",
    ".md",
    ".py",
    ".sh",
    ".sql",
    ".txt",
    ".yaml",
    ".yml",
})
# Width of a high-entropy unbroken word inside a path segment that, if present,
# disqualifies the path exemption (a secret blob glued onto a path prefix, e.g.
# logs/AbCdEf...0123456789). Mirrors _looks_like_benign_file_token's per-part
# guard so genuine secrets-in-paths still redact.
_PATH_SEGMENT_SECRET_RUN_LEN = 24
_PATH_SEGMENT_SECRET_RUN_ENTROPY = 3.5
SAFE_BARE_DIGEST_FIELDS = frozenset({
    "artifact_sha256",
    "endpoint_origin_hash",
    "provider_probe_hash",
    "prompt_sha256",
    "raw_output_hash",
    "runner_output_sha256",
    "stderr_hash",
    "stdin_sha256",
})
SUSPICIOUS_HEX_DIGEST_FIELDS = frozenset({
    "checksum",
    "content_digest",
    "digest",
    "fingerprint",
    "integrity",
    "sha256_note",
})
SRI_CONTEXT_FIELDS = frozenset({
    "integrity",
    "sri",
    "subresource_integrity",
})
SRI_EXPECTED_BYTES = {
    "sha256": 32,
    "sha384": 48,
    "sha512": 64,
}
ENDPOINT_AUDIT_SKIP_FIELDS = frozenset({
    "endpoint_origin_hash",
    "endpoint_origin_label",
    "endpoint_origin_public",
    "endpoint_origin_public_url",
    "endpoint_origin_redacted",
})
STRUCTURED_REDACTION_FIELDS = frozenset({
    "command_env_redacted",
    "provider_config_redacted",
})
RECORD_HASH_FIELD_SUFFIXES = ("_hash", "_sha256")
RECORD_PATH_FIELDS = frozenset({
    "artifact_path",
    "blocked_evidence_path",
    "dispatch_intent_path",
    "dispatch_result_path",
    "evidence_artifact_path",
    "expected_artifact",
    # F38: repo-relative path of the OpenCode-written sibling file the
    # wrapper validated + promoted. A declared path field (like
    # artifact_path), not a secret-bearing scalar.
    "opencode_promoted_artifact_path",
    "output_artifact_path",
    "prompt_path",
    "raw_output_path",
    # DC-19 / F36: path to the fence-normalized raw stdout (recorded when the
    # single-outer-Markdown-fence strip changes bytes). A declared path field,
    # like raw_output_path — not a secret-bearing scalar.
    "raw_stdout_normalized_path",
    "resolved_executable",
    "resolved_executable_realpath",
    "stderr_path",
    "stdin_path",
    "transcript_or_log_path",
})
RECORD_HIGH_ENTROPY_SUPPRESSED_FIELDS = frozenset({
    "capture_id",
    # dispatch_id / dispatch_batch_id are framework-generated deterministic
    # identifier slugs (manifest-slug + phase + family + role + round), not
    # secret-bearing scalars — the same class as capture_id / run_id. Their
    # hyphenated slugs can score just over the high-entropy heuristic, so they
    # must be exempted like the other identifier fields. This only surfaces on
    # routes that scalar-scan record fields (record_requires_file_scan → True
    # for attested-third-party / non-native serving_provider legs, e.g.
    # neuralwatt/opencode GLM); native routes skip the scan, so a native
    # dispatch_id was never entropy-tested and the gap stayed latent.
    "dispatch_id",
    "dispatch_batch_id",
    "producer",
    "run_id",
    # Supersession lineage uses the same wrapper-generated run identifier as
    # run_id.  The fields appear in receipt records (including attested GLM
    # rows) and must not trip only the entropy heuristic on an otherwise
    # redaction-safe deterministic identifier.
    "superseded_by_run_id",
    "supersedes_run_ids",
    "superseded_by_capture_id",
    "supersedes_capture_ids",
})
RECORD_MODEL_ID_FIELDS = frozenset({
    "expected_model",
    "model_requested",
    "model_id",
    "model_ref",
    "model_used",
    "opencode_model_ref",
    "primary_model_requested",
    "resolved_model",
})
MAX_WALK_DEPTH = 64
_DEPTH_LIMIT = object()


def is_redaction_marker(value):
    return isinstance(value, str) and value in POSITIVE_REDACTION_MARKERS


def _normalized_allowed_high_entropy_tokens(allowed_high_entropy_tokens=None):
    if allowed_high_entropy_tokens is None:
        return frozenset()
    if isinstance(allowed_high_entropy_tokens, str):
        values = (allowed_high_entropy_tokens,)
    else:
        try:
            values = tuple(allowed_high_entropy_tokens)
        except TypeError:
            values = (allowed_high_entropy_tokens,)
    return frozenset(value for value in values if isinstance(value, str) and value)


def _is_manifest_deliverable_identity_token(value):
    if not isinstance(value, str):
        return False
    token = value.strip()
    if token != value or not token:
        return False
    if DELIVERABLE_ID_RE.fullmatch(token) is None:
        return False
    return "-" in token or "." in token


def allowed_high_entropy_tokens_from_manifest(manifest):
    """Return exact manifest identity tokens eligible for entropy allowance.

    The deliverable manifest schema permits compact ids, but only separator-
    shaped slugs need help against the high-entropy token heuristic. Requiring
    a schema-shaped token with a component separator keeps opaque operator
    strings from becoming global redaction exceptions.
    """
    if not isinstance(manifest, dict):
        return frozenset()
    manifest_id = manifest.get("id")
    if not _is_manifest_deliverable_identity_token(manifest_id):
        return frozenset()
    manifest_id = manifest_id.strip()
    allowed = {manifest_id}
    explicit = manifest.get("deliverable_id")
    if isinstance(explicit, str) and explicit.strip() == manifest_id:
        allowed.add(explicit.strip())
    return frozenset(allowed)


def is_secret_key(key):
    if not isinstance(key, str):
        return False
    name = key.strip().upper().replace("-", "_")
    if name in NON_SECRET_NAME_EXACT or NON_SECRET_NAME_SUFFIX_RE.search(name):
        return False
    return name in SECRET_NAME_EXACT or SECRET_NAME_SUFFIX_RE.search(name) is not None


def _entropy(text):
    if not text:
        return 0.0
    counts = {}
    for ch in text:
        counts[ch] = counts.get(ch, 0) + 1
    total = float(len(text))
    return -sum((count / total) * math.log2(count / total) for count in counts.values())


def _normalized_key(key):
    if not isinstance(key, str):
        return ""
    return key.strip().lower().replace("-", "_")


def _context_allows_bare_digest(context_key):
    return _normalized_key(context_key) in SAFE_BARE_DIGEST_FIELDS


def _context_flags_hex_digest(context_key):
    return _normalized_key(context_key) in SUSPICIOUS_HEX_DIGEST_FIELDS


def _looks_like_safe_digest(text, context_key=None, allow_bare=False):
    s = text.strip()
    if re.match(r"^sha256:[0-9a-f]{64}$", s):
        return True
    if re.match(r"^[0-9a-f]{64}$", s):
        return allow_bare or _context_allows_bare_digest(context_key)
    return False


def _high_entropy_problem(text, context_key=None, allow_bare_digest=False):
    s = text.strip()
    if len(s) < 32 or _looks_like_safe_digest(s, context_key, allow_bare_digest):
        return None
    if not re.fullmatch(r"[A-Za-z0-9._~+/=-]+", s):
        return None
    if HEX_TOKEN_RE.fullmatch(s):
        if len(s) == 64 and _context_flags_hex_digest(context_key):
            return "high-entropy"
        return None
    if _entropy(s) >= 4.2:
        return "high-entropy"
    return None


def _split_url(url):
    try:
        return urlsplit(url), None
    except ValueError:
        return None, "malformed-url"


def _url_secret_problem(url):
    parsed, problem = _split_url(url)
    if problem:
        return problem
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


def _valid_sri_digest(algorithm, digest):
    try:
        decoded = base64.b64decode(digest, validate=True)
    except (binascii.Error, ValueError):
        return False
    return len(decoded) == SRI_EXPECTED_BYTES.get(algorithm.lower())


def _sri_context_allowed(text, start, context_key=None):
    normalized = _normalized_key(context_key)
    if normalized in SRI_CONTEXT_FIELDS or normalized.endswith("_integrity"):
        return True
    line_start = text.rfind("\n", 0, start) + 1
    prefix = text[line_start:start].lower()[-80:]
    return (
        re.search(r"(?:^|[^a-z0-9])(?:integrity|sri)(?:$|[^a-z0-9])", prefix)
        is not None
    )


def _valid_image_data_uri(mime_type, payload):
    try:
        decoded = base64.b64decode(payload, validate=True)
    except (binascii.Error, ValueError):
        return False
    lowered = mime_type.lower()
    if lowered == "image/png":
        return decoded.startswith(b"\x89PNG\r\n\x1a\n")
    if lowered == "image/jpeg":
        return decoded.startswith(b"\xff\xd8\xff")
    if lowered == "image/gif":
        return decoded.startswith((b"GIF87a", b"GIF89a"))
    if lowered == "image/webp":
        return (
            len(decoded) >= 12
            and decoded.startswith(b"RIFF")
            and decoded[8:12] == b"WEBP"
        )
    return False


def _without_benign_high_entropy_segments(text, context_key=None):
    sanitized = FULL_INDEX_RE.sub(" index <digest>..<digest> ", text)
    sanitized = EXPLICIT_SHA256_RE.sub(" sha256:<digest> ", sanitized)

    def replace_data_uri(match):
        if _valid_image_data_uri(match.group(1), match.group(2)):
            return " data:<base64> "
        return match.group(0)

    def replace_sri(match):
        if (
            _valid_sri_digest(match.group(1), match.group(2))
            and _sri_context_allowed(sanitized, match.start(), context_key=context_key)
        ):
            return " sri-<digest> "
        return match.group(0)

    sanitized = DATA_URI_BASE64_RE.sub(replace_data_uri, sanitized)
    sanitized = SRI_RE.sub(replace_sri, sanitized)
    return sanitized


def _looks_like_benign_file_token(text):
    lowered = text.strip().lower()
    if not re.fullmatch(r"[a-z0-9]+(?:[-_.][a-z0-9]+){2,}", lowered):
        return False
    parts = [part for part in re.split(r"[-_.]+", lowered) if part]
    if any(part in SECRETISH_TOKEN_PARTS for part in parts):
        return False
    if not any(part in BENIGN_FILE_TOKEN_PARTS for part in parts):
        return False
    aggregate_unknown = "".join(
        part for part in parts if part not in BENIGN_FILE_TOKEN_PARTS
    )
    if len(aggregate_unknown) >= 20 and _entropy(aggregate_unknown) >= 3.5:
        return False
    for part in parts:
        if len(part) >= 24 and _entropy(part) >= 3.5:
            return False
    return True


def _path_segment_has_secret_run(segment):
    """True if a path segment hides a high-entropy secret blob.

    A legitimate path segment is a sequence of short word-tokens joined by
    ``-``/``_``/``.`` (e.g. ``v2-wave0-schema-homes-...-spec``). A secret glued
    onto a path prefix (``AbCdEf...0123456789-_QWERTY``) contains an unbroken
    high-entropy run. We split the segment the same way ``-`` paths are split
    and flag any sub-word that is both long and high-entropy, so the path
    exemption never excuses a secret-bearing segment.
    """
    for word in re.split(r"[-_.]+", segment):
        if (
            len(word) >= _PATH_SEGMENT_SECRET_RUN_LEN
            and _entropy(word) >= _PATH_SEGMENT_SECRET_RUN_ENTROPY
        ):
            return True
    return False


def _word_is_plausible_path_token(word):
    """True if ``word`` reads like an ordinary path word-token.

    Legitimate path components are made of lowercase/digit runs
    (``services``, ``v2``, ``2026``), Capitalized words / CamelCase identifiers
    (``InvoiceReconciliationController``), or short all-caps acronyms/version
    fragments (``D``, ``FK``). Random mixed-case base64 material
    (``wKUzUt4K8k3UOfUvK``) matches none of these and is rejected, so a
    slash-split high-entropy blob cannot be laundered as a path even when every
    segment is shorter than ``_PATH_SEGMENT_SECRET_RUN_LEN``.
    """
    if not word:
        return False
    if re.fullmatch(r"[a-z0-9]+", word):  # lowercase / digit run
        return True
    if re.fullmatch(r"[A-Z][a-z0-9]+", word):  # Capitalized word
        return True
    if re.fullmatch(r"[A-Z0-9]+", word) and len(word) <= 6:  # short acronym / version
        return True
    # CamelCase identifier: optional leading lowercase run, then >=1 Capitalized
    # word. Excludes runs that mix case without word boundaries (base64).
    if re.fullmatch(r"[a-z0-9]*(?:[A-Z][a-z0-9]+)+", word):
        return True
    return False


def _segment_is_plausible_path_component(segment):
    """True if a whole path segment is word-structured (not random base64).

    Allows a single leading dot for hidden dirs (``.prompts``, ``.config``),
    then requires every ``-``/``_``/``.``-joined word-token to read like an
    ordinary path token. Combined with the per-segment + whole-token secret-run
    guards, this admits genuine repo-relative paths while rejecting arbitrary
    mixed-case/base64 material split on slashes.
    """
    core = segment[1:] if segment.startswith(".") else segment
    words = [word for word in re.split(r"[-_.]+", core) if word]
    if not words:
        return False
    return all(_word_is_plausible_path_token(word) for word in words)


def _looks_like_repo_relative_path(text):
    """#108: True for a benign repo-relative file path in free-text evidence.

    Matches multi-segment paths (containing ``/`` or a leading ``./``/``../``)
    where every segment is a word-structured path component (lowercase/digit
    runs, Capitalized/CamelCase identifiers, short acronyms, version/date
    tokens). The exemption admits real repo-relative paths — including the
    OpenCode deeply-nested-adopter-path gotcha and hidden ``.prompts``/``.raw``
    dirs — while two complementary walls keep secrets out:

    1. No single path segment may hide an embedded high-entropy secret run
       (``logs/AbCdEf...QWERTY`` — a secret blob glued onto a path prefix).
    2. Every segment must be word-structured, so arbitrary mixed-case/base64
       material is rejected even when each slash-separated piece is short
       (``wKUzUt4K8k3UOfUvK/xiJtLOPM/SWOc5USXCCRRawlIe``). This closes the
       slash-laundering hole the per-segment length threshold alone left open:
       a base64 blob split into sub-threshold slash-segments still trips the
       word-structure wall because random mixed-case material is not a
       plausible path token. Whole-token de-delimited entropy is deliberately
       NOT used here — it false-positives on long legitimate nested paths whose
       reassembled words overlap the random-blob entropy band.
    """
    stripped = text.strip()
    if not stripped or any(ch.isspace() for ch in stripped):
        return False
    # Reject URLs / schemes / query-strings / userinfo shapes: those are handled
    # (and gated) by the dedicated URL scanners, not the path exemption. A
    # genuine repo-relative path has no ':', '?', or '@'.
    if ":" in stripped or "?" in stripped or "@" in stripped:
        return False
    core = stripped.lstrip("./")
    if "/" not in core:
        return False
    if not re.fullmatch(r"[A-Za-z0-9._/+-]+", stripped):
        return False
    segments = [seg for seg in stripped.split("/") if seg and seg not in (".", "..")]
    if len(segments) < 2:
        return False
    # Wall 1: no single path segment may hide an embedded high-entropy secret
    # blob (a secret glued onto a path prefix).
    for seg in segments:
        if _path_segment_has_secret_run(seg):
            return False
    # Wall 2: every segment must read like an ordinary word-structured path
    # component (allowing a single leading dot for hidden dirs). This rejects
    # random mixed-case/base64 segments even when each is short enough to clear
    # the secret-run length threshold above, closing the slash-laundering hole.
    # A known doc/code extension on the final segment is accepted, but only when
    # every segment is still word-structured.
    last = segments[-1]
    dot = last.rfind(".")
    ext = last[dot:].lower() if dot > 0 else ""
    if ext not in BENIGN_PATH_EXTENSIONS and not all(
        re.fullmatch(r"\.?[A-Za-z0-9][A-Za-z0-9._+-]*", seg) for seg in segments
    ):
        return False
    return all(_segment_is_plausible_path_component(seg) for seg in segments)


def _looks_like_bare_git_sha(text):
    """#108: True for a bare 40-hex git SHA / 64-hex digest in free-text prose.

    Schema/path/hash-heavy review prose legitimately cites bare commit SHAs
    (40 hex) and bare 64-hex digests. ``sha256:``-prefixed digests are already
    suppressed by EXPLICIT_SHA256_RE in _without_benign_high_entropy_segments;
    this excuses the *bare* hex form. Only exact all-hex tokens of the canonical
    lengths qualify, so a high-entropy mixed-case secret never matches.
    """
    s = text.strip()
    return bool(re.fullmatch(r"[0-9a-f]{40}", s) or re.fullmatch(r"[0-9a-f]{64}", s))


def _looks_like_model_identifier(text):
    stripped = str(text or "").strip()
    if not stripped or len(stripped) > 200:
        return False
    if any(ch.isspace() for ch in stripped):
        return False
    if "://" in stripped:
        return False
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/+-]*", stripped):
        return False
    raw_parts = [part for part in re.split(r"[/._:+-]+", stripped) if part]
    parts = [part.lower() for part in raw_parts]
    if not parts:
        return False
    if any(part in SECRETISH_TOKEN_PARTS for part in parts):
        return False
    if not any(part in MODEL_IDENTIFIER_TOKEN_PARTS for part in parts):
        return False
    full_token_high_entropy = False
    for match in HIGH_ENTROPY_TOKEN_RE.finditer(stripped):
        token = match.group(0)
        if _looks_like_safe_digest(token, allow_bare=True):
            continue
        if _high_entropy_problem(token, allow_bare_digest=True):
            full_token_high_entropy = True
            break
        threshold = 4.0 if len(token) >= 40 else 4.2
        if _entropy(token) >= threshold:
            full_token_high_entropy = True
            break
    if full_token_high_entropy:
        aggregate_unknown_preserved = "".join(
            raw_part
            for raw_part, part in zip(raw_parts, parts)
            if part not in MODEL_IDENTIFIER_TOKEN_PARTS
        )
        if len(aggregate_unknown_preserved) >= 24 and _entropy(aggregate_unknown_preserved) >= 4.0:
            return False
        for raw_part, part in zip(raw_parts, parts):
            if part in MODEL_IDENTIFIER_TOKEN_PARTS:
                continue
            if len(raw_part) >= 24 and _entropy(raw_part) >= 4.0:
                return False
    aggregate_unknown = "".join(
        part for part in parts if part not in MODEL_IDENTIFIER_TOKEN_PARTS
    )
    if len(aggregate_unknown) >= 20 and _entropy(aggregate_unknown) >= 3.5:
        return False
    for part in parts:
        if part in MODEL_IDENTIFIER_TOKEN_PARTS:
            continue
        if len(part) >= 24 and _entropy(part) >= 3.5:
            return False
    return True


def looks_like_model_identifier(text):
    return _looks_like_model_identifier(text)


def _field_claims_model_identifier_shape(path, key, value, label):
    if not isinstance(value, str) or not _looks_like_model_identifier(value):
        return False
    normalized = _normalized_key(key)
    if normalized in RECORD_MODEL_ID_FIELDS:
        return True
    for field in RECORD_MODEL_ID_FIELDS | {"model_candidate_list", "command_argv_redacted"}:
        if _path_is_under_record_field(path, label, field):
            return True
    return False


def field_claims_model_identifier_shape(path, key, value, label):
    return _field_claims_model_identifier_shape(path, key, value, label)


def _secret_shape_problem(text, context_key=None, suppress_high_entropy=False):
    if not isinstance(text, str) or is_redaction_marker(text):
        return None
    if BEARER_RE.search(text):
        return "bearer token"
    if SK_RE.search(text):
        return "sk-token"
    if GITHUB_RE.search(text):
        return "github token"
    if GITLAB_RE.search(text):
        return "gitlab token"
    if SLACK_RE.search(text):
        return "slack token"
    if GOOGLE_OAUTH_RE.search(text):
        return "google oauth token"
    if AWS_ACCESS_KEY_RE.search(text):
        return "aws access key"
    if JWT_RE.search(text):
        return "jwt"
    for match in URL_RE.finditer(text):
        problem = _url_secret_problem(match.group(0))
        if problem:
            return problem
    sanitized = _without_benign_high_entropy_segments(text, context_key=context_key)
    if not suppress_high_entropy:
        high_entropy = _high_entropy_problem(sanitized, context_key=context_key)
        if high_entropy:
            return high_entropy
        for match in HIGH_ENTROPY_TOKEN_RE.finditer(sanitized):
            token = match.group(0)
            if _looks_like_safe_digest(token, context_key=context_key):
                continue
            hex_problem = _high_entropy_problem(token, context_key=context_key)
            if hex_problem:
                return hex_problem
            threshold = 4.0 if len(token) >= 40 else 4.2
            if _entropy(token) >= threshold:
                return "high-entropy"
    return None


def _is_endpoint_field(key):
    if not isinstance(key, str):
        return False
    lowered = key.strip().lower()
    return lowered in ENDPOINT_FIELD_NAMES or lowered.endswith(ENDPOINT_FIELD_SUFFIXES)


def _walk(value, path, key=None, depth=0):
    yield path, key, value
    if isinstance(value, dict):
        for key, child in value.items():
            child_path = f"{path}.{key}" if path else str(key)
            if depth + 1 > MAX_WALK_DEPTH:
                yield child_path, key, _DEPTH_LIMIT
            else:
                yield from _walk(child, child_path, key, depth + 1)
    elif isinstance(value, list):
        for idx, child in enumerate(value):
            child_path = f"{path}[{idx}]"
            if depth + 1 > MAX_WALK_DEPTH:
                yield child_path, None, _DEPTH_LIMIT
            else:
                yield from _walk(child, child_path, None, depth + 1)


def _strings_for_scan(value):
    if isinstance(value, str):
        return [value]
    if isinstance(value, bytes):
        strings = []
        try:
            strings.append(value.decode("utf-8"))
        except UnicodeDecodeError:
            pass
        if value:
            strings.append(base64.b64encode(value).decode("ascii"))
        return strings
    return []


def validate_structured_redaction(value, label):
    """Validate a parsed env/config snapshot or redacted command payload."""
    problems = []
    for path, key, child in _walk(value, label):
        if child is _DEPTH_LIMIT:
            problems.append(
                f"secret-redaction: structured redaction depth exceeded at {path}"
            )
            continue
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
        for text in _strings_for_scan(child):
            embedded = _embedded_json_value(text)
            if embedded is not None:
                problems.extend(
                    validate_structured_redaction(embedded, f"{path}<json>")
                )
            problem = _secret_shape_problem(
                text,
                context_key=key,
                suppress_high_entropy=_field_claims_model_identifier_shape(path, key, text, label),
            )
            if problem:
                diagnostic = "secret-bearing-url" if "secret-bearing-url" in problem else problem
                problems.append(
                    f"secret-redaction: unredacted {diagnostic} at {path}"
                )
                break
    return problems


def scan_text_for_secrets(
    text,
    label,
    context_key=None,
    suppress_high_entropy=False,
    allowed_high_entropy_tokens=None,
):
    problems = []
    if not isinstance(text, str) or not text:
        return problems
    allowed_high_entropy_tokens = _normalized_allowed_high_entropy_tokens(
        allowed_high_entropy_tokens
    )
    # RP-4 (Wave 2): de-obfuscate zero-width / invisible-format smuggling BEFORE
    # scanning so a secret whose key/value was split by an invisible character
    # (`api​key=…`) is scanned in its visible-glyph form and trips the detectors
    # exactly like the un-obfuscated bytes. Additive: stripping invisible
    # code points can only reveal a hidden secret, never mask a real one. This
    # covers the C1 Gate-3 run-state serialized-bytes scan (run_state_store calls
    # this function READ-ONLY), so a zero-width comment-key residual smuggled into
    # a run-state snapshot is caught too.
    text = _strip_zero_width(text)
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
            diagnostic = "secret-bearing-url" if "secret-bearing-url" in problem else problem
            problems.append(
                f"secret-redaction: unredacted {diagnostic} in {label}"
            )
    for regex, diagnostic in (
        (BEARER_RE, "bearer token"),
        (SK_RE, "sk-token"),
        (GITHUB_RE, "github token"),
        (GITLAB_RE, "gitlab token"),
        (SLACK_RE, "slack token"),
        (GOOGLE_OAUTH_RE, "google oauth token"),
        (AWS_ACCESS_KEY_RE, "aws access key"),
        (JWT_RE, "jwt"),
    ):
        if regex.search(text):
            problems.append(f"secret-redaction: unredacted {diagnostic} in {label}")
    sanitized = _without_benign_high_entropy_segments(text, context_key=context_key)
    if not suppress_high_entropy:
        for match in HIGH_ENTROPY_TOKEN_RE.finditer(sanitized):
            token = match.group(0)
            if token in allowed_high_entropy_tokens:
                continue
            if _looks_like_benign_file_token(token):
                continue
            # #108: repo-relative file paths and bare git SHAs / 64-hex digests
            # in attested-route free-text evidence are benign shapes, not
            # secrets. Bounded so a secret blob glued onto a path prefix still
            # trips _path_segment_has_secret_run below.
            if _looks_like_repo_relative_path(token):
                continue
            if _looks_like_bare_git_sha(token):
                continue
            if _looks_like_safe_digest(token, allow_bare=True):
                continue
            hex_problem = _high_entropy_problem(token, allow_bare_digest=True)
            if hex_problem:
                problems.append(f"secret-redaction: unredacted high-entropy token in {label}")
                break
            threshold = 4.0 if len(token) >= 40 else 4.2
            if _entropy(token) >= threshold:
                problems.append(f"secret-redaction: unredacted high-entropy token in {label}")
                break
    # RP-4 (Wave 2) Board-A/D residual: a secret-bearing comment-key literal —
    # `#api_key: <literal>` (no-space comment-key) or its zero-width-obfuscated
    # sibling — whose value is too short / low-entropy to trip the shape or
    # high-entropy passes above. Reusing the shared KV-literal scan here means the
    # run-state (run_state_store Gate-3 serialized scan) and capability-cache
    # hygiene paths catch this residual, not only the route-profile scan. Additive:
    # env-refs, redaction markers and non-secret look-alike keys stay clean.
    problems.extend(
        _scan_secret_key_literals(text, label, diagnostic="unredacted")
    )
    return problems


def _status_markers_for_stream(text):
    markers = []
    checks = (
        ("429", r"(?i)(^|[^0-9])429([^0-9]|$)|too many requests|rate.?limit|quota.?exceeded|RESOURCE_EXHAUSTED"),
        ("401/403", r"(?i)\b(401|403|unauthori[sz]ed|forbidden|invalid api key|authentication failed|permission denied)\b"),
        ("404", r"(?i)\b(404|not found|model not found|unknown model)\b"),
        ("5xx", r"(?i)\b(500|501|502|503|504|server error|bad gateway|service unavailable|gateway timeout|internal error)\b"),
        ("timeout", r"(?i)\b(timed out|timeout|deadline exceeded|etimedout|context deadline)\b"),
    )
    for label, pattern in checks:
        if re.search(pattern, text):
            markers.append(label)
    return markers


def _safe_route_stream_summary(text):
    markers = _status_markers_for_stream(text)
    lines = ["[redacted route stderr: secret-like content removed]"]
    if markers:
        lines.append("signals: " + ", ".join(markers))
    return "\n".join(lines) + "\n"


def sanitize_text_for_route_stream(text, label="route stderr"):
    """Return a persisted route stream that passes the strict redaction scan.

    The wrapper can inspect raw child stderr transiently for classification,
    but route records must not bind to raw secret-like streams. This helper
    redacts known secret/token shapes and high-entropy tokens, then asks the
    existing detector to prove the persisted text is clean. If the proof fails,
    it falls back to a short status-marker summary.
    """
    if not isinstance(text, str) or not text:
        return ""
    sanitized = text.replace("\r", "")

    def redact_env(match):
        name = match.group(1)
        if is_secret_key(name):
            return f"{name}=<redacted:secret>"
        return match.group(0)

    def redact_url(match):
        value = match.group(0)
        if _url_secret_problem(value):
            return "<redacted:url>"
        return value

    sanitized = ENV_ASSIGN_RE.sub(redact_env, sanitized)
    sanitized = URL_RE.sub(redact_url, sanitized)
    sanitized = BEARER_RE.sub("Bearer <redacted:secret>", sanitized)
    for regex, replacement in (
        (SK_RE, "<redacted:secret>"),
        (GITHUB_RE, "<redacted:secret>"),
        (GITLAB_RE, "<redacted:secret>"),
        (SLACK_RE, "<redacted:secret>"),
        (GOOGLE_OAUTH_RE, "<redacted:secret>"),
        (AWS_ACCESS_KEY_RE, "<redacted:secret>"),
        (JWT_RE, "<redacted:secret>"),
    ):
        sanitized = regex.sub(replacement, sanitized)

    def redact_high_entropy(match):
        token = match.group(0)
        if _looks_like_benign_file_token(token):
            return token
        if _looks_like_safe_digest(token, allow_bare=True):
            return token
        if _high_entropy_problem(token, allow_bare_digest=True):
            return "<redacted:secret>"
        threshold = 4.0 if len(token) >= 40 else 4.2
        if _entropy(token) >= threshold:
            return "<redacted:secret>"
        return token

    sanitized = HIGH_ENTROPY_TOKEN_RE.sub(redact_high_entropy, sanitized)
    if not scan_text_for_secrets(sanitized, label):
        return sanitized

    summary = _safe_route_stream_summary(text)
    if scan_text_for_secrets(summary, label):
        return "[redacted route stderr]\n"
    return summary


def _safe_endpoint_hash(value):
    return isinstance(value, str) and SHA256_RE.match(value.strip()) is not None


def _safe_coarse_label(value):
    if not isinstance(value, str):
        return False
    label = value.strip()
    if not TOKEN_LABEL_RE.match(label):
        return False
    lowered = label.lower()
    parts = [part for part in re.split(r"[-_]+", lowered) if part]
    if any(part in COARSE_LABEL_FORBIDDEN_TOKENS for part in parts):
        return False
    if AWS_REGION_RE.search(lowered) or PRIVATE_LABEL_RE.search(lowered):
        return False
    return True


def _host_is_internal(host):
    labels = [part for part in host.strip(".").split(".") if part]
    if host == "localhost" or host.endswith(INTERNAL_HOST_SUFFIXES):
        return True
    return any(label in INTERNAL_HOST_LABELS for label in labels)


def _host_is_private_or_reserved(host):
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return False
    return (
        not ip.is_global
        or ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_reserved
        or ip.is_unspecified
    )


def _url_looks_like_raw_endpoint_leak(url):
    parsed, problem = _split_url(url)
    if problem or not parsed or not parsed.scheme or not parsed.netloc:
        return False
    host = (parsed.hostname or "").lower()
    if not host:
        return False
    return _host_is_private_or_reserved(host) or _host_is_internal(host)


def _safe_public_url(value):
    if not isinstance(value, str) or not value.strip():
        return False, "missing"
    parsed, problem = _split_url(value.strip())
    if problem:
        return False, problem
    if parsed.scheme != "https" or not parsed.netloc:
        return False, "must be https"
    if parsed.username or parsed.password:
        return False, "userinfo credentials"
    if parsed.query or parsed.fragment:
        return False, "query or fragment"
    host = (parsed.hostname or "").lower()
    if not host or host.startswith((".", "-")):
        return False, "invalid host"
    if _host_is_private_or_reserved(host):
        return False, "private host"
    if _host_is_internal(host):
        return False, "internal host"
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


def _path_is_under_record_field(path, label, field):
    prefix = f"{label}.{field}" if label else field
    return (
        path == prefix
        or path.startswith(prefix + ".")
        or path.startswith(prefix + "[")
    )


def _skip_record_scalar_secret_scan(path, key, label):
    for field in STRUCTURED_REDACTION_FIELDS:
        if _path_is_under_record_field(path, label, field):
            return True
    return False


def _record_field_claims_safe_hash(key, value):
    if not isinstance(key, str):
        return False
    normalized = _normalized_key(key)
    if not normalized.endswith(RECORD_HASH_FIELD_SUFFIXES):
        return False
    if value in (None, ""):
        return True
    return isinstance(value, str) and _looks_like_safe_digest(value, allow_bare=True)


def _record_field_claims_path_shape(key, value):
    if not isinstance(key, str) or not isinstance(value, str):
        return False
    normalized = _normalized_key(key)
    if normalized not in RECORD_PATH_FIELDS:
        return False
    stripped = value.strip()
    if not stripped or any(ch.isspace() for ch in stripped):
        return False
    if "://" in stripped or ":" in stripped:
        return False
    return "/" in stripped or stripped.startswith(".")


def _record_field_claims_identifier_shape(path, key, value, label):
    if not isinstance(value, str):
        return False
    normalized = _normalized_key(key)
    if normalized in RECORD_HIGH_ENTROPY_SUPPRESSED_FIELDS:
        return True
    for field in RECORD_HIGH_ENTROPY_SUPPRESSED_FIELDS:
        if _path_is_under_record_field(path, label, field):
            return True
    return False


def _record_scalar_secret_problems(
    text,
    label,
    suppress_high_entropy=False,
    allowed_high_entropy_tokens=None,
):
    problems = []
    for problem in scan_text_for_secrets(
        text,
        label,
        allowed_high_entropy_tokens=allowed_high_entropy_tokens,
    ):
        if "malformed-url" in problem:
            continue
        if suppress_high_entropy and "high-entropy token" in problem:
            continue
        problems.append(problem)
    return problems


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


def validate_record_redaction(
    record,
    label="record",
    route_trust=None,
    allowed_high_entropy_tokens=None,
):
    problems = []
    if not isinstance(record, dict):
        return problems
    allowed_high_entropy_tokens = _normalized_allowed_high_entropy_tokens(
        allowed_high_entropy_tokens
    )
    for key in STRUCTURED_REDACTION_FIELDS:
        if key in record:
            problems.extend(validate_structured_redaction(record.get(key), f"{label}.{key}"))
    problems.extend(
        validate_endpoint_origin(
            record,
            require_audit=route_requires_endpoint_audit(route_trust),
            label=label,
        )
    )
    endpoint_audit_asserted = (
        record.get("endpoint_origin_redacted") is True
        or record.get("endpoint_origin_public") is True
    )
    row_secret_scan_in_scope = record_requires_file_scan(record, route_trust)
    # Catch raw endpoint/base-url fields accidentally added to result rows.
    for path, key, child in _walk(record, label):
        if child is _DEPTH_LIMIT:
            problems.append(
                f"secret-redaction: structured redaction depth exceeded at {path}"
            )
            continue
        endpoint_metadata_field = key in ENDPOINT_AUDIT_SKIP_FIELDS
        if not endpoint_metadata_field and key is not None and _is_endpoint_field(key):
            if is_redaction_marker(child):
                continue
            if isinstance(child, str) and URL_RE.search(child):
                problems.append(
                    f"endpoint-origin: unredacted raw endpoint field {path}"
                )
        if endpoint_audit_asserted and not endpoint_metadata_field:
            for text in _strings_for_scan(child):
                for match in URL_RE.finditer(text):
                    if _url_looks_like_raw_endpoint_leak(match.group(0)):
                        problems.append(
                            f"endpoint-origin: unredacted raw endpoint at {path}"
                        )
                        break
        if row_secret_scan_in_scope and not _skip_record_scalar_secret_scan(path, key, label):
            if _record_field_claims_safe_hash(key, child):
                continue
            if key is not None and is_secret_key(key):
                if not is_redaction_marker(child):
                    problems.append(
                        f"secret-redaction: unredacted secret key {key!r} at {path}; "
                        "expected explicit redaction marker"
                    )
                continue
            suppress_high_entropy = (
                _record_field_claims_path_shape(key, child)
                or _record_field_claims_identifier_shape(path, key, child, label)
                or _field_claims_model_identifier_shape(path, key, child, label)
            )
            for text in _strings_for_scan(child):
                problems.extend(
                    _record_scalar_secret_problems(
                        text,
                        path,
                        suppress_high_entropy=suppress_high_entropy,
                        allowed_high_entropy_tokens=allowed_high_entropy_tokens,
                    )
                )
    return problems


def _is_profile_secret_key(key):
    """True if a route-profile key name implies a credential value.

    Combines the profile-shaped lowercase config names (PROFILE_SECRET_KEY_NAMES)
    with the existing ENV-var-name classifier so e.g. ``NEURALWATT_API_KEY`` keyed
    inline still trips. Non-secret look-alikes (``public_key``, ``cache_key``,
    ``routing_key``, ``primary_key``) are excluded via the shared NON_SECRET sets.

    NORMALIZATION DOMAIN (must stay in lock-step with ``PROFILE_KV_RE``'s key
    capture, see ``PROFILE_KEY_NORMALIZE_SEPARATORS`` / ``PROFILE_KEY_TOKEN_CHARS``):
    case-folds and treats ``-`` and ``.`` as separators equivalent to ``_``, so
    ``api-key``, ``api.key`` and ``api_key`` all normalize to ``api_key`` and match
    identically. The root cause of the earlier round-2 bypass was that the regex's
    key class and this normalizer disagreed (the regex captured a narrower
    character class than the normalizer folded over), so a hyphenated/dotted alias
    parsed to a different — non-secret — trailing token. They are now derived from
    the same separator/character-class constants.
    """
    if not isinstance(key, str):
        return False
    # RP-4 (Wave 2) defense-in-depth: strip any residual zero-width / invisible
    # character spliced INTO the key (`api​key`) before normalizing, so the
    # de-obfuscated token folds to its real secret name even if a caller passes a
    # key that was not pre-stripped by scan_route_profile. Belt-and-suspenders with
    # the line-level _strip_zero_width in the profile scan.
    normalized = _strip_zero_width(key).strip().lower()
    for separator in PROFILE_KEY_NORMALIZE_SEPARATORS:
        normalized = normalized.replace(separator, "_")
    upper = normalized.upper()
    if upper in NON_SECRET_NAME_EXACT or NON_SECRET_NAME_SUFFIX_RE.search(upper):
        return False
    if normalized in PROFILE_SECRET_KEY_NAMES:
        return True
    return is_secret_key(normalized)


def _profile_flow_scalar(value):
    """Trim a captured value to its own scalar when it sits inside a flow mapping.

    The per-line scan-all (see ``scan_route_profile`` Pass 1) re-parses every
    ``key:value`` pair, including those inside YAML flow mappings
    (``{ api_key: {env:NAME} }``). The value the regex captures for such an inner
    pair runs to end-of-line and therefore drags in the flow-mapping tail — the
    closing ``}``/``]`` and any sibling pairs after a ``,``
    (``"{env:NAME}" }`` / ``${A}, api_key: …``). Left untrimmed this would make a
    legitimate flow-mapping env-ref look like a raw literal (false positive).

    Return the value up to the first TOP-LEVEL flow delimiter (``,`` ``}`` ``]``),
    honoring ``{}``/``[]`` nesting opened *inside* the value so an env-ref's own
    braces (``{env:NAME}``) are kept whole, and skipping delimiters inside a quoted
    scalar. A plain (non-flow) value with no top-level flow delimiter is returned
    unchanged. Trimming can only SHORTEN the value, so it never unflags a raw
    literal — a secret before a top-level ``,``/``}`` is still a raw literal — it
    only strips flow punctuation so an allowed env-ref is recognized.
    """
    if not isinstance(value, str):
        return value
    depth = 0
    quote = None
    out = []
    for ch in value:
        if quote is not None:
            out.append(ch)
            if ch == quote:
                quote = None
            continue
        if ch in ("'", '"'):
            quote = ch
            out.append(ch)
            continue
        if ch in "{[":
            depth += 1
            out.append(ch)
            continue
        if ch in "}]":
            if depth == 0:
                break
            depth -= 1
            out.append(ch)
            continue
        if ch == "," and depth == 0:
            break
        out.append(ch)
    return "".join(out)


def _profile_value_is_credential_ref(value):
    """True if a profile value is an allowed credential *reference*, not a secret.

    Allowed: env indirections (``{env:NAME}`` / ``$ENV{NAME}`` / ``${NAME}`` /
    ``$NAME``) and the structured redaction markers. Everything else keyed by a
    secret-bearing name is treated as a raw secret literal and fails closed.
    """
    if not isinstance(value, str):
        return False
    stripped = value.strip().strip("'\"")
    if not stripped:
        return False
    if is_redaction_marker(stripped):
        return True
    return PROFILE_ENV_REF_RE.match(stripped) is not None


def _scan_secret_key_literals(text, label, diagnostic):
    """Flag a secret-bearing ``key: <raw-literal>`` pair in arbitrary text.

    RP-4 (Wave 2): shared per-line KV-literal scan, extracted from the profile
    Pass-1 loop so the SAME comment-key / secret-key-literal detection covers both
    route-PROFILE text AND the run-state / capability-cache serialized-bytes scan
    (``scan_text_for_secrets``). This is what catches the ``#api_key: <literal>``
    no-space comment-key residual and its zero-width-obfuscated sibling even when
    the literal value is too short / low-entropy to trip the shape/high-entropy
    scanners on its own — the exact Board-A run-state residual RP-4 must block.

    It reuses the frozen profile machinery unchanged: the ``PROFILE_KV_RE`` scan
    (whose leading boundary now includes ``#`` for the no-space comment-key), the
    zero-width strip, the scan-all-pairs line loop, the flow-mapping scalar trim,
    the inline-comment trim, ``_is_profile_secret_key`` (which folds
    ``-``/``.``/zero-width and case), and the env-ref / redaction-marker allowance.
    So a legitimate ``api_key: {env:NAME}`` / ``api_key: <redacted:secret>`` /
    non-secret look-alike key (``cache_key``/``public_key``/``routing_key``) never
    false-positives, while a raw literal after a secret-bearing key fails closed.
    Additive: it only ADDS findings the shape/URL/entropy passes miss; it never
    suppresses an existing finding.

    ``diagnostic`` selects the message prefix so a run-state/cache finding reads in
    the caller's terms rather than "route-profile".
    """
    problems = []
    if not isinstance(text, str) or not text:
        return problems
    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        line = _strip_zero_width(raw_line.rstrip("\n"))
        pos = 0
        line_len = len(line)
        while pos <= line_len:
            match = PROFILE_KV_RE.search(line, pos)
            if not match:
                break
            quoted = match.group(_PROFILE_KV_QUOTED_KEY_GROUP)
            key = quoted or match.group(_PROFILE_KV_BARE_KEY_GROUP)
            value = match.group(_PROFILE_KV_VALUE_GROUP)
            if quoted is not None:
                key_end = match.end(_PROFILE_KV_QUOTED_KEY_GROUP)
            else:
                key_end = match.end(_PROFILE_KV_BARE_KEY_GROUP)
            pos = max(key_end, match.start() + 1)
            value = _profile_flow_scalar(value)
            comment = re.search(r"\s+#", value)
            if comment:
                value = value[: comment.start()]
            if _is_profile_secret_key(key) and not _profile_value_is_credential_ref(value):
                stripped_value = value.strip().strip("'\"")
                if stripped_value and not is_redaction_marker(stripped_value):
                    problems.append(
                        f"secret-redaction: {diagnostic} secret-bearing key {key!r} "
                        f"carries a raw literal value (line {lineno}) in {label}; "
                        "use an env-ref ({env:NAME}) or secret-store reference"
                    )
    return problems


def scan_route_profile(routes_yaml_text, label="route profile", mode="strict"):
    """RP-4: flag raw secrets / secret-bearing endpoints in route-PROFILE text.

    Operates on the *raw text* of a route profile (``.llm-dev/routes.yaml`` or a
    route-profile artifact) so smuggled credentials are caught even in YAML
    comments or otherwise-unparsed lines that the structured
    ``verify-route-profile.py`` walk never reaches. Layered ON TOP of the general
    scanner — it inherits, and never weakens, the #108 path/SHA exemptions and the
    token/URL/high-entropy detection in ``scan_text_for_secrets``.

    Flagged (hygiene FAIL / must be redacted before commit):
      * raw API keys / tokens by shape — ``sk-…``, ``ghp_…``, ``glpat-…``,
        ``xox?-…``, ``ya29.…``, AWS access keys, JWTs, bearer headers,
        high-entropy blobs (via ``scan_text_for_secrets``).
      * a profile-shaped secret-bearing key (``api_key:``, ``bearer:``,
        ``token:``, ``password:``, …) carrying a raw literal value — even when the
        value is too short / low-entropy to trip the shape scanners on its own.
      * secret-bearing endpoint URLs — credentials in userinfo
        (``https://user:pass@host``) or query string (``…?api_key=…``).

    Allowed (no false positive):
      * env-refs (``{env:NEURALWATT_API_KEY}`` / ``$ENV{NAME}`` / ``${NAME}``)
        and redaction markers as credential-key values.
      * public ``https`` URLs with no embedded credential.
      * long legitimate nested repo paths and bare git SHAs (inherited #108).

    PROFILE-ONLY: this scans declarative route-profile text. It does NOT touch
    capability-cache or run-state hygiene (RP-2 + C1, Wave 2). ``mode`` is accepted
    for caller symmetry; only ``"strict"`` is defined today (any other value is
    treated as strict — this scan never silently downgrades).
    """
    problems = []
    if not isinstance(routes_yaml_text, str) or not routes_yaml_text:
        return problems
    if mode not in ("strict",):
        # Defensive: an unknown mode must not weaken hygiene — fall through to the
        # strict scan rather than skip it.
        mode = "strict"

    # Pass 1: profile-shaped secret-key literals.
    #
    # SCAN-ALL-MATCHES (D.4 r3, codex Board-D round-3 class fix): a line may carry
    # MORE THAN ONE `key:value` pair — a later secret-bearing key can hide behind a
    # non-secret one in an inline YAML comment (`description: clean # api_key: …`), a
    # comment-only line (`# operator note: api_key: …`), or a flow mapping
    # (`refs: { api_key: … }`). The earlier single ``PROFILE_KV_RE.search(line)``
    # examined ONLY the first pair, so the first key's value swallowed the rest of
    # the line (it is EOL-anchored) and any shadowed `api_key:` literal was never
    # checked — a whole line-shadowing bypass class. We now evaluate EVERY pair on
    # the line: re-search from just past each matched KEY (not past its value), so a
    # pair embedded inside a prior pair's value is re-parsed and tested in turn.
    #
    # The value-capture regex is left UNCHANGED (frozen semantics): the first pair on
    # a line still captures its full to-EOL value exactly as before, so env-refs,
    # spaced values, and URLs are unaffected. Extra pairs surfaced by the re-scan are
    # gated by ``_is_profile_secret_key`` just like the first, so non-secret
    # fragments (`https://…` re-parsing `https:` as a "key", `env:` inside
    # `{env:NAME}`) never false-positive. A secret-key token that is NOT preceded by
    # a match boundary (e.g. `…#api_key` glued to a URL with no separating space) is
    # not re-parsed as a key, so legitimate secret-store refs stay clean.
    # De-obfuscation (zero-width strip), the scan-all-pairs line loop, the flow /
    # inline-comment trims, and the secret-key / env-ref gating all live in the
    # shared _scan_secret_key_literals helper (RP-4 Wave 2), so route-profile and
    # the run-state/cache serialized scan use ONE source of truth for the
    # comment-key / secret-key-literal residual. Frozen semantics are preserved:
    # the value capture is still to-EOL, extra pairs are re-scanned from just past
    # each key, and non-secret / env-ref / redaction-marker values stay clean.
    problems.extend(
        _scan_secret_key_literals(routes_yaml_text, label, diagnostic="route-profile")
    )

    # Pass 2: the general shape/URL/high-entropy scan over the whole profile text.
    # This is the sole-writer #108 scanner — it already exempts repo-relative
    # paths, bare git SHAs and safe digests, and flags secret-bearing URLs.
    problems.extend(scan_text_for_secrets(routes_yaml_text, label))
    return problems


# RP-4 (Wave 2, G1) at-rest re-validation exemption registry.
#
# WHY THIS EXISTS: T2 hardened the KV-literal / comment-key scanner
# (`scan_text_for_secrets` → `_scan_secret_key_literals`). On the integration
# tree the committed-artifact RE-SCAN in verify-family-dispatch now trips on
# ILLUSTRATIVE fake secrets (`#api_key: <literal>`, `token: <literal>`) baked
# into a handful of HISTORICAL GLM review-prose / stderr sidecars that validated
# clean before the hardening. Those receipts are §2-frozen (no restamping), so
# the fix is a hash-pinned, AT-REST-ONLY exemption: a specific (path, sha256)
# pair whose committed bytes are known-benign is skipped by the re-scan ONLY.
#
# STRICTLY SCOPED — the registry is consulted by exactly ONE function,
# `scan_committed_artifact`, called ONLY from the committed-file re-scan sites in
# verify-family-dispatch. It is NEVER consulted by:
#   * capture-time scanning of NEW dispatch output (dispatch-family-review), or
#   * the cache / run-state persist path (run_state_store.scan_json_blob,
#     capability_cache) — both call `scan_text_for_secrets` directly.
# VOID ON EDIT: an edited historical receipt is no longer the grandfathered
# artifact. That guarantee is anchored at the CALL SITES, not here: before the
# re-scan, verify-family-dispatch gates the file's RAW-byte sha256 (`sha256_file`)
# against the receipt's claimed `artifact_sha256` and only re-scans on a match, so
# any raw-byte edit already trips that gate. `scan_committed_artifact` then keys
# on the sha256 of the UTF-8-encoded DECODED content it is handed (not the raw
# bytes); for the UTF-8 text receipts in scope the two hashes coincide, so an edit
# also changes this function's key and misses the registry. The registry is a
# grandfather list, never a raw-byte integrity primitive of its own.
_AT_REST_EXEMPTIONS_PATH = os.path.join(
    "manifest", "redaction-at-rest-exemptions.yaml"
)
# Per-bundle-root cache: {resolved_registry_path: {(path, sha): reason}}.
_AT_REST_EXEMPTIONS_CACHE = {}


def _parse_at_rest_exemptions_text(text):
    """Minimal stdlib parser for the fixed-shape exemptions YAML.

    The registry is a hand-frozen file of a known, tiny shape — a top-level
    ``exemptions:`` list whose entries each carry ``path:``, ``sha256:`` and
    ``reason:`` scalars. We parse it WITHOUT importing ``yaml`` so this module
    stays stdlib-only (it is imported by the embedded Python in the shell
    verifiers beside ``route_trust.py``). We read only the three keys we need and
    ignore everything else (``schema_version``, comments, blank lines), so an
    unexpected extra key never crashes the scan. Returns
    ``{(path, "sha256:<hex>"): reason}``.
    """
    exemptions = {}
    cur = None

    def _unquote(raw):
        s = raw.strip()
        if len(s) >= 2 and s[0] in "'\"" and s[-1] == s[0]:
            return s[1:-1]
        return s

    def _flush(entry):
        if entry and entry.get("path") and entry.get("sha256"):
            exemptions[(entry["path"], entry["sha256"])] = entry.get("reason", "")

    for raw_line in text.splitlines():
        line = raw_line.rstrip("\n")
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- "):
            # New list entry begins; flush the previous one.
            _flush(cur)
            cur = {}
            stripped = stripped[2:].strip()
            if not stripped:
                continue
        if cur is None:
            # Not inside the list yet (e.g. schema_version); ignore.
            continue
        if ":" not in stripped:
            continue
        key, _, value = stripped.partition(":")
        key = key.strip()
        value = _unquote(value)
        if key in ("path", "sha256", "reason"):
            cur[key] = value
    _flush(cur)
    return exemptions


def load_at_rest_exemptions(bundle_root=None):
    """Load the at-rest re-validation exemption registry.

    Resolves ``manifest/redaction-at-rest-exemptions.yaml`` relative to
    ``bundle_root`` (or CWD when omitted) and returns
    ``{(path, "sha256:<hex>"): reason}``. A MISSING file is tolerated (returns
    ``{}``) so trees without the registry — or scans run outside a bundle root —
    simply have no exemptions. Cached per resolved registry path.
    """
    root = str(bundle_root) if bundle_root else "."
    registry_path = os.path.join(root, _AT_REST_EXEMPTIONS_PATH)
    key = os.path.abspath(registry_path)
    cached = _AT_REST_EXEMPTIONS_CACHE.get(key)
    if cached is not None:
        return cached
    try:
        with open(registry_path, "r", encoding="utf-8") as handle:
            text = handle.read()
    except (FileNotFoundError, NotADirectoryError, IsADirectoryError, OSError):
        _AT_REST_EXEMPTIONS_CACHE[key] = {}
        return {}
    exemptions = _parse_at_rest_exemptions_text(text)
    _AT_REST_EXEMPTIONS_CACHE[key] = exemptions
    return exemptions


def scan_committed_artifact(
    path,
    content,
    label,
    bundle_root=None,
    allowed_high_entropy_tokens=None,
):
    """Re-scan a COMMITTED capture file, honoring the at-rest exemption registry.

    This is the ONLY entry point that consults
    ``manifest/redaction-at-rest-exemptions.yaml``. It is called from
    verify-family-dispatch's committed-file re-scan sites (the artifact ``.md``,
    the raw_output / stderr / prompt / stdin sidecars) and NOWHERE else — never
    from capture-time scanning of new dispatch output, never from the cache /
    run-state persist path (both call ``scan_text_for_secrets`` directly).

    ``path`` is the file's REPO-RELATIVE path; ``content`` its committed text as
    the caller decoded it. The registry key is ``(path, "sha256:" +
    sha256(content.encode("utf-8")))`` — i.e. the hash of the UTF-8-encoded
    DECODED ``content``, NOT the raw file bytes. If that pair is a registered
    exemption the file is grandfathered and NO problems are returned; otherwise
    this delegates to the unchanged ``scan_text_for_secrets``.

    Void-on-edit against the raw file is NOT this function's guarantee to make on
    its own: it is guarded upstream by the call sites in verify-family-dispatch,
    which compute the file's RAW-byte ``sha256_file`` and require it to equal the
    receipt's claimed ``artifact_sha256`` BEFORE the re-scan runs — so a raw-byte
    edit is caught by that gate regardless of the registry. For the UTF-8 text
    receipts pinned here the decoded-then-re-encoded bytes equal the raw bytes, so
    an edit also changes this function's key and misses the registry; the two
    checks agree. The registry is purely a grandfather list, never a raw-byte
    integrity check of its own.
    """
    exemptions = load_at_rest_exemptions(bundle_root)
    if exemptions:
        content_bytes = content.encode("utf-8") if isinstance(content, str) else bytes(content)
        content_sha = "sha256:" + hashlib.sha256(content_bytes).hexdigest()
        if (path, content_sha) in exemptions:
            return []
    return scan_text_for_secrets(
        content,
        label,
        allowed_high_entropy_tokens=allowed_high_entropy_tokens,
    )
