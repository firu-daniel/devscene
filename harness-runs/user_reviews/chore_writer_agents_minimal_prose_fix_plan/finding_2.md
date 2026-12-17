### 2. Ten agent files declare `<app_dir>` and then say no step uses it

**File:** `plugin/agents/*.md`, `## Resolved values`, the `| \`<repo_root>\` / \`<app_dir>\` |` row (or the separate `| \`<app_dir>\` |` row in the two conventions agents) — "No step in this file uses `<app_dir>`."
**Class:** Broken contract
**Failure:** If `task-plan-writer` loads `plugin/agents/task-plan-writer.md`, then it reads "`<app_dir>` is `appDir`, the app's repo-relative directory; … No step in this file uses `<app_dir>`.", a token declaration that changes nothing it does.

**Problem.** `No step in this file uses \`<app_dir>\`.` appears in 10 agent files, found with `git grep -l -F 'No step in this file uses \`<app_dir>\`' -- plugin`. Each of them declares a token and then says the token is unused. The sentence that only qualifies `<app_dir>` goes with it. That sentence steers the `layers[].path` scopes away from `<app_dir>` (`The \`layers[].path\` scopes of \`<layer_path_map>\` do not resolve against it: …`, or a variant naming this file's own searches). Once `<app_dir>` is no longer declared, no reader has a reason to resolve anything against it. In every file, the body step that uses layer paths already says they resolve against `<repo_root>`:

| File | `<app_dir>` text to remove | Where the body already states the resolution |
|---|---|---|
| `task-plan-writer.md` | `<app_dir>` half of the `<repo_root>` row, from `` `<app_dir>` is `appDir` `` to the end of the cell | `## Process` step 6: "repo-relative, resolved against `<repo_root>`" |
| `task-plan-reviewer.md` | same | step 3: "resolved against `<repo_root>` (the catch-all `.` included)" |
| `ui-tests-plan-writer.md` | same | `<layer_path_map>` row: "the repo-relative directory" |
| `user-review-fix-plan-writer.md` | same, including "It is **not** what a file-and-line reference … resolves against `<repo_root>`." | `## Process` step 2, **File and line**: "resolving its path against `<repo_root>`" |
| `review-plan-reviewer.md` | same, including "— and so do the changed paths you map onto them, …" | step 3: "map each changed path onto the `layers[].path` scopes … (both sides repo-relative)" |
| `branch-reviewer.md` | same, including "It is **not** what the Pass 0 caller check or the Leg 2 precedent grep scope to: …" | (b) caller check: "resolved against `<repo_root>`"; Leg 2 in the call-out bullet: "resolved against `<repo_root>` — every layer path **except** the catch-all" |
| `business-parity-reviewer.md` | same, including "It is **not** what the Leg 2 precedent grep scopes to: …" | Leg 2 bullet: "resolved against `<repo_root>` — every layer path **except** the catch-all" |
| `skeptic-reviewer.md` | same, including "It is **not** what the check 1 caller search or the Leg 2 precedent grep scope to: …" | caller-search bullet: "resolved against `<repo_root>`"; Leg 2: "every layer path **except** the catch-all" |
| `conventions-writer.md` | the whole `| \`<app_dir>\` | config value | …` row | `scope` row: "Every `layers[].path` is repo-relative and resolves against `<repo_root>`" |
| `conventions-reviewer.md` | the whole `| \`<app_dir>\` | config value | …` row | `scope` row: the dispatch hands `scope` over as absolute paths; checklist item 14: "Every token that names a location … resolves against `<repo_root>`" |

`plugin/agents/docs-reviewer.md`, `docs-writer.md` and `qa-tester.md` use `<app_dir>` in their bodies (`<repo_root>/<app_dir>`), so their rows stay as they are. No test reads an `<app_dir>` row, and no file outside `plugin/agents/` quotes one (`git grep -n -F 'app_dir' -- cli/test` prints nothing).

**Fix.**

1. **The eight `<repo_root>` / `<app_dir>` rows** (`task-plan-writer.md`, `task-plan-reviewer.md`, `ui-tests-plan-writer.md`, `user-review-fix-plan-writer.md`, `review-plan-reviewer.md`, `branch-reviewer.md`, `business-parity-reviewer.md`, `skeptic-reviewer.md`): replace the whole row with exactly the `<repo_root>` row `architecture-reviewer.md` already carries:

   ```
   | `<repo_root>` | derived at runtime | The absolute root of the checkout this run executes in — in an autonomous run, its **run copy**, not the main checkout. Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable. |
   ```

2. **`conventions-writer.md` and `conventions-reviewer.md`:** delete the `| \`<app_dir>\` | config value | …` row. In `conventions-writer.md`'s `## Invocation contract` `scope` row, replace `Every \`layers[].path\` is repo-relative and resolves against \`<repo_root>\`, never against \`<app_dir>\`.` with `Every \`layers[].path\` is repo-relative and resolves against \`<repo_root>\`.`

3. In each of the ten files, check that the `## Resolved values` lead-in names no `<app_dir>`. None does at `HEAD`, because each names `<repo_root>` as the only runtime-derived token.

**Read against the bar and kept, with the reader who needs it.** The user asked for `Never nest the \`$(…)\` in another command, or carry it across Bash calls in a shell variable.` to be read in all 19 files that carry it. The sentence stays, byte-identical in all 19, because each half has a reader:
- *Never nest the `$(…)` in another command*: an agent in an unattended run whose permission profile allow-lists the bare `git rev-parse --show-toplevel` but not a compound such as `cd "$(git rev-parse --show-toplevel)" && …`. Without this half, the agent issues the compound and the call is denied mid-run. "Take it from a **bare** …" names the form, and this half rules out the commonest way of breaking it.
- *or carry it across Bash calls in a shell variable*: an agent that sets `ROOT=$(git rev-parse --show-toplevel)` in one Bash call and writes to `$ROOT/<state_dir>/…` in the next. Shell state does not persist between calls, so `$ROOT` is empty and the write lands at `/<state_dir>/…`.

**Verification:** `git grep -l -F '<app_dir>' -- plugin/agents` prints exactly `docs-reviewer.md`, `docs-writer.md` and `qa-tester.md`. `git grep -n -F 'No step in this file uses' -- plugin` prints nothing. `git grep -c -F 'Never nest the \`$(…)\` in another command, or carry it across Bash calls in a shell variable.' -- plugin/agents` still prints 19 files.
