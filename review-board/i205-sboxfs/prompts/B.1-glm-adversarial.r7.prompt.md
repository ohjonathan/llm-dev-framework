You are the GLM adversarial reviewer for `i205-sboxfs` at phase B.1, **round 7** — a full fresh
strict three-seat board — through the attested Neuralwatt/OpenCode route.

## Review target

Review the contract as it stands at this commit:

```
01b483b104679d329c21eec062dc62c9f70ecd9f
```

That is the **rev11.4** control commit. **Do NOT echo, quote, or repeat that identifier anywhere in
your output.** It appears here only so you know which state you are reviewing.

## Output contract (read first)

Your ONLY output is the final verdict artifact on stdout. **The first three bytes must be `---`
(frontmatter first).** Do not wrap it in a code fence. Do not think aloud, narrate, summarize your
reading, or print any preamble, plan, or tool-chatter. **Do not write, create, or edit any file.**

## Redaction rules (violating these fails the dispatch)

An earlier artifact failed the redaction scan because a bullet began with a word, a colon, and a
value. Do not repeat that.

- Never begin a line, bullet, heading, or table cell with a word followed by a colon and a value.
  Banned shapes include `Signature: …`, `Key: …`, `Token: …`, `Scope: …`, `Cleanup: …`,
  `Residual: …`. Write a sentence — "The signature is …", "Cleanup aborts when …".
- Do not include full hash values, commit identifiers, capture ids, dispatch ids, URLs, absolute
  paths, environment values, or any `key=value` string.
- Do not paste regular expressions, file paths with more than one slash, long function or test
  names, or **any single token longer than 24 characters**.
- Refer to files by short basename or prose label only.
- Do not include an `id` frontmatter field.

Artifact path for redispatch preflight only — do not echo it in the body:
`review-board/i205-sboxfs/B.1-glm-adversarial.r7.md`.

## Reading allowance

You may silently read exactly these two files, and nothing else:
- `docs/specs/i205-sboxfs-spec.md`
- `manifests/i205-sboxfs.yaml`

Read them without commentary. Do not run shell commands. Do not list directories. Do not open any
other file. **Evidence honesty is mandatory** — claim only what you actually read.

## No cross-round stitching, no retry

**Re-attack the contract fresh.** Do **not** carry forward, reuse, or cite as settled any finding or
verdict from rounds 1–6 — **yours or any other seat's**. **No prior approval of yours carries over.**
There is **no same-round retry**: this is your one pass.

## Preflight facts (established; do not re-derive)

- Implementation not written. This reviews the contract at a single commit.
- Manifest schema and changed-path scope validation both passed.
- The previous round accepted **one real defect** from the peer seat: the contract had promised
  **absolutely** that every persisted byte and **every** hash derives only from the sanitized
  post-capture snapshot, while the **same** contract preserved **exact-byte** model-written artifact
  behavior. Both could not be true. **The current revision narrows that promise — and that narrowing
  is your primary target.**
- Two older overclaims were **withdrawn**: that quiescence could be "proven", and that the capture
  spool was "inaccessible" to the child. **Unlinking removes a name, not reachability.**
- Everything built earlier for an expanded promise — projections, leases, quarantines, reservations,
  write transactions, receipt discriminators, a read-only tool policy — was **rejected and deleted**.

## Adversarial task

Attack the contract. Try to break these claims. Report only what you can substantiate from the two
files you read; if you find nothing, say so plainly and do **not** invent findings.

**The new boundary (attack this hardest):**

1. **Only** model-written worker-file and promoted-artifact bytes sit outside the capture sanitizer;
   nothing broader is carved out.
2. The raw-transcript promotion path is treated as **capture-derived**, stays **inside** the
   sanitizer boundary, and is sanitized before any downstream use — it is **not** in the carve-out.
3. **All existing artifact acceptance and rejection gates remain unchanged and still apply** — shape
   and frontmatter checks, schema, family and role checks, the existing secret scans, the promotion
   rules, and the verifier re-scan. The slice adds **no new** runtime-root-specific sanitizer and
   **no new** rejection predicate, and **does not promise that artifacts are never rejected**.
4. The exact integrity bindings bind the **final accepted** on-disk artifact bytes, and the verifier
   rehashes them.
5. Serialized result, receipt, and attestation documents are **themselves sanitized surfaces**, and a
   generated root never appears in their own bytes.

**And the standing bounds:**

6. The two defined states mean exactly what the contract says and **no more** — neither is treated
   anywhere as proof that all descendants have terminated.
7. The asymmetry holds: a descendant that **keeps** a capture pipe blocks end-of-file and forces a
   fail-closed outcome, while one that **closes** the pipes but keeps a data-or-state path is
   recorded as an unsolved residual.
8. The same-user cross-process descriptor residual is stated **honestly and completely**, and no
   surface still implies the spool is protected.
9. Both spool creation modes are handled — never linked, and unlinked before the child starts — and
   the close-on-exec, non-inheritance, and unchanged-standard-input claims are exact.
10. The temporal rules are sound, cleanup is genuinely best-effort with residue permitted, the
    producer/verifier marker split carries **no age discriminator**, and the sanitizer ordering is
    complete.
11. The fixture contract states and enumerates exactly **seventeen** isolation assertions, with ten
    supervisor, six local-class, and four historical-compatibility items, and the manifest agrees. No
    scope expansion has crept back.

## Required frontmatter

---
deliverable_id: i205-sboxfs
phase: B.1
role: adversarial
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# B.1 GLM Adversarial Review (Round 7)

Use sections:
## Attack Surface
## Issues Found
## Verdict

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`, `Request changes`,
`Reject`, or `Concur`.
