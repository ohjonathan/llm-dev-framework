---
phase: D.5
role: verifier
family: claude
deliverable_id: model-routing-glm-neuralwatt-opencode-dogfood
status: completed
evidence_labels_used:
  - static-inspection
---

# S4 GLM Neuralwatt OpenCode Dogfood D.5 Claude Verifier

## Verdict

Concur

I concur with the two D.2 Approve verdicts on a recommendation-only basis. The
one contract property I can confirm at first hand from the seat-permitted packet
— the recommendation-only / `strict_p3_certified: false` governance boundary —
is present and internally consistent in the dispatch intent. The remaining
enforcement claims (GLM lineage, slash-laundering rejection, Neuralwatt
serving-provider boundary, OpenCode tooling fencing, redaction, failure classes,
live-probe skip) are consolidated from the D.2 Claude peer's static inspection
and are not independently re-derived by this seat, because the implementation
source files are not inside the brief + intent + D.2 packet this seat was scoped
to. Those carry forward as residual verification risk, consistent with the
Gemini adversarial seat's recorded constraints. No blocking findings; one
inherited LOW (non-exploitable, deferrable).

## Seat scope and evidence discipline

- Evidence label: `static-inspection` only.
- Sources actually read by this seat: the review brief, the dispatch intent
  (`...dispatch-intent.yaml`), the D.2 Claude peer artifact, and the D.2 Gemini
  adversarial artifact.
- Hard limit honored: no shell, no validation commands, no fixtures, no probes
  executed; no higher-cap evidence is claimed.
- The implementation files named in the brief §Files To Inspect
  (`scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`,
  `scripts/_lib/route_redaction.py`,
  `examples/model-routing-opencode-fixture.py`,
  `examples/model-routing-neuralwatt-opencode-live-probe.py`, the route
  descriptor YAML, and `manifest/deliverable-manifest.schema.yaml`) are **not
  part of the packet handed to this seat**. Per instruction, I record their
  enforcement as consolidated (second-hand) evidence plus residual risk rather
  than claiming I verified the source directly. Where the D.2 Claude peer cites
  specific line numbers, those citations originate from the peer's inspection,
  not from re-derivation by this seat.

## Cross-seat consolidation

| D.2 seat | Family | Verdict | Inspection depth | Net |
|---|---|---|---|---|
| Peer | claude | Approve (1 LOW, non-blocking) | Reports line-cited static inspection of dispatcher, verifier, redaction lib, fixture, live probe, schema, route YAML, docs | Strongest evidence in packet |
| Adversarial | gemini | Approve | Explicitly **could not** inspect implementation scripts/fixtures/schema; produced attack notes + residual risks | Approval is governance-level only |

The two seats agree on the verdict and on governance posture. They diverge on
inspection depth: the Claude peer asserts it read the implementation and reports
PASS on every focus area with line citations; the Gemini seat explicitly
recorded that seat constraints blocked implementation inspection and logged the
script/redaction/probe/schema layers as residual risk. The two are not in
conflict — the Gemini residuals are precisely the surfaces the Claude peer
claims to have covered. This verifier cannot adjudicate that gap from the packet
alone, so the Claude peer's enforcement findings are carried as
unrefuted-but-not-reproduced.

## Contract-property verification

Legend — **Confirmed (packet)**: directly checkable in a source this seat read.
**Consolidated (D.2 peer)**: asserted with line citations by the Claude peer;
not re-derived by this seat. **Residual**: source not in this seat's packet;
risk recorded.

### 1. GLM lineage enforcement — Consolidated (D.2 peer) / Residual
Peer reports `same_family_model("glm", m)` requires a slash-free `glm` / `glm-*`
token and re-checks every model-bearing field (intent, result, fallback,
provenance, `opencode_model_ref` segment, `provider_config_redacted.model_ref`)
on both dispatcher and verifier sides, with fixture FAIL cases for non-GLM
leakage. Not re-derived by this seat; source not in packet → residual.

### 2. Slash / inverse-slash laundering rejection — Consolidated (D.2 peer) / Residual
Peer reports both `neuralwatt/glm-5.2/qwen3` and `neuralwatt/qwen3/glm-5.2` fail
because the GLM check forbids any `/` in the model segment, pinned at intent,
result, and wrapper layers. The GLM-vs-Qwen asymmetry rationale (Qwen's
legitimate HF-style slash id needs per-segment validation) is plausible and
internally coherent. Gemini independently flags this as a primary attack vector,
reinforcing that it must hold. Not re-derived → residual.

### 3. Neuralwatt as serving-provider metadata (not family/provider) — Consolidated (D.2 peer) / Residual
Peer reports `family: neuralwatt` rejected at dispatcher allowlist and at both
`intent.family`/`result.family` in the verifier, with the GLM-Neuralwatt route
locked all-or-nothing (`serving_provider`==`provider_id`==neuralwatt plus the two
env handles and `endpoint_origin_label`), preserving the separate S3
GLM-through-`zai` path. Not re-derived → residual.

### 4. Provider / cardinality drift — Consolidated (D.2 peer) / Residual
Peer reports `execution_provider == family` is the load-bearing guard, blocking
`execution_provider: neuralwatt|zai`, fixture-pinned for GLM-Neuralwatt, Qwen,
and base. Gemini lists serving-provider cardinality inflation as an attack note;
peer's guard is the claimed mitigation. Not re-derived → residual.

### 5. OpenCode tooling boundary — Consolidated (D.2 peer) / Residual
Peer reports `family: opencode` rejected at dispatcher and verifier; OpenCode
admitted only as `execution_cli: opencode` under a real family behind the
`glm:opencode`/`qwen:opencode` substrate allowlist; schema blocks top-level
`agy`/`opencode` capability-family keys while permitting
`cli_capability_matrix.glm.execution_clis.opencode`. Not re-derived → residual.

### 6. Redaction / fail-closed — Consolidated (D.2 peer) / Residual
Peer reports `NEURALWATT_API_KEY`/`NEURALWATT_BASE_URL` in `SECRET_NAME_EXACT`,
endpoint origins hashed + coarse-labelled, mandatory endpoint audit metadata, and
all four off-record surfaces (artifact, prompt, raw_output, stderr) independently
scanned, with fixtures for keys, bearer tokens, secret URLs, raw endpoint, and
the four-surface leak. Gemini logs redaction regex/logic as residual risk
(uninspected). Not re-derived → residual.

### 7. Failure classes — Consolidated (D.2 peer) / Residual
Peer reports `opencode_dispatch_failure_class` as a closed seven-value enum that
is state-bound (required+in-enum on `failed`; forbidden on `completed` /
non-terminal), fixture-pinned including end-to-end stub runs for all seven
classes across GLM-Neuralwatt and Qwen. Not re-derived → residual.

### 8. Live-probe skip behavior — Consolidated (D.2 peer) / Residual
Peer reports the probe returns `0` with a `SKIP` message on missing
`NEURALWATT_BASE_URL`/`NEURALWATT_API_KEY` (keeping `verify-all` green), defaults
to GLM `glm-5.2`, switches to Qwen only via explicit
`NEURALWATT_PROBE_FAMILY=qwen`, records no secrets, validates only
`completed`/`failed` receipt shape, and never asserts strict-P3. A *classified*
live failure returning rc=1 is characterized as a probe-health signal, not a
trust claim — a reading consistent with the brief. This seat did not execute the
probe. Not re-derived → residual.

### 9. Recommendation-only governance, `strict_p3_certified: false` — Confirmed (packet)
Directly verifiable in the dispatch intent this seat read:
- `strict_p3_claim: false` (line 6)
- `review_board_classification.strict_p3_capable_evidence: false` (line 9)
- `review_board_classification.strict_p3_certified: false` (line 10)
- `review_board_classification.merge_authority: recommendation_only` (line 11)
- `review_board_classification.mode: executable_allowlist_followup_review` (line 8)
- rationale: the route "remains self-asserted-router evidence and is not
  strict-P3 eligible" (line 12)
All three D.2 dispatches carry `evidence_cap: static-inspection`, and the board
is a claude + gemini (2-family, provider-limited) panel — consistent with a
package that certifies `strict_p3_certified: false`. Both D.2 seats independently
affirm this boundary. **Confirmed: the package is recommendation-only and does
not promote strict-P3.**

## Consolidated challenge ledger

Results reflect packet evidence: **Confirmed** = checkable in a source this seat
read; otherwise the result is the D.2 Claude peer's reported outcome, carried as
consolidated/residual (not re-derived by this seat).

| Challenge (brief §Required Challenges) | Packet result |
|---|---|
| Forged `family: opencode` / `family: neuralwatt` / `expected_provider: neuralwatt` | Peer: rejected at dispatcher + verifier (consolidated/residual) |
| Route tuple missing serving-provider / provider-id / endpoint / env metadata | Peer: rejected (all-or-nothing predicate; endpoint audit mandatory) (consolidated/residual) |
| Provider/cardinality drift from serving_provider / provider_id / execution_provider | Peer: rejected (`execution_provider == family`) (consolidated/residual) |
| Non-GLM model leakage in intent/result/fallback/provenance | Peer: rejected across model-bearing fields (consolidated/residual) |
| Slash + inverse slash laundering in `opencode_model_ref` | Peer: rejected (GLM segment forbids `/`) (consolidated/residual) |
| Provider-prefix mismatch (`opencode_provider_id` vs `opencode_model_ref`) | Peer: rejected (consolidated/residual) |
| Trust-tier forgery (`first-party-native` / missing `self-asserted-router`) | Peer: rejected; governance disclaimer **Confirmed (packet)** |
| Endpoint / secret / stderr / raw / prompt / config / artifact leaks | Peer: rejected (consolidated/residual; Gemini logged as residual) |
| OpenCode failure rows with missing / invalid / state-inconsistent classes | Peer: rejected (closed, state-bound enum) (consolidated/residual) |
| Live probe failing hard / printing secrets / accepting malformed receipts | Peer: skips cleanly; no secrets; shape-validated (consolidated/residual) |
| Schema drift treating OpenCode/Neuralwatt/serving-provider as family evidence | Peer: OpenCode fenced in schema; Neuralwatt fenced at runtime (LOW; consolidated/residual) |
| Accidental strict-P3 promotion / `strict_p3_certified: true` | **Confirmed (packet)**: not present; advisory boundary intact |

## Inherited observation (LOW — non-blocking, hardening only)

The D.2 Claude peer's LOW note: the schema's
`cli_capability_matrix.propertyNames.not.enum` fences `agy` and `opencode` as
top-level capability-family keys but not `neuralwatt`. Peer assesses it
non-exploitable because cardinality is sourced from `family` /
`execution_provider`, both of which hard-reject `neuralwatt` at runtime, making
any such entry inert dead config. This seat cannot re-verify the schema text
(source not in packet), but the exploitability reasoning is coherent and I concur
it is non-blocking, deferrable defense-in-depth. A future slice may extend the
enum to `["agy","opencode","neuralwatt"]` for symmetry.

## Residual verification risk (this seat)

Because the implementation source is outside the packet handed to this seat, the
following remain second-hand and not reproduced here — the same surfaces the
Gemini adversarial seat logged as residual:

1. Dispatcher/verifier enforcement logic
   (`dispatch-family-review.sh`, `verify-family-dispatch.sh`) — GLM lineage,
   allowlist rejection of `opencode`/`neuralwatt` families, the all-or-nothing
   Neuralwatt tuple, the `execution_provider` cardinality guard, slash-laundering
   rejection, and failure-class state binding.
2. Redaction logic (`route_redaction.py`) — secret-name and four-surface scan
   coverage.
3. Live-probe skip-on-missing-env, secret hygiene, and receipt-shape validation
   (`model-routing-neuralwatt-opencode-live-probe.py`).
4. Schema fencing (`deliverable-manifest.schema.yaml`), including the unfenced
   `neuralwatt` capability key.

These do not change the verdict: the governance boundary — the property a
recommendation-only board package must guarantee — is confirmed in the packet,
and both D.2 seats approve. A strict-P3 certification (which this package
explicitly disclaims) would require first-hand reproduction of items 1–4.

## Consolidation outcome

Both D.2 seats returned Approve. The Claude peer review is thorough and its
findings are internally coherent and unrefuted within the packet; the Gemini
adversarial seat was execution-constrained and left the implementation,
redaction, live-probe, and schema surfaces as explicit residual risks. This
verifier seat is held to static inspection of the brief + intent + D.2 artifacts
only and therefore consolidates rather than re-derives the enforcement claims,
while directly confirming the recommendation-only / `strict_p3_certified: false`
governance boundary from the dispatch intent. I concur: approve for the
recommendation-only board package; the single LOW schema-symmetry note is
non-exploitable and deferrable; first-hand reproduction of the four residual
surfaces is the gate any future strict-P3 promotion would have to clear.
