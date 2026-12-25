# llm-dev-framework

Get a second opinion on a change from a model made by a different vendor, before you merge it.

- [METHOD.md](METHOD.md): the whole method on one page.
- [prompts/](prompts/): five short prompts for spec, review, combining reviews, checking fixes, and the merge list.
- [bin/xreview](bin/xreview): sends one commit range to other vendors' CLIs and collects their verdicts.

## Run a review

You need git, Python 3.9 or later, and at least one of the `codex`, `agy` or `claude` CLIs, signed in. Keep one checkout of this repo and run the script from inside any project:

```bash
path/to/llm-dev-framework/bin/xreview --author claude --by codex,agy
```

It reviews the commits on your branch since it left `origin/main`. Uncommitted changes are not included.

| Option | Use |
|---|---|
| `--author` | Who wrote the change. Use a comma for several, or `human`. Reviewers from the same vendor are refused. |
| `--by` | The reviewers. They run at the same time. |
| `--base`, `--head` | Another range. To re-review, add your fixes as new commits and set `--base` to the commit reviewed last time. |
| `--note` | Context for the reviewer, or `@file`. A note with a line that hands over an approval is refused. |
| `--prompt verify` | Check that the blockers in `--note` are closed. A saved review works: `--note @<file>`. |
| `--timeout` | Minutes before a reviewer is stopped. Default 30. |

| Exit status | Meaning |
|---|---|
| 0 | Every reviewer finished, and none found a blocker |
| 1 | A reviewer found a blocker |
| 2 | Could not run: bad options, same vendor, a missing CLI, or a setup error |
| 3 | A reviewer failed or gave no verdict. Another may still have found a blocker, so read the output. |

Each review is printed and saved in `.git/xreview/`, outside the files git tracks. To share one, paste it into the pull request.

## What a reviewer can do

Each reviewer works in a throwaway copy of the commit, with only the environment variables it needs. Its edits and commits there are thrown away.

| Reviewer | Limits |
|---|---|
| `codex` | Can run commands. Can write only in its copy and its own temp folder. No network. Your `config.toml` is ignored, so it uses Codex's default model. |
| `agy` | Runs with its own `--sandbox` option. |
| `claude` | Can read and search files, but cannot run commands. |

If a change is over 1 MB, deleted files are listed without their contents, and the reviewer is told so.

These limits cover writing, not reading: `codex` and `agy` may be able to read other files on your computer. The change is also sent to that vendor. Use this only on code you would run yourself and may share with the vendor.

## Tests

```bash
python3 tests/test_xreview.py
```

They use fake CLIs, so they need no network and make no model calls.

## Version 2

Versions 1 and 2 also had manifests, receipts, certification and about 65,000 lines of scripts. That is all still at tag `v2.0.4`, and projects pinned to a v2 tag keep working. See [CHANGELOG.md](CHANGELOG.md) for why it was removed.

## License

[Apache 2.0](LICENSE)
