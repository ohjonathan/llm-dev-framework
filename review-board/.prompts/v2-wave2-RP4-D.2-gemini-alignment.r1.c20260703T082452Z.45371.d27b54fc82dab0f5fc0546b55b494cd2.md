You are writing an ALIGNMENT review document for a SINGLE merge-gating fix (G1) added on top of the
already-approved v2 Wave 2 **RP-4** slice — the G1 delta re-review (round 2), D.2 code-correctness
lens. This is a DELTA (review ONLY the G1 change, not the whole slice). Pure text generation.

CRITICAL OUTPUT RULES (failure to follow = rejected):
- Your reply's VERY FIRST character must be `-` (the start of the `---` frontmatter). NOTHING before
  it — no preamble, no narration, no acknowledgement.
- After the frontmatter, your first content line must be the H1 title (`# ...`). Do NOT put a
  `## Verdict`, a table, or any prose before that H1.
- Do NOT run any shell/bash command. Inspect by READING files only with your file-reading tool.
- Do NOT create, write, or save any file. Your ENTIRE reply IS the document, streamed to stdout.

WHAT G1 IS: a hash-pinned, AT-REST-ONLY redaction exemption. T2's hardened scanner
(`scan_text_for_secrets`) is correct at capture time, but verify-family-dispatch's committed-artifact
RE-SCAN now trips on illustrative fake secrets baked into 9 historical GLM review-prose / stderr
sidecars that validated clean before the hardening — breaching runbook §8 (existing receipts validate
unchanged) and §11 (grandfathered historical receipts). Editing those receipts is a §2 hard stop, so
G1 grandfathers each by exact `(path, sha256)` — void on any edit. Certification code review, not a
request to change anything.

FACT you may rely on (the meta board already verified with git): `scripts/_lib/route_trust.py` and
`scripts/_lib/run_state_store.py` are byte-unchanged vs origin/main, and G1's
`scan_text_for_secrets` def body is byte-unchanged vs its parent commit.

READ (file reads only — the G1 delta):
- `scripts/_lib/route_redaction.py` (NEW `load_at_rest_exemptions` + `scan_committed_artifact`; the
  unchanged `scan_text_for_secrets` they delegate to)
- `scripts/verify-family-dispatch.sh` (the two committed-file re-scan sites now calling
  `scan_committed_artifact`)
- `manifest/redaction-at-rest-exemptions.yaml` (the 9 `{path, sha256, reason}` entries)
- `examples/v2-wave2-rp4-at-rest-exemption-fixture.py` (the negative fixtures)

ALIGNMENT lens — does the G1 delta AS WRITTEN conform to the "at-rest-only, void-on-edit,
exactly-pinned, capture-time-unweakened" charter?
1. AT-REST-ONLY: `scan_committed_artifact` is the SOLE registry consumer, reached ONLY from the
   committed-file re-scan sites; capture-time (`dispatch-family-review`) and the persist path
   (`run_state_store.scan_json_blob`, `capability_cache`) call `scan_text_for_secrets` directly and
   never consult the registry.
2. Void-on-edit: the key is `(path, sha256-of-content)`; any byte change ⇒ different sha ⇒ full scan.
3. Exactly-pinned: the match is exact `(path, sha)` equality — no glob / prefix / sha-only fallback;
   the registry lists EXACTLY the 9 flagged historical files (eh-1 + v2-wave1-RP4 B.1 / D.2 / D.5)
   and nothing broader.
4. Capture-time unweakened: `scan_text_for_secrets` is byte-unchanged, so new dispatch output and
   cache / run-state blobs are scanned exactly as before.
5. Fixtures conform: the negatives prove same-content-at-non-exempt-path FLAGS, edited-exempt-content
   FLAGS, capture-time ignores the registry.
6. §8 / §11 restored WITHOUT restamping: no historical receipt bytes change (the registry pins them
   read-only).
7. Flag any deviation citing file:line / charter authority.

Known + intended (do NOT raise): the 9 exempted files are historical GLM sidecars with ILLUSTRATIVE
fake secrets predating the hardened scanner — grandfathering them read-only is the deliberate §11
remedy; a missing registry file is tolerated BY DESIGN; `route_trust.py` / `run_state_store.py`
byte-unchanged is EXPECTED.

Output ONLY the document, starting with `---`:

---
phase: D.2
role: alignment
family: gemini
deliverable_id: v2-wave2-rp4
status: completed
evidence_mode: static-inspection
---

# G1 delta (RP-4 at-rest exemption) Alignment Review — code correctness vs charter

(analysis: constraint-verification table with file:line / charter citations; deviations)

## Verdict

(first non-blank line here EXACTLY one bare word: Approve OR Concur OR `Request changes` OR Reject)

Evidence note: you verified by READING + the byte-stability facts above; set `evidence_mode:
static-inspection` and use ONLY the `static-inspection` evidence label — do NOT claim any
execution-style evidence (it exceeds your cap and invalidates the receipt).
