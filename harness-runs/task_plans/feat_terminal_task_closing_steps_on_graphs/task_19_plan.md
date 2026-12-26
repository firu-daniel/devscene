### Task 19 — Give the session the run's end instead of its closing steps

**Goal:** The session of a typed task run knows that the flow host drives the run to its end, what it does itself, and what it shows the user when the run is done.

**Depends on:** Task 8. What the session meets: `action: done` with `next: E` when the interactive tests are open, as today. Otherwise the run is over: `action: done` carries `summary: <path>` when the summary is committed, and no `summary:` line when it could not be written or committed, which a `note:` then explains. A run that was already finished prints a `note:` that says so. The questions of the closing steps and of the end-of-run checks come as `action: ask`.

**Where this task stops.** The orchestration fork is Task 20's.

### Targets

- `plugin/commands/branch-start-plan-autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- `plugin/instructions/terminal_walk.md`

**Work:**

- [ ] `task_plan_writing_instructions_autonomous.md` → `## The session's part`: the flow host takes every step but the interactive tests. On `action: done` with no `next:` line the session shows the user the `## Task run` section of the file `summary:` names, word for word, or, without that line, the notes that say why there is none; says when the run was already finished; and closes with the optional next step, `/devscene:branch-user-review <branch>: <your observations>`, with the pointer to `${CLAUDE_PLUGIN_ROOT}/samples/sample_user_review.md`. It starts no fix cycle. The title names what the file now covers.
- [ ] The same file → `## Clarification channel`: the part of a typed task run the flow host drives is all but the interactive tests, wherever the part is listed. No heading changes.
- [ ] `branch-start-plan-autonomous.md`: the `description:`, `## Context`, step 5 and step 6. Step 7 goes. `## Retaining improvement observations — read before step 1` goes too, since the flow host records what its calls did; Task 20 gives the session its duty for the interactive tests where it runs them.
- [ ] `terminal_walk.md`: the `action: done` bullet, whose `summary:` and `next:` lines now both occur in a task run, and any bound that speaks of what follows the walk.

**Verification:**

- Followed literally, the two files take a run from the first command to its shown summary with one typed command in each of four cases: interactive tests on or off, documentation phase on or off.
- Every sentence is an instruction its reader acts on, and no file tells the session to write, commit or tick a closing step.
- The tree guards these files select pass, each run through the single-file command.

**Deviations from plan:**

- **Assumption:** the session says the run was already finished only when its first call ended in `action: done`. The flow host prints that note for every `run` that drives no table row (`EngineOutcome.already_finished`), which includes the `run` after an answered end-of-run question, where this session itself finished the run. Reversible: one sentence in `## The session's part`.
- **Assumption:** the notes that explain a missing summary may come from an earlier call of the session, for the same reason, and with no such note the session says that the branch holds no committed summary. Reversible: two sentences in the same step.
- `## Clarification channel`: the task-flow bullet on other origins now says that a session reads no pair, since the closing step that read them is the flow host's.
