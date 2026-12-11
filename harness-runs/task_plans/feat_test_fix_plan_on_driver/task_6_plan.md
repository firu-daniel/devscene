### Task 6 — `FixPlanPromptBuilder`: G.2's writer, revision and architecture-gate prompts from `host/gate_templates/`

**Goal:** Build the run gates row's agent prompts for its four dispatch nodes from package-data templates that copy G.2's text. Each prompt is filled from the round G.0 derives on the tree at build time.

**Depends on:**
- **Task 1**'s graph: dispatch nodes `write`, `answer` and `revise` (agent `test-fix-plan-writer`) and `gate` (agent `architecture-reviewer`), none declaring `promptSource`.
- **Task 4**'s `records/test_fix_plans.py` → `test_fix_plan_path`, `test_fix_findings_dir` and `test_fix_review_folder`, each `(state_dir, branch, gate_key, j) -> str`, repo-relative; and `records/gate_lane.py` → `gate_log_path(state_dir, branch, label) -> str` and `earlier_gate_logs(repo_root, state_dir, branch, gate_key, j) -> tuple[str, ...]`.
- **Task 5**'s `host/gate_rounds.py` → `gate_answer_pairs(repo_root, state_dir, branch, gate_key, gate_round) -> tuple[GateAnswerPair, ...]`, each pair carrying `index`, `question` and `answer`.

**Where this layer stops.** This task builds text and keeps one memory. It reads no agent return: Task 7's executor records the gate's `FAIL` findings file into the memory defined here. It writes no file. Task 12 constructs the builder. Task 11 holds the templates to the core. A text template the program renders ships as package data, read through `importlib.resources`, never as string literals (`harness-runs/lessons.md` → *"A text template a program renders … ships as its own file of package data"*).

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/gate_templates/write.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/gate_templates/revise.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/gate_templates/gate.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_prompts.py` (new)
- `devscene-flow-host/tests/test_fix_plan_prompts.py` (new)

**Work:**

- [ ] **The three templates**, each the core's text byte for byte with one trailing newline. They are cut from `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.2 Write and review the test fix plan`:
  - `write.md`: the fenced prompt block, `Write the test fix plan. Branch: <branch>. Test log: <log>. Earlier logs: <paths or none>. Output: <test_fix_plan_path>. Park answer: <question_file> + <answer_file>.`
  - `revise.md`: the backticked revision sentence, `Revise the test fix plan at <test_fix_plan_path> per architecture findings: <findings_file>. Park answer: <question_file> + <answer_file>.`
  - `gate.md`: the architecture gate's fenced block. That is five lines, `story_path: <test_fix_plan_path>` through `iteration: <test_fix_review_index>`.
- [ ] **`fix_plan_prompts.py` names.**
  - Node constants `WRITE_NODE = "write"`, `ANSWER_NODE = "answer"`, `REVISE_NODE = "revise"` and `GATE_NODE = "gate"`.
  - Agent constants `WRITER_AGENT = "test-fix-plan-writer"` and `GATE_AGENT = "architecture-reviewer"`.
  - `PARK_CLAUSE = " Park answer: <question_file> + <answer_file>."`.
  - **`FixPlanMemory`**: one drive's last gate-`FAIL` findings file, repo-relative. It has `record(path: str)` and `findings() -> str | None`.
- [ ] **`FixPlanPromptBuilder(*, repo_root, state_dir, branch, memory)`**, an `AgentPromptBuilder`. Per dispatch:
  - Derive `round = resolve_gate_round(repo_root, state_dir, branch, TASK_GATE_KEY)`. Let `j = round.number` and `pairs = gate_answer_pairs(…, round)`.
  - `write`, `answer` and `revise` of `WRITER_AGENT` render `write.md` (for `write` and `answer`) or `revise.md` (for `revise`). The tokens:
    - `<branch>`;
    - `<log>`, which is `gate_log_path(state_dir, branch, gate_label(TASK_GATE_KEY, j))`;
    - `<paths or none>`, which is `earlier_gate_logs(…, j)` joined by `, `, or `none`;
    - `<test_fix_plan_path>`;
    - `<findings_file>`, which is `memory.findings()`. None recorded at `revise` is a `ValueError`.
  - **The clause.** With `pairs` non-empty, `<question_file> + <answer_file>` becomes every pair as `<question> + <answer>`, joined by `; `. With none, `PARK_CLAUSE` is removed from the text, so a `write` dispatch never carries it.
  - `gate` of `GATE_AGENT` renders `gate.md`. Its tokens are `<test_fix_plan_path>`, `<test_fix_findings_dir>`, `<log>`, `<test_fix_review_folder>`, and `<test_fix_review_index>`, which is `records/round_files.py` → `next_review_index(repo_root / <test_fix_review_folder>)`, never the `iteration` counter.
  - **Refusals.** Any other node or agent is a `ValueError`, and a `RecordError` propagates.
  - **Substitution and caching.** Tokens are replaced in one pass, as `host/loop_prompts.py` → `LoopPromptBuilder` replaces them, so a substituted value is never rescanned. A dispatch equal to one built before returns its earlier text, as `host/agent_prompts.py` → `CorePromptBuilder` does, so a retried session gets the same prompt.
- [ ] **Module docstring**, with *"The rule:"* and *"Deliberately not covered"*. Not covered here: reading returns and narrating heartbeats (Task 7's executor); the parks (`host/gate_parks.py`); and the clause's answer files, whose contents are never opened here. Only their paths are passed.
- [ ] **`tests/test_fix_plan_prompts.py`**, records planted under `tmp_path`, every expected prompt a literal written from the core's G.2 text.
  - **Header.** The module docstring opens *"The rule this file exists to enforce"* (`.claude/context/conventions.md` → `## The testing bar`). It states the rule: G.2's prompts are the core's templates with every token filled from the tree, and the `Park answer:` clause is present only when G.0's round has answer pairs. It names what it deliberately does not cover: reading returns and heartbeats (`tests/test_fix_plan_executor.py`), the parks (`tests/test_gate_parks.py`), and the templates' agreement with the core (`tests/test_run_gates_agreement.py`).
  - **Cases:**
    - `write` with no index and no earlier log: `… Earlier logs: none. Output: state/test_fix_plans/b_task_round_1.md.` with no clause;
    - `write` for round 2 with round 1's log present: names that log;
    - `answer` with two answered pairs naming a tracked, entry-free round-1 index: ends ` Park answer: <q1> + <a1>; <q2> + <a2>.`;
    - `revise` with a recorded findings file;
    - `revise` with none: `ValueError`;
    - `gate` with `review_0.md` planted: `iteration: 1`;
    - an unknown node: `ValueError`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_plan_prompts.py` passes.
- The wheel carries the templates: `[tool.hatch.build.targets.wheel]` packages all of `src/devscene_flow_host`, as it already carries `host/loop_templates/`. No `pyproject.toml` change is needed. Confirm by reading.

**Deviations from plan:**
- `loop_prompts.py` → `render_loop_template` matches only single `<token>` names, and the clause's `<question_file> + <answer_file>` spans two, so `fix_plan_prompts.py` has its own one-pass `_render` over full literal keys (longest first). Substituted values are still never rescanned. `PARK_PAIR_JOIN` / `PARK_PAIR_SEPARATOR` are imported from `loop_prompts.py`, not redefined.
- Wheel bullet: met by reading `devscene-flow-host/pyproject.toml` → `[tool.hatch.build.targets.wheel]` `packages = ["src/devscene_flow_host"]`. Nothing was built.
