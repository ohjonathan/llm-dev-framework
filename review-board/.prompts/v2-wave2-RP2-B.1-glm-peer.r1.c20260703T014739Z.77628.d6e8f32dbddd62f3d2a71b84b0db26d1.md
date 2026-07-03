# B.1 Design Review (peer) — v2-wave2-rp2 (V2-RP-2 capability-cache write-path)

You are the **glm peer** B.1 reviewer. Author family = anthropic (EXCLUDED). Minimal tool use: READ
the files, then emit your verdict to stdout.

OUTPUT DISCIPLINE (failure = rejected):
- Your FIRST output character MUST be `-` (start of the YAML frontmatter). NO prose preamble, NO
  acknowledgement, NO ``` code fence anywhere.
- Emit the verdict to STDOUT. Write NO file.
- Do NOT echo long filenames in shell; do NOT paste any git SHA, sha256 hash, full fixture
  path/filename, or any other unbroken token ≥40 chars. Report qualitatively. Keep prose normal-width.
- Minimal tool use: READ the files, then emit the verdict.

This is a **B.1 design review** (not a line audit — that is D.2) of the V2-RP-2 durable
capability-cache WRITE PATH + READ-BACK: a new append-only, content-addressed store of W0-L3 record
BODIES behind the shipped W0-L3 adapter. Assess whether the DESIGN soundly realizes the intent. The
frozen `manifest/capability-record.schema.yaml` is byte-unchanged — do NOT propose edits to it.

READ:
- `review-board/v2-wave2-RP2-B.1-design.md` (the design note; §4 records the Q10 expiry decision
  verbatim).
- `scripts/_lib/capability_cache.py` (the module the design describes).
- `docs/v2/specs/v2-wave0-l3-capability-record-contract-spec.md` (frozen W0-L3 record + §3 hard wall).
- `scripts/_lib/run_state_store.py` (the C1 store — the canonicalization + key-skeleton discipline the
  cache mirrors).

PEER lens — design quality + completeness against the Board-D charter:
1. The cache NEVER becomes evidence and NEVER promotes trust — no receipt-inventory path, no
   `evidence_trust_tier` WRITE.
2. SC-2 re-asserted on the DURABLE cache: write-time firewall rejects a forbidden tier / strict-P3 key
   (skeleton-normalized) AND a raw secret, fail-closed, before persist.
3. Identity looked-up not parsed (SC-9): typed 5-tuple taken as given; `model_id` never split.
4. No raw secrets in the cache.
5. Content-address mirrors the C1 store's canonicalization discipline.

FOUR B.1 adjudication points (design note §5) — these are surfaced HONESTLY, not defects; ratify or
push back: file-store vs SQLite; whole-body hash vs C1's allowlist preimage; self-derived fingerprint;
captured_at/expiry provenance. Plus the Q10 read-time-expiry decision (§4: miss iff `now >= expiry` OR
fingerprint drift; freshness by supersession; no delete/restamp; tamper-inert on read).

Emit a verdict-shaped artifact to stdout: YAML frontmatter (`phase: B.1`, `role: peer`,
`family: glm`, `deliverable_id: v2-wave2-rp2`, `status: completed`, `round: 1`), H1 title, a findings
table, then a `## Verdict` heading whose first non-blank line is exactly `Approve` (or `Concur`) when
the design is sound and the four adjudication points resolve as the note reads (ratify Q10), or
`Request changes` for a GENUINE new design soundness hole (id + doc:section authority + required
action — a contract re-open).
