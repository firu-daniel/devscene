# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **Task 10 (`task_10_plan.md`) — adding `run-summary.sh` to `OUTER_LOOP_SCRIPTS` breaks `cli/test/init.test.mjs`, which no task edits**
   `cli/test/init.test.mjs` → `OUTER_LOOP_SCRIPT_FILES` is a hand-written list of every outer-loop script. Its header says it is *"Spelled out rather than imported from the shipped table"*. `writtenWrappers` subtracts that list from the `.sh` files `init` writes, and treats whatever is left as a generated wrapper. `run-summary.sh` is not on the list. Once Task 10 ships it, `init` writes it into every fixture's `scriptsDir`, so it survives the subtraction. Three assertions then fail:
   - the test *"the wrappers init wrote and the profile that allow-lists them agree in both directions"* (`assert.deepEqual(written, ['start-dev-server.sh', 'test.sh', 'typecheck.sh'])`);
   - the test *"a command init could not detect gets no wrapper, and therefore no allow entry"* (`assert.deepEqual(await writtenWrappers(dir), [])`);
   - in that same test, `assert.deepEqual(scriptPaths(profile, 'allow'), [])`, because the new agent-invocable row adds an allow entry `scriptPaths` no longer filters out.

   Every earlier outer-loop script was added to that list, `review-sweep.sh` and `prompt-injection-screen.sh` among them. Task 10's `### Targets` does not name `cli/test/init.test.mjs`. Its Verification runs only `test/run-summary-script.test.mjs` and the tree guards over `cli/templates/scripts/**`, `cli/src/**/*.ts` and `cli/test/**/*.mjs`, and `init.test.mjs` is none of those.
   **Raised against:** "`OUTER_LOOP_SCRIPTS`: add `Object.freeze({ file: 'run-summary.sh', mode: 0o755, agentInvocable: true })` beside `flow-walker.sh`."
   **Must hold:** After Task 10, every existing `cli` test passes. Any test that keeps its own list of outer-loop script names includes `run-summary.sh`, edited in the task that adds the row.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 10 and the closing `commands.test` runs `cli/test/init.test.mjs`, then the test *"the wrappers init wrote and the profile that allow-lists them agree in both directions"* fails its `deepEqual`: `written` is `['run-summary.sh', 'start-dev-server.sh', 'test.sh', 'typecheck.sh']`.
   **Fix:** In `task_10_plan.md`:
   - add `cli/test/init.test.mjs` → `OUTER_LOOP_SCRIPT_FILES` to `### Targets`;
   - add a Work bullet appending `'run-summary.sh'` to that list;
   - add a Verification bullet running `npm test --workspace cli -- test/init.test.mjs` (a file the task now edits).

2. **Task 7 (`task_7_plan.md`) — "every line containing `**Assumption:**`" collects plan prose that only quotes the marker**
   Task 7 defines the assumptions value as *"take every line containing `**Assumption:**`"*. The line form it reads is the one `plugin/agents/layer-implementer.md` → **Ask or assume.** writes: an assumption goes on *"its own `**Assumption:** <…>` line"* under the detail file's `**Deviations from plan:**` note. A per-task file whose prose only mentions the marker matches "containing" too. This branch's own `task_7_plan.md` does so on two lines:
   - *"- every `**Assumption:**` line of the per-task files, by task;"*
   - *"take every line containing `**Assumption:**`."*

   Both would be rendered under **To check in your review** as assumptions the run made. Neither is one. The task prompt asks for *"every `**Assumption:**` line in the per-task files, by task"*: the assumption lines, not every mention of the marker. None of Task 7's test cases holds a quoted, mid-line marker, so nothing catches this.
   **Raised against:** "For each `<state_dir>/task_plans/<branch>/task_<N>_plan.md`, in ascending `N`, take every line containing `**Assumption:**`."
   **Must hold:** The assumptions value holds only lines in the form the implementer writes: the line opens with the `**Assumption:**` marker, after optional indentation and an optional list marker. A line that mentions the marker anywhere else is not an assumption.
   **Class:** Wrong behaviour
   **Failure:** If the running program writes a run summary for a branch whose `task_7_plan.md` reads as this branch's does, then **Assumptions:** lists `- Task 7: \` line of the per-task files, by task;` and `- Task 7: \`.`, two entries that are not assumptions.
   **Fix:** In `task_7_plan.md`:
   - restate the match as a line whose content, after leading whitespace and an optional `- ` or `* ` list marker, opens with `**Assumption:**`, and take the text after the marker;
   - add a `tests/test_task_run_review.py` case: a per-task file carrying one real `**Assumption:** …` line and one bullet that quotes `` `**Assumption:**` `` mid-line. Only the real line is listed.

3. **Task 6 (`task_6_plan.md`), rendered by Task 8 (`task_8_plan.md`) — the QA line drops today's blocked-tests clause, which `harness-runs/lessons.md` forbids without a prompt exclusion**
   The run summary replaces today's Done summary. Today's QA "passed" arm (`plan_orchestration_instructions_core.md` → `### D.2 Done summary`, the QA bullet) appends `; N test(s) blocked — Test <T> — <cause>[, …]` when the passing round left tests blocked. A session that did not walk that round reads the ids off the tree: the `**Test <T>**` entries still `[ ]` in `<ui_test_index>`. It words each cause as unreachable. The ledger records the same case: the template's `E` entry reads *"QA passed (UI-test index all [x], or only blocked tests left / no_ui)"*.
   - Task 6 defines `QaPassed(round, fixed)` with no blocked tests.
   - Task 8 renders it as `passed on round <round>, with <fixed> finding(s) fixed across the rounds`.
   - The task prompt names no exclusion for this clause. Its only narrowing is what the *session* adds, and the blocked test ids are readable off an artifact, not something only the session witnessed.

   `harness-runs/lessons.md` → Ports and parallel implementations: *"A port keeps every output the original produced, and keeps it when the original produced it: live log lines, narration lines and observations included. Moving an output from live to end-of-session, or dropping one, is a divergence the task prompt must name."*
   **Raised against:** "`QaPassed(round, fixed)` — QA only: `E` is `[x]` with a UI-test index." / "Otherwise: `passed on round <round>, with <fixed> finding(s) fixed across the rounds`."
   **Must hold:** When `E` is `[x]` and the UI-test index still holds `[ ]` entries after a passing round, the QA line names each one, as today's passed arm does. The cause is worded as not recorded in any artifact the script reads, never omitted and never "none".
   **Class:** Broken contract
   **Failure:** If the running program writes the summary of a run whose QA passed with two tests left blocked (`E` `[x]`, two `[ ]` entries in `<state_dir>/ui_test_plans/<branch>_ui_test_plan.md`), then the QA line reads `passed on round 1, with 0 finding(s) fixed across the rounds` and names neither blocked test, an output today's Done summary produces.
   **Fix:**
   - In `task_6_plan.md`, give `QaPassed` a `blocked: tuple[int, ...]` field: the test numbers of the UI-test index's readiness entries still `[ ]` when `E` is `[x]`, read through `records/readiness.py` → `read_readiness`. Add one `tests/test_task_run_phases.py` case with two blocked tests and one with none.
   - In `task_8_plan.md`, render the clause `; <N> test(s) blocked — Test <T> — cause not recorded in any artifact; it is in the run log[, …]` after the passed arm, and omit it when `blocked` is empty. Add a literal-expected render case for each.

## Should Fix
1. **Task 12 (`task_12_plan.md`) — "the core's `### 1.8` completion check" (raised in round 0, still present).** `plan_orchestration_instructions_core.md` has no `### 1.8`. The heading is `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.8 Completion check — no Done summary over an unresolved ledger`, which this fork already cites as "canonical-doc `### 1.8`" (`## Override G`, the `D` bullet). Name that file, so Override L's citation resolves.
2. **Task 15 (`task_15_plan.md`) — "Keep the quoted wording, which is unchanged" (raised in round 0, still present).** `docs/remote-execution.md`'s bullet quotes `` QA (Phase E): skipped — this run was launched headless … `` for the task run. After Task 12 the task run prints `- **QA:** skipped — this run was launched headless …` plus the owed-before-merge `/devscene:branch-qa-test <branch>` line. That is what Task 15's own `docs/development.md` bullet states. Restate the task-run quote as the rendered lines, and keep the user-review round's quote, which Override K in `user_review_fixes_instructions_autonomous.md` still owns.
3. **Story index `## Scope register` — disposition (ii): plan targets and one mirrored copy that no derivation entry reaches.** D1–D6 re-run verbatim and close: every site they reach is a row. These durable-corpus sites are reached by none of them:
   - `plugin/agents/branch-reviewer.md` and `plugin/agents/skeptic-reviewer.md` (Task 2, `change`);
   - `plugin/schemas/branch-reviewer.return.json` and `plugin/schemas/skeptic-reviewer.return.json` (Task 2, `change`);
   - `devscene-flow-host/README.md` → `## The command line` (Task 9, `change`);
   - `cli/templates/state-dir/run_summaries/README.md` (new, Task 1, `change`);
   - `.claude/context/conventions.md` → `## Commit-message policy`. This is a conventions-document site, so it takes `no-change`. Its reason cell should record the two missing fixed subjects as `stale-rule` staleness.
   - `examples/notes-app/.claude/settings.autonomous.json`. It is a parallel copy of `cli/templates/claude/settings.autonomous.json`, which Task 10 edits, and it carries the "orchestrating session runs four of them" comment. The rendered profile also gains a `run-summary.sh` allow entry and write-protect entries. `.claude/context/conventions.md` → `## Documents of record` says this file is re-rendered whenever a token-carrying `cli/templates/` file changes. A dot-path in this tree is supervised-only to write (`docs/development.md`, gate 6a's `.claude/` paragraph). So its row is `no-change` with that reason and a named supervised follow-up, or a `Manual setup required:` entry.

   A corrected entry strictly wider than D4 is `git grep -lE 'prompt-injection-screen\.sh' -- docs plugin/docs README.md ARCHITECTURE.md cli/templates/claude cli/templates/scripts/README.md examples/notes-app/.claude ':!docs/*-research/**'`, which reaches the last site. For the rest, add a procedure entry:
   - artifact: the per-task files' `### Targets` lists;
   - traversal: each target line in task order;
   - decision rule: a target that is durable corpus text.
4. **Task 12 (`task_12_plan.md`) — new commit-point entry 20 leaves out the planning fork's record commit.** Task 11's `## Override 7 — record the plan writer's report` issues `--artifact run-reports --push` from the planning session. That is an autonomous-fork commit point too. The list is the *"single source of truth"* for those points, and entry 20 names only *"the Phase B/C2 record steps and Override L's step 1"*. Name Override 7 in `task_plan_writing_instructions_autonomous.md` in entry 20 as well.
5. **Story index (`feat_run_summary_file_story_plan.md`) — `Top risks:` runs to six sentences.** `task-plan-writer.md` → step 7 (a) admits *"2–3 sentences"*. The Context is within its 500-word cap (463 by the bullet's `awk` command). Fold each risk and its guarding task into one sentence.

## Nice to Have
1. **Task 1 (`task_1_plan.md`) — heading and readiness title differ.** The heading omits the entry's *"keep the reports record out of unit commits"* clause. Match the readiness entry.
2. **Task 5 (`task_5_plan.md`) — conditional target (raised in round 0, still present).** `tests/test_driver_return_fields.py` joins `### Targets` only "if" it lists the fields read. The file is checkable now, so settle it before the run.
3. **Task 9 (`task_9_plan.md`) — helpers imported from a test module.** Case (c) reuses *"Task 5's helpers"* from `tests/test_run_reports_drive.py`. A helper two suites share belongs in a test-support module with its own docstring (`.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, *A test-support module*), which Task 5 would create.
