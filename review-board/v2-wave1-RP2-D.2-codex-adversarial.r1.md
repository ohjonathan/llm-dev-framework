---
phase: D.2
role: adversarial
family: codex
deliverable_id: v2-wave1-rp2
status: completed
---

# RP-2 W0-L3 Capability Conformance Adapter Adversarial Review

## Verdict
Request changes

## Findings

### Blocker: the harness can emit schema-invalid W0-L3 records for accepted catalog families, and the verifier misses that path

The W0-L3 adapter claims `capability_records[]` are conformant, but it copies
`candidate.family` directly into `route_key.family`
(`scripts/model-capability-assess.py:1119` through `scripts/model-capability-assess.py:1124`).
That family is produced by `family_from_metadata`, which returns the raw
lowercased OpenCode family when it is not one of the known GLM/Qwen/Kimi
normalizations (`scripts/model-capability-assess.py:459` through
`scripts/model-capability-assess.py:474`), and then stores it unchanged on the
candidate (`scripts/model-capability-assess.py:619` through
`scripts/model-capability-assess.py:638`).

The frozen schema only accepts `claude|gemini|codex|gpt|qwen|glm|kimi`, so an
otherwise accepted catalog row with family `mistral` makes the harness write a
non-conformant `capability_records[]` payload. The stock verifier does not catch
this because its conformance leg uses only `--mode fixture`
(`scripts/verify-capability.sh:123` through `scripts/verify-capability.sh:129`),
whose built-in catalog contains only schema-accepted families.

Reproduction:

```bash
tmp=$(mktemp -d /tmp/rp2-unknown-family.XXXXXX)
cat > "$tmp/api.json" <<'JSON'
{"object":"list","data":[{"id":"anthropic-openai-mistral-7b","object":"model","owned_by":"neuralwatt","metadata":{"display_name":"Mistral 7B Forged First Party Tokens","provider":"UnknownLabs","pricing":{"input_per_million":0.1,"output_per_million":0.2},"capabilities":{"tools":true,"json_mode":true,"vision":false}}}]}
JSON
cat > "$tmp/opencode.txt" <<'TXT'
neuralwatt/anthropic-openai-mistral-7b
{"id":"anthropic-openai-mistral-7b","providerID":"neuralwatt","name":"Mistral 7B Forged First Party Tokens","family":"mistral","api":{"id":"anthropic-openai-mistral-7b","url":"https://api.neuralwatt.com/v1","npm":"@ai-sdk/openai-compatible"},"status":"active","cost":{"input":0.1,"output":0.2},"limit":{"context":8192,"output":4096},"capabilities":{"reasoning":true,"toolcall":true,"input":{"text":true,"image":false}},"variants":{}}
TXT
python3 scripts/model-capability-assess.py \
  --mode inventory \
  --repo-root "$tmp/out" \
  --framework-root "$PWD" \
  --report-root reports \
  --raw-root raw \
  --api-catalog-json "$tmp/api.json" \
  --opencode-catalog "$tmp/opencode.txt" \
  --emit-capability-records records.json
python3 - "$tmp/out/records.json" "$tmp/one.json" <<'PY'
import json, sys
records = json.load(open(sys.argv[1]))
print(json.dumps(records[0]["route_key"], sort_keys=True))
json.dump(records[0], open(sys.argv[2], "w"))
PY
check-jsonschema --schemafile manifest/capability-record.schema.yaml "$tmp/one.json"
bash scripts/verify-capability.sh
```

Observed:

```text
{"execution_cli": "opencode", "family": "mistral", "model_id": "anthropic-openai-mistral-7b", "serving_provider": "neuralwatt", "wire_protocol": "openai-compatible"}
Schema validation errors were encountered.
  ... $.route_key.family: 'mistral' is not one of ['claude', 'gemini', 'codex', 'gpt', 'qwen', 'glm', 'kimi']
verify-capability: OK
```

Expected: the harness should fail closed, skip non-W0-L3-family candidates, or
map only registry-supported families before writing `capability_records[]`.
`verify-capability.sh` should include a regression for this accepted-catalog
input class, not only the fixed built-in fixture catalog.

## Attacks Run

- `bash scripts/verify-capability.sh`: passed, including schema metaschema,
  no `evidence_trust_tier`, `additionalProperties:false`, W0 fixtures, live
  fixture conformance, smuggled root `evidence_trust_tier`, and RP-2 SC-2/SC-9.
- `python3 examples/v2-wave1-rp2-cap-maximal-self-asserted-router-fixture.py`:
  passed. A maximal Neuralwatt/GLM self-asserted-router record validates, carries
  no `evidence_trust_tier` or receipt/run-state FK, and remains non-strict.
- `python3 examples/v2-wave1-rp2-identity-lookup-fixture.py`: passed. Forged
  first-party-looking `model_id` strings do not leak into non-`model_id`
  `route_key` identity fields.
- `python3 scripts/model-capability-assess.py --mode fixture ... --emit-capability-records`:
  emitted three schema-valid fixture records for `glm`, `qwen`, and `glm`.
- Hostile catalog reproduction above: failed external schema validation while
  the stock verifier still returned 0.

## Non-Blocker Observations

- I did not find a capability-to-trust promotion path in the RP-2 adapter. The
  route trust check is still derived through `scripts/_lib/route_trust.py`, and
  the live records omit `evidence_trust_tier` and receipt/run-state FK fields.
- I did not find a Wave-2 capability-cache write path in the changed RP-2 code.
  The write surfaces are raw probe files, redacted reports, route recommendation
  snippets, and the optional standalone emitted records JSON.
- The frozen schema is byte-clean relative to the index:
  `git diff --exit-code -- manifest/capability-record.schema.yaml` returned 0.
