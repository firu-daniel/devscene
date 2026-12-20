### Task 4 — Run one check or fix script, and keep the record of the tree before a fix

**Goal:** Give the `host` layer two small parts for the end-of-run step: one that runs a configured script from the main checkout, and one that stores what was uncommitted before the first fix.

**Depends on:** Task 3, whose `uncommitted_changes(repo_root) -> Mapping[str, str]` (path to fingerprint) is the value the record stores. This task stores that mapping as given and never computes it.

**Where this task stops.** Neither part decides anything: when a script runs, what its failure means, and when the record is written or cleared are Task 5's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_scripts.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_record.py` (new)
- `devscene-flow-host/tests/test_end_of_run_scripts.py` (new)
- `devscene-flow-host/tests/test_end_of_run_record.py` (new)

**Work:**

- [ ] `end_of_run_scripts.py`: add `run_script(main_repo: Path, script: str, worktree: Path, environ: Mapping[str, str]) -> ScriptRun`, where `ScriptRun` is a frozen dataclass of `passed: bool`, `exit_code: int` and `output: str`.
  - It runs `bash <main_repo>/<script>` with no argument, as one fixed argument vector with no shell string. The working directory is the worktree, the environment is exactly `environ`, and stdin is `DEVNULL`.
  - stdout and stderr are captured together, in the order written, and decoded with `errors="replace"`. `passed` is exit 0.
  - On `asyncio.CancelledError` the child is killed and awaited, and the cancellation is re-raised.
- [ ] `end_of_run_scripts.py`: a script that could not be run raises `ScriptNotRunError`, its message one line naming the script's repo-relative path and the cause. The cases are:
  - the main checkout has no readable regular file at that path, tested before anything starts;
  - `bash` could not be started;
  - the script exits 126 or 127;
  - a signal ended it.

  Every other non-zero exit is an ordinary `ScriptRun` with `passed` false. The docstring's "Deliberately not covered" says that a script that never ends is left to the watcher's stall watchdog.
- [ ] `end_of_run_record.py`: add `EndOfRunRecord(repo_root, state_dir, branch)` with `read() -> Mapping[str, str] | None`, `write(changes)` and `clear()`. The file is `<stateDir>/.flow_walker_state/end_of_run_checks/<quote(branch, safe="")>.json`, its directory name a `Final`, written whole through `records/atomic_file.py` → `replace_file`.
  - No file is `None`, which means no fix was started. An empty mapping is a real record: the tree was clean.
  - A file that cannot be decoded reads as an empty mapping, so every uncommitted change then counts as the fix's and none is stranded.
  - As for the other records in that directory, the caller holds `RefusalStore`'s lock around `write` and `clear`.
  - Paths that are not UTF-8 survive the round trip.
- [ ] `test_end_of_run_scripts.py`: cover a pass, a failure with its output from both streams, each `ScriptNotRunError` cause, the working directory, and the environment. One case plants a different script at the same path in the worktree and asserts that only the main checkout's one ran.
- [ ] `test_end_of_run_record.py`: cover no file, an empty mapping, a round trip with a non-UTF-8 path, an undecodable file, `clear` with and without a file, and two branches whose names differ only by `/`, kept apart.

**Verification:**

- Both test files pass: `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- `bash scripts/python-service.sh --package devscene-flow-host lint` and `… typecheck` are clean.
