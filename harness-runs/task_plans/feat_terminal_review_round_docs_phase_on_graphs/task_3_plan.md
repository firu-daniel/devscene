### Task 3 — Run the round's docs row in a typed round

**Goal:** `run_review_docs_row` drives a typed round's documentation phase over the headless graph, functions and prompts, for the round it is given. It hands each agent to the session, keeps the user's files, and takes no older round's answer for its own.

**Depends on:** Task 2: `DocsSurveyFunctions(…, users_checkout=True)`, with which the clean-up of `leave_clean` returns only the run's own files.

**What is there.**

- `run_docs_row` (`host/docs_survey_run.py`) already takes a `terminal`: the agents go to the session through `TerminalExecutor`, the row's state is kept between two calls by `host/docs_row_state.py`, and `GuardedDocsFunctions` asks before a function touches the user's files. It takes the run's section and the ledger entry as arguments.
- `ScreenedExecutor` (`host/terminal_docs_phase.py`) asks `require_screened_prompt`, the task run's check, before each agent. A round's check is `require_screened_fixes(repo_root, state_dir, branch, number)`.
- `run_review_docs_row` takes the newest review file's round. A round's other typed rows are given the ledger's as `round_number` and raise a `ValueError` without it (`host/review_gates_run.py` → `NO_ROUND_NUMBER`).
- `DocsPhaseOff` takes any answered pair raised at `user_review_docs_survey switched_off` as this round's answer. The pair names no round.
- When a stopped call left a saved `Call`, `run_review_docs_row` discards the walk and starts again at `check`.

**Where this task stops.** The engine does not run the row in a typed round yet: that is Task 4.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/review_docs_run.py`, `devscene-flow-host/src/devscene_flow_host/host/docs_survey_run.py`, `devscene-flow-host/src/devscene_flow_host/host/terminal_docs_phase.py`, `devscene-flow-host/src/devscene_flow_host/host/docs_phase_off.py`, `devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py`
- `devscene-flow-host/tests/test_terminal_review_docs_row.py` (new)
- `devscene-flow-host/tests/test_terminal_docs_phase.py`, `devscene-flow-host/tests/test_docs_phase_off.py`

**Work:**

- [ ] `run_review_docs_row` takes `round_number: int | None = None`. With a `terminal` it is the round, also beside a newer review file, and `None` is a `ValueError`. Without a `terminal` it is not read and the active round stays the rule.
- [ ] `run_docs_row` takes the check that `ScreenedExecutor` asks before an agent goes out: `require_screened_prompt` for a task run, `require_screened_fixes` with the round's number for a round. A return that is owed is still taken without the check. With a `terminal`, a round's functions get `users_checkout`.
- [ ] An answer about the switched-off phase counts in a typed round only when this round asked: the row's saved walk stood at `switched_off`, as an interrupt or a call, when the row was entered, read before the walk may be discarded. Otherwise the pairs raised there are handed to `DocsPhaseOff` as already used, so the phase asks again and the old pairs are archived. A headless round is unchanged.
- [ ] Update the module docstrings, among them the sentence in `terminal_docs_phase.py` that says no round is typed through this row, and what `GuardedDocsFunctions` leaves unguarded now that the clean-up precedes the tick.

**Verification:**

- `test_terminal_review_docs_row.py`, over the real `user_review_docs_survey` graph and a planted repository: the survey, a new document with a failed review and a revision, an update, and the `INDEX`, one agent per call, to the tick of `R5d`. The prompts are literals.
- The same suite: a target an earlier section left open is taken over; a newer review file on disk changes neither the section's heading nor the round; each function node asked over a change of the user's; the phase switched off, answered both ways; a pair of an older round at `switched_off`, answered, with the phase off: the round asks and the old pair is archived.
- `forbid_agent_cli` finds no call of an agent CLI.
- `test_terminal_docs_phase.py`: a review file edited since it was screened stops an agent from going out, and does not stop an owed return.
- Without a `terminal`, `run_review_docs_row` is still called with `worked_in_this_drive` alone and behaves as before. `run_docs_survey_row` keeps its signature, and a headless task run behaves as before.

**Deviations from plan:**

- `devscene-flow-host/tests/test_docs_survey_step.py`, not a target, passes `used_phase_off_answers=()` explicitly: with the new parameter of `DocsSurveyFunctions`, `mypy` refused the `**` argument of its fixture.
- That a headless round and a headless task run behave as before rests on reading: their suites, `test_review_docs_run.py` and `test_docs_survey_run.py`, are not edited here and are deferred to the Run gates phase.
- **Assumption:** a round killed after its walk reached `switched_off` and before its question was written counts an older round's pair still on disk, since the saved walk stands at `switched_off`. This is the rule as the Work states it; the docstring of `review_docs_run.py` names it, and it is reversible by a narrower test of the saved walk.
