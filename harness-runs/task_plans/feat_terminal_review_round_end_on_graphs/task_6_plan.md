### Task 6 — Carry the shared planted round on to its end

**Goal:** `RoundPlanningRun` drives a planted round to its end on both routes, so that the suites of the last two steps can compare, cut, refuse and hold them.

**Depends on:** Task 4: a typed round goes through `R5c` and `R5` and ends with no entry open.

**What is there**, in `tests/round_planning_run.py`:

- The planted commit wrapper takes the round's artifacts up to `observations`. `TICKING_COMMITS` names the commits that can be killed once their entry is ticked.
- `stops_after(<entry>)` writes a `STOP` once the commit that ticks the entry landed. `drive_headless(until=…)` runs the driver inside it.
- `plant_documented` commits a round with every entry up to `R5d` resolved. `resolve_closing_steps` commits `R5s` and `R5o` ticked.
- `task_planning_run.py` has the task run's counterparts: its wrapper takes `clarification-digest` and `run-summary`, and `Outcome.summary` keeps the summary's text apart.
- `devscene_run_report.commands.run_summary` can be run as a module. It needs only the standard library and `devscene_flow_host.records`.

### Targets

- `devscene-flow-host/tests/round_planning_run.py`
- `devscene-flow-host/tests/test_round_planning_run.py`

**Work:**

- [ ] The wrapper takes `clarification-digest` with the tick of `R5c` and `run-summary` with that of `R5`, neither with a `--path`, and the lone ticks of both. The kills, refusals, held pushes and lost branches reach these commits by the names `clarification-digest-R5c`, `run-summary-R5`, `ledger-flip-R5c` and `ledger-flip-R5`.
- [ ] The main checkout's `run-summary.sh` runs the real command: this checkout's `devscene-run-report/src` and `devscene-flow-host/src` on `PYTHONPATH`, `sys.executable -m devscene_run_report.commands.run_summary` with the script's arguments. So the section compared is the one a round gets. Nothing of that package is imported in this process. It refuses any call but `write-round feat_x`, and can be made to fail as the task run's can.
- [ ] `stops_after` and `drive_headless(until=…)` take `R5c`. Without `until`, a new argument value lets the headless drive go to its own end, with no `STOP`.
- [ ] `plant_observed` commits the files of `plant_documented` with `R5s` and `R5o` resolved, with optional question and answer files, an earlier digest and an earlier summary. `resolve_closing_steps` commits `R5c` and `R5` ticked too, so that a typed drive with nothing left to do still ends by itself.
- [ ] Update the module docstring: the rows covered, the real summary command, and what stays out.

**Verification:**

- `test_round_planning_run.py`: one planted round driven to its end each way; the summary holds `## User-review round 1` written by the real command; each new commit name killed, refused and held once; a call the wrapper or the script does not take fails its case.
- The existing cases of that file pass, those about `resolve_closing_steps` with the two more ticks.
- No module under `tests/` imports `devscene_run_report` (`.claude/context/devscene-flow-host.md` → `## What it may depend on`): `git grep -nE "^[[:space:]]*(from|import) devscene_run_report" -- devscene-flow-host/tests` finds nothing.

**Deviations from plan:**

- Two existing cases of `test_round_planning_run.py` expected the hand-over at `R5c` that Task 4 removed, and failed before this task's change. They now end inside `stops_after("R5o")`. The first then has one more commit of the observations file, made by the stopped call at its end, which the case states as a literal.
- `test_round_planning_run.py` had no case about `resolve_closing_steps`. One was added, with all four ticks.
- **Assumption:** the new argument value for a headless drive to its own end is `until="R5"`, as `task_planning_run.py` takes `until="D"`. `stops_after("R5")` is refused. Reversible: one name in a test-support module.
- **Assumption:** the wrapper refuses the call without a tick that the digest and completion steps make after a ref lock, because the planted wrapper never answers one. Reversible: one more accepted form.
