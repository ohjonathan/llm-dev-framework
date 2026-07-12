---
id: i205-sboxfs-codex-host-r6-preflight
deliverable_id: i205-sboxfs
phase: B.1
role: meta-consolidator
family: claude
status: completed
---

# Codex Host Recovery — Pre-R6 Preflight Record (immutable)

**The Codex execution-host precondition for B.1 Round 6 is SATISFIED.** Round 6 **may now be
prepared**. It is **not** prepared, and **no provider was called**, by this commit.

**Phase C remains LOCKED** and stays locked **until B.1 Round 6 unanimity**. Nothing here
adjudicates the contract, and nothing here counts as review evidence.

## What was NOT done

- **No install, upgrade, symlink, host injection, or repair of any kind.**
- **The durable Homebrew 0.144.0 defect REMAINS.**
  `/opt/homebrew/Caskroom/codex/0.144.0/codex-code-mode-host` is **still absent** — this is the
  exact fault that produced the R5 Codex evidence failure. It has **not** been fixed, only
  **routed around**.
- **`CODEX_CODE_MODE_HOST_PATH` is NEVER set.** It is unset now and must remain unset. Forcing a
  host path is not the mechanism and is not authorized.
- **No global mutation.** Nothing on the machine was changed.

## The selected pair — coherent, per-process, no global mutation

Resolution is achieved **per-process only**, by prepending to `PATH` for the duration of a single
command:

```
PATH=/opt/homebrew/opt/ripgrep/bin:/Applications/ChatGPT.app/Contents/Resources:$PATH
```

Under that `PATH`, `codex` resolves to
`/Applications/ChatGPT.app/Contents/Resources/codex`, reporting version **`codex-cli
0.144.0-alpha.4`**. Crucially, the code-mode host lives **adjacent to that executable**, so the CLI
finds its own host by locality — which is precisely why no host-path override is needed.

The CLI and its adjacent host are a **coherent pair**, verified together:

| Component | sha256 |
|---|---|
| CLI | `e48ce8a0455b97ba25aa6b373f694ad7788f960c4bfc311f68b6d5bf7121f2f4` |
| adjacent host | `3b7a1a7b4652d7e3cb905f3c0ffe4604db242dd3dc59d7ea6b65c58140352713` |

Both are signed **OpenAI team `2DC432GLL2`**, and **strict signature verification passed** on each.

## The 400 rejection was NOT a host failure

A first diagnostic passed a **literal `gpt-5.3-codex`** and was **rejected 400 before any shell
executed**, because the ChatGPT account does not support that literal.

Recorded exactly, because the distinction is load-bearing:

- This is **NOT a host failure** — the host resolved fine; the request never reached execution.
- It is **NOT a board dispatch**, and it is **not review evidence**.
- It **produced no repository command** and no artifact.

**The R6 intent uses `expected_model: auto`, so no literal model belongs in the real dispatch.**
The 400 is an artifact of the diagnostic's own bad input, not of the recovery.

## Successful canonical smoke — same auto/default behavior

The smoke used the **same auto/default model behavior the real dispatch will use** — no literal
model:

```
codex exec --sandbox read-only -c 'approval_policy="never"' --ephemeral --json -C "$PWD" ...
```

**Exit 0.** The JSONL stream proves the host actually executed a command:

- a `command_execution` of `/bin/zsh -lc pwd`;
- output `/Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs`;
- that command's exit **0**;
- final marker **`HOST_SMOKE_OK`**.

**`git status` remained clean** — the smoke mutated nothing.

This is the capability that was missing at R5: a shell that starts and a repository command that
runs. **It is a capability check only. It is not a review, not a verdict, and not countable.**

## Binding rules for the counted R6 wave

1. **Prepend the exact `PATH` above ONLY to the Codex wrapper command.** Do not export it globally,
   and do not apply it to the Gemini or GLM legs.
2. **This is same-family executable distribution selection — NOT provider substitution, NOT model
   substitution, and NOT fallback.** The family remains `codex`; only which `codex` binary resolves
   changes. **No provider-limited fallback is claimed or authorized.**
3. **The R6 result must honestly record the resolved app executable and its version**
   (`0.144.0-alpha.4`), not the Homebrew path or version.
4. **Recheck BOTH sha256 values immediately before and immediately after the R6 wave. If either
   changes, ABORT the wave.** The ChatGPT app can self-update underneath us; a mid-wave swap would
   silently change the reviewing binary.
5. **Never set `CODEX_CODE_MODE_HOST_PATH`.**

## Verification run for this record

All facts above were re-verified locally at this commit — read-only, **no provider call**:
resolution, version, both sha256 values, `codesign --verify --strict` on both binaries (team
`2DC432GLL2`), the continued **absence** of the Homebrew host, and `CODEX_CODE_MODE_HOST_PATH`
unset. The required meta kickoff lint
(`scripts/check-meta-orchestrator-handoff.sh`) remains **unpiped exit 0**.

**No R5 wrapper evidence byte was touched.** No R6 file was created.

## Verdict

Codex host precondition satisfied — R6 may be prepared; Phase C remains locked until R6 unanimity
