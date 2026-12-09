### Task 6 — Read a gate round's lane as `run-test-suite.sh --wait` does

**Goal:** A record reader the run driver uses to collect a gate round's verdict without running the run copy's `run-test-suite.sh`. The driver runs outside any sandbox, and the target's own scripts are never run unsandboxed. So it reads the lane files the worker writes, as data, and answers exactly what the wait form would answer from them.

**Where this layer stops.** This module reads and returns values; it decides nothing about the walk (`.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`). Task 9 calls `read_gate_lane` on every poll, and maps its four answers onto the gate round's outcomes. Task 9 also owns the launch, the retry and the narration. This task runs no process and sends no signal.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/gate_lane.py` (new)
- `devscene-flow-host/tests/test_gate_lane.py` (new)

**Work:**

- [ ] **Module, constants and path.**
  - The docstring rule names the bash it reads as: `cli/templates/scripts/run-test-suite.sh` → `wait_for_verdict`, `run_alive`, `emit_verdict`; `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_test_run_lane_dir`, `hr_sanitize_branch`, `hr_heartbeat_age`. A *"Deliberately not covered"* list names the wait slice (the caller polls) and the `.commit` reuse (the launcher's).
  - `Final` constants: `LANE_DIRECTORY = "test_run_logs"`, mirroring `HR_TEST_RUN_LOG_SUBDIR`; `GATE_RUN_STALE_SECONDS = 30`, mirroring `HR_TEST_RUN_STALE_SECONDS`; `RUNNING_SUFFIX = ".running"`; `VERDICT_SUFFIX = ".verdict"`; `PASS_LINE = "pass"`; `FAIL_PREFIX = "fail "`.
  - `gate_lane_dir(repo_root, state_dir, branch) -> Path` is `<repo_root>/<state_dir>/test_run_logs/<branch with every "/" replaced by "-">`. An empty branch is a `RecordError`.
  - `gate_label(gate_key, gate_round) -> str` is `f"{gate_key}_round_{gate_round}"`. It is the label G.1 resolves (`plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates`, *"`<gate_key>_round_<gate_round>`"*).
- [ ] **`read_gate_lane(repo_root, state_dir, branch, label, *, now: float) -> GateLane`**, a frozen dataclass `GateLane(kind, line)`. `kind` is one of `"pass"`, `"fail"`, `"pending"` or `"no_run"`; `line` is the verdict line on `pass` / `fail`, else `None`. Answer in `wait_for_verdict`'s order:
  1. `<label>.verdict` present → its text without the trailing newline. `pass` is `pass`; a line opening `fail ` with at least one more character is `fail`; any other text is a `RecordError` naming the file, *"holds no verdict line"*.
  2. `<label>.running` present with mtime age `max(0, floor(now - mtime)) <= GATE_RUN_STALE_SECONDS` → `pending`.
  3. Otherwise read `.verdict` once more, since the worker renames it into place before removing `.running`. Present → as in 1; absent → `no_run`.
  - A missing file is the only `OSError` read as absence (`.claude/context/devscene-flow-host.md` → `## Errors`). A `.running` that exists but whose `stat` raises otherwise propagates, as the wait form refuses an unreadable heartbeat.
- [ ] **`tests/test_gate_lane.py`.** Its header names its rule. Plant lane files under `tmp_path` and pass `now` explicitly. One case per answer:
  - `pass`;
  - `fail harness-runs/test_run_logs/b/task_round_1.log` → `fail` carrying the whole line;
  - a malformed verdict → the exact `RecordError` text;
  - a fresh heartbeat → `pending`;
  - a heartbeat aged exactly 30 → `pending`;
  - a heartbeat aged 31 with no verdict → `no_run`;
  - neither file → `no_run`;
  - a branch `feat/x` → lane `…/test_run_logs/feat-x`.
  - All expected values are written as literals.
- [ ] **The mirror case.** One case reads `cli/templates/scripts/lib/harness-run-lib.sh` as read-only input. It asserts that its `HR_TEST_RUN_STALE_SECONDS=` and `HR_TEST_RUN_LOG_SUBDIR=` assignments equal `GATE_RUN_STALE_SECONDS` and `LANE_DIRECTORY`. The assertion message names both files. This is a fixed-file read, not a tree-reading test, so no `treeGuards` entry is added (`harness-runs/lessons.md` → *"Register a tree guard only when its test can be run by the single-file command of every layer whose files its `covers` glob matches"*).

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gate_lane.py` passes.
- The module imports only the standard library and `devscene_flow_host.records.errors`, never `graphscene`: the `records` layer's import contract, `devscene-flow-host/pyproject.toml` → `[tool.importlinter]`.

**Deviations from plan:**
- **Assumption:** the empty-branch `RecordError` reads `'<repo_root>/<state_dir>/test_run_logs': no branch to name a gate lane by`; the plan fixed no wording. It is reversible because no caller parses it yet.
- **Assumption:** the verdict file is judged as bytes with every trailing newline stripped, which is how `$(cat …)` treats it. A `fail` line that is not UTF-8 is returned decoded with `backslashreplace` rather than refused, which keeps `emit_verdict`'s acceptance. It is reversible because only Task 9's narration reads `line`.
