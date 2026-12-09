### Task 7 — Derive the gate round and its arm as G.0 does

**Goal:** Port `### G.0 Resolve the round` to the flow host. The driver must derive the same `<gate_round>` a resumed engine session derives, and the same arm. Then it runs a gate round only where G.0 would run G.1, and hands off everywhere else.

**Where this layer stops.** This task returns a value: the round number and its arm. It launches nothing and walks nothing. **Task 10**'s `resolve_gate_round` function maps the arm to the graph's outcomes: `run` → `run`; `answer` and `fix` → `hand_off`. Task 10 also binds the round number for the gate round's label. Writing or applying a test fix plan (G.2–G.4) is the next branch's, **Test fix plans on the driver**.

**The split between the two layers** (`.claude/context/devscene-flow-host.md` → `## The internal layers`: *"Reading a record into a value is `records`; answering a GraphScene protocol over it is `host`"*). Every read of a test fix plan index goes through the new `records/test_fix_plans.py`: listing the round indices, reading an index's text, and answering whether that text has an open entry, any entry, or the `Park answer consumed:` marker. The clarification lookup and the git reads are `records` too (`records/clarifications.py`, `records/git_tracked.py`, `records/worktree_status.py`). `host/gate_rounds.py` reads nothing itself. It applies G.0's rule to the values those readers return: the complete count, the arm order and the pending-an-answer conjunction.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/test_fix_plans.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/clarifications.py`
- `devscene-flow-host/src/devscene_flow_host/host/gate_rounds.py` (new)
- `devscene-flow-host/tests/test_test_fix_plans.py` (new)
- `devscene-flow-host/tests/test_clarifications.py`
- `devscene-flow-host/tests/test_gate_rounds.py` (new)

**Work:**

- [ ] **`records/clarifications.py` → `pairs_naming(repo_root, state_dir, branch, text) -> tuple[str, ...]`.** It reads as the autonomous fork's `<park_answer_lookup>` row does (`plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Mode contract`): every `question_<n>.md` directly under `<stateDir>/clarifications/<branch>/` and under its `answered/` archive whose bytes contain `text`, kept only where `answer_<n>.md` sits in the same directory.
  - It returns their repo-relative question paths, sorted. A missing directory yields `()`.
  - It opens no answer file. The docstring names the binding it reads as.
  - Cases in `tests/test_clarifications.py`: a top-level pair; an archived pair; a question with no answer; a question not naming `text`; no directory.
- [ ] **`records/test_fix_plans.py` — the test fix plan index reader.** It lands with the record-reader accompaniment (`.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A record reader*; `## Shared code and constants`).
  - `Final` constants: `TEST_FIX_PLANS_DIRECTORY = "test_fix_plans"`; `PARK_ANSWER_CONSUMED_PREFIX = "Park answer consumed:"`; the compiled `re.MULTILINE` patterns `_OPEN_ENTRY = ^[0-9]+\. \[ \]` and `_ANY_ENTRY = ^[0-9]+\. \[[ x]\]` (the core's two `grep -cE` patterns), and `_CONSUMED` anchored at line start on `PARK_ANSWER_CONSUMED_PREFIX`. The index name `<branch>_<gate_key>_round_<j>.md` is composed in the path function, as `records/ledger.py` → `ledger_path` composes its own.
  - `test_fix_plan_path(state_dir, branch, gate_key, j) -> str` returns the repo-relative `<state_dir>/test_fix_plans/<branch>_<gate_key>_round_<j>.md`, as the core's `## Setup` step 2 `<test_fix_plan_path>` row spells it. Task 11 holds the two to each other.
  - `FixPlanIndex(number: int, rel: str)`, a frozen dataclass. It is deliberately not named `Test…`, so `pytest` never tries to collect it where a suite imports it.
  - `list_fix_plan_indices(repo_root, state_dir, branch, gate_key) -> tuple[FixPlanIndex, ...]`, sorted by `number`. It lists the directory that holds `test_fix_plan_path(state_dir, branch, gate_key, 1)`, which is a subdirectory of `test_fix_plans/` when `branch` carries a `/`. It keeps each file whose name fully matches the last segment of that path, with `1` replaced by `([0-9]+)` and every other part `re.escape`d. A missing directory yields `()`. It reads no index's text.
  - `read_index_text(repo_root, rel) -> str` reads the working file as bytes and decodes it as UTF-8. A missing file is `RecordError("<repo_root>/<rel>: no such test fix plan index")`. Bytes that are not UTF-8 are `RecordError("<repo_root>/<rel>: not UTF-8 text")`, the wording `records/git_tracked.py` → `committed_text` uses. Any other `OSError` propagates.
  - `has_open_entry(text) -> bool`, `has_any_entry(text) -> bool` and `has_park_answer_consumed(text) -> bool` read given text, either the working file or `committed_text`'s. They match the entry form only, never a bare `[ ]`, because the index's lead paragraph names the marker in prose.
  - The docstring's *"The rule:"* names what it reads as: `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` steps 1–2 and the **Pending an answer.** paragraph's two `grep -c` counts. It states that the module returns values and decides nothing about the round. Its *"Deliberately not covered"* list names which index is tracked (`records/git_tracked.py`), which is modified (`records/worktree_status.py`), and the rule itself (`host/gate_rounds.py`).
- [ ] **`tests/test_test_fix_plans.py`** — the header names its rule. Indices are planted under `tmp_path`, and every expected value is written as a literal.
  - `test_fix_plan_path("harness-runs", "feat_x", "task", 2)` → `"harness-runs/test_fix_plans/feat_x_task_round_2.md"`.
  - The lister: no directory → `()`. Rounds 1, 2 and 10 are returned in numeric order. These are skipped: another key's index (`feat_x_review_round_1.md`), another branch's index (`feat_xy_task_round_1.md`), `feat_x_task_round_1.md.bak`, and `feat_x_task_round_a.md`. For branch `feat/x`, the index under `test_fix_plans/feat/` is found.
  - The text readers each have a positive and a negative case. One extra case plants an index whose lead paragraph names `[ ]` in prose and that has no numbered entry, and `has_open_entry` reads it as `False`. The planted entries have the shape `test-fix-plan-writer` emits (`1. [ ] **Fix 1** — …`), never a bare marker.
  - One `RecordError` case per unreadable shape, each asserting the exact message: a missing index, and an index whose bytes are not UTF-8.
- [ ] **`host/gate_rounds.py`.** It imports the readers of `records/test_fix_plans.py`, `records/git_tracked.py` (`is_tracked`, `committed_text`), `records/worktree_status.py` (`modified_tracked_paths`) and `records/clarifications.py` (`pairs_naming`), each from its defining module. It lists no directory, opens no file and holds no regex.
  - `TASK_GATE_KEY: Final = "task"`, the core's `## Setup` step 2 `<gate_key>` row. Task 11 holds it to that row.
  - `GateRound(number: int, arm: Literal["run", "answer", "fix"])`, a frozen dataclass.
  - `resolve_gate_round(repo_root, state_dir, branch, gate_key) -> GateRound`, in G.0's own order:
    1. Take the indices from `list_fix_plan_indices`, and which of them are tracked from `is_tracked`.
    2. An index is **complete** when it is tracked, `has_open_entry(read_index_text(…))` is `False`, and it is not pending an answer.
    3. `number = 1 + complete count`.
    4. For the index numbered `number`, if one exists, test in order: pending an answer → `answer`; tracked with an open entry → `fix`; untracked → `run`. No index → `run`.
  - **Pending an answer** holds when all of these hold:
    - the index is tracked;
    - it is the highest-numbered index of this key;
    - in its committed text, `has_any_entry` and `has_park_answer_consumed` are both `False`. The committed text is `read_index_text` when `modified_tracked_paths` does not list the index, else `committed_text`;
    - `pairs_naming(…, <its repo-relative path>)` is non-empty.
  - A `RecordError` from any reader propagates unchanged (`.claude/context/devscene-flow-host.md` → `## Errors`: *"a `RecordError` propagates through `host`"*).
  - The docstring states the rule, citing `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` and its **Pending an answer.** paragraph. Its *"Deliberately not covered"* list names reading the index (`records/test_fix_plans.py`), the answer mode's dispatch, and the `Park answer:` clause (G.2's).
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
- **Deviations from plan:**
  - **Assumption:** G.0's arms do not cover a tracked, entry-complete, not-pending index sitting at `number`. That can only happen with a gap in the round numbers. `resolve_gate_round` falls through to `run` there, the same as the *None* arm. Reversible: it is the last return in `host/gate_rounds.py` → `resolve_gate_round`.
  - **Assumption:** a tracked index that `modified_tracked_paths` lists but `HEAD` does not hold (staged, never committed) has no committed text. `committed_text` returns `None` for it, which is read as `""`, so both counts are 0, as `git show HEAD:<index>` printing nothing gives. Reversible: one expression in `pending`.
  - **Assumption:** `tests/test_test_fix_plans.py` imports `test_fix_plan_path` under the alias `fix_plan_path`, so pytest does not collect the imported function as a test. The source module carries no `__test__` marker. Reversible: an import line.
  - **Assumption:** `pairs_naming` requires each question and its `answer_<n>.md` to be regular files (`is_file`), matching `read_answered_pairs`. Reversible.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_test_fix_plans.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gate_rounds.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_clarifications.py` passes.
- `grep -n -e "iterdir" -e "read_bytes" -e "read_text" -e "import re" devscene-flow-host/src/devscene_flow_host/host/gate_rounds.py` prints nothing: the host module reads no record itself.
- The story index's first `Top risks:` entry is a pending answer misread as complete. The three pending-answer cases above prove the round number does not advance past an answered `fixable: 0` index.
