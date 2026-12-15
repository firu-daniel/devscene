### Task 4 — Read and write the run reports record

**Goal:** Add the committed record of what agents reported for the run summary, `<state_dir>/run_summaries/<branch>_reports.json`. This task adds a `records` reader that tells three states apart for the plan writer's corpus staleness, a `host` writer that adds one agent return's report to the record with machine paths scrubbed, and a `host` helper that commits the record through the wrapper's `run-reports` kind.

**Depends on:** Task 1, which added the commit wrapper's kind `--artifact run-reports`:

- subject `chore: Record run reports for <branch>`;
- the one staged path `<state_dir>/run_summaries/<branch>_reports.json`;
- exit 3 when nothing changed.

**The record, as this task defines it — later tasks restate this contract and call it:**

- **Path.** `run_reports_path(repo_root, state_dir, branch)` returns `<repo_root>/<state_dir>/run_summaries/<branch>_reports.json`. `run_summary_path(repo_root, state_dir, branch)` returns `<repo_root>/<state_dir>/run_summaries/<branch>.md`. Both live in `records/run_reports.py`, beside `RUN_SUMMARY_DIRECTORY: Final = "run_summaries"`.
- **Reporters.** `REPORTERS: Final = ("task-plan-writer", "branch-reviewer", "skeptic-reviewer")`.
- **JSON shape.** `{"reports": {"<agent>": {"returns": <int ≥ 1>, "corpus_staleness": [<str>, …]}}}`. It is written with sorted keys, a two-space indent and a trailing newline.
  - `returns` counts every return recorded for that agent.
  - `corpus_staleness` is the union of the entries those returns carried. Each entry is flattened to one line. The list keeps first-seen order and drops an exact repeat within that agent.
  - An entry repeated across two agents stays in both, because duplicates across reporters are accepted.
- **Read states** (`records/run_reports.py` → `read_run_reports(repo_root, state_dir, branch) -> RunReports`, a frozen dataclass):
  - `plan_writer` is one of `NotReported()`, `NoneReported()` or `Reported(entries: tuple[str, ...])`:
    - `NotReported()` when there is no file, or the file has no `task-plan-writer` key;
    - `NoneReported()` when the key's `corpus_staleness` is empty;
    - `Reported(entries)` otherwise.
  - `reviewers` is a read-only mapping from `branch-reviewer` and `skeptic-reviewer` to their entry tuples, `()` when absent.
  - A file that exists but is not that shape raises `RecordError`, with a one-line message naming the file and the cause. Do this for every unreadable shape: not JSON, not an object, an unknown agent key, a non-integer `returns`, a non-string entry. The caller decides what that becomes.
- **Write** (`host/run_reports.py` → `record_report(repo_root, state_dir, branch, agent, entries, needles) -> bool`):
  - Refuse an agent outside `REPORTERS` with `ValueError`.
  - Read the current record. A missing one starts empty, and an unreadable one propagates its `RecordError`.
  - Add one return: `returns` + 1, and the entries merged as above. Each entry passes first through `host/machine_paths.py` → `rewrite_machine_paths` with `needles`, then through `scrub_absolute_paths`, in the order `host/observations.py` applies them.
  - Write atomically through `host/atomic_file.py` → `replace_file`, creating `run_summaries/` when absent.
  - Return `True` when the bytes changed.
  - A return with no entries still adds the agent with `returns` ≥ 1 and an empty list. That is what makes "none reported" distinguishable from "not reported".
- **Commit** (`host/run_reports.py` → `async def commit_run_reports(wrapper, worktree, state_dir, branch) -> str | None`):
  - Run `host/commit_points.py` → `commit_artifact(wrapper, worktree, "run-reports", push=True)` only when the record differs from its bytes at `HEAD`. `records/git_tracked.py` → `committed_bytes` gives those bytes.
  - Return `None` on a landed commit or the wrapper's exit 3.
  - Otherwise put back the `HEAD` bytes when `HEAD` holds the file, and return one line opening `run-reports: not committed — ` with the flattened cause. `refresh-branch.sh` refuses a dirty tracked file, which is why the bytes go back.
  - Leave an untracked record in place.
  - Never raise for a wrapper or `OSError` failure.

**Where this layer stops.** This task adds no call site. Task 5 calls `record_report` from the drivers and `commit_run_reports` at drive end. Task 8 reads `read_run_reports`. Task 9's `report` verb calls `record_report`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/run_reports.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/run_reports.py` (new)
- `devscene-flow-host/tests/test_run_reports.py` (new)

**Work:**

- [ ] `records/run_reports.py`: the constants, the two path functions, the three state dataclasses, `RunReports` and `read_run_reports`, as above. Write the docstring under *"The rule:"* and *"Deliberately not covered"*. Since no bash reader exists, its docstring says so in place of naming one.
- [ ] `host/run_reports.py`: `record_report` and `commit_run_reports`, as above, with the same docstring form. Import each name from its defining module; `devscene-flow-host/src/devscene_flow_host/__init__.py` → `__all__` exports nothing.
- [ ] `tests/test_run_reports.py`, with records planted under `tmp_path`:
  - one case per read state;
  - one `RecordError` case per unreadable shape, asserting the exact message;
  - the union and de-duplication across two returns;
  - the cross-agent repeat kept;
  - a write with entries carrying the planted worktree's own absolute path and a home-like path, read back with neither machine path present;
  - `commit_run_reports` against a planted fixture repository committing through `cli/templates/scripts/commit-on-branch.sh`, in the way `tests/drive_scripts.py` or `tests/observed_run.py` already reach the real wrapper. One case for a landed commit, one for an unchanged record (`None`, no new commit), and one for a refused wrapper that leaves the tracked record at its `HEAD` bytes.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_reports.py` passes.
- Every tree guard registered over this task's paths passes, as `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 7 runs them.
- `records/run_reports.py` imports nothing from `host` or `graphscene`, as `.claude/context/devscene-flow-host.md` → `## The internal layers` requires.

- **Deviations from plan:**
  - Neither `tests/drive_scripts.py` nor `tests/observed_run.py` reaches the real wrapper; both plant fakes. The commit cases instead copy the real `cli/templates/scripts/commit-on-branch.sh`, `push-branch.sh` and `lib/` into the fixture repository, which is the wrapper's own `REPRO` recipe. The refused case uses a branch listed in `protectedBranches`, which makes the wrapper exit 2.
  - **Assumption:** `records/run_reports.py` also exposes `AgentReport` and `read_agent_reports`, which return every agent's `returns` and entries. `record_report` needs the counts, and `RunReports` does not carry them. This is reversible: the additions are new names, and nothing else uses them yet.
  - **Assumption:** `commit_run_reports` treats a `landed_wrong_reason` result as not committed. After a ref lock it also makes one more wrapper call with no push, so the restored bytes get staged. A failure to put the record back joins the returned line after `; not put back: `. All three copy `host/clarification_digest_step.py` → `_commit` / `_not_committed`, and each is reversible.
  - **Assumption:** the record is written with `ensure_ascii=False`, so non-ASCII entries stay readable. This is reversible: either form parses the same.
  - The refused-wrapper cases assert the line's prefix up to `exited 2: `. They do not assert the wrapper's own cause wording, which belongs to the wrapper's suites.
