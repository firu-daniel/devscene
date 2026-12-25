### Task 1 — Let a review's commits leave named files out

**Goal:** `commit-on-branch.sh` takes `--leave-out <file>` for `--unit review_item` and `--unit review_plan_file` as it already does for `--unit task`, so that a commit of a review or of its fix can keep the user's own files out.

**Where this task stops.** It changes the shipped templates alone. The flow host passes the flag from Task 2 on, and this repository's own copies under `scripts/` are Task 18's. `--unit ui_test_pass` and every `--artifact` kind still refuse the flag.

### Targets

- `cli/templates/scripts/commit-on-branch.sh`
- `cli/templates/scripts/lib/unit-commit-lib.sh`
- `cli/test/commit-on-branch-unit.test.mjs`
- `cli/test/unit-commit-lib.test.mjs`

**Work:**

- [ ] `unit-commit-lib.sh`: the read of the NUL-separated list into `UCL_LEAVE_OUT`, today inside `ucl_stage_set`, becomes its own function, `ucl_read_leave_out <leave_out_abs>`, which `ucl_stage_set` calls. `review_plan_file` builds no stage set, so the wrapper calls the function itself there. An unreadable list stays status 2 with the same line. The library's header `REPRO` gains the function.
- [ ] `commit-on-branch.sh`: `fe_takes` of `review_item` and of `review_plan_file` gain `--leave-out`. Every refusal of a bad `--leave-out` path is the one that exists. The filter after the staging loop already drops a listed path from the final list, the plan and a `--flip` ledger excepted, so for `review_plan_file` it now also covers a file inside the findings folder and inside `--extra`.
- [ ] For `review_item`, a listed path is no work file, so `--require-work` does not count it, also when it is another finding's detail file.
- [ ] The header paragraphs **THE UNIT AND ARTIFACT FORMS**, **THE STAGE SET** and `Usage`, and `FE_USAGE`, name the three units. The `REPRO` block gains one `review_plan_file` call with a list.

**Verification:**

- `cli/test/commit-on-branch-unit.test.mjs`, for `review_item`: a listed tracked, staged and untracked file stays as the working tree and the git index hold it, and is in no commit; with only listed files changed, `--require-work` is exit 5 and nothing is ticked.
- The same file, for `review_plan_file` with `--extra` and `--flip`: a listed file in the findings folder and one in the `--extra` folder are left out, the index and the ledger land although the list names them, and a listed path that selects a filter driver does not refuse the commit.
- The two refusal cases that today expect `--leave-out is not taken by --unit review_item` and `… review_plan_file` are gone; those for `ui_test_pass` and `--artifact` stay.
- A call without the flag produces the commit it produced before, for every unit.

**Deviations from plan:**

- **Assumption:** a unit's own detail file that is listed and lies under `--findings` is not in the commit, so its `**Cause:** ` line is not copied into the commit body. The plan names no such case; the wrapper's header already limits the cause to a detail file in the stage set. Reversible: one condition in `commit-on-branch.sh` and one test case.
