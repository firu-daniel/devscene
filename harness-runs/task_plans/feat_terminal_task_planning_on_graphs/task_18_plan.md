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
- [ ] The planning file loses its bindings table, the reroute and hand-off subsections and Overrides 2 to 7. `## Ask-vs-assume policy` stays as it is, but for the convergence summary it names, which is now the run summary. The `<MAIN_REPO>` row stays word for word.
- [ ] `## Clarification channel — file format (canonical, single source of truth)` keeps its heading and format. Change who writes and archives: in planning the flow host writes the questions on both routes, and in a terminal it archives a pair once it was used; a session writes no question of its own. Its references to Override 2(a) name the flow host for the task flow, and the user-review flow's stay.

**Verification:**

- `git grep -nE "Override [2-7]" -- plugin/instructions/task_plan_writing_instructions_autonomous.md plugin/commands/branch-start-plan-autonomous.md` names the user-review file's section only.
- `git grep -n "task_plan_writing_instructions_autonomous" -- plugin` shows no citation of a removed heading outside `plugin/docs/`, which Task 20 corrects.
- Each removed rule is one the graphs or the flow host hold, or stands in the implementation fork; none is lost that the session still acts on.
