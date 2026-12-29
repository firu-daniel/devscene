### Task 6 — Hold a round's checks equal on both routes

**Goal:** The shared planted round can configure end-of-run checks, and a new suite proves that for the same branch, checks and answers a typed and a headless round leave the same fixes, commits and questions.

**Depends on:** Task 4. A typed round runs the checks after its last closing step, in the same call, and any answer runs them again in the same session. `devscene-run-driver --engine user_review` did so before.

**What is there.**

- `tests/round_planning_run.py` → `RoundPlanningRun` plants one round for either route. Its docstring says that no end-of-run check is configured.
- `tests/observed_run.py` → `PlantedCheck(name, check, fix)` is one `endOfRunChecks` entry with its two bash scripts under `bin/`; `None` plants no script. `tests/task_planning_run.py` takes a `checks` argument, configures them in the main checkout alone and lets the wrapper commit the kind `end-of-run-fixes` with `--path`.
- `tests/test_terminal_review_end_agreement.py` compares the round's last two steps on the two routes, and `tests/test_terminal_closing_agreement.py` a task run's end with its checks. Follow the first one's form.

### Targets

- `devscene-flow-host/tests/round_planning_run.py`
- `devscene-flow-host/tests/test_terminal_review_checks_agreement.py` (new)

**Work:**

- [ ] `RoundPlanningRun` takes `checks: Sequence[PlantedCheck] = ()`: configured in the main checkout alone, or, with `main_checkout`, in the one checkout there is; the scripts are planted there, executable. Its wrapper takes `--artifact end-of-run-fixes` with its `--path`s and `--push`, commits those paths alone under `chore: Apply end-of-run fixes for <branch>`, and can be refused, killed and have its push held as the other kinds can. Without `checks` nothing planted changes, so no existing suite is touched. Update the docstring.
- [ ] The new suite, each case planted twice, driven one each way and compared with `assert_same_outcome`, the commits and questions also being literals:
  - a check that fails, is fixed and passes: one commit of the fixes, after the commit of the section;
  - a check that still fails after its fix: the same question on both routes; the correction is committed by the user, and the answer ends both rounds;
  - a held push of the fixes' commit: the question follows the checks, and after the push and the answer the checks run once more and the round ends.
- [ ] The docstring states the rule, each difference the user's own checkout causes with the case that asserts it, and what is deliberately not covered: a round with no check, in `test_terminal_review_end_agreement.py`; every other question and the step's rounds, in `test_end_of_run_step.py`; a push held before the checks, in `test_terminal_review_end_agreement.py` → `test_a_held_push_of_the_section`; and changes of the user's, interruptions and a newer review file, in the suites of Tasks 7, 8 and 9.

**Verification:**

- `test_terminal_review_checks_agreement.py` passes.
- In every case the agent CLI first on `PATH` is never called by the typed round.
- `git grep -nE "^\s*(import|from) devscene_run_report" -- devscene-flow-host/tests` finds nothing.
- Every expected value is a literal written from the step's lines, the park templates and the commit-message policy.
