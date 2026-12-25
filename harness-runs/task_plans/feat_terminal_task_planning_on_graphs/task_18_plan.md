### Task 18 — Cut the task run's command and planning instructions to the session's part

**Goal:** `/devscene:branch-start-plan-autonomous` starts the flow host's walk, acts on what it prints, and goes on with implementation in the same session once the plan is committed. The planning file holds that part and the two contracts other flows cite.

**Depends on:** Task 7 and Task 12: `bash <MAIN_REPO>/<scripts_dir>/flow-walker.sh run --engine task --branch <branch> --plugin-dir <plugin_root>`, whose `action: done` prints `next: <entry>` or no such line. Task 16: `plugin/instructions/terminal_walk.md` states what to do on each action. Task 17: the implementation fork needs nothing from the sections removed here.

### Targets

- `plugin/commands/branch-start-plan-autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] The command's steps: take the checkout root and `$APP_ROOT`, the branch (stop when none is checked out), `<MAIN_REPO>` and `<plugin_root>`, spelled as `plugin/commands/branch-start-docs-autonomous.md` does; follow the planning file; then follow the implementation fork. The kill switch, the task-prompt check, the screen and the planning-loop digest go. The `## Resolved values` rows and binding names the body no longer uses go too. The hard boundary stays.
- [ ] The command's `## Retaining improvement observations` keeps its two passages and its note-only rule, now covering what the session sees in the planning calls, `note:` lines included.
- [ ] The planning file, new `## The session's part`: the first command as one fenced literal line; act on each action as `terminal_walk.md` states; on `action: done` go straight on to implementation with no gate, at the entry `next:` names, and with no `next:` line tell the user that the run is already complete. An agent's return is the flow host's to read, and nothing is added to a prompt.
- [ ] The planning file loses its bindings table, the reroute and hand-off subsections and Overrides 2 to 7. What announces or cites them elsewhere in the file goes too: the opening paragraph's and the `## Resolved values` lead's words on bindings and overrides, and `## What this file does NOT redefine`, which cites Overrides 5 and 7. The `<MAIN_REPO>` row stays word for word. `## Ask-vs-assume policy` keeps its heading and the `**Assumption:** ` literal, and changes in two places only. The convergence summary it names is now the run summary. The last sentence of **Park-and-ask only for:** no longer cites the reroute subsection: a question goes to the user by the route of the flow that applies the policy, which is that flow's own `<escalate>` or `<ask>` binding, or the flow host where it runs the flow. It does not say "live", because a headless run parks.
- [ ] `## Clarification channel — file format (canonical, single source of truth)` keeps its heading and format. Change who writes and archives: in planning the flow host writes the questions on both routes, and in a terminal it archives a pair once it was used; a session writes no question of its own. Its references to Override 2(a) name the flow host for the task flow, and the user-review flow's stay.

**Verification:**

- `git grep -nE "Override [2-7]" -- plugin/instructions/task_plan_writing_instructions_autonomous.md plugin/commands/branch-start-plan-autonomous.md` names the user-review file's section only.
- `git grep -n "clarification reroute" -- plugin/instructions/task_plan_writing_instructions_autonomous.md` has no hit, and every section the planning file cites, in itself or in another file, exists.
- `git grep -n "task_plan_writing_instructions_autonomous" -- plugin` shows no citation of a removed heading outside `plugin/docs/`, which Task 20 corrects.
- Each removed rule is one the graphs or the flow host hold, or stands in the implementation fork; none is lost that the session still acts on.

**Deviations from plan:**

- The command's `## How it starts` section went too, and its `## Context` was rewritten. The plan names neither, but both described the session dispatching the planning agents and asking every question itself. `plugin/instructions/terminal_walk.md` and the implementation fork state what the session does.
- The planning file states "an agent's return is the flow host's to read" without citing `plugin/instructions/agent_return_contract.md`: that module's citer list in `docs/instruction-files.md` is checked by `cli/test/agent-return-schemas.test.mjs` and is another layer's file.
- `.claude/context/plugin.md` → `## The sections an asset carries` still cites the planning file's removed `## What this file does NOT redefine`. Not edited: it is a conventions document outside this layer's path.
