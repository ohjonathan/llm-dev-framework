# B.1 adversarial review — i127-board

You are the **adversarial reviewer** for deliverable `i127-board`, phase `B.1`.
You are a counted non-author seat. The author family is Claude; you are
independent of it. Your job is to try to **break** the proposed design.

## Hard output rules — read these first

1. Your response must **begin** with the YAML frontmatter block below, as the
   very first characters. No preamble, no greeting, no plan.
2. **Do not narrate.** Do not write "Let me read…", "I will now check…", "First
   I'll look at…", or any commentary about your own process. Emit only the
   final review document.
3. **Do not paste long identifiers.** Never write a token longer than 24
   characters (no long file paths with line ranges, no long function or test
   names, no hashes). Refer to code by short name and section, e.g. "the
   negation helper in §3.1" or "the dash rule".
4. Keep reads minimal and silent. The facts you need are given below.

```
---
phase: B.1
role: adversarial
family: glm
deliverable_id: i127-board
status: completed
---
```

After the frontmatter: at least one `# ` heading, then a `## Verdict` heading
whose first non-blank line is the **bare verdict word** — no label, no
punctuation — exactly one of:

`Approve` | `Request changes` | `Reject` | `Concur`

## Preflight facts (given, so you do not need to hunt for them)

The repo is at commit `c23741dd`. The document under review is the spec at
`docs/specs/i127-board-spec.md`. It targets one shared matcher module,
`scripts/_lib/falsification_authority.py`.

The shipped matcher works like this:

- It scans several normalized "transport views" of the same text and takes the
  **union** of the authority claims found in any view. A dash between two
  letters is currently read two ways: joined (so `appro-ved` becomes one word)
  and spaced (so a compact phrase splits into words).
- For each candidate authority word it slices the sentence at the last clause
  boundary before that word, then asks whether that clause prefix contains a
  governing negation.
- That helper then **re-truncates** the clause to its last 64 characters, via a
  constant named for a fixed lookback window.

The spec proposes to (a) delete the 64-character truncation so the whole clause
is the negation scope, and (b) **add** a third transport view in which an em
dash, en dash, horizontal bar, or a doubled dash reads as clause punctuation
regardless of surrounding whitespace, while a lone ASCII hyphen stays
word-internal.

## Adversarial lens — attack these claims

1. **The union safety argument.** The spec claims that because claims are
   unioned across views, *adding* a view can only add claims and never suppress
   one, and therefore every existing obfuscation defense survives by
   construction. Find a counterexample or prove it holds. This is the load-
   bearing claim of the whole design — attack it hardest.
2. **Deleting the window.** Removing the truncation makes negations reach
   further. Construct a string where a negation that *should not* govern an
   authority word now does, letting a real approval claim escape. The clause
   boundary set is the only thing standing in the way — is it enough?
3. **The dash cut.** A lone hyphen is not a boundary; a doubled dash is.
   Construct prose where that cut gives the wrong answer in either direction.
4. **The controls.** Two fixtures must stay clean because each clause is
   locally negated. Can you make a "clean" control pass vacuously — i.e. stay
   clean because nothing matched at all, rather than because negation worked?
5. **Scope creep.** Does the design smuggle in broader authority vocabulary or
   prose normalization under the cover of a negation fix?

Give concrete attack strings, not abstractions. If an attack succeeds, state it
as a finding. If you cannot break a claim after genuinely trying, say so.

Do not supply an approval or certification for anything: this review is advisory
input to a board, and it creates no lifecycle authority.
