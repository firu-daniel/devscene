### Task 7 — Derive the gate round and its arm as G.0 does

**Goal:** Port `### G.0 Resolve the round` to the flow host. The driver must derive the same `<gate_round>` a resumed engine session derives, and the same arm. Then it runs a gate round only where G.0 would run G.1, and hands off everywhere else.

**Where this layer stops.** This task returns a value: the round number and its arm. It launches nothing and walks nothing. **Task 10**'s `resolve_gate_round` function maps the arm to the graph's outcomes: `run` → `run`; `answer` and `fix` → `hand_off`. Task 10 also binds the round number for the gate round's label. Writing or applying a test fix plan (G.2–G.4) is the next branch's, **Test fix plans on the driver**.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/gate_rounds.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/clarifications.py`
- `devscene-flow-host/tests/test_gate_rounds.py` (new)
- `devscene-flow-host/tests/test_clarifications.py`

**Work:**

- [ ] **`records/clarifications.py` → `pairs_naming(repo_root, state_dir, branch, text) -> tuple[str, ...]`.** It reads as the autonomous fork's `<park_answer_lookup>` row does (`plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Mode contract`): every `question_<n>.md` directly under `<stateDir>/clarifications/<branch>/` and under its `answered/` archive whose bytes contain `text`, kept only where `answer_<n>.md` sits in the same directory.
  - It returns their repo-relative question paths, sorted. A missing directory yields `()`.
  - It opens no answer file. The docstring names the binding it reads as.
  - Cases in `tests/test_clarifications.py`: a top-level pair; an archived pair; a question with no answer; a question not naming `text`; no directory.
- [ ] **`host/gate_rounds.py`.**
  - `TASK_GATE_KEY: Final = "task"`, the core's `## Setup` step 2 `<gate_key>` row. Task 11 holds it to that row.
  - `test_fix_plan_path(state_dir, branch, gate_key, j) -> str` returns `<state_dir>/test_fix_plans/<branch>_<gate_key>_round_<j>.md`, as the `<test_fix_plan_path>` row spells it.
  - `GateRound(number: int, arm: Literal["run", "answer", "fix"])`, a frozen dataclass.
  - `resolve_gate_round(repo_root, state_dir, branch, gate_key) -> GateRound`, in G.0's own order:
    1. List the indices `<branch>_<gate_key>_round_<j>.md` directly under `<state_dir>/test_fix_plans/`, `j` a run of decimal digits. Take which are tracked through `records/git_tracked.py` → `is_tracked`.
    2. An index is **complete** when it is tracked, its readiness list has no entry matching `^[0-9]+\. \[ \]`, and it is not pending an answer.
    3. `number = 1 + complete count`.
    4. For the index numbered `number`, if one exists, test in order: pending an answer → `answer`; tracked with an open entry → `fix`; untracked → `run`. No index → `run`.
  - **Pending an answer** holds when all of these hold:
    - the index is tracked;
    - it is the highest-numbered index of this key;
    - its committed text has no `^[0-9]+\. \[[ x]\]` entry and no `^Park answer consumed:` line. The committed text is the working file when `records/worktree_status.py` → `modified_tracked_paths` does not list it, else `records/git_tracked.py` → `committed_text`;
    - `pairs_naming(…, <its repo-relative path>)` is non-empty.
  - The docstring states the rule, citing `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` and its **Pending an answer.** paragraph. Its *"Deliberately not covered"* list names the answer mode's dispatch and the `Park answer:` clause (G.2's).
- [ ] **`tests/test_gate_rounds.py`** — the header names its rule. Plant a real `git init` repository under `tmp_path` with committed and uncommitted indices. One case per arm and per clause, each expected `GateRound` written as a literal:
  - no index → `(1, run)`;
  - an untracked round-1 draft → `(1, run)`;
  - a tracked round-1 index with `[ ]` → `(1, fix)`;
  - a tracked all-`[x]` round 1 → `(2, run)`;
  - a tracked round 1 with no readiness entry, no marker and an answered pair naming it → `(1, answer)`;
  - the same with no answer file → `(2, run)`;
  - the same with a `Park answer consumed:` line → `(2, run)`;
  - the same with a round-2 index beside it → round 1 complete, so round 2's own arm decides;
  - an answer-mode revision modified in the working tree with `[ ]` entries, its committed text still entry-free → `(1, answer)`, never `fix`;
  - a branch with `/` in its name.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gate_rounds.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_clarifications.py` passes.
- The story index's first `Top risks:` entry is a pending answer misread as complete. The three pending-answer cases above prove the round number does not advance past an answered `fixable: 0` index.
