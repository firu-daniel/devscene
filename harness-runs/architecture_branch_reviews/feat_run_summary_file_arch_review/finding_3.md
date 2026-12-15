### 3. Read branch commits and their disposition records through `records/unit_commits.py`, not a second reader

**Site:**
- `devscene-flow-host/src/devscene_flow_host/records/branch_commits.py` → `read_branch_commits`, a new module.
- `devscene-flow-host/src/devscene_flow_host/records/task_run_review.py` → `_dispositions` and its `_DISPOSITION` pattern (`"(?i:record) disposition of (?:Task|Finding) [0-9]+ — (?P<cause>.*\S)\s*"`).

**Grade:** Should Fix. Two owners of one record read, which the conventions forbid. On today's commit bodies the two readers give the same dispositions for a task run, so no wrong result can be shown, and the failure sentence cannot be completed.

**Problem.** `records/unit_commits.py` → `read_unit_commits` is already the flow host's reader for two things:
- `git log` over `origin/<default_branch>..HEAD`, falling back to `<default_branch>..HEAD`;
- the body records `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_body_record` writes. Its `UnitCommit.disposition` is *"the cause of a `record disposition of` or an `already passing` record"*.

This branch adds a second reader of the same range and a second parser of the same record:
- **The range, read again.** `records/branch_commits.py` runs `git log` over the same range with its own `_git`, `_REMOTE` and `_LOG_OPTIONS`. Its docstring says *"as `records/unit_commits.py` → `read_unit_commits` does"*. Its fallback differs: it falls back only when the remote ref is absent, while `unit_commits` falls back on any refusal. Its error messages differ too.
- **The record, parsed again.** `records/task_run_review.py` → `_dispositions` parses `record disposition of` with its own pattern. It does not anchor on the subject's unit label the way `unit_commits._record` does, and it ignores the `already passing` arm.
- **The sibling module repeats the pattern.** `records/task_run_review.py` → `_delivery` adds its own `_git` helper and its own `_REMOTE`.

So the flow host now has two definitions of "this branch's commits" and two of "a unit's disposition record". When `ucl_body_record`'s form changes, both must change together, and nothing holds them aligned.

The rule sources:
- `.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"* and *"Before adding a copy of anything, grep for it"*. The `cli/src/core/repoPaths.ts` story cited there is this exact failure: two readers of one thing that drift.
- `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`: a record reader *"reads its record as the harness's bash reader of it does"*. The bash side here has one writer, `ucl_body_record`.

**Fix.**
1. In `devscene-flow-host/src/devscene_flow_host/records/unit_commits.py`, expose the branch-range read once:
   - Factor `_log_text` / `_git_log` into a public reader that returns the range it read (`origin/<default_branch>` or `<default_branch>`) and each commit's subject and body.
   - Have `read_unit_commits` keep using it.
   - Keep `unit_commits`'s existing fallback and messages.
2. Delete `records/branch_commits.py`. Point its callers at the reader from step 1, mapping `BranchCommits.base` / `.commits` onto it:
   - `records/task_run_phases.py`, for the `docs: ` subject count;
   - `records/task_run_review.py`, for `_delivery`'s count and base.
3. In `records/task_run_review.py` → `_dispositions`:
   - build the dispositions from `read_unit_commits(...)`: `UnitCommit.label` as the unit label, `UnitCommit.disposition` as the cause;
   - delete `_DISPOSITION`, `_unit_label`, `_SUBJECT_PREFIX_END` and `_LABEL_END`.

   If the run summary must leave out the `already passing` arm, add the distinction to `unit_commits` rather than re-parsing. Add a field there that says which arm matched, and filter on it in `_dispositions`.
4. In `records/task_run_review.py` → `_delivery`, keep the `origin/<branch>` push-state read. It is a different range, so it stays local. Run it through one small git helper, reused rather than redefined, wherever step 1 places one.
5. Tests:
   - Delete `devscene-flow-host/tests/test_branch_commits.py`. Move its range and fallback cases into the unit-commits suite, against the public reader, keeping their hand-written expected values.
   - Keep `tests/test_task_run_review.py`'s disposition cases, now passing through `read_unit_commits`.
   - Update the module docstrings of `records/unit_commits.py`, `records/task_run_phases.py` and `records/task_run_review.py` to name the single reader.
