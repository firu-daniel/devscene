### 3. Give the task prompt's path its owner in `records/branch_artifacts.py`

**Site:** `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py` → `_SCREENED_FILES`, and `devscene-flow-host/src/devscene_flow_host/host/planning_run.py` → `_ScreenedPromptBuilder.__call__`, both importing `PROMPT_PATH_TEMPLATE` from `devscene-flow-host/src/devscene_flow_host/host/agent_prompts.py`.

**Problem.** `.claude/context/devscene-flow-host.md` → `## Shared code and constants` states that a branch run-artifact name more than one module uses *"is owned by `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py` and imported from there"*. The task prompt's path, `{state_dir}/task_prompts/{branch}_task_prompt.md`, is owned by the prompt builder instead. Before this branch `host/agent_prompts.py` and `host/setup_functions.py` used the constant; the branch adds a second `host` module and the first `commands` module. `host/loop_rows.py` also spells the same path as a literal twice, in the `task_prompt_path` tokens of the code-review and skeptic-review rows.

In `_SCREENED_FILES` the two owners sit side by side: the checklist comes from `records`, the task prompt from a `host` module about agent prompts. The branch moved the four plan review folders into `branch_artifacts.py` for this same rule and left this name out.

**Fix.**

- [ ] Add `TASK_PROMPT: Final = "{state_dir}/task_prompts/{branch}_task_prompt.md"` to `records/branch_artifacts.py`. In its docstring, add the name to the sentence listing the paths `plugin/instructions/task_plan_writing_instructions_core.md` names.
- [ ] Remove `PROMPT_PATH_TEMPLATE` from `host/agent_prompts.py`, with no alias left behind, and import `TASK_PROMPT` from `records/branch_artifacts.py` in `host/agent_prompts.py`, `host/setup_functions.py`, `host/planning_run.py` and `commands/terminal_run.py`.
- [ ] Use `TASK_PROMPT` for both `task_prompt_path` tokens in `host/loop_rows.py`.
- [ ] In `devscene-flow-host/tests/test_branch_artifacts.py`, assert the new name's value as a literal and add it to the header's rule. In `devscene-flow-host/tests/test_setup_functions.py`, replace `PROMPT_PATH_TEMPLATE` in the header with the new name.

**Verification:** the configured typecheck passes, and `tests/test_branch_artifacts.py` and `tests/test_setup_functions.py` each pass on their own through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`. No file under `devscene-flow-host/` names `PROMPT_PATH_TEMPLATE`, and the path is spelled once under `devscene-flow-host/src/`.
