---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave1-c1
status: completed
---

# Board A Peer Review — V2-C1 Run-State Store

## Verdict
Request changes

The supplied fixture (`examples/v2-wave1-c1-run-state-store-fixture.py`) and the
Board-A gate verifier (`scripts/verify-run-state.sh`) pass end-to-end on this
worktree, and the three runtime gates the frozen DDL explicitly defers to Wave
1 fire fail-closed exactly as designed (Gate 1 UPDATE/DELETE triggers + content-
address check, Gate 2 append-only triggers + CAS + event-matrix, Gate 3 JSON-
blob tier/strict-P3 + secret scan). SC-6 (read-only shadow emitter, `import
fsm`/scheduler/wire grep clean) and SC-7 (no tier column on any run-state
table, no `evidence_receipts` table, `route_trust` reads no run-state
construct) also hold. The frozen contracts
`manifest/run-state.ddl.sql` / `manifest/run-state.schema.yaml` are
byte-unchanged by the C1 commit (`git diff 58bc36c9^..58bc36c9 --stat` is
empty for both).

That said, the peer lens asks *is the store well-designed, complete, and
implementable without follow-up questions?* Three concrete design/completeness
gaps with reproductions below say no — they would each require a follow-up
before this slice can be merged as the "durable run-state" spine.

## Findings

### V2C1-PEER-GLM-001 — major (durable store cannot be re-opened across restart)
Severity: major
Location: `scripts/_lib/run_state_store.py:269` (`__init__`) and `:275-276`
(`_apply_sql_file` for the DDL).

The slice is headlined "durable run-state store" and the engine docstring says
it "opens (or creates) the SQLite store from the FROZEN declarative DDL". In
practice it can only *create*: `__init__` always re-runs the DDL via
`executescript`, and `manifest/run-state.ddl.sql` uses plain `CREATE TABLE`
with no `IF NOT EXISTS`, so reopening an existing store file fails with
`OperationalError: table runs already exists`. That undercuts the word
*durable* at the API surface most adopters will reach for first. (The Wave-1
triggers file is idempotent — `CREATE TRIGGER IF NOT EXISTS` — so only the DDL
half is the issue.)

Why it matters: durability across process restart is the spine's central
promise; the only working usage today is `:memory:` (exactly what the fixture
exercises), which is the *non*-durable mode.

Reproduction:
```
$ python3 - <<'PY'
import sys, os, tempfile
sys.path.insert(0, "scripts/_lib")
from run_state_store import RunStateStore
p = tempfile.mktemp(suffix=".sqlite3")
try:
    s1 = RunStateStore(p); s1.init_run("run.f","2026-06-26T00:00:00Z"); s1.close()
    try:
        RunStateStore(p); print("re-open OK")
    except Exception as e:
        print("re-open FAILED:", type(e).__name__, str(e)[:80])
finally:
    if os.path.exists(p): os.remove(p)
PY
re-open FAILED: OperationalError table runs already exists
```

Concrete fix: open stores via `CREATE TABLE IF NOT EXISTS` (DDL, the byte-frozen
contract — work with the contract owner) **or** make the engine idempotent by
introspecting `sqlite_master` and skipping `CREATE TABLE` when the table
already exists (engine-side, no contract change). The latter keeps the frozen
DDL untouched and is the cleanest authoring choice.

### V2C1-PEER-GLM-002 — major (§4.1 canonical preimage includes denormalized spine ids the spec excludes)
Severity: major
Location: `scripts/_lib/run_state_store.py:121` (`canonical_preimage_bytes`)
and `:139-141` (only `route_resolution_sha256` is excluded).

L1 spec §4.1 step 1 enumerates the canonical preimage fields explicitly — the
12 `route_resolution` properties from `manifest/run-state.schema.yaml`
(here `definitions.route_resolution.properties`): `route_resolution_id`,
`attempt_id`, `plan_digest`, `policy_digest`, `catalog_snapshot_hash`,
`resolver_version`, `requested_model_id`, `selected_catalog_model_id`,
`provider_returned_model_id`, `execution_policy`, and — when present —
`capability_record_ref`. Spec §4.1 explicitly states this is normatively
specified "so two independent implementations compute the same hash," and the
L4 receipt inventory binds to it. The denormalized `run_id`/`dispatch_id`
columns the DDL stores for the composite FK spine are **not** `route_resolution`
properties at the YAML/schema layer, so they must not be in the preimage.

`canonical_preimage_bytes()` excludes only `route_resolution_sha256`, so when
the engine computes its hash from the resolution dict it includes `run_id` and
`dispatch_id`. A verifier recomputing `route_resolution_sha256` per spec §4.1
from the canonical field set therefore gets a *different* hash than the one the
engine stored as PRIMARY KEY.

Reproduction:
```
$ python3 - <<'PY'
import sys, json
sys.path.insert(0, "scripts/_lib")
from run_state_store import compute_route_resolution_sha256
# Engine-side hash (the engine takes run_id/dispatch_id from the caller dict,
# so they ARE present when the engine hashes):
engine = {"route_resolution_id":"rr.x","run_id":"run.a","dispatch_id":"disp.a",
  "attempt_id":"att.a","plan_digest":"sha256:"+"a"*64,"policy_digest":"sha256:"+"b"*64,
  "catalog_snapshot_hash":"sha256:"+"c"*64,"resolver_version":"resolver.v1",
  "requested_model_id":"m1","selected_catalog_model_id":"m2",
  "provider_returned_model_id":"m3",
  "execution_policy":{"workspace_access":"read-only","network_access":"none",
    "shell_permissions":"none","secret_path_access":"env-refs-only",
    "sandbox_policy":"local-sandbox"}}
spec_11_fields = {k:engine[k] for k in
  ["route_resolution_id","attempt_id","plan_digest","policy_digest",
   "catalog_snapshot_hash","resolver_version","requested_model_id",
   "selected_catalog_model_id","provider_returned_model_id","execution_policy"]}
print("engine hash:", compute_route_resolution_sha256(engine))
print("spec   hash:", compute_route_resolution_sha256(spec_11_fields))
PY
engine hash: sha256:e40f...
spec   hash: sha256:b3f1...
```

Why it matters: L4 receipts that bind by content (`route_resolution_sha256`)
cannot verify a stored row if two independent implementations compute different
hashes for the same record. The content-address stops being an address.

Concrete fix: build the preimage from the explicit §4.1 field list (mirroring
the schema `properties` keys), not by exclusion-of-one. Reject any caller key
not in that list before hashing (additionalProperties:false mirror), and OMIT
absent optionals (never serialize as `null`) — which also closes the next
finding.

### V2C1-PEER-GLM-003 — should-fix (absent-optional serialized as `null`; extra non-contract keys hashed but not persisted)
Severity: should-fix
Location: `scripts/_lib/run_state_store.py:139-151` (the dict-comprehension
preimage) and `:376-399` (INSERT select-list excludes extras).

Spec §4.1 step 1: "An absent OPTIONAL field (`capability_record_ref`,
`capability_record_ref.capability_record_sha256`) is OMITTED from the preimage
(its key does not appear), never serialized as `null`." The engine's
`canonical_preimage_bytes` does not strip None values; if a caller sets
`capability_record_ref=None`, the preimage emits `"capability_record_ref":null`
— diverging from any spec-strict recomputation. Symmetrically, the engine
hashes any *extra* top-level key the caller passes, but the INSERT select-list
in `put_route_resolution` only persists the canonical column set, so an
attacker/forgetful caller can land a stored row whose `route_resolution_sha256`
PK no longer equals the hash of the persisted bytes — a content-address
round-trip failure.

Reproduction (both halves):
```
$ python3 - <<'PY'
import sys
sys.path.insert(0, "scripts/_lib")
from run_state_store import canonical_preimage_bytes
print("absent-optional preimage:",
      canonical_preimage_bytes({"a":1,"capability_record_ref":None}).decode())
print("extra-key inclusion:",
      b"rogue_extra_key" in canonical_preimage_bytes(
          {"a":1,"rogue_extra_key":"ATTACKER"}))
PY
absent-optional preimage: {"a":1,"capability_record_ref":null}
extra-key inclusion: True
```
And the round-trip failure against an actual store (lowercased ids to clear
the GLOB check):
```
STORED route_resolution_sha256 : sha256:8c936c8ff17e059f6bcd12ec6921e70a8f020c7e2b1007d2628a5691bb5a130a
hash recomputed from stored row: sha256:7f331f32988fa4d61c35ce431d254b94b5bf845bcb4bada9b53a288b6dfbea4e
content-address ROUND-TRIPS for a downstream verifier?: False
```

Why it matters: this is the same root cause as V2C1-PEER-GLM-002 — the preimage
function hashes whatever the caller put in the dict rather than the normative
canonical shape. Fixing #002 (build from the explicit field list, enforce
`additionalProperties: false`, strip absent optionals) closes this one too.

### V2C1-PEER-GLM-004 — should-fix (triggers.sql header overclaims attempts/dispatches UPDATE-immutability)
Severity: should-fix
Location: `manifest/run-state.triggers.sql:62-69` (header comment) and `:70-74`
(only `attempts_no_delete` declared).

The header says: "attempts are create-once and terminal ... `runs` permits
UPDATE; attempts/dispatches do not." But the file installs only
`attempts_no_delete`; no `attempts_no_update` (and no `dispatches_no_*`)
trigger exists. A direct SQL `UPDATE attempts SET terminal_status='succeeded'
WHERE attempt_id=...` succeeds and mutates a terminal attempt after the fact —
matching the spec's "every attempt is terminal; no `retrying` state" only in
the DDL/CKECK layer, not via the runtime trigger the comment promises.

Reproduction:
```
UPDATE attempts rowcount = 1 (should be -1/blocked if spine truly write-once)
stored terminal_status now = succeeded (was 'failed'; was it tampered?: True)
```
This is outside the strict three-gate Board-A charter (Gates 1/2 cover
route_resolutions and run_event_log), so it is should-fix not a blocker. Either
add the matching `BEFORE UPDATE` triggers on `attempts`/`dispatches`, or amend
the header comment to say "DELETE-only backstop" so the file claims what it
enforces.

### V2C1-PEER-GLM-005 — should-fix (multi-connection CAS collision surfaces as IntegrityError, not CASViolation)
Severity: should-fix
Location: `scripts/_lib/run_state_store.py:427-490` (CAS read outside BEGIN; the
atomic guard becomes the PK `UNIQUE(run_id, sequence)` not the engine predicate).

The CAS read of `runs.next_sequence` happens outside the BEGIN block; the
engine relies on `PRIMARY KEY (run_id, sequence)` to atomically reject the
race loser. That *is* fail-closed, but the loser surfaces as
`sqlite3.IntegrityError: UNIQUE constraint failed: run_event_log.run_id,
run_event_log.sequence` rather than the engine's `CASViolation`. Engine API
consumers catching `CASViolation` to retry would not catch the race-loss path.
Given the engine is single-connection-scoped (python `sqlite3` raises
`ProgrammingError` for cross-thread use), this is low-probability, but the
charter explicitly lists "monotonic append-only ordering under concurrency,"
so it is worth a docstring note and/or a `BEGIN IMMEDIATE` + `INSERT ... ON
CONFLICT` -> `CASViolation` mapping rather than relying on the raw PK error.

## Held

The three runtime gates, the SC-6 read-only shadow emitter, the SC-7 grandfathering/no-restamp,
- No `evidence_trust_tier` / `strict_p3` column on any table (probed via `PRAGMA table_info`);
- No `evidence_receipts` table in the run-state store;
- `route_trust.py` reads no `run_state_store` / `run_event_log` construct;
- Frozen DDL/schema YAML byte-unchanged by the C1 commit;
- `shadow_projection()` is SELECT-only and carries no tier key;
- The forbidden-key matcher (`_FORBIDDEN_KEY_SUBSTRINGS`) catches the canonical
  `evidence_trust_tier` / `strict_p3_core` / `trust_tier` spellings the fixture
  exercises. (Alternate-case / dotted / proxied variants of the tier-key are
  out of scope for the peer lens — that surface belongs to the adversarial
  reviewer — but the engine's substring-on-normalized key matcher is a
  reasonable design choice for the canonical names it commits to.)

Recommendation: addressing V2C1-PEER-GLM-001 (reopen an existing store) and
V2C1-PEER-GLM-002/003 (build the preimage from the explicit §4.1 field list,
enforce `additionalProperties: false`, and OMIT absent optionals) together
would clear both the durability promise and the §4.1 "two implementations
agree" guarantee. Items 004 and 005 are clarity/defence-in-depth tidy-ups that
can land in the same follow-up round.
