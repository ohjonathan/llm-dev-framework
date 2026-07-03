"""capability_cache.py — v2 Wave 2 (RP-2 / V2-RP-2) durable capability cache.

WHAT THIS IS
------------
A durable, append-only, content-addressed store of W0-L3 capability-record
BODIES (manifest/capability-record.schema.yaml, capability-record-v1). It is the
Wave-2 WRITE PATH + READ-BACK that sits behind the shipped W0-L3 capability
adapter (scripts/model-capability-assess.py, Wave 1). The probe logic, role
recommendations, and the W0-L3 record shape ALL shipped in Wave 1; this module
adds ONLY persistence + freshest-valid read-back, nothing else.

The store is operator-local under `.llm-dev/capability-cache/` (a sibling of the
existing `.llm-dev/capability-runs/` raw-run directory). Layout:

    <cache-dir>/
        <sha256-hex>.json     one file per unique record BODY (content-addressed)
        index.jsonl           append-only ledger, one JSON line per write

CONTENT ADDRESS (mirrors the C1 run-state store's §4.1 discipline)
------------------------------------------------------------------
The content address of a record body is
    "sha256:" + hex(sha256(JCS-canonical record bytes))
where the canonical bytes are produced with json.dumps(sort_keys=True,
separators=(",",":"), ensure_ascii=False).encode("utf-8") — no trailing newline.
This is byte-for-byte the same canonicalization the run-state engine uses
(run_state_store.canonical_preimage_bytes), so a `capability_record_sha256`
minted here equals the shape of the frozen L1
`capability_record_ref.capability_record_sha256` for the same body.

THE SC-2 HARD WALL (this store is NOT evidence)
-----------------------------------------------
A capability record is NOT evidence and NOT a strict-P3 promotion surface. This
store enforces that STRUCTURALLY at write time (fail-closed):

  * Before persisting ANY body it runs the framework secret/tier scanner via a
    READ-ONLY import of scripts/_lib/route_redaction.py (scan_text_for_secrets +
    validate_structured_redaction — the same pair run_state_store.scan_json_blob
    uses). A body carrying a raw secret / secret-bearing endpoint is REJECTED.
  * It REJECTS any body that carries an `evidence_trust_tier` / `strict_p3` /
    `trust_tier` key at ANY depth. Keys are normalized to their bare alphanumeric
    skeleton first (mirroring run_state_store._normalize_key), so camelCase /
    spaced / dotted / zero-width obfuscations collapse to the same skeleton and
    are caught.
  * It creates NO path from the cache into the lifecycle-receipt inventory. There
    is no FK, no receipt import, and no receipt write anywhere in this module.

APPEND-ONLY IMMUTABILITY (EH-4 raw-connect closure discipline)
--------------------------------------------------------------
A cache entry, once written, is NEVER mutated or deleted. There is NO raw SQLite
connection anywhere in this module (no `sqlite3` connect call at all) — the store
is a content-addressed FILE store plus an append-only `index.jsonl`. A body file
is written atomically
(temp file + os.replace) and only when it does not already exist; re-persisting an
identical body is a content-addressed no-op on the body file and appends a fresh
index line (idempotent write, new captured_at). Freshness is by SUPERSESSION: a
newer probe appends a new index entry (new captured_at + new sha256); read-back
returns the freshest valid entry. Stale entries remain immutably for audit but
are inert.

Q10 CACHE-SIDE EXPIRY (DECIDED — read-time invalidation, append-only)
---------------------------------------------------------------------
An entry is a cache-MISS on read-back iff EITHER
  (a) now >= the VERIFIED BODY's OWN expiry  (coarse TTL backstop), OR
  (b) its route_key fingerprint != the current registry fingerprint
      (registry-owned primary invalidation).
There is NO delete and NO restamp: a stale entry is simply never returned.
RP2-B1-01 (codex B.1 adversarial): read-time freshness keys on the VERIFIED
BODY's OWN expiry, never an overrideable/forgeable index row — so an expired
IMMUTABLE body can NOT be restamped into a fresh hit by a future-dated index
expiry (the index captured_at/expiry are a content-derived MIRROR of the body's
frozen fields; write rejects a divergent override, and lookup reads the body's
own expiry). The fingerprint is a stable hash of the typed route_key tuple (the
registry-owned identity); a mismatch means the registry identity changed.

SC-9 IDENTITY LOOKUP
--------------------
`lookup(route_key, *, now)` keys on the TYPED route_key tuple
(family, serving_provider, execution_cli, wire_protocol, model_id). Identity is
NEVER parsed from model_id — the tuple is taken as given (the caller looked it up
from the registry). model_id is one opaque component of the key, never split.

STDLIB ONLY (json, hashlib, os, tempfile, time). The only non-stdlib import is
the framework's own route_redaction secret scanner, imported READ-ONLY (never
mutated). This module does NOT import or mutate route_trust.py.
"""

import hashlib
import json
import os
import re
import tempfile
import unicodedata

# READ-ONLY import of the framework secret scanner (same pair run_state_store
# uses in scan_json_blob). We call these functions; we NEVER modify
# route_redaction. This module imports NOTHING from route_trust.
from route_redaction import scan_text_for_secrets, validate_structured_redaction


# --------------------------------------------------------------------------
# Store layout constants.
# --------------------------------------------------------------------------
INDEX_FILENAME = "index.jsonl"
# The typed route_key tuple order (SC-9). This is the identity the cache keys on;
# every field is a registry-looked-up component, never parsed from model_id.
ROUTE_KEY_FIELDS = (
    "family",
    "serving_provider",
    "execution_cli",
    "wire_protocol",
    "model_id",
)


# --------------------------------------------------------------------------
# Forbidden keys (SC-2 wall): a capability record is never evidence. No record
# BODY may carry an evidence trust-tier / strict-P3 promotion key. Mirrors
# run_state_store's _FORBIDDEN_KEY_SUBSTRINGS + _normalize_key skeleton approach
# so obfuscated variants collapse to the same forbidden skeleton.
# --------------------------------------------------------------------------
_FORBIDDEN_KEY_SUBSTRINGS = (
    "evidencetrusttier",
    "strictp3",
    "trusttier",
)
_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")


class CapabilityCacheError(Exception):
    """Base class for capability-cache write-path rejections (fail-closed)."""


class TierWallViolation(CapabilityCacheError):
    """A record body embedded a forbidden evidence-tier / strict-P3 key (SC-2)."""


class SecretInRecordError(CapabilityCacheError):
    """A record body carried a raw secret / secret-bearing endpoint (fail-closed)."""


class RouteKeyError(CapabilityCacheError):
    """A route_key was malformed (not the typed 5-field tuple, SC-9)."""


class ContentAddressMismatch(CapabilityCacheError):
    """A body read back from disk did not hash to its content address (tamper)."""


# ==========================================================================
# Canonicalization + content address (mirrors run_state_store §4.1 discipline).
# ==========================================================================

def canonical_record_bytes(record):
    """Return the JCS-canonical UTF-8 bytes for a capability-record body.

    Same canonicalization discipline as the C1 run-state store
    (run_state_store.canonical_preimage_bytes): sort_keys=True,
    separators=(",",":"), ensure_ascii=False, UTF-8, NO trailing newline. So the
    content address minted here equals the shape of the frozen L1
    capability_record_ref.capability_record_sha256 for the same body.
    """
    if not isinstance(record, dict):
        raise CapabilityCacheError("capability record body must be an object")
    text = json.dumps(
        record,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return text.encode("utf-8")


def compute_capability_record_sha256(record):
    """Return 'sha256:' + lowercase-hex SHA-256 of the canonical record bytes
    (the content address for a capability-record body)."""
    digest = hashlib.sha256(canonical_record_bytes(record)).hexdigest()
    return "sha256:" + digest


# ==========================================================================
# SC-2 wall — forbidden tier/strict-P3 key scan + secret scan on the BODY.
# ==========================================================================

def _normalize_key(key):
    """Reduce a JSON key to its bare alphanumeric skeleton for forbidden-token
    matching (mirrors run_state_store._normalize_key): NFKC-fold, lowercase, then
    strip EVERY non-ASCII-alphanumeric char (dashes, underscores, dots, spaces,
    zero-width joiners/spaces). `evidence_trust_tier`, `evidenceTrustTier`,
    `evidence trust tier`, `evidence.trust.tier` all reduce to
    `evidencetrusttier`."""
    if not isinstance(key, str):
        return ""
    folded = unicodedata.normalize("NFKC", key).lower()
    return _NON_ALNUM_RE.sub("", folded)


def _scan_forbidden_keys(value, where):
    """Recursively reject any forbidden tier/strict-P3 key anywhere in a parsed
    record body (SC-2 wall)."""
    if isinstance(value, dict):
        for key, child in value.items():
            norm = _normalize_key(key)
            for bad in _FORBIDDEN_KEY_SUBSTRINGS:
                if bad in norm:
                    raise TierWallViolation(
                        f"forbidden key {key!r} in {where}: a capability record "
                        f"body must not carry an evidence trust-tier / strict-P3 "
                        f"key (SC-2 hard wall — the cache is NOT evidence)")
            _scan_forbidden_keys(child, where)
    elif isinstance(value, list):
        for item in value:
            _scan_forbidden_keys(item, where)


def scan_record_body(record, where="capability-record"):
    """SC-2 write-time firewall for one capability-record body (a python dict).

    1. Reject any embedded evidence_trust_tier / strict-P3 / trust_tier key at
       any depth (tier wall).
    2. Reject any raw secret / secret-bearing endpoint via the framework scanner
       (same pair run_state_store.scan_json_blob uses).

    Raises TierWallViolation / SecretInRecordError; returns None when clean.
    """
    if not isinstance(record, dict):
        raise CapabilityCacheError(
            f"{where}: capability record body must be an object")
    _scan_forbidden_keys(record, where)
    # Structured secret scan over the parsed object (catches secret-named keys
    # with unredacted values + raw endpoint fields), plus a serialized-bytes scan
    # (catches secrets smuggled into free-text string values).
    problems = list(validate_structured_redaction(record, where))
    serialized = json.dumps(record, sort_keys=True, ensure_ascii=False)
    problems.extend(scan_text_for_secrets(serialized, where))
    if problems:
        raise SecretInRecordError(
            f"secret-shaped content in {where}: " + "; ".join(problems))


# ==========================================================================
# SC-9 route_key — the typed identity tuple (never parsed from model_id).
# ==========================================================================

def normalize_route_key(route_key):
    """Return the typed route_key as a canonical (family, serving_provider,
    execution_cli, wire_protocol, model_id) tuple of strings (SC-9).

    Identity is taken AS GIVEN — every field is a registry-looked-up component.
    model_id is one opaque component; it is NEVER split/parsed to derive any
    other field. A route_key missing a field, or carrying an extra field, is
    REJECTED (fail-closed).
    """
    if not isinstance(route_key, dict):
        raise RouteKeyError(
            "route_key must be the typed object with fields "
            f"{list(ROUTE_KEY_FIELDS)} (SC-9: identity is looked-up, not parsed)")
    extra = set(route_key) - set(ROUTE_KEY_FIELDS)
    if extra:
        raise RouteKeyError(
            f"route_key carries non-identity key(s) {sorted(extra)!r}: only the "
            f"typed tuple {list(ROUTE_KEY_FIELDS)} is permitted")
    values = []
    for field in ROUTE_KEY_FIELDS:
        val = route_key.get(field)
        if not isinstance(val, str) or val == "":
            raise RouteKeyError(
                f"route_key.{field} must be a non-empty string (SC-9 typed tuple)")
        values.append(val)
    return tuple(values)


def route_key_fingerprint(route_key):
    """Return a stable hex fingerprint of the TYPED route_key tuple.

    This is the registry-owned identity fingerprint (Q10 primary invalidation):
    a stable sha256 over the canonical typed tuple. A mismatch on read-back means
    the registry identity changed, so the cached entry is invalid. Computed from
    the typed tuple ONLY — never from model_id string-parsing (SC-9).
    """
    tup = normalize_route_key(route_key)
    payload = json.dumps(list(tup), separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _route_key_index_key(route_key):
    """A hashable, JSON-stable index key for a route_key tuple (used to group
    index rows by route in read-back). It is the typed tuple as a list."""
    return list(normalize_route_key(route_key))


# ==========================================================================
# The durable, append-only, content-addressed cache.
# ==========================================================================

class CapabilityCache:
    """A durable capability cache under a `.llm-dev/capability-cache/` directory.

    API surface
    -----------
        CapabilityCache(cache_dir)                     open/create the store
        .write_record(record, *, captured_at=None, expiry=None) -> str
                          SC-2 firewall, then content-address + append (immutable)
        .write(...)                                    alias of write_record
        .lookup(route_key, *, now) -> dict | None      freshest VALID entry
        .entries() -> list[dict]                       READ-ONLY index projection

    Durability: the store is a plain directory. `write_record` persists the BODY
    to `<sha256-hex>.json` (content-addressed, written once) and appends one line
    to `index.jsonl`. Nothing is ever mutated or deleted. NO sqlite3 anywhere
    (EH-4 raw-connect closure discipline: there is no connection to seal because
    there is no database).
    """

    def __init__(self, cache_dir):
        self.cache_dir = os.path.abspath(cache_dir)
        os.makedirs(self.cache_dir, exist_ok=True)
        self.index_path = os.path.join(self.cache_dir, INDEX_FILENAME)

    # ---- internal helpers ----------------------------------------------
    def _body_path(self, sha256):
        """Return the on-disk path for a content-addressed body (sha256 is the
        'sha256:<hex>' address; the file is named by the bare hex)."""
        hex_digest = sha256.split(":", 1)[1] if sha256.startswith("sha256:") else sha256
        return os.path.join(self.cache_dir, f"{hex_digest}.json")

    @staticmethod
    def _atomic_write(path, data_bytes):
        """Write bytes to `path` atomically (temp file + os.replace) so a body
        file is never observed half-written. Append-only in spirit: a body file
        is only written when it does not already exist."""
        directory = os.path.dirname(path)
        fd, tmp = tempfile.mkstemp(dir=directory, suffix=".tmp")
        try:
            with os.fdopen(fd, "wb") as fh:
                fh.write(data_bytes)
            os.replace(tmp, path)
        except BaseException:
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise

    def _append_index(self, entry):
        """Append one index line (append-only ledger). One JSON object per line."""
        line = json.dumps(entry, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False)
        with open(self.index_path, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")

    def _read_index(self):
        """Read the append-only index ledger (READ-ONLY). Returns a list of
        entry dicts in append order. A missing index is an empty store."""
        if not os.path.exists(self.index_path):
            return []
        entries = []
        with open(self.index_path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                entries.append(json.loads(line))
        return entries

    # ---- WRITE path (SC-2 firewall + content-address + append) ----------
    def write_record(self, record, *, captured_at=None, expiry=None):
        """Persist ONE sanitized capability-record body into the cache (immutable).

        Steps (fail-closed):
          1. SC-2 firewall: reject a body carrying a forbidden evidence-tier /
             strict-P3 key OR a raw secret / secret-bearing endpoint.
          2. Validate the typed route_key tuple (SC-9) and compute its
             registry-owned fingerprint (Q10 primary invalidation key).
          3. Content-address the body (sha256 over JCS-canonical bytes).
          4. Write the body file ONCE (content-addressed; identical body is a
             no-op on the file) and APPEND one index line (never mutate/delete).

        `captured_at` / `expiry` default to the record body's own fields when
        omitted (the frozen record carries both). They are recorded in the index
        entry for read-time freshness (supersession + TTL backstop).

        Returns the content address ('sha256:<hex>').
        """
        # (1) SC-2 firewall on the BODY before anything is persisted.
        scan_record_body(record, where="capability-record")

        # (2) Typed route_key + fingerprint (SC-9 / Q10).
        route_key = record.get("route_key")
        route_tuple = normalize_route_key(route_key)
        fingerprint = route_key_fingerprint(route_key)

        # captured_at / expiry: the index row is a content-derived MIRROR of the
        # body's OWN frozen fields (the schema requires both on every record body).
        # RP2-B1-01 (codex B.1 adversarial): the index MUST NOT carry a
        # captured_at/expiry that diverges from the body — a divergent (e.g.
        # future-dated) index expiry would restamp an expired IMMUTABLE body into a
        # fresh read-back hit WITHOUT changing its content hash, which Q10 forbids
        # (append-only, no restamp; freshness keys on the body's OWN expiry). An
        # explicit override is therefore accepted ONLY when it equals the body
        # field; a divergent override is rejected fail-closed. (Read-back is also
        # content-bound in lookup() as defense-in-depth.)
        body_captured_at = record.get("captured_at")
        body_expiry = record.get("expiry")
        if not isinstance(body_captured_at, str) or not body_captured_at:
            raise CapabilityCacheError(
                "capability record body requires a 'captured_at' timestamp")
        if not isinstance(body_expiry, str) or not body_expiry:
            raise CapabilityCacheError(
                "capability record body requires an 'expiry' timestamp")
        if captured_at is not None and captured_at != body_captured_at:
            raise CapabilityCacheError(
                "captured_at override must equal the record body's captured_at "
                "(no restamp: the index mirrors the body's own frozen field)")
        if expiry is not None and expiry != body_expiry:
            raise CapabilityCacheError(
                "expiry override must equal the record body's expiry "
                "(no restamp: the index mirrors the body's own frozen field)")
        entry_captured_at = body_captured_at
        entry_expiry = body_expiry

        # (3) Content address over the canonical bytes.
        canonical = canonical_record_bytes(record)
        sha256 = "sha256:" + hashlib.sha256(canonical).hexdigest()

        # (4) Write the body ONCE (content-addressed, immutable), then append the
        # index line. A body whose file already exists is a no-op (identical
        # content by construction of the address); we still append a fresh index
        # entry so a re-probe records a new captured_at (supersession).
        body_path = self._body_path(sha256)
        if not os.path.exists(body_path):
            self._atomic_write(body_path, canonical)

        index_entry = {
            "route_key": list(route_tuple),
            "route_key_fingerprint": fingerprint,
            "captured_at": entry_captured_at,
            "expiry": entry_expiry,
            "capability_record_sha256": sha256,
        }
        self._append_index(index_entry)
        return sha256

    def write(self, record, *, captured_at=None, expiry=None):
        """Ergonomic alias of write_record (the canonical persist method)."""
        return self.write_record(record, captured_at=captured_at, expiry=expiry)

    # ---- READ-BACK (freshest valid entry; Q10 read-time invalidation) ---
    def _load_verified_body(self, sha256, where):
        """Load a body file for a content address and VERIFY it re-hashes to that
        address (tamper detection). A tampered body fails sha256 verification and
        is NOT returned (raises ContentAddressMismatch)."""
        body_path = self._body_path(sha256)
        if not os.path.exists(body_path):
            raise ContentAddressMismatch(
                f"{where}: body file missing for {sha256}")
        with open(body_path, "rb") as fh:
            raw = fh.read()
        recomputed = "sha256:" + hashlib.sha256(raw).hexdigest()
        if recomputed != sha256:
            raise ContentAddressMismatch(
                f"{where}: body for {sha256} re-hashes to {recomputed} "
                f"(tampered content — not returned)")
        record = json.loads(raw.decode("utf-8"))
        # Belt-and-suspenders: the canonical re-serialization of the parsed body
        # must also match the address (rejects a body that parses equal but whose
        # canonical bytes differ, i.e. non-canonical on-disk bytes).
        canonical_again = "sha256:" + hashlib.sha256(
            canonical_record_bytes(record)).hexdigest()
        if canonical_again != sha256:
            raise ContentAddressMismatch(
                f"{where}: body for {sha256} is not canonical "
                f"(canonical re-hash {canonical_again})")
        return record

    def lookup(self, route_key, *, now):
        """Return the FRESHEST VALID capability-record body for `route_key`, or
        None (cache-miss).

        Q10 read-time invalidation (no delete/restamp): an index entry is a
        cache-MISS iff
          (a) now >= entry.expiry                          (coarse TTL backstop),
              OR
          (b) entry.route_key_fingerprint != the CURRENT registry fingerprint of
              `route_key`                                   (registry-owned).
        Among the VALID entries for the route, the FRESHEST is returned
        (supersession by captured_at, then by append order as a tiebreak). A body
        that fails sha256 verification on read-back (tamper) is skipped, NOT
        returned. `now` is the ISO-8601 UTC timestamp string to compare against
        `expiry` (string lexicographic compare is monotonic for the frozen
        `YYYY-MM-DDTHH:MM:SSZ` shape).

        SC-9: `route_key` is the typed tuple; identity is NEVER parsed from
        model_id — the tuple is matched component-wise as given.
        """
        want_tuple = list(normalize_route_key(route_key))
        current_fingerprint = route_key_fingerprint(route_key)

        best = None
        best_sort = None
        for seq, entry in enumerate(self._read_index()):
            if entry.get("route_key") != want_tuple:
                continue
            # (b) registry-owned fingerprint invalidation.
            if entry.get("route_key_fingerprint") != current_fingerprint:
                continue
            # RP2-B1-01 (codex B.1): load + verify the body FIRST, then evaluate
            # freshness from the VERIFIED BODY's OWN expiry/captured_at — never the
            # index row. A tampered/non-canonical body is inert (skipped). Binding
            # freshness to the content-addressed body means a crafted index row can
            # NOT restamp an expired immutable body into a fresh hit (the index is a
            # mirror, not the source of truth for TTL).
            sha256 = entry.get("capability_record_sha256")
            try:
                body = self._load_verified_body(sha256, where="lookup")
            except ContentAddressMismatch:
                continue
            # (a) coarse TTL backstop — from the body's OWN expiry.
            if now >= body.get("expiry", ""):
                continue
            # Freshness: newest body captured_at wins; append order breaks ties.
            sort_key = (body.get("captured_at", ""), seq)
            if best_sort is None or sort_key > best_sort:
                best = body
                best_sort = sort_key
        return best

    # ---- READ-ONLY projections -----------------------------------------
    def entries(self):
        """READ-ONLY projection of the append-only index ledger (append order).
        No write path; returns a list of entry dicts."""
        return list(self._read_index())
