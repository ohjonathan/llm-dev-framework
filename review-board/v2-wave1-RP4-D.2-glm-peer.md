---
phase: D.2
role: peer
family: glm
deliverable_id: v2-wave1-rp4
status: completed
---

# RP-4 Route-Profile Secret Hygiene Review (peer)

## Verdict
Request changes

## Finding

The design is coherent and the implementation quality is high, but one concrete
fail-open gap in a non-exotic shape must close before the profile-hygiene half
can be declared complete "without follow-up."

`scan_route_profile` Pass 1 (the profile secret-key literal scan) does not start
a key match after a leading `#` YAML-comment marker with NO following space.
`PROFILE_KV_RE`'s leading boundary is `(?:^|[\s,{[]])`: at start of line `^`
matches (zero-width) but then immediately requires a quote or an
`[A-Za-z_]` key-start char, and `#` is neither; elsewhere a `#` is not in the
boundary set, so `#api_key:` inside a comment is never parsed as a
`key:value` pair. A low-entropy raw literal there is then also missed by Pass 2
(`scan_text_for_secrets`), which only catches token shapes (`sk-`, `ghp_`, …)
and high-entropy blobs.

This re-opens exactly the gap Pass 1 was built to close: `fail-api-key-literal.yaml`
exists precisely to prove a short/low-entropy literal keyed by `api_key` (too
low-entropy for the shape scanners) fail-closes. The no-space comment form lets
that same low-entropy literal pass — and `#api_key:` (no space) is ordinary
YAML comment syntax, not an exotic attack. The scanner docstring claims
"smuggled credentials are caught even in YAML comments"; the no-space form
falsifies that claim.

Code refs: [route_redaction.py:201](/Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py:201) (`PROFILE_KV_RE` boundary), [route_redaction.py:1537](/Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py:1537) (scan loop), [route_redaction.py:1482](/Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py:1482) (docstring comment-coverage claim).

Repro:

```bash
tmp="$(mktemp)"; trap 'rm -f "$tmp"' EXIT
printf '%s\n' '#api_key: abcd1234efgh5678' > "$tmp"
bash scripts/verify-route-profile-hygiene.sh "$tmp"; echo "exit=$?"
```

Observed:

```text
verify-route-profile-hygiene: hygiene OK (.../tmp.XXX)
exit=0
```

Expected: exit `1` with a `secret-bearing key 'api_key' ... raw literal value`
diagnostic, same as the spaced `# api_key: abcd1234efgh5678` form (which IS
flagged). Same bypass for `#"api_key":`, `#'api_key':`, `#api-key:`, `#api.key:`
(any no-space comment-prefixed secret key).

Scope of the gap: **low-entropy literals on secret-bearing keys in no-space
comments only.** High-entropy / `sk-`-shaped secrets in the same position ARE
caught (by Pass 2), so this is a narrow re-opening of the literal-class, not a
wholesale comment bypass. Fix is localized and in-class: extend the key-token
leading boundary to tolerate a `#`-comment run (e.g. `#` + optional
whitespace) before the key, or strip a leading comment marker per line —
consistent with the r3 scan-all discipline and the existing
comment-trimming helper at [route_redaction.py:1566](/Users/jonathanoh/Developer/workspaces/wt-rp4-hygiene/scripts/_lib/route_redaction.py:1566).

## Design assessment

- **Flag-vs-allow boundary is coherent.** Flag: profile-shaped secret keys
  (`api_key`, `bearer`, `token`, …) carrying raw literals; secret-bearing URLs
  (userinfo + query params `api_key`/`token`/`signature`/…); the token shapes
  and high-entropy blobs. Allow: env-refs (`{env:NAME}` / `$ENV{NAME}` /
  `${NAME}` / `$NAME`), redaction markers, credential-free public `https` URLs,
  model ids, secret-store URI refs, long nested repo paths, bare git SHAs
  (inherited #108). The env-ref allowance correctly requires an UPPERCASE name
  (`[A-Z][A-Z0-9_]*`), which agrees with the frozen schema's
  `credential_refs.env.name` pattern (`^[A-Z][A-Z0-9_]*$`) — `{env:api_key}` is
  correctly rejected (fail-closed).
- **The regex/normalizer lock-step is sound.** `PROFILE_KEY_NORMALIZE_SEPARATORS`
  / `PROFILE_KEY_TOKEN_CHARS` are the single source of truth for both the key
  capture and `_is_profile_secret_key`'s normalization domain, so the r2 class
  of hyphenated/dotted-alias bypasses (`api-key`, `api.key`) closes by
  construction rather than by enumeration. Good class-fix discipline.
- **The r3 scan-all loop is correct and terminates.** Cursor advances past each
  pair's KEY (not its value) with a `max(…, match.start()+1)` guard, so a
  shadowed `api_key:` inside a prior pair's value is re-parsed; `https:`/`env:`
  re-parses are harmless (neither is a secret key). Verified: line-shadowing in
  inline comments, comment-only lines, and flow mappings all fail-closed.
- **Fail-closed by default for ambiguous shapes.** Block/folded scalar
  indicators on a secret key (`api_key: |`, `api_key: >-`) are flagged (the
  indicator is not a credential ref); an empty `api_key:` (null value) is
  correctly clean. Unknown `mode` falls through to strict, never downgrades.
- **Additive layering is clean.** `scan_route_profile` is a new entry point that
  delegates Pass 2 to the merged #108 `scan_text_for_secrets`; the #108 wall is
  intact (`model-routing-redaction-fixture.py` passes). Pure additions in the
  RP-4 diff (`scripts/_lib/route_redaction.py` +298).

## Verification

Passed the official suite:

```text
python3 examples/route-profile-hygiene-fixture.py      -> OK (all 13 fixtures + 30 unit cases)
python3 examples/model-routing-redaction-fixture.py     -> OK (#108 regression)
```

Verifier exit codes confirmed: exit 1 on all 9 `fail-*` fixtures, exit 0 on all
4 `pass-*` fixtures. Verifier messaging is actionable — the key-literal
diagnostic names the key, line number, and remediation (`use an env-ref … or
secret-store reference`); the inherited URL diagnostic omits a line number
(whole-text scan) but is acceptable for Wave 1 and the worst offenders (key
literals) carry line numbers.

Edge probes (all coherent / fail-closed): `api_key: |` -> flag; `api_key: >-`
-> flag; `api_key:` (null) -> clean; `api_key: {env:api_key}` (lowercase) ->
flag; `api_key: {env:NAME}` -> clean; `api_key: sk-… # note` -> flag.

## Scope boundary

Clean. `scan_route_profile` and the verifier both explicitly document
PROFILE-ONLY and defer capability-cache / run-state hygiene (RP-2 + C1) to
Wave 2. `scripts/_lib/route_trust.py` is unchanged in the `origin/main..HEAD`
diff (RP-4 commits do not touch it); `manifest/route-profile.schema.yaml` is
frozen (no diff vs `origin/main`). No cache/run-state hygiene paths were added
to the RP-4 verifier or scanner.

## Disposition

Approve the design; request one localized, in-class fix to close the no-space
comment (`#api_key:`) low-entropy-literal bypass before declaring the
profile-hygiene half complete. This concurs with the independent
`v2-wave1-RP4-D.2-codex-adversarial` finding on the same shape; no other
follow-up is required.
