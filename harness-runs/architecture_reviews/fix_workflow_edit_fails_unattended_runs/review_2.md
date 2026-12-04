# Architecture review — round 2

verdict: PASS
review_mode: converging

Round 1 raised no Must Fix, so there was none to confirm resolved. This round read the revision note (`harness-runs/plan_revisions/fix_workflow_edit_fails_unattended_runs/task_plan_revision_2.md`), the plan diff since `3fc1681d` (`chore: Plan round 1 for fix_workflow_edit_fails_unattended_runs`), and the text that diff reaches in the story index and in Tasks 5–8. The plan has no `## Rejected findings` section to test.

What the round's changes reach, checked against this lens:

- **Layer placement.** No task's target set changes.
  - Task 5 still edits only `plugin/agents/conventions-writer.md`, and Task 6 only `plugin/agents/conventions-reviewer.md` (`plugin`).
  - Task 7 still creates only `cli/test/workflow-park-point-corpus.test.mjs` (`cli`). Its Verification now also forbids any template edit.
  - Task 8 still edits only `devscene.config.json` → `treeGuards` (`general`).
  - Each target sits under the `layers[].path` its `_(layer: …)_` tag names.
- **Dependency direction.**
  - Task 7's suite now also reads `cli/templates/scripts/push-branch.sh`. That is a read inside its own layer: `.claude/context/cli.md` → `## What this layer owns, and what it is not` puts both `cli/templates/` and `cli/test/` in `cli`. Its other new reads, `plugin/agents/conventions-writer.md` and `conventions-reviewer.md`, are read-only text reads of the kind round 1 already accepted.
  - The suite's "Not covered" list excludes this repository's self-adopted `scripts/push-branch.sh`. That keeps the guard on the template, which is the source `init` writes from (`.claude/context/cli.md`: *"Settle which audience a file serves"*).
- **Agent prose cites the adopter's path, not a literal.** Tasks 5 and 6 now spell the provenance as *the `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` header of `push-branch.sh` in `<scripts_dir>`*. This names the wrapper by its `<scripts_dir>` destination through the placeholder, as `.claude/context/plugin.md` → `## What this layer is` requires (*"A shell wrapper an adopting repository runs is not a plugin asset … named by their `<scripts_dir>/` destination"*; *"No adopter's value is ever a literal here"*). No adopter value becomes a literal.
- **Accompanying set.** The suite's wider read set comes with matching `treeGuards` registration: Task 8's **Depends on:** lists all seven files, with one `covers` entry per file. This satisfies `unit_loop_core.md` → `## The test-run rule` point 8.
- **No plan asks for a test run.** Task 7 still runs only its own new file. Tasks 5 and 6 name the point-7 guard (`main-repo-resolution-corpus`) only as the reason for the spelling. Neither adds a test run to its `**Verification:**` bullets, which are greps.

## Should Fix

1. **`task_5_plan.md` — the `harness-runs/lessons.md` citation in **What this task defines** → *what the rule says* is still unmarked.** This is round 1's Should Fix 1, unchanged.
   - The third Work bullet still tells the implementer to state "the four parts listed under **What this task defines** above".
   - If that citation is carried across, a literal of this repository's `stateDir` lands in `plugin/` (`.claude/context/plugin.md` → `## What this layer is`).
   - The round's new "Required spelling in the agent definition" sentence sits in that same list and cites `cli/test/main-repo-resolution-corpus.test.mjs`. It should also be marked as plan rationale, not text for the target.
   - **Fix:** mark both as rationale not to be copied into the target.

2. Round 1's Should Fix 2–4 (park-point ordering against the bottom-up rule, the reroute's "one exception" sentence, and the `cli` Task 7 placed after `plugin`) are outside what this round's changes reach, and remain as recorded. The index now justifies the Task 7 exception with "Tasks 1–6". That makes the dependency stronger but does not change the point that the call belongs to `task-plan-reviewer`.

## Nice to Have

1. **`task_6_plan.md` → **Depends on:**.** The closing fence of the label block runs straight into prose on the same line (`` ``` Task 5 also adds the writer's … ``). A Markdown renderer will not close the fence there, so the rest of the paragraph may render as code. This is plan formatting, outside this lens.
