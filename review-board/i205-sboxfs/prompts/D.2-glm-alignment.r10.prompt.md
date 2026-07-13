You are the GLM alignment reviewer for `i205-sboxfs` at phase D.2, **round 10**, through the attested
Neuralwatt/OpenCode route. This is a fresh strict three-seat **implementation** board over a
**merged** surface: the code is **written and shipped**, and you are reviewing it, not a plan.

## OUTPUT CONTRACT — READ FIRST, IT OVERRIDES EVERYTHING ELSE

**Your first emitted character must be a hyphen. Your first line must be exactly `---`.**

**Stdout IS the artifact.** The only thing you may emit on stdout is the final verdict document:
YAML frontmatter, then an H1, then the required sections. Nothing before it. Nothing after it.

**Absolutely forbidden on stdout:**

- any preamble, plan, or "I will …" / "I'll …" line;
- any planning, reasoning, or thinking-aloud narration;
- any tool-progress, status, or step-announcement sentence;
- any wait, yield, pause, or "I will now wait for …" sentence;
- any running summary of what you are reading or running, outside the required sections;
- any postscript, sign-off, or commentary after the document;
- any code fence wrapped around the document.

**A prior dispatch of this exact seat was DISCARDED for precisely this reason**: a single sentence
emitted before the opening `---` invalidated an otherwise-valid verdict. Shape validation reads the
**first bytes**. **There is no preamble stripping and no normalization.** **Frontmatter-first is your
output obligation.** There is **no same-round retry**: this is your one pass.

**Run your commands SILENTLY.** Executing the shell commands below is **required** — but narrate none
of it on stdout. Report exactly which commands you ran and the exit codes you observed **only inside
the `## Scope Checked` section of the final document**.

**Do not write, create, or edit any file.**

Artifact path, for redispatch preflight only — do not echo it in the body:
`review-board/i205-sboxfs/D.2-glm-alignment.r10.md`


**Additionally (attested route).** Do not think aloud, do not summarize your reading, and print no
tool-chatter. Execute the required commands silently and emit only the final document. **Never emit a
capture identifier or any nonce-bearing token** — those are unbroken high-entropy strings that the
route-redaction scan rejects. Bare commit identifiers, repository-relative product paths, command
text, and exit codes are permitted and scan clean.


## The repository

```
/Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs
```

**Prove it first:**

```bash
git rev-parse --show-toplevel
```

If the printed toplevel is not that path, **stop**: set `evidence_labels_used: [static-inspection]`,
say plainly that the repository could not be bound, and return `Request changes`.

## The review target — the frozen merged surface

```
3849a742477177e721eac0971a94c9e8f36f821f
```

The pre-product control base is:

```
02436f567a530bbc0fd4f4b96d416facb7b2ab8a
```

The **seven product paths** under review are exactly:

```
CHANGELOG.md
examples/model-routing-neuralwatt-opencode-live-probe.py
examples/model-routing-opencode-fixture.py
scripts/_lib/opencode_capture.py
scripts/dispatch-family-review.sh
scripts/verify-family-dispatch.sh
templates/02-phase-dispatch-handoff.md
```

## Required evidence protocol — run these, in this order

**Step 1 — bind the target.**

```bash
git cat-file -t 3849a742477177e721eac0971a94c9e8f36f821f
git merge-base --is-ancestor 3849a742477177e721eac0971a94c9e8f36f821f HEAD && echo ANCESTOR-OK || echo ANCESTOR-FAIL
```

**Step 2 — bounded name-status comparison over the seven product paths.**

```bash
git diff --name-status 02436f567a530bbc0fd4f4b96d416facb7b2ab8a 3849a742477177e721eac0971a94c9e8f36f821f -- CHANGELOG.md examples/model-routing-neuralwatt-opencode-live-probe.py examples/model-routing-opencode-fixture.py scripts/_lib/opencode_capture.py scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh templates/02-phase-dispatch-handoff.md
```

**Step 3 — prove target-to-HEAD and target-to-worktree equality BEFORE any active check.**

```bash
for p in CHANGELOG.md examples/model-routing-neuralwatt-opencode-live-probe.py examples/model-routing-opencode-fixture.py scripts/_lib/opencode_capture.py scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh templates/02-phase-dispatch-handoff.md; do
  t=$(git rev-parse 3849a742477177e721eac0971a94c9e8f36f821f:$p)
  h=$(git rev-parse HEAD:$p)
  w=$(git hash-object "$p")
  if [ "$t" = "$h" ] && [ "$t" = "$w" ]; then echo "BOUND $p"; else echo "DRIFT $p"; fi
done
```

If any path reports `DRIFT`, the active checks would not be measuring the target. Stop and
self-downgrade.

**Step 4 — bounded commit-scoped source inspection.**

Read source **only** through these two forms, and **only** over the seven permitted product paths:

```bash
git show 3849a742477177e721eac0971a94c9e8f36f821f:<path> | sed -n '<start>,<end>p'
git grep -n <pattern> 3849a742477177e721eac0971a94c9e8f36f821f -- <path>
```

Do not run discovery, globbing, broad listing, or whole-file dumps. You may also read
`manifests/i205-sboxfs.yaml` and `docs/specs/i205-sboxfs-spec.md` for the contract you are checking
the code against.

**Step 5 — active checks. Each runs EXACTLY ONCE, in the foreground, to a terminal exit.**

```bash
bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh; echo "EXIT-SYNTAX $?"
bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml; echo "EXIT-SCHEMA $?"
python3 examples/model-routing-opencode-fixture.py; echo "EXIT-FIXTURE $?"
```

**The fixture takes over two minutes.** Run it **exactly once**, in the **foreground**, and wait for
its terminal exit before any further reasoning, command, or verdict. **A timeout, a pending call, or
a killed call is not a terminal exit** — if you do not obtain one, self-downgrade and do not
approve. **Report every exit code you actually observed.**

**Step 6 — read-only post-run binding.**

```bash
git diff --check; echo "EXIT-DIFFCHECK $?"
git status --short
```

## Your alignment task — the SHIPPED CODE against the frozen contract

Nothing about the outcome of any check is given to you. **Derive it.**

The slice claims to add exactly this and nothing more: a sandbox-filesystem failure class with a
capture-bound classifier; a wrapper-owned per-capture writable data and state runtime root;
sanitization of that generated root before anything is persisted; two redacted environment markers;
focused fixtures, a live probe, and docs; and a narrow process-supervisor helper.

Your alignment lens:

1. **Does the shipped code stay inside the Phase 0 charter and issue #205** — nothing added, nothing
   the charter requires missing?
2. **The one mandatory piece of product work.** The frozen contract requires the raw-transcript
   promotion path to consume the **sanitized** post-capture stdout snapshot, and states plainly that
   the pre-implementation code fed that path **raw** stdout — declaring the correction to be **real
   product work, not a wording change**. **Go and check what the shipped code actually feeds it.**
   If it still consumes raw stdout, the contract's central mandatory requirement is unimplemented.
3. **Environment scope.** Only the data home and state home may be rebound. The home directory, the
   config home, and the cache home must never be set, cleared, or rebound.
4. **Honesty of the declared bounds.** The two defined states, and the fact that neither proves
   tree-wide descendant termination; best-effort cleanup that may leave residue; the residual risks
   the contract admits rather than conceals. Are they stated honestly in the code and its docs?
5. **Coverage.** Count the fixture's enumerated assertions **yourself**, from the output you
   actually produced, and compare them against the manifest's declared expectations. Do not take any
   count on faith — including the manifest's.
6. **Scope discipline.** Did anything land outside the seven product paths?

Report only what you can substantiate from what you actually ran and read. If you find nothing
blocking, say so plainly and do **not** invent findings.

## Fresh, independent review — no carryover

Judge the shipped tree **on its own**. Do **not** carry forward, reuse, or cite as settled any
finding or verdict from any earlier round — yours or any other seat's. There is **no same-round
retry**: this is your one pass.

## Required frontmatter

---
deliverable_id: i205-sboxfs
phase: D.2
role: alignment
family: glm
evidence_labels_used: [direct-run]
status: completed
---

# D.2 GLM Alignment Review (Round 10)

Use sections:
## Scope Checked
## Issues Found
## Verdict

In `## Scope Checked`, state which commands you ran and the exit codes you observed, and confirm you
reviewed the frozen target. If the repository could not be bound, a required command failed, or the
fixture did not reach a terminal exit, say so there, label the evidence `static-inspection`, and do
**not** approve.

Under `## Verdict`, the first nonblank line must be exactly one of: `Approve`, `Request changes`,
`Reject`, or `Concur`.
