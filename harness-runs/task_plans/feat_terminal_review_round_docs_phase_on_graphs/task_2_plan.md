### Task 2 — Put back only the run's own files at the end of the phase

**Goal:** When the docs functions work in the user's checkout, what a round puts back before its docs entry is resolved is only what is shown to be the run's own. Every other modified documentation file stays as it is.

**What is there.**

- `DocsSurveyFunctions` with `leave_clean`, which a round sets, calls `put_back_docs_step` (`host/open_docs_step.py`) at three points: before `tick_entry`, before `settle_docs_phase_off` skips the entry, and before the commit of an empty survey, there with the list kept.
- `put_back_docs_step` returns every modified tracked file under `docs.root`, the target list, `needs_review.md` and the reviews folder to `HEAD`. A headless round needs that, because its next launch parks on a modified tracked file. In a typed round it would discard a document the user is editing.
- `docs_phase_changes` (`host/docs_phase_changes.py`) already decides, for the files the phase works on, which are the user's. Its rules: the list by `run_made_list`, a document by `is_records_document`, the register by its lines, a review file by the progress record or its target's mark.

**Where this task stops.** Nothing passes the new argument yet: Task 3 sets it for a typed round. A headless round and a task run keep their behaviour.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_phase_changes.py`
- `devscene-flow-host/src/devscene_flow_host/host/open_docs_step.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py`
- `devscene-flow-host/tests/test_docs_phase_changes.py`, `devscene-flow-host/tests/test_open_docs_step.py`, `devscene-flow-host/tests/test_docs_survey_step.py`

**Work:**

- [ ] `docs_phase_changes.py`: add `runs_docs_changes(repo_root, state_dir, branch, *, run) -> tuple[str, ...]`, the uncommitted paths the phase looks at that are the run's by the same rules. Both functions take their answer from one classification, so a path is never in both. Where `docs_phase_changes` looks at nothing, such as over a list at `HEAD` that does not parse, `runs_docs_changes` is empty.
- [ ] `open_docs_step.py`: `put_back_docs_step` takes `only: Collection[str] | None = None`. With it, a path outside the collection is neither put back nor unstaged. `None` is today's behaviour. The docstring's **What cannot be told apart** says that it holds without `only`.
- [ ] `docs_survey_step.py`: `DocsSurveyFunctions` takes `users_checkout: bool = False`. With it, `_put_back_left` passes the paths of `runs_docs_changes` for its `run` as `only`. An error while finding them is one `LEFT_NOT_PUT_BACK_LINE`, and nothing is put back.
- [ ] State in the docstrings what stays on disk in the user's checkout although a headless round would put it back: a document no target names, whoever changed it, since a writer's stray edit cannot be told from the user's. State too that without a section of targets for `run` on disk, an empty survey included, nothing but the list can be shown to be the run's.

**Verification:**

- `test_docs_phase_changes.py`: for each kind of file, one change of the user's and one of the run's, and which function names it. The run's: a document whose digest is the record's, one a cut writer left half done, a list the run wrote, a register with the run's own lines, a review file of a finished target.
- `test_open_docs_step.py`: with `only`, a modified file, a staged new one and a register outside the collection keep their bytes and their index state. The existing cases pass unchanged.
- `test_docs_survey_step.py`, with `users_checkout` and `leave_clean`:
  - Before `tick_entry`, and before `settle_docs_phase_off` skips the entry, each with a section of targets for `run` on disk: the user's edited document, `INDEX`, register line and note in a review folder keep their bytes and mode, and the run's leftover goes back.
  - Before the commit of an empty survey: every modified documentation file but the list keeps its bytes and mode, whoever changed it, the list is committed, and no `LEFT_PUT_BACK_LINE` is narrated.
  - Without `users_checkout`, all of them go back at each of the three points, but for the list an empty survey's commit keeps, as before.
- The three changed modules import nothing from `commands`.
