### Task 4 — Add `host/gates_dispatch.py`: the G.2 prompt builder and the executor over the writer and gate returns

**Goal:** One new `host` module holds two things. The first is the `AgentPromptBuilder` for the Run gates graph's three dispatch nodes, which cuts each prompt from the core and fills it from the tree. The second is the `graphscene.Executor` wrapper that narrates each heartbeat and turns `test-fix-plan-writer`'s and `architecture-reviewer`'s returns into the graph's outcomes.

**Depends on:** Task 2, whose graph defines the nodes this module serves: dispatch nodes `write` and `revise` (agent `test-fix-plan-writer`) and `arch` (agent `architecture-reviewer`). Each declares a `heartbeat` with `{iteration}` and a `promptSource` cutting one fenced block from Task 1's headings, and the counter `iteration` has a cap of 5. The writer's outcomes are `returned`, `not_fixable`, `questions`, `blocker` and `error`; the gate's are `PASS`, `FAIL`, `blocker` and `error`. Task 3, which produces `resolve_gate_round(...)` → `GateRound(number, arm, pairs)`, `test_fix_plan_path`, `test_fix_findings_dir`, `test_fix_review_folder` and `gate_log_path`.

**Where this layer stops.** This module builds prompts and maps returns. It writes no park: it records what a park needs in `GatesMemory`, which **Task 7** reads when the walk stops and **Task 5** renders. It commits nothing (**Task 6**), and it does not decide which pairs are pending (Task 3) or when a delivered pair is consumed (**Task 7**, through `host/loop_answers.py` → `ReviewAnswers`).

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/gates_dispatch.py` (new)
- `devscene-flow-host/tests/test_gates_dispatch.py` (new)

**The contract this task produces** (consumed by Tasks 7 and 9):

- Node-id constants `WRITE_NODE = "write"`, `REVISE_NODE = "revise"`, `ARCH_NODE = "arch"`, agent constants `WRITER_AGENT = "test-fix-plan-writer"` and `GATE_AGENT = "architecture-reviewer"`, and outcome constants `NOT_FIXABLE_OUTCOME = "not_fixable"` and `RETURNED_OUTCOME = "returned"`.
- `GatesMemory`, one drive long: `questions() -> tuple[str, ...]` (the last writer `questions` items), `blocker() -> str | None` (the last writer or gate `blocker` text), `findings() -> str | None` (the last gate `FAIL`'s `findings_file`, repo-relative when under `repo_root`).
- `GatesPromptBuilder(graph, *, plugin_dir, repo_root, state_dir, branch, memory, answer_pairs: Callable[[], Sequence[ReviewParkPair]])` and `GatesExecutor(inner, *, graph: FlowGraph, repo_root, state_dir, branch, memory, documents, narrate)`. `graph` is the loaded Run gates graph, the same `FlowGraph` the builder takes, as `host/planning_executor.py` → `PlanningExecutor` takes `graph` for its node lookups; the executor reads each dispatch's heartbeat from `graph.nodes[dispatch.node].heartbeat` (graphscene's `DispatchNode.heartbeat: str`), so the heartbeat narrated is the graph's copy — the one Task 9's check (5) holds equal to the core — and no heartbeat string is spelled in `gates_dispatch.py`. `documents` is `NodeSessions.return_document`, as `host/loop_prompts.py` → `EntryLoopExecutor` takes it.

**Work:**

- [ ] `GatesPromptBuilder` construction: for each of the three dispatch nodes, parse its `promptSource` and cut its blocks through `records/prompt_blocks.py` (`parse_prompt_source`, `read_prompt_blocks`). A node with no `promptSource`, any block count other than 1, or a dispatch node other than the three is a `ValueError` naming the node and heading. A `RecordError` propagates. Per dispatch, read `resolve_gate_round(repo_root, state_dir, branch, TASK_GATE_KEY)` and fill each token in one pass, so a substituted value is never rescanned:
  - `<branch>`; `<log>` = `gate_log_path(…, j)`; `<paths or none>` = `gate_log_path` for each `j' < j` whose file exists under `repo_root`, joined by `, `, or `none`;
  - `<test_fix_plan_path>`, `<test_fix_findings_dir>` and `<test_fix_review_folder>` from Task 3's functions at round `j`;
  - `<test_fix_review_index>` = `records/round_files.py` → `next_review_index` over the rendered review folder, resolved at every `arch` dispatch and never taken from the `iteration` counter;
  - `<findings_file>` = `memory.findings()`. A `revise` dispatch with none recorded is a `ValueError`.

  Every other `<…>` stays literal. A dispatch equal to one built before returns the same text, so a retried session gets the same prompt.
- [ ] The `Park answer:` clause, in the `write` and `revise` blocks only. When the round's arm is `answer`, replace `<question_file> + <answer_file>` with each `answer_pairs()` pair as `<question> + <answer>`, joined by `; `. An `answer` arm whose `answer_pairs()` is empty is a `ValueError`. On any other arm, remove the exact suffix ` Park answer: <question_file> + <answer_file>.` from the block, leaving the sentence before it ending at its `.`. The clause is decided from the tree at each dispatch, so the revisions of an answer-mode G.2 keep it (`plan_orchestration_instructions_core.md` → **The `Park answer:` clause**). Call `answer_pairs()` only on an `answer`-arm build: calling it is what marks the pairs delivered.
- [ ] `GatesExecutor.run`: narrate `graph.nodes[dispatch.node].heartbeat` with `{iteration}` filled from `dispatch.counters` (0 when absent) — a `dispatch.node` that is not a `DispatchNode` of `graph` is a `ValueError` naming it, and no heartbeat literal appears in this module — then delegate to `inner`, then map the result:
  - Writer `Completed("returned")`: read the return document; a non-integer `fixable` is `Failed("infra", "returned carries no fixable")`. When `<test_fix_plan_path>` is not a file under `repo_root`, the result is `Failed("agent", "test-fix-plan-writer returned and wrote no <path>")`. `fixable` 0 becomes `Completed(NOT_FIXABLE_OUTCOME)`; otherwise the result is unchanged.
  - Writer `questions`: record the document's string `questions` items. Writer or gate `blocker`: record the `blocker` string.
  - Gate `FAIL`: a blank or absent `detail` is `Failed("infra", "FAIL carries no findings_file")`; otherwise record it as `findings()`.
  - Any other result passes through unchanged.
- [ ] Docstring: *"The rule:"* covering the above, naming `plan_orchestration_instructions_core.md` → `### G.2 Write and review the test fix plan`, `### G.2.1 …` and `### G.2.2 …` as the text it reads. Under *"Deliberately not covered"*: writing a park, consuming a pair and the commit.
- [ ] `tests/test_gates_dispatch.py`, with the header rule; graph and core planted under `tmp_path` (a copy of the shipped graph and a minimal core carrying the three headings); expected prompts written out literally:
  - the `write` prompt on a `run` arm, with no clause and `Earlier logs: none`, and on round 2 with round 1's log present;
  - the `write` and `revise` prompts on an `answer` arm with two pairs, joined by `; `;
  - the `arch` block, its review index 1 when the folder holds `review_0.md`;
  - the wrong-block-count refusal, and `revise` with no recorded findings;
  - the executor's `returned`/`fixable: 0` → `not_fixable` mapping, the missing-index `Failed`, a gate `FAIL` with no detail, and one heartbeat line, byte for byte, read from the planted graph's `write` node (a planted graph whose heartbeat differs narrates the planted text, so the case proves the graph is the source).

  Drive the async code with `asyncio.run` inside plain test functions, and use a stub inner executor returning planted `Completed` values. Assert no duration.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gates_dispatch.py` passes.
- `git grep -n "test-fix-plan · " -- devscene-flow-host/src` prints no line from `host/gates_dispatch.py`: the heartbeats live only in the graph.
- Running the builder against the real `plugin/instructions/plan_orchestration_instructions_core.md` and the real graph is Task 9's and Task 10's. This task's cases plant their own copies, so they never depend on Task 1's text landing first.

**Deviations from plan:**
- **Assumption:** "A dispatch equal to one built before returns the same text" is implemented as a one-entry cache keyed on the dispatch **and** the `GateRound` the tree resolves to. If the cache kept every dispatch ever built, a later round's `write` at `iteration` 0 (the counter is reset by `commit_plan`) would equal round 1's and get round 1's paths. Keying on the round still gives a retried session the same prompt and delivers no pair twice. This is reversible: a widened cache key would change only `GatesPromptBuilder.__call__`.
- **Assumption:** construction refuses a `write` or `revise` block that does not end in ` Park answer: <question_file> + <answer_file>.`, with a `ValueError` naming the node and heading. Without that check, a block missing the clause would silently drop it on the `answer` arm. The shipped core's two blocks end in it. This is reversible: removing the check is a one-line change.
- **Assumption:** the executor picks the writer or gate mapping by `dispatch.node` (`write`/`revise` vs `arch`), not by agent. The heartbeat substitutes `{iteration}` with `str.replace`, so any other braces in a heartbeat stay literal.
- The answer-arm prompt case and the retry case need a tracked index and its clarification pair. They plant both under `tmp_path` with `git init`, as `tests/test_gate_rounds.py` does.
