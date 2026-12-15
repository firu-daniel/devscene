### 4. Move the run-summary `write` path out of the GraphScene host, or record the scope decision

**Site:**
- `devscene-flow-host/src/devscene_flow_host/commands/run_summary.py` → `WRITE_VERB` and the `write` path through `host/run_summary.py` → `render_task_run_section` / `append_task_run_section`, with `host/summary_templates/task_run.md`.
- The readers that serve only that path: `records/task_run_phases.py` and `records/task_run_review.py`.
- `devscene-flow-host/README.md` → `## What it is`, the sentence this branch adds: *"and `devscene-run-summary`, which an engine session runs to write the run summary and record an agent's report"*.

**Grade:** Should Fix. The scope rule's failure sentence cannot be completed with an observable wrong result: the command works as built. The fix also needs a decision an implementing run cannot make alone (see the fix).

**Problem.** The layer's scope is stated in two places:
- `.claude/context/devscene-flow-host.md` → `## What this layer is, and what it is not`: the layer is *"the harness's GraphScene host"*, and *"a DevScene Python integration that does not feed GraphScene, has drifted out of this layer"*.
- `.claude/context/conventions.md` → `## The layers`: `devscene-flow-host/` *"holds only the code that feeds GraphScene the harness's configuration, records, predicates, hooks and functions, the harness's executor …, and the commands over it; any other DevScene Python integration gets its own `devscene`-prefixed package rather than a place there"*. That document's `### Where a new responsibility goes` table repeats the rule.

The branch splits cleanly against that scope:
- **In scope: the `report` route.** `host/node_sessions.py` records a `Completed` launch's return through `host/run_reports.py` → `record_report`, and the run driver commits the record at drive end. This is the harness's executor observing GraphScene's launches.
- **Out of scope: the `write` route.** It feeds GraphScene nothing:
  - no graph declares a function node for it, and no phase-table row runs it;
  - an engine session calls it through `run-summary.sh write <branch>` (`plugin/instructions/plan_orchestration_instructions_autonomous.md`, Override K);
  - it reads the ledger, `git` and the branch's artifacts and renders a Markdown report.

That is the shape the two documents send to its own `devscene`-prefixed package. The README sentence the branch adds does not authorise it. The same `## What it is` paragraph still says *"Any other DevScene Python integration gets its own `devscene`-prefixed package rather than a place here"*, so the README now contradicts itself. `.claude/context/devscene-flow-host.md` cites that README as its source and was not changed.

The task prompt does not license the placement either. It asks for *"a script"* that *"writes the file"* (`harness-runs/task_prompts/feat_run_summary_file_task_prompt.md`, the scope sentence and the decision on line 10). It names no package.

**Fix.** Settle the decision first. The rule-source documents leave only two routes, and an implementing run may take only the first by itself.

1. **Relocate (implementer-actionable).** Create a `devscene`-prefixed package for the summary writer, for example `devscene-run-summary/`, with `src/devscene_run_summary/`. It needs everything `.claude/context/conventions.md` → `## What accompanies a new unit of each kind` → *"A Python package"* requires:
   - its `layers` entry in `devscene.config.json`;
   - its row in `scripts/python-service.sh`'s package table;
   - its gate 13 legs in `docs/development.md`;
   - an `undescribed-layer` entry raised for the supervised `/devscene:analyze` pass. The implementing run never writes that package's conventions document.

   Then:
   - Move `commands/run_summary.py`'s `write` verb into it, together with `host/run_summary.py`, `host/summary_templates/task_run.md`, `records/task_run_phases.py` and `records/task_run_review.py`, and their suites (`tests/test_run_summary.py`, `tests/test_task_run_phases.py`, `tests/test_task_run_review.py`, and the `write` cases of `tests/test_run_summary_command.py`).
   - Keep the `report` verb and `records/run_reports.py` / `host/run_reports.py` in `devscene-flow-host`, since the driver route shares them.
   - Ship the new package beside the flow host the way `cli/src/flowHost/layout.ts` and `stage.ts` ship the others, and launch it through `hr_flow_host_exec` from `cli/templates/scripts/run-summary.sh`.
   - Remove the README sentence that claims the `write` verb for this package.
2. **Keep it here (maintainer decision, not the fix loop's).** If the maintainer rules that the run summary belongs to the host, the change is to the rule, not the code. Raise a `stale-rule` entry for a supervised `/devscene:analyze` re-run or a hand edit of `.claude/context/devscene-flow-host.md` and `.claude/context/conventions.md` → `## The layers` that widens the layer's scope to name run reporting. In the same change, reword `devscene-flow-host/README.md` → `## What it is` so it no longer contradicts itself. The implementer must not edit either conventions document.

If the fix loop reaches this item without that decision, park it as a question naming these two routes, rather than picking one.

**Scope decision (recorded by the implementer):** Route 2, keep it here (`harness-runs/clarifications/feat_run_summary_file/answer_6.md`, screened per the ledger's `P0` entry).
- The ruling in `answer_6.md` replaces the route 1 ruling of `answer_3.md` and the deferral of `answer_5.md`. The deferral changed no file, so its unit commit escalated `no_work` (`question_6.md`); the maintainer then ruled that run reporting belongs to the host on this branch.
- What stays: the `write` verb, `host/run_summary.py`, `host/summary_templates/task_run.md`, `records/task_run_phases.py`, `records/task_run_review.py` and their suites stay in `devscene-flow-host`.
- What changed: `devscene-flow-host/README.md` → `## What it is` now names run reporting — `devscene-run-summary`'s `report` and `write` verbs — in the package's scope sentence, and the "any other DevScene Python integration" sentence now excludes one that reports on the run, so the paragraph no longer contradicts itself.
- Not edited, per the ruling: `.claude/context/devscene-flow-host.md` and `.claude/context/conventions.md`. Each is reported as a `stale-rule` corpus staleness entry in the implementer's return `flags`:
  - `.claude/context/devscene-flow-host.md` → `## What this layer is, and what it is not`: "a DevScene Python integration that does not feed GraphScene, has drifted out of this layer" owes run reporting as a restatement.
  - `.claude/context/conventions.md` → `## The layers` (`devscene-flow-host/` bullet) and `### Where a new responsibility goes`: "holds only the code that feeds GraphScene …" owes run reporting as a restatement.
- **Deviations from plan:** The fix's route 2 assigns the conventions-document change to a `stale-rule` entry or a hand edit; the implementer raised the entries and made no edit to either document.
