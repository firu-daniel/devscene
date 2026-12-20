### Task 9 — Register the user-review engine and its questions

**Goal:** Make `user_review` an engine of the run driver with one setup row and no phase rows, and give its two checks their questions.

**Depends on:**

- Task 2: the `**User-review engine**` template block in `plugin/instructions/autonomous_pause_and_ledger.md`.
- Task 5: `cli/templates/scripts/flows/user_review_setup.graph.json`, whose function nodes `check_review_file` and `check_tree` route `missing` and `modified` to `<ask>` resuming at themselves.
- Task 8: `CHECK_REVIEW_FILE`, `CHECK_TREE`, `MISSING_OUTCOME` and `MODIFIED_OUTCOME` in `host/setup_functions.py`. `missing` carries the missing file's repo-relative path; `modified` carries the paths, one per line.

**Where this task stops.** The drive's order around the setup row is Task 10's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_exits.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_templates/missing_review.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/setup_templates/modified_tree.md` (new)
- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`, `test_phases.py`, `test_setup_run.py`, `test_run_exits.py` and `test_run_driver_command.py` beside it

**Work:**

- [ ] `phases.py`: `PHASE_TABLES["user_review"] = ()` and `SETUP_TABLES["user_review"] = (USER_REVIEW_SETUP_PHASE,)`, the row being `Phase("user_review_setup", (), "[setup-drive] ")`. Every phase after the start is the engine session's. Update the tests that pin the engine list, the `known: task` usage message among them.
- [ ] `core_agreement.py`: rows for `user_review_setup` in `CORE_FOR_FLOW` (`plugin/commands/branch-start-user-review-fix-autonomous.md`), `PROMPT_SOURCE_DOCUMENTS` (the screen document, as `task_setup` has) and `_FUNCTION_TABLES` (`SETUP_FUNCTIONS`); the user-review block in `_ENGINE_BLOCKS`, ended by the line opening `An existing ledger may hold lines`; and `check_review_file` → `missing` and `check_tree` → `modified` in `_OWED_PARK`. Add the cases that the real graph agrees and that each owed park, removed or routed elsewhere, is found.
- [ ] `setup_run.py`, the two questions, each a template read as package data as `host/gates_parks.py` reads its own.
  - *The user review is missing* names the file. Locally, write it there in the run's working copy; it needs no commit. For a GitHub job, commit it to the branch and push. Answering runs the check again.
  - *The working copy has modified files* lists at most 20 paths in a text block, then how many more. The person commits or discards them, then answers, and the check runs again.
- [ ] `setup_run.py`: `SetupRequest` gains `restart: bool = False`, for a round whose ledger is not written yet. With it set, a saved walk belongs to an earlier start. While any top-level question is open and the saved step is an `Interrupt`, the row parks as still parked and runs nothing. Otherwise it ignores the saved walk and starts at the graph's start. With it unset, behaviour is as today but for one case, on the `user_review` engine only: a saved `Interrupt` at a function node, resuming at that node, with no answered pair naming it.
  - While any top-level question is open, the row parks as still parked and runs nothing.
  - With none open, it starts again at the graph's start. The question was answered, and a launch that could not use the driver archived the pair, so no later launch would ever see it. Starting again is safe because every node checks before it acts.
  - An answered pair naming the node still continues there. The `task` engine still parks in this case. State the rule in the module docstring.
  - Tests in `test_setup_run.py`, each from a saved `check_tree` interrupt whose pair is under `answered/`: a clean tree passes; a tree still modified parks with a new question; another top-level question open parks and runs nothing. The `task` engine's saved interrupt with no pair and no open question still parks.
- [ ] `run_exits.py`: the STOP line names the engine's own command. Add `REENTRY_COMMANDS` by engine, `user_review` being `/devscene:branch-start-user-review-fix-autonomous`, and an optional `reentry_command` argument on `act_on_exit` that defaults to today's value. The setup row passes its engine's. Cover both engines' STOP lines, both questions and their re-run on an answer, and each `restart` case.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py` passes for each of the five test files above.
- The task engine's STOP line and its missing-prompt question are byte-identical to before.
- `bash scripts/python-service.sh --package devscene-flow-host lint` and `… typecheck` pass.
