# Context: instructions for Claude on how to conduct a full PR review.

## Resolved values

The tokens below resolve from the adopting repository's `devscene.config.json`, except `<repo_root>`, which is derived at runtime. Every other `<…>` name in this file is resolved where it appears.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this session runs in. Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory the generated wrapper scripts live in. |
| `<layer_path_map>` | config value | `layers[].path` together with `layers[].conventions` — the paths a scope hint narrows a re-review to, and the rules document that layer is reviewed against. |

---

## Flow

1. **Determine the current git branch** with `git branch --show-current`.

2. **Spawn the `branch-reviewer` agent** to produce the review. The agent's prompt should be self-contained:
   - The current branch name.
   - The expected paths for the task prompt and **story index** files (`<state_dir>/task_prompts/<branch>_task_prompt.md` and `<state_dir>/story_plans/<branch>_story_plan.md`) so it can read them for context.
   - Any user-supplied scope hint (e.g., "focus on one layer's `conventions` compliance" or "skip the test files"), if given.

   Add nothing else to the prompt: the agent's own definition says how it reviews and what it writes.

3. **Read every `branch-reviewer` return in this flow** — step 2's and any step-4 re-spawn's — as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states:
   - An `outcome` of `returned` → present `` `branch-reviewer.index_path` ``, `` `branch-reviewer.findings_dir` ``, `` `branch-reviewer.finding_count` `` and each `` `branch-reviewer.questions` `` item to the user. `questions` is optional: absent or empty means none.
   - An `outcome` of `blocker`, or the third consecutive return that fails the check (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`) → report `` `branch-reviewer.blocker` `` or the check that failed, and stop.

4. **If anything in the review is unclear or seems off**, ask the user. If the user wants a deeper pass on one area, dispatch `branch-reviewer` again with a focused prompt that names the layer's `path` from `<layer_path_map>`, or a subtree of it, and the checks of that layer's `conventions` document to look at.

5. **After the user approves**, go to step 6. The review is already on disk: do not write or duplicate it. The index is `<state_dir>/code_reviews/<branch>_code_review.md`, and the per-finding files are `<state_dir>/code_reviews/<branch>_code_review/finding_<N>.md` (folder name mirrors any round suffix: `<branch>_code_review_2/` for round 2).

6. **Branch statistics on a clean pass only.** Take these two steps only when the index's `## Phase 2 Readiness — Ordered Fix List` has **no** `[ ]` entry. A Nice to Have finding is an entry too.

   1. **Run the gates.** Run no gate or suite any other way (`${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The test-run rule`). From `<repo_root>`, run `bash <scripts_dir>/run-test-suite.sh task_supervised` and read only its stdout line:
      - `pass` → step 2.
      - `fail <log>` → write no statistics. Tell the user the gates failed, name `<log>`, and stop. Once the failure is fixed, `/devscene:branch-implement-review` re-runs the gates in its Phase 3. Where the cause was cleared outside the branch, so that nothing outside the state directory changed, tell the user to delete `<log>` with `.log` replaced by `.commit` first; otherwise the re-run collects this same `fail`.
      - No stdout line → report the wrapper's one stderr line and stop.
      - The command prints `pending` at once, or the verdict of a finished run of the same label. After each `pending`, re-issue it with `--wait` before the label, as a plain foreground command, until it prints the verdict line. Never stop or re-launch a run in flight. No `Monitor` and no `sleep`. A `--wait` refusal is the no-line case.

   2. **Dispatch the `statistics-plan-writer` agent** with the **first-write** prompt:

      ```
      Write branch statistics. Branch: <branch>. Story index: <state_dir>/story_plans/<branch>_story_plan.md. Output: <state_dir>/branch_statistics/<branch>/statistics.md.
      ```

      Read its return as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states:
      - An `outcome` of `written` → relay `` `statistics-plan-writer.success_rate` `` and `` `statistics-plan-writer.statistics_file` `` to the user. Never open the file to verify.
      - An `outcome` of `not_written`, or the third consecutive return that fails the check (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`) → tell the user the statistics were not written and why — `` `statistics-plan-writer.cause` ``, or the check that failed — invent no numbers, and stop. This is this dispatch's `error` route.

   **If there are findings to fix, write no statistics here**: `/devscene:branch-implement-review` writes them once every item is `[x]`.

   Stop after this — fix implementation (when there are findings) happens in a separate session via `/devscene:branch-implement-review`.
