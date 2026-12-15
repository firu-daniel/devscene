### Task 13 — Describe the run summary in the plugin's flow documents

**Goal:** Bring the plugin's own flow description and the autonomous engine command in line with the new closing step. A task run now ends by writing and committing `<state_dir>/run_summaries/<branch>.md`, whose task-run section is the Done summary. Agents' corpus-staleness reports reach it through the run reports record.

**Depends on:** Task 12, which made `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override L — the run summary file (autonomous fork only)` the owner of the closing step:

- after the `D` flip, a `run-reports` commit;
- `bash <scripts_dir>/run-summary.sh write <branch>`;
- a `run-summary` commit;
- the Done summary as the printed section plus the session's witnessed lines.

Also Task 11, which made `plugin/instructions/run_reports.md` → `## Recording a report` the owner of the in-session record step. These documents cite those two owners and restate neither.

**Where this layer stops.** This task edits the plugin's description, not its contracts. If wording here disagrees with Override L or the module, the instruction file is right, and this task changes the description. The user-review engine's command and documents are not this branch's work.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md` → **6. The closing phase (Phase D).**, and `## The wiring table`
- `plugin/commands/branch-start-plan-autonomous.md`, the paragraph opening *"Per-run statistics and the Done summary stay **per-run-copy**"*
- `plugin/instructions/run_reports.md` → `## Who may cite this` (one roster entry)

**The roster rule.** `plugin/instructions/run_reports.md` keeps a `## Who may cite this` roster of every plugin document that points at it, and Task 11 wrote it with the two autonomous forks. The wiring-table row below makes `plugin/docs/AUTONOMOUS_FLOW.md` a citer, so the same edit adds it to that roster. Task 11 created the module; this task edits only that roster.

**Work:**

- [ ] `AUTONOMOUS_FLOW.md` §6: after *"then the clarification digest,"*, say the task engine then writes the run summary file and commits it. Its task-run section is the Done summary that ends the session at "branch ready for review". It is one file per branch, each run appending its own section, and a script writes it from the run's artifacts and the committed reports record. Name Override L as the owner, and add no detail Override L states.
- [ ] `AUTONOMOUS_FLOW.md` → `## The wiring table`: add one row, *"Run summary file — the Done summary's committed form, and the record of agents' corpus-staleness reports"*, pointing at:
  - `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_autonomous.md` (Override L);
  - `${CLAUDE_PLUGIN_ROOT}/instructions/run_reports.md`;
  - `<scripts_dir>/run-summary.sh`.

  Put it in the table's existing order, beside the Phase-D rows, and match their cell form. In the same edit, add `` - `${CLAUDE_PLUGIN_ROOT}/docs/AUTONOMOUS_FLOW.md` `` to `plugin/instructions/run_reports.md` → `## Who may cite this`, in that list's own form and order.
- [ ] `branch-start-plan-autonomous.md`: the per-run-copy sentence gains that the run summary file is written inside the run copy and committed on the branch, so unlike the transcript it survives the run copy. Keep the sentence's other claims unchanged.

**Verification:**

- The tree guards over `plugin/**/*.md` pass, run as `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 7 states.
- `grep -n "run_summaries\|run-summary.sh\|run_reports.md" plugin/docs/AUTONOMOUS_FLOW.md plugin/commands/branch-start-plan-autonomous.md` shows each edit.
- `grep -rln "instructions/run_reports.md" plugin` lists only documents on `run_reports.md`'s own roster, plus the module itself, and `plugin/docs/AUTONOMOUS_FLOW.md` is among them.
- Every `${CLAUDE_PLUGIN_ROOT}/…` path you added resolves to a file under `plugin/`. List them with `grep -on '\${CLAUDE_PLUGIN_ROOT}/[A-Za-z_/.-]*' plugin/docs/AUTONOMOUS_FLOW.md`.

**Deviations from plan:**

- The roster grep `grep -rln "instructions/run_reports.md" plugin` also lists `plugin/instructions/agent_return_contract.md` and `plugin/instructions/main_repo_resolution.md`. Neither cites `run_reports.md`: each lists it as a citer on its **own** `## Who may cite this` roster. Every other match is on `run_reports.md`'s roster, and the module itself does not match its own path. `cli/test/agent-return-schemas.test.mjs` → *"the plugin files naming the module equal its ## Who may cite this roster"* passed.
- The wiring-table row's first cell adds the parenthetical `(canonical; `Override L` in the task engine's **autonomous** fork)` after the plan's piece text. This matches the form of the Phase-D rows beside it, which are the Override H/I/J rows.
