# Commit calls — committing and pushing through the main checkout's wrappers

## Resolved values

| Token | Class | How to resolve it |
|---|---|---|
| `<MAIN_REPO>` | derived at runtime | The main checkout the citing flow resolved per its own `## Resolved values` row. This file never resolves it again. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<repo_root>` | derived at runtime | The absolute root of the checkout this run executes in, as the citing flow resolved it. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory of the generated wrapper scripts; `devscene-scripts/` when the key is absent. |

Every other `<…>` name in this file, the paths and the subject included, is the citing flow's.

## Commit mechanics (single source of truth)

Commit **only** through the wrapper — never a raw `git add` / `git commit`:

```zsh
bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> "<changed_path>" [<other changed paths…>] -- "<subject>"
```

Then issue the push as its **own** Bash call, never in the same call as the commit:

```zsh
bash <MAIN_REPO>/<scripts_dir>/push-branch.sh <repo_root>
```

Spell each call by these rules; one that breaks any of them is refused, or runs where it cannot commit:

- Spell `<MAIN_REPO>`, `<repo_root>` and `<branch>` each as the text it resolves to, with no `$` anywhere in the command.
- Name `<MAIN_REPO>`'s copy of each wrapper, never the run copy's own.
- Make each call the only command in its Bash call.
- Put no `$(…)`, backtick, `|`, `>` or `<` in any argument, the subject included, quoted or not.
- Put the subject alone after `--`, with no trailer.

**Issue the push whatever the commit returned.** Never wrap it in `if …; then … fi`: that call is refused. A failed push does not stop the flow.

The commit call's exits:

- **0** — committed.
- **1** — an error: report it. Two cases differ:
  - The branch moved under the commit: nothing was committed, and the given paths are left staged.
  - The stderr line begins `commit-on-branch.sh: committed <short_sha> on <branch>, but `: the commit landed. Count it committed, never revert it, and issue the identical commit call once more: expect exit 3, and report any other status.
- **2** — the branch is protected: report it.
- **3** — nothing to commit.

Never repair a commit that landed, on exit 0 or on that exit 1, as `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop` step 5 states.
