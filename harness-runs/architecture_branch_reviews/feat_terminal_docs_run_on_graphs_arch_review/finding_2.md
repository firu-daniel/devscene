### 2. The scratch directory's name is spelled again instead of having one owner

**Site:** `devscene-flow-host/src/devscene_flow_host/host/terminal_record.py` → `return_file`, the expression `repo_root / state_dir / "scratch" / f"flow-walker-{branch_fold(branch)}"`.

**Rule:** `.claude/context/devscene-flow-host.md` → `## Shared code and constants`: a record's fixed directory name is a module-level `Final` constant, and "A branch run-artifact name in the state directory that more than one module uses is owned by `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py` and imported from there". `.claude/context/conventions.md` → `### Where a new responsibility goes` adds: "Before adding a copy of anything, grep for it, and import the owner instead".

**Problem:** The new function writes the state directory's `scratch` as a bare literal. The package already spells that name twice:

- `devscene-flow-host/src/devscene_flow_host/commands/run_reports.py` → `SCRATCH_DIRECTORY: Final = "scratch"`;
- `devscene-flow-host/src/devscene_flow_host/host/screen_calls.py` → `verdict_file_path`, inside the string `{state_dir}/scratch/prompt-injection-screen-…`.

The existing constant sits in `commands`, which `host` may not import (`## The internal layers`: imports point down only). So the new `host` module could not reuse it where it stands. With a third user the name needs an owner in `records`, the layer both can import.

All three spellings agree today and nothing fails, so this is a Should Fix.

**Fix:**

1. In `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py`, add `SCRATCH_DIRECTORY: Final = "scratch"`. In the module docstring's rule, say that it is a directory name under the state directory, shared by every branch, whose contents git ignores.
2. In `devscene-flow-host/src/devscene_flow_host/commands/run_reports.py`, delete the local `SCRATCH_DIRECTORY` and import it from `devscene_flow_host.records.branch_artifacts`. Its uses stay as they are.
3. In `devscene-flow-host/src/devscene_flow_host/host/terminal_record.py` → `return_file`, use the imported constant in place of `"scratch"`.
4. In `devscene-flow-host/src/devscene_flow_host/host/screen_calls.py` → `verdict_file_path`, build the path from the same constant.
5. In `devscene-flow-host/tests/test_branch_artifacts.py`, pin the new name with its literal value, as that file pins the others.

Every path stays byte-identical, so no expected value in another suite changes.
