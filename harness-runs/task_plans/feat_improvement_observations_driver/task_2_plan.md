### Task 2 — Keep an uncommitted observations file out of every unit commit

**Goal:** Let the run driver keep `<stateDir>/improvement_observations/<branch>.md` uncommitted while a drive runs, without a unit commit taking it.

**Why this is needed.** A `--unit task` or `--unit review_item` commit stages every changed and untracked path (`commit-on-branch.sh` → THE STAGE SET). From Task 8 on, that listing holds the observations file during a whole drive. Left alone, the first unit's commit would carry it, `--require-work` would accept a unit that did no work, and the `mark <token> done — …` record of an index-only commit would never be written.

**Where this task stops.** It edits the shipped templates. The self-adopted copies under `scripts/` are re-rendered after the merge. The `--artifact observations` form, which commits the file on purpose, does not change.

### Targets

- `cli/templates/scripts/lib/unit-commit-lib.sh`
- `cli/templates/scripts/commit-on-branch.sh`
- `cli/test/unit-commit-lib.test.mjs`
- `cli/test/commit-on-branch-unit.test.mjs`

**Work:**

- [ ] **The library.** `ucl_stage_set` takes a sixth argument, `<observations_rel>`. A listed path equal to it is left out of the stage set, of `UCL_WORK_COUNT` and of `UCL_INDEX_ONLY_SET`. An empty or missing value excludes nothing, so today's five-argument calls behave as before. Update the function's comment and the header's `REPRO` line for it.
- [ ] **The wrapper.** `commit-on-branch.sh` passes the branch's observations path, built from the `state_dir` and `branch` it already resolved, in the `task | review_item` arm. Take the path from `ucl_artifact observations`, which already declares it, rather than spelling the directory a second time; mind that the call overwrites `UCL_SUBJECT` and `UCL_PATHS`.
- [ ] **The header.** THE STAGE SET says that the branch's observations file is never part of a unit's commit, and why: the run driver keeps it uncommitted until its drive ends.
- [ ] **Library cases:** a modified and an untracked observations file are each left out, with the work count and the index-only set unchanged by them; another branch's observations file is still staged.
- [ ] **Wrapper cases:**
  - a task with a work file and a modified observations file: the commit does not contain the observations file, and the file is still modified afterwards;
  - `--require-work` with only the index and the observations file changed: exit `5`, nothing ticked;
  - the same without `--require-work`: the `mark <token> done — …` body line, naming no observations path;
  - an already-`[x]` entry whose only change is the observations file: exit `3`.

**Verification:**

- `cli/test/unit-commit-lib.test.mjs` and `cli/test/commit-on-branch-unit.test.mjs` pass, their existing cases unedited.
- The case for `--artifact observations` in `commit-on-branch-unit.test.mjs` still commits the file.

**Deviations from plan:**

- `ucl_stage_set` also sets `UCL_CHANGED_COUNT`, the number of listed paths without the observations file, and the wrapper's "nothing changed" test for an already-`[x]` entry reads it instead of the raw listing's size. With the raw listing, an already-`[x]` entry whose only change is the observations file would exit `5` under `--require-work`, not `3`. The exit-`3` case covers both forms.
