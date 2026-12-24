### Task 10 — Park the docs rows on a phase found off, and carry the answered run on

**Goal:** A person who meets the park can continue with the documents or without them, and either way the drive goes on past the docs entry.

**Depends on:** Task 9. Its contract: `settle_docs_phase_off`, at the function node `switched_off`, returns `Completed("phase_off", detail)` when the run must ask, `detail` naming the docs entry, what the run recorded and what the configuration says now. On the answered park it goes back to `check` when `phases.docs` is `true` in the run copy's `devscene.config.json`; when it is `false` it records the phase as off, marks the entry `[-]`, commits and ends the walk. Answered with any other value, it asks again. `PHASE_OFF_OUTCOME` is the constant in `host/docs_phase_off.py`. An unreadable committed list is logged, observed and ticked. `DocsSurveyFunctions.used_phase_off_answers` is a `tuple[int, ...]`: the indices of the answered pairs raised at `switched_off` that the function acted on in this drive, `()` when it did not run. `SWITCHED_OFF_NODE`, in the same module, is that node's id.

**When the answer is spent.** `run_single_row` reports every answered pair of its graph as `consumed` once a walk ran, and the watcher archives those. The function at `switched_off` reads its answer, so a pair raised there is reported as consumed only by a drive in which the function acted on it. A drive that halts or parks before that leaves the pair where the next drive reads it. The watcher itself still archives every pair a run was launched with when that run ends on STOP, as it does for every park; this branch does not change it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_phase_off_park.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_templates/phase_off_park.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/call_failures.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/review_docs_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` (`_held` and its docstring rule only)
- `devscene-flow-host/tests/docs_drive_run.py`
- `devscene-flow-host/tests/test_engine_run.py` (one `held` case)
- `devscene-flow-host/tests/test_call_failures.py`
- `devscene-flow-host/tests/test_docs_survey_run.py`
- `devscene-flow-host/tests/test_docs_survey_drive.py`
- `devscene-flow-host/tests/test_review_docs_run.py`
- `devscene-flow-host/tests/test_user_review_docs_drive.py`
- `devscene-flow-host/tests/test_user_review_docs_earlier_sections_drive.py`
- `devscene-flow-host/tests/test_user_review_docs_interruptions.py`

**Work:**

- [ ] The park text, following `host/run_complete_park.py`: a template read through `importlib.resources`, its tokens replaced in one pass. It quotes the detail, then gives the two ways on. With the documents: set `phases.docs` to `true` in the run copy's `devscene.config.json`, commit that, then answer. Without them: leave it `false` and answer; the run then records the phase as off and finishes without documents. It says a value that is neither must be set first, and ends with one `## Q1 — …` question. `docs_phase_off_park.py` imports nothing from `host` that imports `call_failures`, so there is no cycle; `function_failure_park` picks this text for a `Completed` `phase_off`.
- [ ] `docs_survey_run.py`: pass the graph's flow to `DocsSurveyFunctions`; drop `_entry_open` and the `next_entry` it set. The row returns `run_single_row`'s outcome with one change: from `consumed` it takes out every pair raised by exactly `<flow> switched_off` + `RAISED_BY_SUFFIX`, then adds `used_phase_off_answers`, ascending and without duplicates. State that rule in the docstring. In `engine_run.py` → `_held`, the task engine also holds, while `Dd` is open, each answered pair raised at `task_docs_survey`'s `switched_off` that is not in `consumed`, so a park before the docs row (the setup row's screen, for one) does not lose the answer. The user-review engine already holds every unused pair.
- [ ] `review_docs_run.py`: keep the rule that a call saved past `check` starts again at `check`, `switched_off` included, since with the phase off `check` reaches it again and it reads the answer from disk, and with the phase on `check` goes on to the documents with no need of the answer. Rewrite the docstring's reason, which names the engine session.
- [ ] Row and drive cases for a task run and a round: the phase off at the start of the row and reported by the survey's agent, each parking with the full expected question; answered with the phase on, documents written; answered with it off, `Dd` or `R5d` `[-]`, no docs session, and the drive going on to the statistics; an unanswered park running nothing; a drive killed between the commit and the walk's end, which finishes with no second question. For `Dd` and `R5d`, each with the phase on and with it off: the park is answered, PAUSE halts the drive before the call at `switched_off`, `consumed` does not name the pair, and the next drive goes on by the answer with no second question; one STOP case asserts the same `consumed`. In `test_engine_run.py`, a task drive that parks before the docs row holds the pair. For an unreadable list: the entry ticked, the list byte-identical, the cause in the log and the observations file, and the drive going on.
- [ ] Replace every case in these suites that asserted a hand-off at `Dd` or `R5d`, and the `HANDS_OFF_DD` constant.

**Verification:**

- The suites named under Targets pass, each through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- One task run and one round case each continue an answered park, with the documents and without them, through to `next: done`, with a configured end-of-run check applied.
- In every case above, an answered pair raised at `switched_off` is in `consumed` exactly when `settle_docs_phase_off` acted on it in that drive.
- The question's text contains no absolute path.

**Deviations from plan:**

- The verification bullet asks for every suite under Targets to pass. `test_engine_run.py` still has 20 failing cases, none about the docs rows' new behaviour. Two expect a hand-off at `E` (`test_e_open_before_g_…`, `test_e_open_before_dd_…`) and 18 are round cases that expect one at `R4`; Task 7 skips both entries at setup, so a round goes on to its Run gates row, which parks with no launcher planted. The file last changed before this branch, and Tasks 12 and 13 own these cases. That they failed before this task was not run: it rests on reading a sample of the round cases' parked questions (`Raised by: user_review_run_gates gates`), on the assertions printed, and on this task changing nothing those cases reach. The cases this task added there pass.
- The three round docs suites did not finish in one serial run (moved to the background at 600 s, then stopped). Each was then run on its own through the same command with `-n 8` added, and passed. After that run, `test_user_review_docs_interruptions.py` had one test helper's import changed for the typecheck; only the five cases that use it or its neighbour were run again.
- `docs_drive_run.py`'s planted ledger gained a `- phases:` line, which the driver's question reads. Its other users (`test_docs_documents_drive.py`, `test_docs_documents_failures_drive.py`, `test_docs_since_survey_drive.py`, `test_docs_since_survey_resume_drive.py`) were not edited, so they were not run: deferred to the Run gates phase.
- **Assumption:** in a round paused before the answer is read, with the phase on, the pair stays unconsumed after the documents are written, because `check` never reaches `switched_off`. The plan's *exactly when `settle_docs_phase_off` acted on it* requires this; it is reversible in `run_docs_row`'s `consumed` rule.
- **Assumption:** the task engine holds a `switched_off` pair only when the docs-survey graph is among the request's graphs, as `_held` does for every other row; the driver command always passes that graph, so it is reversible with no effect on a real run.
