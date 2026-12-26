### Task 26 — Record the decisions and update the watcher reference

**Goal:** `docs/flow-graph-walker.md` records why the typed closing steps were built this way, and `docs/watcher.md` names both readers of the closing graphs and scripts.

**Depends on:** every earlier task. The facts of each decision are in the module docstrings of `host/observations.py`, `host/closing_files.py`, `host/terminal_closing.py`, `host/statistics_run.py` and `commands/terminal_run.py` under `devscene-flow-host/src/devscene_flow_host/`.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`

**Work:**

- [ ] `docs/flow-graph-walker.md`: a new dated section, `### A task run's closing steps typed in a terminal`, after the one on its documentation phase. Each decision with its reason and its cost:
  - the call that ends the documentation phase goes on to the statistics, and the whole table is driven;
  - one typed `run` with its `returned` calls is one drive of the observations, held in the record a headless run uses, and the file is written only at its step;
  - the session's notes of the interactive tests go through a scratch file, so the session neither commits nor rewrites paths;
  - a user's change in a closing file is judged by `HEAD`, the file's own form and a digest the run keeps, and is asked about where a headless run goes on;
  - the statistics question comes before the walk, because the graph opens with its agent and no graph may change;
  - the end-of-run checks run in the user's checkout as in a docs catalog run, and leave the run's own leftovers out of their question;
  - no graph file changed, so the closing sentence in the descriptions of the four closing graphs, that the run driver is their only reader, is out of date until each changes for another reason.
- [ ] The same section, which older statements it supersedes, those of the documentation phase's entry on what stays the session's and on the session's observations among them. What still follows the session's instructions is the interactive tests, and a user-review round typed in a terminal.
- [ ] Then what no real session has shown yet, with the suites that hold it until then: the `test_terminal_closing*` suites, `test_terminal_observations_agreement.py`, `test_terminal_statistics_row.py` and `test_closing_files.py`. No suite holds that a session writes its notes of the interactive tests; what becomes of the file is held.
- [ ] `docs/watcher.md`: the script-table rows of `flow-walker.sh`, `run-summary.sh` and `commit-on-branch.sh`, a row for the four closing graphs with both readers, and every sentence that ends a typed task run's drive at the documentation phase. Where it describes the observations record, that a typed run of the branch uses the same file.

**Verification:**

- Each path and symbol the new section names exists, and no older decision's text is rewritten.
- `git grep -nE "until its documentation phase|after .Dd." -- docs/watcher.md` finds no sentence that ends a typed task run there.
- The tree guards these files select pass, each run through the single-file command.

**Deviations from plan:**

- `docs/watcher.md` described the observations record nowhere. **Assumption:** the plan wants the fact stated all the same, so **Where node streams land.** now names `observations.json` and says that a typed run uses the same file; reversible, since it is two sentences of prose.
- The `run-summary.sh` row cited `## Override L — the run summary file (autonomous fork only)` of the orchestration fork, a heading this branch removed. The citation is removed with the row's update.
