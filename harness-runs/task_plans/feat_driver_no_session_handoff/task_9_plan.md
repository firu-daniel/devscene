### Task 9 — Settle a docs phase found off, and close the entry on an unreadable list

**Goal:** The docs step's functions no longer leave their entry open: a phase found off goes to a function that parks and then acts on the answer, and a committed list that cannot be read is logged, observed and ticked.

**Depends on:** Task 1 and Task 7.

- Task 1's graphs, `task_docs_survey` and `user_review_docs_survey`: `check` routes `phase_off` to the function node `switched_off` and `unreadable` to `tick`; the `survey` agent's `phase_disabled` also goes to `switched_off`. That node runs `settle_docs_phase_off`, whose `phase_off` parks and resumes at itself, `phase_on` goes to `check`, `skipped` ends the walk, and `landed_wrong` and `error` park. The outcome `listed` is gone.
- Task 7's `host/ledger_skips.py` → `skip_docs_phase(repo_root, state_dir, branch, entry) -> bool` marks the entry `[-]` and records `docs=false` on the ledger's `- phases:` line. It does not commit, and a second call is safe.

**What this task does not do.** The park's title and body, and the rows that run these functions, are Task 10's: this task returns `Completed(PHASE_OFF_OUTCOME, detail)`, and `detail` is the text Task 10 quotes.

**The contract on the answer.** `DocsPhaseOff.used_answers`, exposed unchanged as `DocsSurveyFunctions.used_phase_off_answers`, is a `tuple[int, ...]`: the indices, ascending, of the answered pairs raised at `switched_off` that this drive acted on, `()` when the function has not run. The watcher archives a pair the driver reports as consumed, so Task 10's row reports a pair of this node only when it is in this tuple.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_phase_off.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py`
- `devscene-flow-host/tests/test_docs_phase_off.py` (new)
- `devscene-flow-host/tests/test_docs_survey_step.py`
- `devscene-flow-host/tests/test_docs_survey_dispatch.py`
- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`

**Work:**

- [ ] `docs_survey_step.py` → `_check`: a configuration that cannot be read, or a `phases.docs` that is not `True`, is `Completed("phase_off")`. A committed list that cannot be read is `Completed("unreadable")`, in the cases that are `UNREADABLE_LINE` today; it keeps that log line and adds one `silent-failure` observation with the cause. The list is not edited. `LISTED_OUTCOME` and *"the docs entry stays open"* go.
- [ ] `docs_phase_off.py` → `DocsPhaseOff`, run by `DocsSurveyFunctions` for `settle_docs_phase_off`, by the first of these that holds: the entry is already `[-]` — commit and answer `skipped`; the run copy's configuration cannot be read — its `RecordError` is a failed call; `phases.docs` is `True` or `False` and this node's park has an answer not yet used in this drive — `True` is `phase_on`, `False` calls `skip_docs_phase`, commits and answers `skipped`; anything else is `phase_off`, with a detail naming the entry, the recorded `docs` value from `read_recorded_run_mode` and the live one, a value that is neither `true` nor `false` said so. One answer is used once per drive, so an agent that reports the phase off again parks again instead of looping.
- [ ] The answer is an answered pair raised by exactly `<flow> switched_off` + `RAISED_BY_SUFFIX`, read from disk on each call, so the functions take the graph's flow; the node's id is the constant `SWITCHED_OFF_NODE` in `docs_phase_off.py`. Every such pair on disk is added to `used_answers` when the function finds the entry already `[-]`, answers `phase_on`, has marked the entry `[-]` (whether or not the commit then lands, since the next call finds the mark), or asks again because the value is neither `true` nor `false`. A configuration that cannot be read, or an error before the mark is written, uses none. The commit is `commit_artifact` of `ledger-flip` with the entry, pushed, mapped as `entry_ticks.tick_entry` maps its own, with `report_push`. For a round, what the docs step left modified is put back first, as before `tick`.
- [ ] `docs_survey_dispatch.py`: `phase_disabled` is still returned unchanged and logged, but adds no observation, since the run now parks on it; `blocker` keeps both. In `core_agreement.py`, bind the new function in the docs flows' table and give it an owed park on `phase_off`.
- [ ] Tests: each branch of `DocsPhaseOff` for `Dd` and `R5d`, the used answer, an answer raised by another node, a refused and a ref-locked commit, and a second run after the commit landed, each asserting `used_answers`, with an unreadable configuration and a pair of another node leaving it `()`; `check`'s outcomes; the observation's exact fields; and the list byte-identical after `unreadable`.

**Verification:**

- The four suites named above pass, each through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- After an answered `false`, `host/completion_check.py` → `check_completion` over that ledger and configuration reports no disagreement for `docs` and does not list the entry.
- `grep -rn 'listed\b' devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py` finds no outcome of that name.

**Deviations from plan:**

- **Assumption:** `DocsSurveyFunctions` takes `flow` with the default `host/phases.py` → `DOCS_SURVEY_PHASE.flow`, as `run` and `entry` default to the task run's. Reversible: `docs_survey_run.py`, not a target here, passes no flow until Task 10. Until then a round's row reads its answers under the task run's flow and so finds none.
- **Assumption:** `check`'s log line for a phase found off is now `docs_survey_dispatch.py` → `NO_SURVEY_LINE`, the same text without *"the docs entry stays open"*, and `PHASE_OFF_LINE` is gone. Reversible: one log line. The drive suites Tasks 10 and 11 own still expect the old text.
