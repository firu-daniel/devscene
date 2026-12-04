### Task 8 — Retire step 4a and restate who creates the ledger in the plugin contracts

**Goal:** Bring the three plugin contracts that describe the setup session, and the ledger's creation under script-driven planning, in line with what Tasks 1–7 built. The watcher no longer launches the step-4a session. Under the pilot, the driver's `task_setup` graph creates the ledger ahead of the screen and marks `P0` after it. Write each change in `.claude/context/plugin.md` → `## Writing agent prose` terms: a rule stated once, wire literals and cited headings byte-for-byte.

**Depends on:** Task 7, after which nothing launches a session carrying `PLANNING IS SCRIPT-DRIVEN ON THIS LAUNCH`. The behaviour the prose describes, built by Tasks 3–6:
- `write_ledger` lays down the §1.3 task-engine template with its `## Run mode` block. The `phases:` line comes from `devscene.config.json`; the `remote-skipped:` line from the driver's `--remote-skipped`, which the watcher passes in a job whose `phases.qa` is `true`.
- It writes the `- graph-hash:` line in that same write, plus the seeded `[-]` entries, and `P0` `[ ]`.
- `commit_ledger` commits it with `commit-on-branch.sh --artifact ledger`, with no `--push`. A commit and its push stay two effects. The ledger reaches the remote through the planning row's drive-start publish (`[plan-drive] publish: pushed`).
- After a clear screen, `mark_screened` flips `P0` to `[x]`, and the `commit_marked` node commits it as `--artifact ledger-flip --entry P0` (`chore: Flow progress P0 for <branch>`).
- The graph-change gate still writes the line on a ledger that has none, and on a `continue` answer.

**Where this layer stops.** The non-pilot path is unchanged: the engine session's `## Override 5` in `plugin/instructions/task_plan_writing_instructions_autonomous.md` still creates the ledger with `P0` `[x]`, and this task does not touch it. The developer documents under `docs/` are **Task 9**'s.

### Targets

- `plugin/commands/branch-start-plan-autonomous.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/prompt_injection_screen.md`

**Work:**

- [ ] `branch-start-plan-autonomous.md`:
  - Delete step `4a.` and its three sub-steps and closing sentence.
  - In `## Context`, drop *"— except on a launch that step 4a ends after setup —"*.
  - Before deleting the literal, run `git grep -n 'step 4a\|4a\.' -- plugin` and repoint or drop every citer the grep prints.
- [ ] `autonomous_pause_and_ledger.md` → `### 1.3 Templates`, the `## Run mode` paragraph's graph-hash sentences:
  - **Who writes the line.** Under script-driven planning, the run driver's `task_setup` graph writes it in the ledger's creation write. The driver's graph-change gate writes it on a ledger that has none, such as one the engine session created, and again on a `continue` answer.
  - **What stays.** Keep *"neither fenced template carries it"*, *"the fork's create path never lays it down"* and *"a resume never rewrites it"*.
  - **The commit.** At creation the line is committed with the ledger. Otherwise it is committed through `--artifact graph-hash`.
- [ ] `autonomous_pause_and_ledger.md` → `### 1.4 Creation` and `### 1.5 Who flips`:
  - Under **Task engine**, add the script-driven creation path once:
    - the driver's `task_setup` graph creates the ledger before the screen and commits it with `--artifact ledger`, with no `--push`. This is the one creation commit that departs from §1.6's creation call `--artifact ledger --push`. The planning row's drive-start publish pushes it. Leave §1.6's own call unchanged: the engine session and the user-review fork still use it.
    - the `remote-skipped:` line is taken from the driver's `--remote-skipped`;
    - `P0` is seeded `[ ]` and flipped `[x]` once the screen is clear, committed as `chore: Flow progress P0 for <branch>`.
  - Under **The screen entry.**, qualify *"A launch whose screen parks writes nothing to the ledger"* to the engine session's path. Under the driver, the ledger is already committed with `P0` `[ ]` when its screen parks.
  - In `### 1.5`, the `P0` writer sentence names the run driver's setup graph as writing the entry, not only appending record lines.
- [ ] `prompt_injection_screen.md`:
  - In the paragraph opening *"Under script-driven planning, the run driver's task setup graph runs it again"*, drop *"after the setup session's"* and *"Because the session screens first, the driver's `plan` normally reports `clear`"*.
  - State instead that under the pilot the driver's screen is a launch's first. The engine session's own step-4 screen then normally finds every file recorded and dispatches nothing. The driver writes the ledger before its screen runs, and marks the screen entry `[x]` once `plan` reports `clear`.

**Verification:**

- `git grep -n 'SCRIPT-DRIVEN ON THIS LAUNCH\|after the setup session\|first drive of a ledger' -- plugin` prints nothing.
- Every heading another file cites in the three edited files is byte-identical to before. Re-derive the citers of `### 1.3 Templates`, `### 1.4 Creation` and `### 1.5 Who flips` with `git grep -n '### 1.3 Templates\|### 1.4 Creation\|### 1.5 Who flips'`; every hit still resolves.
- `devscene-flow-host/tests/core_agreement.py` → check 15 still finds the task-engine block under `### 1.3 Templates` unchanged, so Task 1's alignment test still holds. The fenced template is not edited.

**Deviations from plan:**
- The check-15 bullet names a test this unit neither created nor edited (`devscene-flow-host/tests/test_core_agreement.py` runs `core_agreement.py`), so it was not run: deferred to the Run gates phase, whose `commands.test` runs it. The claim rests on `git diff -U0 plugin/instructions/autonomous_pause_and_ledger.md`: its hunks start at old lines 203, 235, 275 and 286, all below the fenced templates under `### 1.3 Templates`, so no fenced line changed.
- The **Task engine** bullet under **The screen entry.** (*"the creation write lays `P0` down `[x]`"*) was left as written: the new script-driven paragraph in `### 1.4 Creation` states the driver's `[ ]`-then-flip path once, and the plan asked only for the screen-park bullet to be qualified.
