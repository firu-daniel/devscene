### 4. `qa-tester.md`'s `<app_root>` row carries rationale and a repeated resolution sentence

**File:** `plugin/agents/qa-tester.md` (`## Resolved values`, the `| \`<app_root>\` |` row) — "This is a **mode-contract binding** rather than a config value"
**Class:** Broken contract
**Failure:** If `qa-tester` loads `plugin/agents/qa-tester.md`, then it reads "This is a **mode-contract binding** rather than a config value, and is deliberately a different name from the config token `<app_dir>` it is built from.", which changes nothing it does.

**Problem.** The row's last two sentences give the agent nothing to act on:

- `This is a **mode-contract binding** rather than a config value, and is deliberately a different name from the config token \`<app_dir>\` it is built from.` This is rationale. The row's `Class` cell already says `derived at runtime`, and the row's first sentence already says how to build the value. `plugin/instructions/mode_contract.md` owns the two-names distinction (`**\`<app_root>\` and \`<app_dir>\` are deliberately two names.**`).
- `The \`layers[].path\` scopes of \`<layer_path_map>\` do not resolve against it: like every path in \`devscene.config.json\`, they resolve against \`<repo_root>\`.` This repeats the steer that Finding 2 removes elsewhere. In this file the `<layer_path_map>` row already calls each `path` "the repo-relative directory", and the agent uses layer paths only to map a fix-target path to a layer. Both of those are repo-relative, so no step can resolve one against `<app_root>`.

Task 8 kept the first sentence because "five instruction files share" it. `git grep -F 'deliberately a different name from the config token' -- . ':!harness-runs'` finds only `plugin/agents/qa-tester.md`. The instruction files word the distinction in their own, different sentences, so they hold no copy to change.

**Fix.** Replace the `How to resolve it` cell of the `<app_root>` row so that the row reads exactly:

```
| `<app_root>` | derived at runtime | `<repo_root>/<app_dir>` — the bare `git rev-parse --show-toplevel` result joined to `devscene.config.json` → `appDir`. It is the application root the caller serves at `base_url`. |
```

**Kept, with the reader who needs it:**
- `` `<repo_root>/<app_dir>` — the bare `git rev-parse --show-toplevel` result joined to `devscene.config.json` → `appDir`. `` Reader: `qa-tester`. Without this sentence it cannot resolve `<app_root>`, which `## Invocation contract` boundary 1 uses.
- `It is the application root the caller serves at \`base_url\`.` Reader: `qa-tester` applying boundary 1. Without it, the agent cannot tell which server lifecycle it must never touch.

Leave this file's `<repo_root>` / `<app_dir>` row unchanged. This row uses `<app_dir>`, so the token stays declared, and Finding 2 does not reach this file.

**Verification:** `git grep -n -F -e 'deliberately a different name from the config token' -e 'do not resolve against it' -- plugin/agents/qa-tester.md` prints nothing, and `git grep -n -F '| \`<app_root>\` | derived at runtime |' -- plugin/agents/qa-tester.md` prints the one row.
