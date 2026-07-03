# D.2 code — G1 delta re-review (round 2) — v2-wave2-rp4 (at-rest redaction exemption)

You are the **codex adversarial** D.2 reviewer. Author family = anthropic (EXCLUDED).

This is a **DELTA** re-review of ONE merge-gating fix (G1) added on top of the already-approved
RP-4 (Wave 2 / T2) slice — NOT a fresh review of the whole slice. G1 adds a hash-pinned,
AT-REST-ONLY redaction exemption so verify-family-dispatch's committed-artifact RE-SCAN stops
tripping on illustrative fake secrets baked into 9 historical GLM review-prose / stderr sidecars
that validated clean BEFORE T2 hardened the scanner (runbook §8 "existing receipts validate
unchanged" / §11 grandfathering). Review ONLY the G1 delta below. Attack the code AS WRITTEN —
find a correctness or security hole that would let a NEW secret slip through.

FILES UNDER REVIEW (the G1 delta only — inspect the diff vs the parent commit; you MAY run git):
- `scripts/_lib/route_redaction.py`: NEW `load_at_rest_exemptions(bundle_root)` +
  `scan_committed_artifact(path, content, label, bundle_root)` (and the tiny stdlib registry
  parser). `scan_text_for_secrets` is BYTE-UNCHANGED.
- `scripts/verify-family-dispatch.sh`: the two committed-file re-scan sites (the artifact `.md`
  re-scan; the prompt/stdin/raw_output/stderr sidecar loop) now call `scan_committed_artifact`
  with the repo-relative path + `bundle_root=repo_root`. `validate_record_redaction` and every
  other scan are unchanged.
- `manifest/redaction-at-rest-exemptions.yaml`: NEW registry of 9 `{path, sha256, reason}` entries
  pinning EXACTLY the historical GLM files the hardened scanner newly flagged (eh-1 + v2-wave1-RP4
  B.1 / D.2 / D.5).
- `examples/v2-wave2-rp4-at-rest-exemption-fixture.py`: NEW negative fixtures.
- `scripts/verify-all.sh`: the 11 Wave-2 fixtures registered.

ADVERSARIAL CHECKLIST (try to break each — a hole here is a SECURITY REGRESSION):
1. **AT-REST-ONLY containment:** confirm `scan_committed_artifact` is the ONLY consumer of the
   registry, called ONLY from verify-family-dispatch's committed-file re-scan sites. Confirm the
   capture-time path (`dispatch-family-review.sh`) and the persist path
   (`run_state_store.scan_json_blob`, `capability_cache`) call `scan_text_for_secrets` directly and
   NEVER reach the registry. Find any path where a NEW secret in fresh dispatch output or a cache /
   run-state blob could be exempted.
2. **Void-on-edit:** the key is `(path, sha256-of-content)`. Any byte change ⇒ different sha ⇒ miss
   ⇒ full scan. Find a way an edited exempted file still gets grandfathered (hash computed over the
   wrong bytes, normalization before hashing, encoding mismatch, etc.).
3. **Exactly the 9 pinned files, nothing more:** confirm the match is an exact `(path, sha)`
   equality — no glob, no prefix / substring path match, no sha-only or path-only fallback. Could an
   attacker add a real secret to a NEW file (or a new path) and get it exempted? (Expected: no —
   path AND content-hash pinned.)
4. **`scan_text_for_secrets` byte-unchanged:** confirm capture-time / persist detection is NOT
   weakened by the delta (the def body is identical vs the parent).
5. **Fixtures prove the properties:** the negative fixtures actually demonstrate (a) identical
   content at a NON-exempt path still FLAGS; (b) an exempt path with EDITED content (different sha)
   FLAGS; (c) the capture-time path ignores the registry. Find a property asserted in prose but not
   actually exercised.
6. **Restores §8 / §11 without restamping:** the fix re-greens "existing receipts validate
   unchanged" WITHOUT editing any historical receipt (the registry pins them READ-ONLY by hash).
   Confirm no receipt bytes changed.

KNOWN + intended (NOT blockers — do not raise): the 9 exempted files are historical GLM sidecars
with ILLUSTRATIVE fake secrets that pre-date the hardened scanner; grandfathering them read-only is
the deliberate §11 remedy. A missing registry file is tolerated (returns no exemptions) BY DESIGN.
`route_trust.py` / `run_state_store.py` remain byte-unchanged.

You MAY inspect files / run git. Emit a verdict-shaped artifact: YAML frontmatter (`phase: D.2`,
`role: adversarial`, `family: codex`, `deliverable_id: v2-wave2-rp4`, `status: completed`), H1 title,
a findings table (id, location file:line, severity, authority), then a `## Verdict` heading whose
first non-blank line is exactly `Approve` (the G1 delta is correct; the exemption is at-rest-only,
void-on-edit, exactly-pinned, and does not weaken capture-time detection) or `Request changes` (a
GENUINE new correctness/security blocker — id + file:line + authority + required action).
