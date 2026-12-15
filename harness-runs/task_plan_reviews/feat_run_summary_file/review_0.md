# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **Task 11 (`task_11_plan.md`) — the new `run_reports.md` module cites two roster-guarded modules, and no task adds it to either roster**
   Task 11's module cites `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` in step 2. Its `<MAIN_REPO>` row also resolves through `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md`, worded as the autonomous fork's row words it, so the module carries the `<MAIN_REPO>` resolution clause. Both modules keep a `## Who may cite this` roster, and a tree guard over `plugin/**/*.md` holds each roster equal to the set of files that cite it:
   - `cli/test/agent-return-schemas.test.mjs` → the test *"the plugin files naming the module equal its ## Who may cite this roster"*, which reports `<file> names the module but is not on its roster`.
   - `cli/test/main-repo-resolution-corpus.test.mjs` → case `main-repo-resolution-clause`, whose expected carrier set is built from the roster (`readRoster`), and case `main-repo-resolved-values-row`, which requires each non-`EXEMPT` roster member to carry `MAIN_REPO_ROW` byte for byte.

   Task 11's `### Targets` names neither `agent_return_contract.md` nor `main_repo_resolution.md`. Task 12 does not edit them either. Task 11's own Verification runs the point-7 guards, and those guards fail.
   **Raised against:** "Write the return object, as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` reads it" / "`<MAIN_REPO>` resolves as `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Resolved values` words it, through `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md`"
   **Must hold:** Every plugin file Task 11 makes cite `agent_return_contract.md` or carry the `<MAIN_REPO>` resolution clause is listed in that module's `## Who may cite this`, in the same task, so the roster guards over `plugin/**/*.md` pass after Task 11.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 11 and runs the point-7 tree guards, then `agent-return-schemas.test.mjs` fails with `plugin/instructions/run_reports.md names the module but is not on its roster`, and `main-repo-resolution-corpus.test.mjs` fails its `main-repo-resolution-clause` `deepEqual` with `run_reports.md` absent from the roster-derived expected set.
   **Fix:** In `task_11_plan.md`, make these changes:
   - Add `plugin/instructions/agent_return_contract.md` → `## Who may cite this` to `### Targets`, with a Work bullet appending `` `${CLAUDE_PLUGIN_ROOT}/instructions/run_reports.md` ``.
   - Add `plugin/instructions/main_repo_resolution.md` → `## Who may cite this` the same way. That bullet also updates the roster's "no document beyond these 28" count.
   - State that the module's `<MAIN_REPO>` `## Resolved values` row is the byte-identical row that `main-repo-resolution-corpus.test.mjs` calls `MAIN_REPO_ROW`, literal-spelling sentence included.

   Then re-execute the register's derivation entries and add rows for the two roster sites.

2. **Task 5 (`task_5_plan.md`) and Task 1 (`task_1_plan.md`) — the run reports record stays uncommitted across a multi-row drive, so a later `--unit` commit sweeps it in as work**
   Task 5 writes the record inside `NodeSessions._observe` as each return arrives, but commits it only in `run_driver.py`'s `finally`. One drive walks several rows: `host/engine_run.py` → `run_engine` loops `while index < len(request.table)` and continues past a `handed_off` row. So a `branch-reviewer` return recorded on row `B` leaves the record dirty while a later row's unit loop commits through `commit-on-branch.sh --unit`. The `C` row's code-review fixes are one example; `C2`'s skeptic return before `C2f`'s fix commits is another.

   `--unit` stages every changed or untracked path except the observations file. That one is left out precisely because *"the run driver keeps it uncommitted until its drive ends"* (`cli/templates/scripts/commit-on-branch.sh` header; `unit-commit-lib.sh` → `ucl_stage_set`, its `<observations_rel>` argument). Every other path counts toward `UCL_WORK_COUNT`. Task 1 adds no such exclusion for the record.
   **Raised against:** "In the `finally`, after `await observations.finish()`, call `await commit_run_reports(...)`" (Task 5) / "`ucl_artifact`: add the two `case` arms" (Task 1, which leaves `ucl_stage_set`'s exclusion unchanged)
   **Must hold:** No `--unit` commit ever stages `<state_dir>/run_summaries/<branch>_reports.json` or counts it as a work file, whatever row of the drive wrote it.
   **Class:** Wrong behaviour
   **Failure:** If the run driver records a `branch-reviewer` return on row `B` and then commits a review-fix unit on row `C` in the same drive, then that `fix: Code review finding K — …` commit carries the reports record. A unit whose implementer changed nothing would then pass the wrapper's work check (`UCL_WORK_COUNT` ≥ 1) and tick with the record as its only "work".
   **Fix:** Make one of these changes:
   - In `task_1_plan.md`, extend `commit-on-branch.sh`'s unit path (and the `ucl_stage_set` call that passes `observations_rel`) to leave out the `run-reports` path exactly as it leaves out the observations file. Add a `cli/test/commit-on-branch-unit.test.mjs` case that plants a dirty record beside a unit change and asserts the record is neither staged nor counted. Update the wrapper header's sentence about the observations file.
   - Or, in `task_5_plan.md`, commit the record through `commit_run_reports` right after each `record_report` that changed bytes, rather than only at drive end. Add a drive case (row `B` then a unit commit) asserting the unit commit's tree does not contain the record.

3. **Task 6 (`task_6_plan.md`), rendered by Task 8 (`task_8_plan.md`) — a failed best-effort step renders as "nothing to write"**
   The task prompt's Phases item requires the outcome forms *"nothing to write, failed with its cause"*. It also requires that *"Where a source cannot be reached, the line says so and does not fall back on 'none'"*. Task 6 defines `NothingToWrite()` as *"the step's ledger entry is `[x]` and its file is untracked or absent; for docs, no `docs: ` commit"*. It gives a failure form to statistics alone (`NotWritten`).

   Yet the ledger marks `Do`, `Dc` and `Dd` `[x]` on failure too (`ledger_templates/task.md`: *"…, or failed with the cause logged"*). A first observations or digest write whose commit is refused leaves the file untracked (`plan_orchestration_instructions_autonomous.md` → commit points 5, 11 and 12: *"an untracked first write is left alone on a refusal or failure"*). So the file holds content the run failed to commit, and the plan reports "nothing to write". For docs, "no `docs: ` commit" cannot tell a failed phase from an empty one, so the line states a fact the source does not establish.
   **Raised against:** "`NothingToWrite()` — the step's ledger entry is `[x]` and its file is untracked or absent; for docs, no `docs: ` commit."
   **Must hold:** The observations, digest and docs lines never read "nothing to write" when the artifacts show the step wrote something that did not land, or when they cannot tell nothing-to-write from a failure. Such cases render a not-committed or failed form whose cause is stated as only in the run log, as `NotWritten(None)` does for statistics.
   **Class:** Wrong build
   **Failure:** If the running program reads a branch whose `Do` is `[x]` and whose `<state_dir>/improvement_observations/<branch>.md` is present but untracked after a refused commit, then the committed summary says `- **Improvement observations:** nothing to write`, where the prompt requires the failed form.
   **Fix:** In `task_6_plan.md`:
   - Split `NothingToWrite` so that it applies only when the file is absent.
   - Map a present-but-untracked observations or digest file to a not-committed form, either `NotWritten(None)` generalised beyond statistics or a new form, with one test case per step.
   - For docs with no `docs: ` commit and `Dd` `[x]`, use a form that says the run log holds whether the phase wrote nothing or failed, or state the rule that settles it from an artifact.

   In `task_8_plan.md`, add that form's rendered line and its literal-expected test case.

4. **Story index (`feat_run_summary_file_story_plan.md`) `## Scope register` row 5 — `docs/development.md`'s headless-run check stops passing, and the row says it stays true**
   Row 5 disposes `docs/development.md` as `no-change`: *"The run summary's QA line keeps that wording (Task 6/8), so the check stays true."* That document's hand-run check passes only when *"the Done summary carrying the `QA (Phase E): skipped` line"*. Task 8's template renders the QA phase line as `- **QA:** {qa}`, giving `- **QA:** skipped — this run was launched headless …`. Task 12 makes that section the Done summary. So the string `QA (Phase E): skipped` no longer appears in a correct run's Done summary. This is disposition (iii): the site is a row, and its disposition is wrong. No `## Rejected findings` entry covers it.
   **Raised against:** "| 5 | `docs/development.md` (… the headless-run check's \"Done summary carrying the `QA (Phase E): skipped` line\") | — | D1, D3 | `no-change` | The run summary's QA line keeps that wording (Task 6/8), so the check stays true."
   **Must hold:** After this branch, `docs/development.md`'s headless-run check names a line the new Done summary actually carries. Row 5's disposition and reason match the rendered text.
   **Class:** Wrong action from operative text
   **Failure:** If a maintainer runs `docs/development.md`'s headless-run check on a correct headless task run after this branch, then the check fails: the Done summary carries `- **QA:** skipped — …` and no `QA (Phase E): skipped` line.
   **Fix:** In the story index, change row 5 to `change`, owned by Task 15. In `task_15_plan.md`, add `docs/development.md` to `### Targets`, with a Work bullet rewording the check's Done-summary clause to the rendered QA line and the `/devscene:branch-qa-test <branch>` owed-before-merge line.

   Alternatively, in `task_8_plan.md`, keep the literal `QA (Phase E): skipped` prefix in the rendered `HeadlessSkipped` line, and correct row 5's reason to cite that.

## Should Fix
1. **Task 6 / Task 8 — `QaPassed` drops two clauses of today's QA "passed" arm.** The core's `### D.2 Done summary` QA bullet appends `; N test(s) blocked — Test <T> — <cause>` to the passed arm. A session that did not walk the round reads those ids off the still-`[ ]` entries of `<ui_test_index>`. It also appends `liveness unverified`. `QaPassed(round, fixed)` carries neither, so a passing QA round with blocked tests reads as a clean pass. At minimum, carry the blocked test ids, which are readable from the UI-test index, with the cause worded as unreachable to the script.
2. **Task 12 (`task_12_plan.md`) — "the core's `### 1.8` completion check".** `plan_orchestration_instructions_core.md` has no `### 1.8`. The heading is `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.8`, as register row 12 says. Name that file, so Override L's citation resolves.
3. **Task 15 (`task_15_plan.md`) — "Keep the quoted wording, which is unchanged."** The `docs/remote-execution.md` bullet quotes `QA (Phase E): skipped — …`. Task 8 renders `- **QA:** skipped — …`, so the quoted prefix changes. Restate the quote as the rendered line, or follow whichever resolution Must Fix 4 takes.
4. **Story index `## Scope register` — corpus targets that no derivation entry reaches.** These plan targets are durable corpus text with no row:
   - `plugin/agents/branch-reviewer.md` and `plugin/agents/skeptic-reviewer.md` (Task 2);
   - `plugin/schemas/branch-reviewer.return.json` and `plugin/schemas/skeptic-reviewer.return.json` (Task 2);
   - `devscene-flow-host/README.md` → `## The command line` (Task 9);
   - the new `plugin/instructions/run_reports.md` (Task 11);
   - the new `cli/templates/state-dir/run_summaries/README.md` (Task 1);
   - `.claude/context/conventions.md` → `## Commit-message policy`. This is a conventions-document site, which takes `no-change`, with the two missing fixed subjects in the reason cell as corpus staleness.

   A corrected entry strictly wider than D1–D4 adds a command reaching these. One example is `git grep -lE 'Record clarification digest for|### Return fields|## The command line' -- plugin/agents plugin/schemas .claude/context devscene-flow-host/README.md`, filtered by the scope predicate. The other way is an explicit "plan targets that are corpus text" procedure entry (artifact: the per-task `### Targets` lists; traversal: each target line; decision rule: a durable corpus file). Rows are owed for every site it reaches.

## Nice to Have
1. **Task 5 (`task_5_plan.md`) and Task 1 (`task_1_plan.md`) — conditional `### Targets`.** Both carry targets that join only "if" a grep hits: `test_driver_return_fields.py` in Task 5 and `commit-on-branch.sh` in Task 1. Both files are checkable now. Settle each before the run, so the task's target set is fixed.
