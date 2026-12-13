### Task 1 — Let `--unit ui_test_pass` commit the passing test's review file with its tick

**Goal:** `commit-on-branch.sh --unit ui_test_pass` takes an optional `--extra <path>`, so a passing interactive test's saved file lands in the same commit as that test's `[x]`, and neither can land without the other.

**Where this task stops.** It changes the wrapper only. Task 16 makes the QA flow pass `--extra <qa-tester.findings_file>`, for example `--extra devscene/qa_reviews/feat_x_qa_review/qa_review_0_t3.md`: one file, not a folder.

### Targets

- `cli/templates/scripts/commit-on-branch.sh` — the template. The self-adopted copy at `scripts/commit-on-branch.sh` is `init` output and is not edited.
- `cli/test/commit-on-branch-unit.test.mjs`

**Work:**

- [ ] Accept `--extra` for `ui_test_pass`: add it to that form's `fe_takes` list (`ui_test_pass) fe_takes=" --unit --plan --id --flip --push " ;;`). The existing `--extra` checks (`fe_rel --extra`, `fe_under_state --extra`) already run for every `--unit`, so an absolute path, a `..` segment or a path outside `<stateDir>/` is refused before the tick. Add no second check.
- [ ] In the `ui_test_pass)` arm that sets `paths=("$plan_rel")`, append `"$extra_rel"` when it is non-empty, as the `review_plan_file)` arm does.
- [ ] The `noop: UI test $opt_id already marked` early exit stays for a call with no `--extra`. With `--extra`, an already-`[x]` entry goes on to the commit: the file is committed if it differs from the tip, and an unchanged one is the existing `error: nothing to commit`, exit 3. Report `plan_flipped: already-[x]: <entry line> — not flipped by this call` on that route, as `task` / `review_item` do.
- [ ] Update the script's own header and usage to match, in the places that state this form: the two usage lines, **THE PLAN PATH IS NOT TRUSTED**, **THE TICK** (its `noop:` sentence), **THE STAGE SET** (`` `ui_test_pass` the plan ``) and the `REPRO` entry for `ui_test_pass`.
- [ ] `commit-on-branch-unit.test.mjs`: beside `ui_test_pass: the plan alone, then the noop line`, add cases for: `--extra` naming one untracked file commits exactly the index and that file under `chore: Mark UI test 1 passing for feat_w`; a sibling file in the same folder stays uncommitted; the same call again is exit 3; an already-`[x]` entry with a new `--extra` file commits that file alone and prints the `already-[x]: ` report; and an `--extra` outside `devscene/` is refused with the index byte-identical.

**Verification:**

- `npm test --workspace cli -- test/commit-on-branch-unit.test.mjs` passes, the existing no-`--extra` case unedited.
- Every sentence in the script's header that states what `ui_test_pass` takes or stages names `--extra`.

**Deviations from plan:**

- The Work says to add no second `--extra` check. The existing ones judge only the path's spelling, and the staging loop skips an absent path with a warning, so a missing (or empty) `--extra` would have landed the tick alone, against the Goal. `ui_test_pass` therefore also refuses, before the tick, an `--extra` that is not a regular file; a folder is refused by the same check. `review_plan_file` is unchanged.
