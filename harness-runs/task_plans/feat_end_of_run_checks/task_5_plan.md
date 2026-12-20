### Task 5 — Build the end-of-run step: check, fix, commit or park

**Goal:** Add `run_end_of_run_step`, which runs every configured check over the run's working copy, fixes what fails, commits the fixes once, and answers `passed` or `park`.

**Depends on:** Tasks 1, 3 and 4. The contracts this task calls:

- Task 1: `--artifact end-of-run-fixes` with one `--path` per file, whose subject the wrapper builds.
- Task 3: `records/end_of_run_checks.py` → `read_end_of_run_checks(repo_root) -> tuple[EndOfRunCheck, ...]`, with `name`, `check` and `fix`, raising `RecordError` for a malformed list. Also `records/git_tracked.py` → `uncommitted_changes(repo_root) -> Mapping[str, str]`, path to fingerprint, for every committable path that differs from `HEAD`.
- Task 4: `host/end_of_run_scripts.py` → `run_script(main_repo, script, worktree, environ) -> ScriptRun(passed, exit_code, output)`, raising `ScriptNotRunError`. Also `host/end_of_run_record.py` → `EndOfRunRecord(repo_root, state_dir, branch)` with `read` (`None` for no record), `write` and `clear`, the last two called under `RefusalStore`'s lock.

**Where this task stops.** It does not decide when a drive runs the step or what the command prints: Task 6 calls it, and maps `park` to `stopped: park`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_parks.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_templates/` (new: `still_failing.md`, `not_run.md`, `not_committed.md`)
- `devscene-flow-host/tests/test_end_of_run_step.py` (new)
- `devscene-flow-host/tests/test_end_of_run_parks.py` (new)

**Work:**

- [ ] **Entry.** Add `run_end_of_run_step(request: EndOfRunRequest) -> EndOfRunOutcome`. The request holds `worktree`, `main_repo`, `state_dir`, `branch`, `environ` and `narrate`. The outcome holds `kind` (`"passed"` or `"park"`) and `consumed`, the indices of the answered pairs raised by exactly `end-of-run-checks` + `run_records.RAISED_BY_SUFFIX`, ascending. In this order:
  - An open question with that origin is `park`: nothing runs and nothing is written, because a park is left only by its answer.
  - The checks are read from `main_repo`. None configured is `passed`, with no git call, no script, no record and no log line.
  - The answer's text is never read. Any answer means "check again", so no answer can wave a finding through.
- [ ] **Check and fix.** Run the checks in configured order, in rounds. Narrate one line before each script starts, and a failing check's output line by line.
  - A round in which every check passes ends the loop, so each check has passed over the tree the run ends with.
  - Before the first fix, write `uncommitted_changes` to the record, unless a record is already there. An existing one belongs to an interrupted step and is kept as it is.
  - When a check fails, run its fix, then the same check again, whatever the fix's exit status. If it still fails, park on it.
  - A fix may break a check that passed earlier, so a round that ran a fix is followed by another. At most `MAX_FIX_ROUNDS = 3` rounds may fix. A check that fails in the round after those parks with no further fix, and its text says that the configured fixes undo one another.
  - A script that could not be run, or a check list that is a `RecordError`, parks at once.
- [ ] **Commit.** The fix's files are the paths of `uncommitted_changes` whose fingerprint differs from the record's. With a record present, commit them before every return, `passed` and `park` alike, even when every check passed at the first try: an interrupted fix leaves exactly that state. With no record, commit nothing.
  - Commit once, through `commit_artifact_twice` with the main checkout's wrapper, the kind `end-of-run-fixes` and the push on. Its `landed` check is that no such path is left. Make no call when there is no path.
  - A refusal, or paths still left after a reported success, parks with the commit question. The record stays, so the next drive commits the same files.
  - After a landed commit, `passed` clears the record. `park` rewrites it from the tree as it then stands, so an edit a person leaves uncommitted in the working copy is committed when the run resumes.
  - Narrate the commit, and a push that did not land. Add no observation: the observations file has already been committed.
  - No unattended run may commit a file under the root's `.github/workflows/`: the push refuses it and the run fails. So put such a path back to its bytes at `HEAD`, or delete it when `HEAD` has none, after each fix and also at the start when a record exists. The check then fails again, and its park names the files for the owner.
- [ ] **Parks.** `end_of_run_parks.py` renders title and body from the three templates, read as package data with their tokens replaced in one pass. Each is written through `run_records.write_park`, names the check in its title and ends with one `## Q1 — …` question.
  - `still_failing.md` gives the fix's exit status, the last 60 lines of the check's output in a fence longer than any run of backticks in it, and any workflow file put back. It tells the owner to correct the files and commit them to the branch: in the run's working copy for a local run, or pushed to the branch for a GitHub job. A workflow file must be committed and pushed by hand.
  - `not_run.md` gives the script and the cause, and says that the main checkout's copy is the one to repair. A check list that cannot be read is named `endOfRunChecks`.
  - `not_committed.md` gives the fixed checks' names and the wrapper's cause.
  - Each says that any answer runs the checks again and that the run finishes only when they pass.
- [ ] **Tests**, over real git repositories under `tmp_path`, planted bash checks and fixes, and a planted commit wrapper that makes real commits:
  - no check configured; a pass, with no commit and an unchanged tree; a fix committed once; an unrelated uncommitted file left out of the commit;
  - two checks where the second one's fix breaks the first, ending with both passing; two whose fixes undo each other, parked after the last allowed round;
  - a check still failing, with its partial fix committed; each could-not-run case, for a check and for a fix; a malformed list;
  - a record present with the fix already on disk and the check passing, giving one commit, then none on a further call; a commit landed but its record not cleared, giving no second commit;
  - a refused commit, then a resume that lands it; an answered park whose check now passes, and one whose check still fails, each consuming its pair; an unanswered park, which runs nothing;
  - a person's uncommitted edit after a park, committed on resume; a workflow file put back and named.

**Verification:**

- Both test files pass: `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- `bash scripts/python-service.sh --package devscene-flow-host lint` and `… typecheck` are clean.
- Every path to a script, the wrapper or the check list in `end_of_run_step.py` is built from `main_repo`; none is built from `worktree`.

**Deviations from plan:**

- Three files outside the Targets changed: `records/git_tracked.py` gains `committed_file` (a path's mode and bytes at `HEAD`), with its cases in `tests/test_git_tracked.py` and its name in the README's `records` row. Putting a workflow file back needs the mode as well as the bytes, and the existing `committed_bytes` does not set `GIT_NO_LAZY_FETCH`, so the working copy's git configuration could make it run a program outside the sandbox.
- **Assumption:** when a commit is refused after a check also failed or could not run, only the commit question is written. Reversible: the record stays, and the answer runs every check again.
- **Assumption:** when an earlier drive made the fixes, nothing records which checks they belong to, so the commit question says so and names every configured check. Reversible: wording only.
