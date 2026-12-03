# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_5_plan.md` — the new test file `devscene-flow-host/tests/test_setup_functions.py` is planned without its required header** (`.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A test file*; `.claude/context/conventions.md` → `## The testing bar`)
   Every new test file in this layer must land with the module docstring opening *"The rule this file exists to enforce"*. Tasks 3 and 7 call this out for their new suites (`test_worktree_branch.py`, `test_setup_run.py`). Task 5's Work bullet for its new `test_setup_functions.py` lists the cases, `asyncio.run` and literal expected values, but it never mentions the header. So the plan leaves out an item the conventions require to accompany this new unit.
   **Raised against:** "`test_setup_functions.py`: under `tmp_path`, assert:"
   **Must hold:** Task 5's Work for the new `devscene-flow-host/tests/test_setup_functions.py` requires the header `.claude/context/conventions.md` → `## The testing bar` mandates: a module docstring opening *"The rule this file exists to enforce"* that states the rule the suite enforces (`check_task_prompt` answers `present` only for a regular file at the rendered prompt path, and `missing` with the repo-relative path otherwise).
   **Class:** Broken contract
   **Failure:** If the implementer follows Task 5's `test_setup_functions.py` bullet as written, then `devscene-flow-host/tests/test_setup_functions.py` lands with no module docstring opening "The rule this file exists to enforce", which the layer's accompanying-set table requires of every new test file.
   **Fix:** In `task_5_plan.md` → the `test_setup_functions.py` Work bullet, add: "The header opens with *"The rule this file exists to enforce"*", in the wording Tasks 3 and 7 use. It states that `check_task_prompt` has no effect and answers `present` only for a regular file at `PROMPT_PATH_TEMPLATE`'s rendered path.

## Nice to Have
- `task_3_plan.md` — `records/worktree_branch.py`'s docstring is to name "the command's step 3" as the reader it reads like. `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth` asks a record reader's docstring to name the bash function it reads as. No bash function reads the branch here, so citing the command step is the nearest equivalent. It would help to say so explicitly in the docstring.
