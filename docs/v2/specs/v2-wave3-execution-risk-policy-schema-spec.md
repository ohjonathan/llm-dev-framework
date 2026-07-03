---
id: v2-wave3-s3-execution-risk-spec
deliverable_id: v2-wave3-s3-execution-risk-spec
role: spec-author
family: anthropic
version: 1.0
status: active
---

# Spec v1.0 — v2-wave3-s3-execution-risk-spec

## 1. Overview

**What this delivers.** This spec gives a normative body to the execution-risk
axis that `docs/v2/v2-addendum-1-post-wave-1.md` §4.1 named but left
un-specified. It fixes, as a reviewable contract:

1. the **per-route execution-risk block** in `.llm-dev/routes.yaml` — its field
   vocabulary, value enums, defaults, and required-field set — and its
   **field-by-field alignment** with the frozen run-record snapshot fields
   (`workspace_access`, `network_access`, `shell_permissions`,
   `secret_path_access`, `sandbox_policy`);
2. the **validation semantics** the RP-1a route-profile schema extension carries
   for that block (structural + semantic), specified here and **implemented by
   the Wave-3 slice** — this spec's own PR changes no schema or verifier file;
3. the **§11.9 invariant walk**: a concrete, field-by-field demonstration that
   execution risk never feeds `evidence_trust_tier` and evidence trust never
   widens execution privilege. That walk is the review artifact the consuming
   Board-C invariant check replays, so it is written to be grep-able and
   replayable rather than merely asserted.

**Target version.** No schema-home version bump. The execution-risk vocabulary
is already frozen in two schema homes (see §3); this spec documents and aligns
what those homes already carry and specifies the semantics a Wave-3 slice must
honor. The addendum §4.1 ruling is explicit that this axis is **not new** — the
frozen contracts already carry it — so the deliverable is a normative body, not
a new axis.

**Theme.** Execution-risk / evidence-trust separation (proposal §5.7, preserved
invariant §11 item 9, referred to throughout as "§11.9").

**Risk level.** **Low for the config/run-record shape** (already frozen and
byte-stable), **medium for the invariant-walk framing**: the walk is the load-
bearing review artifact, and if it is vague the Board-C invariant check cannot
falsify a wall breach. The mitigation is that the walk is written as an
enumerated, replayable table (§10.1 + §8), not prose.

## 2. Scope

**In scope (this spec SPECIFIES):**

- [x] The per-route `execution_risk` block in `.llm-dev/routes.yaml`: the five
      operator-config fields, their value enums, their required-field set, and
      the conservative defaults an adopter template emits.
- [x] The explicit **config vs run-record separation**: the mutable-YAML
      `execution_risk` block is OPERATOR CONFIG; the per-attempt
      `route_resolutions.execution_policy` blob is a RUN RECORD that is captured
      once at resolution time and **never re-read from YAML**.
- [x] The **validation semantics** the RP-1a route-profile schema extension
      carries for `execution_risk`: structural (draft-07 shape) plus the
      cross-field semantic clamp for conservative routes.
- [x] The **§11.9 field-by-field invariant walk** demonstrating the two
      non-cross-feeding directions (execution → trust and trust → execution),
      written as the replayable Board-C review artifact.
- [x] The **fixture corpus** the implementing Wave-3 slice MUST ship — the
      negative fixtures proving the wall and the clamp fire, plus the positive
      template-default fixture proving §4.1's conservative defaults — is NAMED in
      §6 here but **authored and shipped by the slice, not by this PR**. This
      docs-only PR ships no fixture (§6 fixture-corpus ownership note).

**Out of scope (with rationale):**

- [ ] **Editing `manifest/route-profile.schema.yaml`** — the `execution_risk`
      definition already exists there (§3); a docs-only spec makes NO schema-file
      change (addendum §12; hard rule 1). The slice that ratifies this spec makes
      any schema edit, if the review finds one is warranted; this spec's finding
      is that **none is required** (§7).
- [ ] **Editing `manifest/run-state.schema.yaml`** — the frozen
      `route_resolutions.execution_policy` blob is a W0 frozen home
      (L1 spec §4); touching it is out of authority (§9).
- [ ] **Changing `scripts/verify-route-profile.py` / any verifier** — the
      semantic clamp (`validate_execution_risk`) and the forbidden-key wall
      (`FORBIDDEN_KEYS`) already exist and are described here for alignment, not
      modified. Implementation deferred to the Wave-3 slice.
- [ ] **The resolver's snapshot-write *mechanism*** (the code path that reads the
      `execution_risk` config and writes the `execution_policy` run record) — the
      IMPLEMENTATION is the RP-3 resolver's behavior, built by the RP-3 slice, not
      by this docs-only PR. **However, the copy-step is NOT left un-owned:** this
      spec owns the config↔snapshot *alignment contract* and names its acceptance
      criteria in **§4.5** (assigning them to the RP-3 implementing slice), so the
      pointer does not dead-end. In scope here = the two SHAPES, their
      byte-identity, and the copy-step acceptance criteria the RP-3 slice must
      satisfy (§4.5); out of scope here = the resolver code that performs the copy.
- [ ] **Expiry/TTL semantics** of a **capability profile/record** — addendum §3
      (Q10) is about *capability-profile* expiry (`manifest/capability-record.schema.yaml`,
      the W0-L3 `capability-record-v1` home, which carries the `expiry` field and
      the fingerprint-drift invalidation). It is **NOT** about the RP-1a route
      profile, which has no `expiry` field at all (verified against
      `manifest/route-profile.schema.yaml`). Q10 splits: the cache-side
      fingerprint/TTL invalidation of the stored capability record is the Wave-2
      T1 B.1 board's; the resolver-side behavior of an expired capability profile
      is RP-3 / Wave 3 via the S2 spec. Neither belongs here.
- [ ] **Any change to `evidence_trust_tier` derivation** (`route_trust.py`) or to
      `strict_p3_core` accept/reject meaning (§9; §11 walls).
- [ ] **Scheduling authority (C5)** — deferred; not pre-blessed (§9).

## 3. Dependencies

**Prerequisites (all present and read):**

- `docs/v2/v2-addendum-1-post-wave-1.md` §4.1 — the adopted execution-risk home
  ruling this spec bodies. States the block lives in `.llm-dev/routes.yaml`,
  validated by `manifest/route-profile.schema.yaml`, and that the resolved
  snapshot is the frozen `route_resolutions.execution_policy` blob.
- `manifest/route-profile.schema.yaml` — **already carries** the
  `execution_risk` definition (`definitions.execution_risk`) and wires it into
  `route` as a required property. This spec's per-route block MUST validate
  under it, and it does today.
- `manifest/run-state.schema.yaml` `route_resolutions.execution_policy`
  (the frozen L1 §4 snapshot) — the run-record side of the alignment.
- `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` §4 — the frozen
  contract text: `execution_policy` "is a DISTINCT axis from evidence trust …
  It carries NO tier."
- `docs/v2/v2-proposal.md` §5.7 + §11 item 9 — the axis definition and the
  preserved invariant this walk enforces.

**Blockers + mitigations:** none. The two schema homes are already frozen and
byte-identical in their execution-risk vocabulary (verified: all five field
enums, required sets, and `additionalProperties: false` match). If a downstream
board found a mismatch, that would be a blocker; this spec asserts (and §8
demonstrates) that there is none.

## 4. Technical Design

> **Docs-only note.** This spec's own PR CREATEs exactly one file (this
> document) and edits one register row. Every "MODIFY/CREATE" below describes
> what the **implementing Wave-3 slice** does against this frozen spec. The
> implementation is deferred to that slice.

### 4.1 Component A — the per-route `execution_risk` config block (`.llm-dev/routes.yaml`)

**Purpose.** Operator configuration declaring what each route is permitted to
touch when it runs: workspace, network, shell, secret paths, sandbox. This is
the operator-owned home the addendum §4.1 ruling adopts.

**Files (slice, not this PR):** none new — the block is `definitions.execution_risk`
in `manifest/route-profile.schema.yaml`, **already present**. The Wave-3 slice
MODIFIES nothing structurally; its job is to ratify the semantics below and ship
the negative fixtures (§6).

**Shape (the frozen vocabulary — cite by exact name, it is the public config
contract).** A `route.execution_risk` object with five required fields,
`additionalProperties: false`:

| Field | Type | Enum values | Meaning |
|---|---|---|---|
| `workspace_access` | string enum | `none`, `read-only`, `scoped-write`, `full-write` | what repo/working-tree access the route gets |
| `network_access` | string enum | `none`, `provider-egress`, `public-egress`, `unrestricted` | outbound network reach permitted |
| `shell_permissions` | string enum | `none`, `read-only`, `sandboxed`, `unrestricted` | shell/command execution latitude |
| `secret_path_access` | string enum | `none`, `env-refs-only`, `secret-store-refs` | how the route may reach secret-bearing config |
| `sandbox_policy` | string enum | `none`, `local-sandbox`, `external-cli-sandbox`, `host-default` | sandbox regime applied to the route |

**Defaults (conservative-by-construction, per proposal §5.7) — a normative
requirement on the implementing slice, not a claim about a shipped artifact.**
The schema imposes NO default value (all five fields are `required`, no
`default:` — verified against `manifest/route-profile.schema.yaml`
`definitions.execution_risk`), so "default" here can only mean "what a generated
adopter template writes," never "what the schema fills in." This spec does not
assert that any template ships these values today; it makes them a requirement
on the slice. **The implementing Wave-3 slice MUST make its adopter route-profile
template emit, for an external open-weight advisory route, the least-privilege
combination:** `workspace_access: read-only`, `network_access: provider-egress`,
`shell_permissions: none` or `read-only`, `secret_path_access: none` or
`env-refs-only`, `sandbox_policy: local-sandbox` or `external-cli-sandbox`.
Writing or shell privilege is never implied by a route being advisory; it MUST
be an explicit operator opt-in **plus** a sandbox (proposal §5.7 defaults). This
requirement is verifiable: the slice ships a positive template fixture asserting
exactly these conservative values (§6), so the "template default" claim becomes a
grep-checkable test rather than an unbacked assertion. (This normativity is
consistent with §6, which declares every claim in this spec grep-checkable.)

**Constraints.** The block is operator config only. It is NOT run state, NOT
evidence, NOT a receipt, NOT a strict-P3 promotion surface (schema header,
route-profile.schema.yaml). No `evidence_trust_tier` key, and no evidence /
receipt / capability-score key, may appear anywhere in the route profile — the
verifier's forbidden-key wall enforces this (§4.3).

### 4.2 Component B — the run-record snapshot (`route_resolutions.execution_policy`) and the config↔record separation

**Purpose.** Per attempt, the resolver captures the execution-risk clamp it
APPLIED as an immutable field of the write-once `route_resolution`. This is a
RUN RECORD, distinct from the mutable config block.

**Files (slice):** none — `execution_policy` is a frozen required field of
`route_resolutions` in `manifest/run-state.schema.yaml` (L1 §4). Untouched here
and by the slice.

**Shape.** Field-identical to `execution_risk`: the same five keys, the same
five enum vocabularies, the same required set, `additionalProperties: false`,
and **no** `evidence_trust_tier` key (L1 §4; verified byte-identical to
Component A's vocabulary).

**The separation, stated explicitly (this is a load-bearing provision).**

- The `.llm-dev/routes.yaml` `execution_risk` block is **mutable operator
  config**. An operator may edit it between runs.
- The `route_resolutions.execution_policy` blob is a **run record**: written
  once at resolution time, content-addressed into `route_resolution_sha256`
  (L1 §4.1 preimage includes `execution_policy`), immutable thereafter.
- **The run record is NEVER re-read from YAML.** Once an attempt's
  `execution_policy` is banked, no later read consults `.llm-dev/routes.yaml`
  to reinterpret it. A subsequent edit to the config block does not, and cannot,
  restamp a banked resolution. A retry/fallback mints a NEW attempt with a NEW
  `route_resolution` carrying its own freshly-captured `execution_policy`
  (L1 §2: every attempt terminal; no attempt reuse).
- Concurrency envelope for the run record: `single-operator-crash-safe` — the
  write-once `route_resolution` is content-addressed and immutable
  (L1 §4 CAS predicate is create-once for `route_resolution`). This spec makes
  no multi-writer guarantee over the run record and none over the config file.

The *copy* that populates this run record from the config block (its
acceptance criteria, and the RP-3-vs-here ownership split) is specified in §4.5.

### 4.3 Component C — validation semantics for the RP-1a route-profile schema extension

**Purpose.** Fix what "valid execution-risk config" means so the Wave-3 slice
can implement (and its board can replay) the checks. Two layers, mirroring how
the route profile is already validated:

**Layer 1 — structural (JSON Schema, draft-07).** `execution_risk` is a required
property of every `route`; the five fields are all required; each is a string
constrained to its enum; `additionalProperties: false` at the block level and at
the route level. An unknown key, a missing field, or an out-of-enum value is a
structural FAIL. This is what `manifest/route-profile.schema.yaml` already
encodes; the slice changes nothing here.

**Layer 2 — semantic (cross-field, `scripts/verify-route-profile.py`).** The
conservative-route clamp: a route whose `execution_cli` is an advisory/router
CLI (opencode / claude-code-router) or whose `serving_provider` is a
conservative provider (neuralwatt / zai) MUST NOT declare the broadest execution
privilege — `workspace_access: full-write`, `network_access: unrestricted`, or
`shell_permissions: unrestricted` are semantic FAILs for such a route. This
mirrors `validate_execution_risk` in `scripts/verify-route-profile.py`, which
**already implements exactly this**. The slice implements nothing new for this
clamp; the spec documents it as the semantics the board replays.

> **Clamp coverage — 3 of 5 dimensions (documented gap, not a defect).** The
> shipped `validate_execution_risk` clamps ONLY three of the five execution-risk
> dimensions for advisory/router routes: `workspace_access` (rejects
> `full-write`), `network_access` (rejects `unrestricted`), and
> `shell_permissions` (rejects `unrestricted`). It does **NOT** semantically
> clamp `secret_path_access` or `sandbox_policy` (verified: no such check exists
> anywhere in `scripts/verify-route-profile.py`). Consequently an advisory/router
> route can pass BOTH structural and semantic validation while declaring
> `secret_path_access: secret-store-refs` (the broadest secret reach) and
> `sandbox_policy: none` (no sandbox) — even though the §4.1 template defaults
> recommend conservative values (`env-refs-only`/`none` and
> `local-sandbox`/`external-cli-sandbox`) for exactly those two fields. This spec
> documents the current 3-of-5 surface **as-is** and does NOT propose widening
> the clamp (that would be a verifier change, out of a docs-only spec's
> authority). The narrower-than-recommended surface is recorded as OQ-4 and as a
> §8 risk line; the recommendation is to accept the 3-field scope as the frozen
> semantics for now and to have the implementing slice ship a fixture asserting
> exactly the 3-field scope, so any future widening to 5 fields is a visible,
> reviewed spec change rather than a silent verifier drift.

**Layer 3 — the wall (two enforcers, in order).** The §11.9 config-side wall — an
execution-risk config file **cannot** carry an `evidence_trust_tier` (or any
receipt / run-state / capability key) — is enforced by **two** layers, and the
ORDER matters (verified against `scripts/verify-route-profile.sh`, which runs
`check-jsonschema` before the Python checker under `set -euo pipefail`):

1. **Structural closure (`check-jsonschema`, fires first).** The schema is
   `additionalProperties: false` at every object level — top level, `route`, and
   `execution_risk` (`manifest/route-profile.schema.yaml`). Any unknown key,
   including `evidence_trust_tier`, is rejected by the **structural** layer before
   the Python checker runs. For a bare forbidden key, THIS is the layer that
   fires; the `.sh` aborts and `scan_for_forbidden_state` is never reached.
2. **Forbidden-key backstop (`FORBIDDEN_KEYS`, defense-in-depth).**
   `scan_for_forbidden_state` in `scripts/verify-route-profile.py` walks the
   profile and rejects `evidence_trust_tier`, `route_resolution`, `run_event_log`,
   `capability_score`, `receipt(s)`, and the rest of `FORBIDDEN_KEYS`. Because the
   structural layer pre-empts it for a bare key, this backstop is what would catch
   a forbidden key **if the schema's `additionalProperties: false` were ever
   loosened** — it makes the wall redundant, not merely conventional.

The wall is thus enforced structurally (not by convention): an execution-risk
config file cannot carry an evidence tier because the schema forbids the unknown
key AND a second scan forbids it by name. §6 wall fixtures WF-1/WF-2/WF-3 assert
each enforcer at the layer that actually fires it.

**What the slice must do.** Nothing to the schema or verifier files (they already
carry all three layers). The slice's deliverable is the **negative fixture
corpus** proving all three layers fire (§6), plus a spec-conformance note in its
PR that the shipped schema/verifier match this frozen semantics table. If a
future review finds the shipped verifier drifts from this table, that is a
`spec-defect` against this frozen spec, resolved by amending the verifier to the
spec — never by silently widening the spec.

### 4.4 Component D — the §11.9 invariant walk (the Board-C review artifact)

**Purpose.** Produce the concrete, replayable demonstration that the two axes
never cross-feed. The walk is enumerated in §8 (field-by-field) and diagrammed
in §10.1. It is the artifact the Board-C invariant check replays: each row names
the field, the axis it belongs to, and the structural reason it cannot reach the
other axis. "Structural reason" means a schema `additionalProperties: false` or
a verifier forbidden-key entry — a grep-able anchor, not an assurance.

### 4.5 The config→snapshot copy-step — alignment contract (this spec owns the criteria; RP-3 owns the mechanism)

**Purpose.** The resolver copies the operator's `execution_risk` config
(Component A) into the write-once `route_resolutions.execution_policy` run record
(Component B) once per attempt. The addendum §4.1 ruling calls this "the resolved
snapshot," but before this correction no spec named the acceptance criteria that
copy must satisfy — the pointer dead-ended (§2 said "the copy step is RP-3"
without stating what "done correctly" means). This subsection closes that gap.

**Ownership split (explicit).**
- **This spec owns the *alignment contract*** — the acceptance criteria below.
  Because this spec owns the two SHAPES and their byte-identity (Components A/B,
  §8, OQ-3), it is the correct home for the criteria that the copy preserves that
  alignment.
- **The RP-3 implementing slice owns the *mechanism*** — the resolver code that
  reads YAML config and writes the run record. This docs-only PR writes no such
  code; §2 lists the write-*mechanism* as out of scope. The slice implements the
  copy so that it satisfies AC-CP-1..4 below.

**Acceptance criteria the RP-3 slice MUST satisfy (named HERE):**

| ID | Acceptance criterion (observable behavior) |
|---|---|
| AC-CP-1 | For a selected route, every key present in the resolved `execution_policy` run record equals the value of the same key in that route's `execution_risk` config **as clamped by Layer 2** — i.e. the run record reflects the *applied* (post-clamp) policy, never a value broader than the config declared. |
| AC-CP-2 | The run record carries **exactly** the five execution-risk keys and no others (no `evidence_trust_tier`, no receipt/run-state key) — it is `additionalProperties: false` over the same five-key vocabulary as the config block (byte-identical enums; §8, OQ-3). |
| AC-CP-3 | The copy is **one-directional and one-shot**: the config value flows into the run record at resolution time only; no read path flows a banked `execution_policy` back into `.llm-dev/routes.yaml`, and no later config edit restamps a banked record (§4.2 separation; L1 §2 attempt-terminal). |
| AC-CP-4 | `execution_policy` participates in the `route_resolution_sha256` preimage exactly as L1 §4.1 already specifies; the copy adds no field to and removes no field from that preimage. |

**Concurrency envelope for the copy:** `single-operator-crash-safe` — the run
record is written once into the content-addressed, immutable `route_resolution`
(L1 §4 create-once CAS predicate). This subsection makes no multi-writer
guarantee and no scheduling claim (C5 stays deferred).

**§11.9 note.** AC-CP-2 restates the config-side wall on the run-record side: the
copy MUST NOT introduce a tier key. The copy carries execution risk only; it
never reads or writes `evidence_trust_tier`. Verification of these criteria is
the RP-3 slice's fixture set (§6), replayed by the Board-C check — this spec
proves the *shapes* align (§8); the slice proves the *copy* preserves the
alignment.

## 5. Open Questions

| # | Question | Options | Recommendation | Status |
|---|---|---|---|---|
| OQ-1 | Should the spec name a schema-imposed *default* value for the five fields, or leave defaults to the adopter template? | (a) schema `default:` per field; (b) template-only defaults, all five `required`. | **(b).** The schema already makes all five `required` with no `default:`; a schema default would let an under-specified profile validate with a silent privilege level. Template-only defaults keep every route's privilege explicit. | Resolved (recommend (b)); reviewer may overturn. |
| OQ-2 | Does the conservative-route clamp (Layer 2) belong in this spec's scope, or is it purely the verifier's concern? | (a) spec documents it as replayable semantics; (b) spec silent, verifier owns it. | **(a).** The clamp is a §11.9-adjacent control (it partially caps execution privilege for advisory routes — see OQ-4 for its exact 3-of-5-field reach); documenting it makes the Board-C walk complete. Documenting ≠ modifying — the verifier is unchanged. | Resolved (recommend (a)). |
| OQ-3 | Should the walk assert byte-identity of the two enum vocabularies, or only field-name alignment? | (a) byte-identity of enums + required sets; (b) field-name alignment only. | **(a).** Byte-identity is checkable (§8 was verified: all five enums, required sets, and `additionalProperties` match). A drift between config enums and record enums would let a config value be un-representable in the run record; asserting byte-identity makes that drift a falsifiable board finding. | Resolved (recommend (a)). |
| OQ-4 | The shipped clamp covers only 3 of the 5 execution-risk dimensions (`workspace_access`, `network_access`, `shell_permissions`); `secret_path_access` and `sandbox_policy` are NOT semantically clamped for advisory routes (verified against `scripts/verify-route-profile.py`). Should this spec (a) accept the 3-of-5 surface as the frozen semantics, or (b) require the slice to widen the clamp to all 5? | (a) freeze the 3-field scope as-is + slice ships a scope-asserting fixture, defer any widening to a later, visible spec change (§9 pointer); (b) mandate the slice add `secret_path_access`/`sandbox_policy` clamps now. | **(a).** Widening the clamp is a verifier change, out of a docs-only spec's authority, and the two uncapped fields are still constrained structurally (enum) and by the conservative template defaults (§4.1). Freezing the current 3-field scope and having the slice ship a fixture that asserts exactly those three dimensions makes any future 5-field widening a visible, reviewed spec change rather than silent verifier drift. The residual gap (an advisory route may declare `secret_path_access: secret-store-refs` + `sandbox_policy: none` and still pass) is recorded as a §8 risk line and deferred per §9, NOT as a §11 wall breach (§11.9 is about the trust⟂execution non-cross-feed, which holds regardless of clamp breadth). | Resolved (recommend (a)); a reviewer with verifier authority may overturn toward (b). |

All open questions carry a recommendation; none needs architectural authority
beyond this spec, and all are resolvable before Phase B closes.

## 6. Test Strategy

**Fixture-corpus ownership (explicit).** This docs-only PR ships **no** fixture,
test, schema, or verifier file — its entire diff is this spec plus one register
row. Every fixture named below is **authored and shipped by the implementing
Wave-3 slice**, against this frozen spec; this section only NAMES the coverage
the Board-C review must see and states, per case, the exact tool and layer that
must produce the pass/fail. "Slice MUST ship" = the slice's PR, not this one.
Every named expectation is grep-checkable against the shipped
`manifest/route-profile.schema.yaml`, `manifest/run-state.schema.yaml`, and
`scripts/verify-route-profile.py` (validation order defined by
`scripts/verify-route-profile.sh`: `check-jsonschema` structural first, then the
Python semantic checker).

**Structural (schema) — positive:**
- A route profile with a fully-specified conservative `execution_risk` block
  validates (`verify-route-profile.sh` OK).

**Template default — positive fixture (slice MUST ship, per §4.1 normative
requirement):** the slice's generated adopter route-profile template, for an
external open-weight advisory route, is asserted to emit the conservative
least-privilege values named in §4.1 (`workspace_access: read-only`,
`network_access: provider-egress`, `shell_permissions: none`/`read-only`,
`secret_path_access: none`/`env-refs-only`,
`sandbox_policy: local-sandbox`/`external-cli-sandbox`). This fixture makes the
§4.1 "template default" requirement a passing test rather than an unbacked
claim, and fails if a future template regresses toward a broader default.

**Structural (schema) — negative fixtures (slice MUST ship):**
- `execution_risk` missing a required field → schema FAIL.
- `execution_risk.workspace_access` with an out-of-enum value (e.g.
  `read-write`) → schema FAIL.
- an unknown key inside `execution_risk` (`additionalProperties`) → schema FAIL.

**Semantic (verifier) — negative fixtures (slice MUST ship):**
- an advisory/router route (opencode CLI or neuralwatt/zai provider) declaring
  `workspace_access: full-write` → semantic FAIL (Layer 2 clamp fires).
- likewise `network_access: unrestricted` and `shell_permissions: unrestricted`
  on such a route → semantic FAIL.

**Semantic (verifier) — clamp-scope assertion (slice MUST ship, per OQ-4 /
§8.4):** a positive fixture pinning the current **3-of-5-field** clamp scope —
an advisory/router route declaring `secret_path_access: secret-store-refs` and
`sandbox_policy: none` (with the three clamped fields conservative) → route
PASSES today (proving those two dimensions are NOT semantically clamped). This
fixture freezes the 3-field surface so a future widening to five fields (or a
regression) is a visible, failing-test spec change, not silent drift.

**Wall (§11.9) — negative fixtures (slice MUST ship, defense-in-isolation per
addendum §7 #125). Corrected to the failure that genuinely replays.**

> **Which layer actually rejects a forbidden KEY — verified against the shipped
> validation order.** `scripts/verify-route-profile.sh` runs
> `check-jsonschema --schemafile route-profile.schema.yaml` **first**, then (only
> on success, under `set -euo pipefail`) the Python `verify-route-profile.py`
> whose `scan_for_forbidden_state` walks `FORBIDDEN_KEYS`. The schema is
> `additionalProperties: false` at **every** object level — top level (`$` line),
> the `route` object, and the `execution_risk` block (verified in
> `manifest/route-profile.schema.yaml`). So an `evidence_trust_tier` key placed
> at any of the three named placements (route level, inside `execution_risk`, top
> level) is rejected by the **structural `check-jsonschema` layer FIRST**; the
> `.sh` aborts before the Python `FORBIDDEN_KEYS` scan runs. A fixture asserting
> "→ FAIL via `FORBIDDEN_KEYS`" for those placements would NOT replay to the
> failure it names. The wall on the config side is therefore the structural
> `additionalProperties: false` rejection; `FORBIDDEN_KEYS` is the
> **defense-in-depth backstop** that fires only if that structural closure is
> ever loosened.

- **Wall fixture WF-1 (structural rejection — the config-side wall that fires
  today).** A route profile with an `evidence_trust_tier` key placed at the route
  level → `verify-route-profile.sh` FAIL, produced by the `check-jsonschema`
  **structural** layer via `additionalProperties: false` on the `route` object
  (the run of the whole `.sh` fails; the assertion is `rc != 0` and the
  structural error names the unexpected `evidence_trust_tier` property). Repeat at
  the two other placements (inside `execution_risk`; top level) — each is rejected
  by `additionalProperties: false` at that object level. This is the fixture that
  proves execution config cannot carry an evidence tier **as the wall actually
  fires**.
- **Wall fixture WF-2 (`FORBIDDEN_KEYS` backstop — proves the second layer is
  wired).** To exercise `scan_for_forbidden_state`/`FORBIDDEN_KEYS` itself (which
  the structural layer otherwise pre-empts for a bare key), the slice ships a
  targeted unit fixture that calls `verify-route-profile.py`'s
  `scan_for_forbidden_state` **directly** on an in-memory profile dict carrying a
  forbidden key (e.g. `evidence_trust_tier`, `route_resolution`, `run_event_log`,
  `capability_score`) → the function returns a non-empty problem list naming that
  key as forbidden. This asserts the backstop is live and would catch a forbidden
  key if a future schema change ever loosened `additionalProperties`, without
  falsely claiming the end-to-end `.sh` reaches it for a bare key today.
- **Wall fixture WF-3 (structural rejection of other run-state/evidence keys).**
  A route profile with a `route_resolution` / `run_event_log` / `capability_score`
  key at any object level → `verify-route-profile.sh` FAIL via the same structural
  `additionalProperties: false` closure (proves no run-state/evidence key rides in
  on the config side); these keys are ALSO in `FORBIDDEN_KEYS`, so WF-2's direct
  unit call covers the backstop for them too.

**Manual / review:** the §8 field-by-field walk is replayed by a reviewer (and by
the Board-C invariant check) against the two live schema files — each row's
byte-identity and each forbidden-key claim is `grep`-checkable against
`manifest/route-profile.schema.yaml`, `manifest/run-state.schema.yaml`, and
`scripts/verify-route-profile.py`. The wall-fixture layer attribution above is
itself grep-checkable: `additionalProperties: false` on the `route` and
`execution_risk` objects in the schema, and the `check-jsonschema`-then-Python
order in `scripts/verify-route-profile.sh`.

## 7. Migration / Compatibility

- **Breaking changes:** none. The execution-risk vocabulary is already frozen in
  both schema homes; this spec introduces no field, no enum value, and no schema
  edit. Existing valid route profiles remain valid.
- **Deprecation:** none.
- **Rollback:** trivial — this PR is one spec doc plus one register-row edit;
  reverting the commit removes both with no runtime effect (no code/schema/
  fixture touched).
- **Adopter compatibility:** an adopter whose `.llm-dev/routes.yaml` already
  carries `execution_risk` blocks (the template emits them) is unaffected; this
  spec ratifies the shape they already use.

## 8. Risk Assessment — the §11.9 field-by-field invariant walk

**Level: medium** (the walk is the load-bearing artifact). **Mitigation: the
walk is enumerated and replayable, below.**

The invariant (proposal §11 item 9, verbatim anchor): *"A high evidence tier
never grants execution privilege, and broad execution privilege never raises the
evidence tier."* The walk proves both directions field-by-field.

### 8.1 Direction 1 — execution risk NEVER feeds `evidence_trust_tier`

For each execution-risk field, the structural reason it cannot reach the trust
axis:

| Execution-risk field | Lives in (config) | Lives in (run record) | Why it cannot feed `evidence_trust_tier` |
|---|---|---|---|
| `workspace_access` | `routes[].execution_risk` | `route_resolutions.execution_policy` | Trust is derived by `scripts/_lib/route_trust.py` from route **lineage** (family/attestation), which does not read `execution_policy`; and the config profile cannot even carry a tier key — the schema's `additionalProperties: false` rejects it structurally (fires first), with `FORBIDDEN_KEYS` as the backstop (§4.3 Layer 3). |
| `network_access` | same | same | same — no code path reads `execution_policy` into a tier; the record blob is `additionalProperties: false` with no tier key. |
| `shell_permissions` | same | same | same. |
| `secret_path_access` | same | same | same. |
| `sandbox_policy` | same | same | same. |

The structural backstops, all grep-able:
- `route_resolutions.execution_policy` is `additionalProperties: false` and
  carries **no** `evidence_trust_tier` key (L1 §4; run-state.schema.yaml).
- The route profile cannot carry `evidence_trust_tier`, `capability_score`,
  `route_resolution`, `run_event_log`, or `receipt(s)`: the schema's
  `additionalProperties: false` (top level, `route`, `execution_risk`) rejects the
  unknown key **structurally and first**, and the `FORBIDDEN_KEYS` scan in
  `scripts/verify-route-profile.py` is the defense-in-depth backstop for that
  closure (§4.3 Layer 3; §6 WF-1/WF-2). Neither layer parses these keys into a
  tier — both simply forbid them.
- Trust derivation lives in `scripts/_lib/route_trust.py` and consumes lineage,
  never `execution_policy` — this spec asserts no execution field is an input to
  that derivation, and changes nothing there.

### 8.2 Direction 2 — evidence trust NEVER widens execution privilege

| Trust surface | Where it lives | Why it cannot widen an execution-risk field |
|---|---|---|
| `evidence_trust_tier` (receipt-owned) | receipt inventory, `route_trust.py` output | The `execution_risk` config is set by the operator (least-privilege template default); nothing in the resolver reads a receipt tier to promote `workspace_access` / `shell_permissions` / etc. A "certifying" (high-trust) route's execution-risk is set **independently** of its certification eligibility (proposal §5.7). |
| capability score (L3, advisory) | `capability-record-v1` | `capability_record_ref` is L1→L3 advisory only (L1 §4); the score never flows into a tier and never widens execution privilege. `capability_score` is a `FORBIDDEN_KEY` in the profile. |

The structural backstop: there is **no** code edge from a trust/capability value
to an `execution_risk` field, and this spec introduces none. The conservative
clamp (Layer 2) only ever **tightens** privilege for advisory routes; it never
widens.

### 8.3 The collapse the walk forbids

The two axes are never collapsed into one field or one derivation: evidence
trust governs what a route may CERTIFY; execution risk governs what a route may
DO to the workspace (proposal §11 item 9). This spec adds no field, edge, or
default that would let either axis read the other.

### 8.4 Residual risk — the semantic clamp covers only 3 of 5 dimensions

**Risk (documented, deferred — NOT a §11 wall breach).** The Layer-2 clamp
(`validate_execution_risk`) enforces conservative privilege on only three of the
five execution-risk dimensions (`workspace_access`, `network_access`,
`shell_permissions`); `secret_path_access` and `sandbox_policy` are NOT
semantically clamped for advisory/router routes (verified: no such check in
`scripts/verify-route-profile.py`). An advisory/router route can therefore pass
BOTH structural (Layer 1) and semantic (Layer 2) validation while declaring
`secret_path_access: secret-store-refs` (broadest secret reach) and
`sandbox_policy: none` (no sandbox) — contradicting the "conservative-by-
construction" framing of §4.1 for exactly those two fields.

**Why it is not a wall breach.** §11.9 concerns the trust ⟂ execution
non-cross-feed (execution risk never raises `evidence_trust_tier`; evidence trust
never widens execution privilege). Both directions hold regardless of how many
dimensions the conservative clamp covers (§8.1/§8.2) — the uncapped fields still
cannot carry or read a tier. The gap is a *breadth-of-conservative-defaults*
limitation, not a cross-axis leak.

**Mitigation (docs-only; no verifier change proposed here).** (1) Both uncapped
fields remain constrained by their structural enums (Layer 1) and by the
conservative template defaults (§4.1: `secret_path_access: none`/`env-refs-only`,
`sandbox_policy: local-sandbox`/`external-cli-sandbox`). (2) Per OQ-4 (recommend
(a)), this spec freezes the current 3-field clamp scope and directs the
implementing slice to ship a fixture asserting **exactly** those three dimensions
(and that the other two are NOT clamped), so any future widening to 5 fields is a
visible, reviewed spec change rather than silent verifier drift. (3) Widening the
clamp to `secret_path_access`/`sandbox_policy` is deferred (§9) to a later spec
revision with verifier authority, not smuggled into this docs-only PR.

**Monitoring.** The Board-C invariant check replays §8.1/§8.2 against the live
files; the negative fixtures in §6 fail-closed if any wall key is introduced.
Ongoing, `verify-route-profile.sh` runs the forbidden-key wall on every adopter
profile. The 3-field clamp scope is pinned by the §6 scope-asserting fixture, so
a future drift to 5 fields (or a regression removing a clamped field) becomes a
failing test.

## 9. Exclusion List

This spec does NOT:

- Edit `manifest/route-profile.schema.yaml`, `manifest/run-state.schema.yaml`,
  or any other `manifest/*.yaml` (no schema-file change).
- Edit `scripts/verify-route-profile.py`, `scripts/_lib/route_trust.py`, or any
  verifier / script / engine file.
- Add, remove, or rename any execution-risk field or enum value.
- Introduce an `evidence_trust_tier` key anywhere, or any edge from a
  trust/capability value into an execution-risk field.
- Change `strict_p3_core` accept/reject meaning, restamp or re-tier any
  historical receipt, or alter `evidence_trust_tier` derivation.
- Implement the resolver's snapshot-write *mechanism* (the RP-3 slice builds the
  code; this spec owns only the config↔snapshot *alignment* acceptance criteria in
  §4.5, not the resolver code).
- Specify **capability profile/record** expiry/TTL — Q10 concerns
  `capability-record-v1` (`manifest/capability-record.schema.yaml`), owned by the
  Wave-2 T1 B.1 board (cache-side) and RP-3 via S2 (resolver-side); the RP-1a
  route profile has no `expiry` field and this spec adds none.
- **Widen the semantic clamp** to cover `secret_path_access` or `sandbox_policy`
  (OQ-4 / §8.4). Widening `validate_execution_risk` from its current 3-of-5-field
  scope is a verifier change requiring verifier authority; it is DEFERRED to a
  later spec revision, not performed by this docs-only PR. This spec freezes the
  existing 3-field scope and pins it with the §6 clamp-scope fixture.
- Pre-bless C5 / flip scheduling authority.
- Touch `.llm-dev/` config, any fixture, or any other worktree/checkout.

**Files NOT to touch:** everything except this new spec file and the S3 row of
the deferred-spec register in `docs/v2/trackers/implementation.md`.

**Approaches NOT to take:** do not "design around" any §11 wall; do not add a
schema `default:` that lets an under-specified profile validate at a silent
privilege level; do not fold capability-profile/record expiry, the resolver
copy-step *mechanism* (only its alignment acceptance criteria are owned here,
§4.5), or the certifying-fallback flow into this spec.

## 10. Diagrams

### 10.1 Architecture / data-flow — the two axes and their one-directional edges

```
                    ┌──────────────────────────────────────────────┐
                    │  OPERATOR CONFIG (mutable)                    │
                    │  .llm-dev/routes.yaml                         │
   external dep ==> │  route.execution_risk {                      │
   (adopter file)   │    workspace_access, network_access,         │
                    │    shell_permissions, secret_path_access,    │
                    │    sandbox_policy }                           │
                    └───────────────┬──────────────────────────────┘
                                    │ validated by (Component C)
                                    v
                    ┌──────────────────────────────────────────────┐
                    │  VALIDATION (Component C), in order:          │
                    │  1. check-jsonschema vs route-profile.schema  │
                    │     additionalProperties:false  [structural,  │
                    │     fires FIRST; rejects unknown/tier keys]    │
                    │  2. verify-route-profile.py:                  │
                    │     validate_execution_risk  [semantic clamp] │
                    │     FORBIDDEN_KEYS   [§11.9 wall — backstop]   │
                    └───────────────┬──────────────────────────────┘
                                    │ resolver captures ONCE at resolution
                                    │ (copy MECHANISM = RP-3 slice; copy
                                    │  ALIGNMENT criteria owned here §4.5)
                                    v
                    ┌──────────────────────────────────────────────┐
                    │  RUN RECORD (write-once, immutable)           │
                    │  route_resolutions.execution_policy {         │
                    │    same 5 fields, byte-identical enums }      │
                    │  → hashed into route_resolution_sha256        │
                    │  NEVER re-read from YAML                       │
                    └──────────────────────────────────────────────┘

   §11.9 WALLS (both blocked, shown as //X):

   execution_risk / execution_policy  --//X-->  evidence_trust_tier
        (no code edge; blob has no tier key; schema additionalProperties:false
         rejects a tier key structurally-first; FORBIDDEN_KEYS is the backstop)

   evidence_trust_tier / capability_score  --//X-->  execution_risk
        (operator-set, least-privilege; clamp only TIGHTENS, never widens)

   external dependency (adopter YAML file) shown with ==> ; internal
   framework artifacts with plain boxes and | edges.
```

Every box (config block, route-profile schema, `validate_execution_risk`,
`FORBIDDEN_KEYS`, `execution_policy` run record) is named in prose (§4, §8).
The blocked cross-axis edges are the §11.9 walls. The adopter YAML file is the
sole external dependency, visually marked `==>`; all other nodes are internal.
The failure path (a forbidden key or an out-of-enum value being rejected) is the
`//X` edge plus the §6 negative fixtures; the happy path is the vertical
config → schema → run-record flow.

### 10.2 Sequence — config validation and the wall check (happy + failure paths)

```
Operator        verify-route-profile          route-profile.schema      FORBIDDEN_KEYS/clamp
   |                    |                             |                          |
   | edit routes.yaml   |                             |                          |
   | (execution_risk)   |                             |                          |
   |------------------->|                             |                          |
   |                    | structural validate ------->|                          |
   |                    |    all 5 fields present?     |                          |
   |                    |    enums in range?           |                          |
   |                    |<-- OK ----------------------|                          |
   |                    | scan_for_forbidden_state ------------------------------>|
   |                    |    any evidence/run-state key?                          |
   |                    |<------ none found (OK) -------------------------------- |
   |                    | validate_execution_risk (semantic clamp) ------------->|
   |                    |    advisory route w/ full-write / unrestricted?         |
   |                    |<------ conservative OK -------------------------------- |
   |<-- OK -------------|                             |                          |
   |                    |                             |                          |
   |  === FAILURE PATHS ===                           |                          |
   | evidence_trust_tier|                             |                          |
   | key present -----> | structural validate ------->|                          |
   |                    |<-- FAIL: additionalProperties (unknown key) -|          |  (§11.9 wall fires
   |<-- FAILED ---------|  [structural layer, FIRST; check-jsonschema aborts .sh] |   structurally-first;
   |                    |  (FORBIDDEN_KEYS backstop would catch it if schema      |   FORBIDDEN_KEYS is
   |                    |   were ever loosened — WF-2 unit-tests that directly)   |   the backstop)
   |                    |                             |                          |
   | advisory route +   |                             |                          |
   | full-write ------> | validate_execution_risk ----------------------------->|
   |                    |<------ FAIL: too broad for advisory ------------------ |  (clamp fires)
   |<-- FAILED ---------|                             |                          |
   |                    |                             |                          |
   | out-of-enum value  | structural validate ------->|                          |
   | ----------------->|<-- FAIL: not in enum --------|                          |  (schema fires)
   |<-- FAILED ---------|                             |                          |
```

Both the happy path (top) and three distinct failure paths are shown: the
forbidden-key wall (rejected by the structural `additionalProperties:false` layer
first — §6 WF-1; the `FORBIDDEN_KEYS` backstop is unit-tested directly by WF-2),
the semantic clamp (§6 semantic negative fixtures), and the structural enum
(§6 structural negative fixtures). In the happy path the Python
`scan_for_forbidden_state` and `validate_execution_risk` DO run, because the
structural layer passed; they only pre-empt each other in the failure ordering.
Every actor named here appears in prose (§4.3, §6, §8).

## 11. Contract enumeration checklist

Every §-level enum/field table above, with its implementation anchor. Anchors
point at ALREADY-SHIPPED surfaces (this spec adds none); where a value's
enforcement is deferred to the implementing slice it is marked `(deferred → §9
/ §6)`.

| Enum / field | Value(s) | Anchor kind | Anchor |
|---|---|---|---|
| `execution_risk.workspace_access` (§4.1) | `none`, `read-only`, `scoped-write`, `full-write` | schema-field | `manifest/route-profile.schema.yaml` `definitions.execution_risk.properties.workspace_access.enum` |
| `execution_risk.network_access` (§4.1) | `none`, `provider-egress`, `public-egress`, `unrestricted` | schema-field | same file, `.network_access.enum` |
| `execution_risk.shell_permissions` (§4.1) | `none`, `read-only`, `sandboxed`, `unrestricted` | schema-field | same file, `.shell_permissions.enum` |
| `execution_risk.secret_path_access` (§4.1) | `none`, `env-refs-only`, `secret-store-refs` | schema-field | same file, `.secret_path_access.enum` |
| `execution_risk.sandbox_policy` (§4.1) | `none`, `local-sandbox`, `external-cli-sandbox`, `host-default` | schema-field | same file, `.sandbox_policy.enum` |
| `execution_risk` required set (§4.1) | all five fields required, `additionalProperties: false` | schema-field | same file, `definitions.execution_risk.required` |
| `execution_policy` (run record) (§4.2) | same 5 fields, byte-identical enums, no tier key | schema-field | `manifest/run-state.schema.yaml` `route_resolutions … execution_policy` (frozen, L1 §4) |
| Structural validation (§4.3 Layer 1) | required / enum / `additionalProperties:false` FAILs | schema-field | `manifest/route-profile.schema.yaml` `definitions.route.properties.execution_risk` |
| Semantic clamp (§4.3 Layer 2) | advisory route ↛ `full-write` / `unrestricted` on 3 fields (`workspace_access`, `network_access`, `shell_permissions`); `secret_path_access` / `sandbox_policy` NOT clamped (OQ-4 / §8.4) | function | `scripts/verify-route-profile.py::validate_execution_risk` (3-of-5-field scope, verified) |
| Clamp-scope assertion (§6 / §8.4) | 3-of-5-field clamp scope pinned; two uncapped fields pass | test | (deferred → §6; slice ships scope-asserting fixture) |
| Clamp widening to 5 fields (§8.4 / §9) | `secret_path_access` / `sandbox_policy` clamp | deferred | (deferred → §9; later spec revision with verifier authority) |
| Forbidden-key wall Layer 1 — structural (§4.3 Layer 3 / §6 WF-1 / §8) | a tier/run-state/capability key at any object level → rejected by `additionalProperties: false` (fires FIRST) | schema-field | `manifest/route-profile.schema.yaml` `additionalProperties: false` on top level, `definitions.route`, `definitions.execution_risk` |
| Forbidden-key wall Layer 2 — backstop (§4.3 Layer 3 / §6 WF-2 / §8) | `evidence_trust_tier`, `route_resolution`, `run_event_log`, `capability_score`, `receipt(s)`, … caught IF schema loosened | function + constant | `scripts/verify-route-profile.py::scan_for_forbidden_state` over `FORBIDDEN_KEYS` |
| Validation order (§4.3 / §6 / §10.2) | structural (`check-jsonschema`) before Python semantic, `set -euo pipefail` aborts | cli-flag / script | `scripts/verify-route-profile.sh` (lines invoking `check-jsonschema` then `verify-route-profile.py`) |
| Template default (§4.1 normative req / §6) | advisory route → conservative least-privilege on all 5 fields | test | (deferred → §6; slice ships positive template-default fixture) |
| §8.1 walk rows (execution ↛ trust) | 5 fields, each blocked | test + schema-field | replayed by Board-C invariant check; anchored on the two schema files + `route_trust.py` (unchanged) |
| §8.2 walk rows (trust ↛ execution) | tier + capability, both blocked | test | replayed by Board-C invariant check; §6 wall fixtures |
| §6 structural negative fixtures | missing field / out-of-enum / unknown key | test | (deferred → §6; slice ships) |
| §6 semantic negative fixtures | advisory + broad privilege | test | (deferred → §6; slice ships) |
| §6 wall fixtures WF-1/WF-2/WF-3 | tier/run-state/capability key → structural FAIL (WF-1/WF-3) + `FORBIDDEN_KEYS` unit backstop (WF-2) | test | (deferred → §6; slice ships) |
| Copy-step alignment contract (§4.5 AC-CP-1..4) | config→record byte-alignment, one-shot/one-directional, tier-free, preimage-stable | acceptance-criteria (owned here) + deferred impl | criteria in §4.5; MECHANISM deferred → RP-3 slice (§2, §4.5) |
| Profile/record expiry/TTL (§2 Q10) | — | deferred | (deferred → RP-3 / S2 + Wave-2 T1 B.1; addendum §3 Q10, `capability-record-v1` — NOT the route profile) |

No enum value above lacks an anchor. Deferred items each link to §9, §6, §4.5, or
the Q10 owners.

## 12. Helper-divergence disclosure

**Scope of this disclosure.** The helper-divergence determination applies to the
IMPLEMENTING WAVE-3 SLICE's reuse of the already-shipped helpers, NOT to this
docs-only spec's own PR. This spec's PR wraps and consumes NO helper — it only
CREATEs one spec file and edits one register row (§4 docs-only note); it
describes the already-shipped `scripts/verify-route-profile.py` functions for
alignment, not for consumption. Under a strict reading of the Template-12 rule
(§12 required IFF this PR consumes a helper family), this section could be
skipped; it is included to record the determination explicitly and unambiguously
for the downstream slice.

Determination: the implementing slice reuses `validate_execution_risk`,
`scan_for_forbidden_state`, and `FORBIDDEN_KEYS` **as-is** (Extend by zero — no
divergence, no modification). No wrapper, no new module, and no `Extend`/`Diverge`
decision is introduced by that reuse. Because neither this spec nor the slice
wraps or modifies any helper, there is no divergence to disclose.

---

## A.5 — Self-review (author attestation)

- **No TBD/placeholder.** Confirmed — every section is filled; no `TODO`,
  `TBD`, `???`, or placeholder remains.
- **Implementable by an unfamiliar dev.** Confirmed — the field vocabulary,
  enums, required set, template-default requirement (§4.1, now normative on the
  slice), three validation layers, the config→snapshot alignment acceptance
  criteria (§4.5 AC-CP-1..4), and the fixture corpus (§6: template-default
  positive fixture; structural / semantic / clamp-scope / wall WF-1/WF-2/WF-3) are
  concrete; a mid-level engineer can ship the fixtures, the copy-step, and the
  spec-conformance note without follow-up. (Evidence: §4 + §4.5 + §6 name exact
  fields, exact acceptance criteria, and exact fixture cases.)
- **Both diagrams present + pass criteria.** Confirmed — §10.1 (architecture /
  data-flow; every box named in prose; external adopter file marked `==>`;
  §11.9 walls shown as `//X`; validation shown in true order — structural
  `additionalProperties:false` FIRST, then Python clamp + `FORBIDDEN_KEYS`
  backstop; copy-step annotated as MECHANISM=RP-3 / ALIGNMENT=§4.5) and §10.2
  (sequence; one happy path + three distinct failure paths, with the forbidden-key
  path correctly rejected by the structural layer first). Diagram/prose
  reconciled: every node appears in §4 / §4.5 / §6 / §8.
- **Every open question has a recommendation.** Confirmed — OQ-1/OQ-2/OQ-3/OQ-4
  each carry a recommendation and status. (OQ-4 surfaces the 3-of-5-field clamp
  coverage gap and recommends freezing the current scope with a §6 scope-asserting
  fixture; a reviewer with verifier authority may overturn toward widening.)
- **Every referenced file path exists (or is flagged CREATE).** Confirmed —
  `manifest/route-profile.schema.yaml`, `manifest/run-state.schema.yaml`,
  `manifest/capability-record.schema.yaml` (the W0-L3 `capability-record-v1` home
  that carries `expiry`, cited for the Q10 relabel), `scripts/verify-route-profile.py`,
  `scripts/verify-route-profile.sh` (the validation-order source of truth:
  `check-jsonschema` then Python), `scripts/_lib/route_trust.py`,
  `docs/v2/v2-addendum-1-post-wave-1.md`, `docs/v2/v2-proposal.md`, and
  `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` all read during
  authoring; this spec file itself is the sole CREATE. The §6 fixtures (positive
  template-default + negatives) are flagged as slice-authored (not asserted to
  exist); this docs-only PR ships none.
- **Honest risk assessment, defensible under adversarial review.** Confirmed —
  §8 states the walk (not the shape) is the load-bearing risk, and mitigates it
  with an enumerated, grep-able, replayable table rather than prose. §8.4 openly
  discloses that the shipped semantic clamp covers only 3 of the 5 execution-risk
  dimensions (`secret_path_access` / `sandbox_policy` are NOT clamped, verified
  against `scripts/verify-route-profile.py`), explains why that is a
  breadth-of-defaults limitation and NOT a §11.9 wall breach, and defers any
  widening to a later spec revision with verifier authority (OQ-4 / §9). The spec
  claims no schema/verifier change and its diff is exactly one new file plus one
  register-row edit.
- **Frontmatter deliverable-id ↔ register traceability.** Confirmed — frontmatter
  `id`/`deliverable_id` and the H1 are `v2-wave3-s3-execution-risk-spec`, the
  kickoff-assigned S3 deliverable id (matching the S1/S2 sibling convention
  `v2-wave3-s{n}-…-spec`, whose ids likewise differ from their descriptive
  filenames). The deferred-spec register keys the S3 row on the file PATH
  (`docs/v2/specs/v2-wave3-execution-risk-policy-schema-spec.md`), not on the
  deliverable id, so a consumer resolving the deliverable by its registered path
  opens this file regardless.
