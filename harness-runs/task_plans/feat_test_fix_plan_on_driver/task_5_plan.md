### Task 5 — `MAX_GATE_ROUNDS` and the answer pairs of a round pending an answer, in `host/gate_rounds.py`

**Goal:** Name G.5's round cap once in the host. Answer G.0's `<park_answer_lookup>` for a round pending an answer: which question / answer pairs the answer-mode writer is handed.

**Where this layer stops.** Pure derivation over `records`, as `resolve_gate_round` is. Nothing is written. Task 6 puts the pairs in the `Park answer:` clause. Task 8 reads `MAX_GATE_ROUNDS` for the cap hand-off and records the pairs as consumed once the commit lands. Task 11 holds `MAX_GATE_ROUNDS` to the core.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/gate_rounds.py`
- `devscene-flow-host/tests/test_gate_rounds.py`

**Work:**

- [ ] **`MAX_GATE_ROUNDS: Final = 5`.** It is `### G.5 Re-run, and the round cap`'s `MAX_GATE_ROUNDS = 5` and counts gate runs, named for what it counts (`harness-runs/lessons.md` → *"Name a ported limit by what the new code measures"*).
- [ ] **`GateAnswerPair`**, a frozen dataclass of `index: int` and repo-relative `question: str` and `answer: str`. Add **`gate_answer_pairs(repo_root, state_dir, branch, gate_key, gate_round: GateRound) -> tuple[GateAnswerPair, ...]`**:
  - It is `()` unless `gate_round.arm == "answer"`.
  - Otherwise, for every question path `records/clarifications.py` → `pairs_naming` yields for `test_fix_plan_path(state_dir, branch, gate_key, gate_round.number)`, it gives the pair. The pair's `answer` is the `answer_<n>.md` beside that `question_<n>.md`, in the same directory, top level or `answered/`.
  - Pairs are ascending by `<n>`.
  - This is G.0's *"Bind the answer pairs … to every pair `<park_answer_lookup>` yielded"*. Because the lookup reads `answered/` too, an archived pair is still delivered.
- [ ] Extend the module docstring: the rule now names `MAX_GATE_ROUNDS` and `gate_answer_pairs`. Drop *"The answer mode's dispatch of `test-fix-plan-writer`, and binding its log and answer pairs"* from *"Deliberately not covered"*, and keep the dispatch itself there as Task 6's.
- [ ] **`tests/test_gate_rounds.py`**, with records planted under `tmp_path` as the suite's existing cases plant them:
  - an `answer` arm with question 2 at the top level and question 1 under `answered/`, both naming the index: yields both pairs, ascending, with their `answer_<n>.md` paths;
  - a question naming another round's index: not yielded;
  - a `run` arm or a `fix` arm: yields `()`;
  - `MAX_GATE_ROUNDS == 5`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gate_rounds.py` passes, the existing cases unchanged.
