### 1. The driver's Phase G `error` park names no failed check, and says "three times" when the cause was one agent failure

**Site:** `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` → `_gates_park` (the `gates_park(...)` call, which passes no failure reason); `devscene-flow-host/src/devscene_flow_host/host/gates_parks.py` → `_detail`, the `if reason == ERROR_REASON:` branch, and the constants `WRITER_CHECK_FAILED` / `GATE_CHECK_FAILED`; `devscene-flow-host/src/devscene_flow_host/host/gates_templates/error_detail.md`.

**Class:** Wrong behaviour

**Failure:** If the run driver's `write` dispatch gets `returned` from `test-fix-plan-writer` with no index on disk (`GatesExecutor._writer` → `Failed("agent", "test-fix-plan-writer returned and wrote no <plan>")`), then the question file `task_run_gates write (driver)` writes reads `Cause: the writer's return failed its check three times.` It names no check, although G.2 requires the escalation to name the check that failed, and the failure happened once, not three times.

**Problem.** `plan_orchestration_instructions_core.md` → `### G.2 Write and review the test fix plan` says: "The third consecutive return that fails the check … → `<escalate>`, naming the check that failed". `### G.2.1` says the same for the gate: "quoting `architecture-reviewer.blocker` or naming the check that failed". On the driver, every `error` stop at `write`, `revise` or `arch` reaches `gates_park(ERROR_REASON, …)`. `_detail` then renders `error_detail.md` with a fixed `<cause>`: `WRITER_CHECK_FAILED` or `GATE_CHECK_FAILED`. Nothing the drive recorded about the failure gets into the park.

Two separate faults follow:

1. **The check that failed is never named.** The reason is available. `NodeSessions` keeps it in `launch_result(node)`, which is the `Failed`/`Completed` that `GatesExecutor` returned, and in `exhausted_attempts(node)`, the `attempt <k> of <max>: <reason>` lines. But `_gates_park` receives neither, so the person answering the park has to dig through the run log to learn what failed.
2. **The fixed text is false for some ways in.** GraphScene's `AttemptBook` (`graphscene/src/graphscene/engine/attempts.py`) records a `Failed("agent", …)` as the failure outcome `error` **at once**, with no retry. So the `GatesExecutor._writer` refusal `"test-fix-plan-writer returned and wrote no <plan>"` reaches the park after a single return, and the park still says the return "failed its check three times". A launch failure retried `MAX_ATTEMPTS` (3) times as `Failed("infra", …)` is not a return failing its check at all, yet it gets the same sentence.

**Why it is reachable.** The graph binds `write.error`, `revise.error` and `arch.error` to `<escalate>` with reason `error` (`cli/templates/scripts/flows/task_run_gates.graph.json`). `GATES_PARK_REASONS` contains `ERROR_REASON`, so `_act` sends every such stop to `_gates_park`. `GatesExecutor` can produce three `Failed` results itself: `returned carries no fixable` (infra), `returned and wrote no <plan>` (agent) and `FAIL carries no findings_file` (infra). ClaudeExecutor's launch errors and stalls are `Failed("infra", …)` as well.

**Proof (precedent, this layer).** Every other driver error park in this package quotes the node's recorded reason:
- `host/loop_exits.py`: on `stop.reason == FAILURE_OUTCOME` it reads `sessions.launch_result(stop.node)` and quotes `result.reason`, or `result.detail` for a `Completed`.
- `host/run_exits.py` → `_session_detail`: it renders `_launch_reason(node)` (else `NOT_CAPTURED`), then every `exhausted_attempts(node)` line.
- `run_gates_run.py`'s own function-node park: `function_failure_park(node, sessions.launch_result(node.id))`.

The gates row is the only error park that discards the reason. No test covers the `error` park: `tests/test_gates_parks.py` has no case for `ERROR_REASON`.

**Fix.**
1. In `gates_parks.py`, give `gates_park` a keyword parameter `failure: str | None`. In `_detail`'s `ERROR_REASON` branch, render `error_detail.md` with:
   - `<cause>`: a new constant per side, `WRITER_FAILED = "Cause: the writer's dispatch failed: {reason}"` and `GATE_FAILED = "Cause: the architecture gate's dispatch failed: {reason}"`. Fill `{reason}` with `failure` passed through `_safe(…, RESERVED_MARKER_TEXT)` (writer) or `_safe(…, GATE_RESERVED_MARKER_TEXT)` (gate), then through `_quote` on a line of its own below the sentence, as the `blocker` branch quotes its text. When `failure` is `None`, use `call_failures.NOT_CAPTURED` as the reason.
   - Remove `WRITER_CHECK_FAILED` and `GATE_CHECK_FAILED`.
   - Update the module docstring's `error` bullet: "`error` quotes the dispatch's recorded failure reason". It must no longer say "names the check that failed three times".
2. In `run_gates_run.py`, pass `sessions` from `_act` into `_gates_park`, and give `gates_park` `failure` built as `run_exits.py` → `_session_detail` builds it:
   - the `Failed.reason`, or the `Completed.detail`, of `sessions.launch_result(exit_.node)`;
   - followed, when `sessions.exhausted_attempts(exit_.node)` is not `None`, by its lines, one per line.

   Pass `failure=None` for every reason other than `error`. Update the docstring's park bullet to match.
3. Add cases to `tests/test_gates_parks.py`:
   - a writer `error` park at `write` whose `failure` is `"test-fix-plan-writer returned and wrote no harness-runs/test_fix_plans/b_task_round_1.md"`: the body quotes that text, and does not contain `three times`;
   - a gate `error` park at `arch` with `failure=None`: the body contains `NOT_CAPTURED`;
   - a `failure` containing `UNTRUSTED_END_MARKER`: the matching reserved-marker text stands in for it.

   Add one drive to `tests/test_run_gates_drive.py`, the suite that already drives the fake writer: the fake writer returns `returned` with `fixable` 1 and writes no index. Assert that the written question file quotes `returned and wrote no`.

**Deviations from plan:**
- The fix spelled the constants `"Cause: the writer's dispatch failed: {reason}"` and also asked for the reason quoted on a line of its own below the sentence. These two can't both hold, so the implementation keeps the line of its own: `WRITER_FAILED = "Cause: the writer's dispatch failed:\n\n{reason}"` and `GATE_FAILED = "Cause: the architecture gate's dispatch failed:\n\n{reason}"`, with `{reason}` being the `_quote`d, `_safe`d failure. This matches how the `blocker` branch quotes its text.
- **Assumption:** `gates_park`'s new `failure` keyword has no default, like its sibling `blocker` / `findings_file` keywords. The existing `tests/test_gates_parks.py` calls now pass `failure=None`. Adding a default later is reversible.
- The third `test_gates_parks.py` case (reserved marker) uses the gate side at `arch`, so `GATE_RESERVED_MARKER_TEXT` is covered. The writer stand-in was already covered by the questions case.
