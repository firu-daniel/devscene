### Task 12 — `ReviewAnswers`: deliver a review park's answers and consume them once the review lands

**Goal:** Add `ReviewAnswers` to `host/loop_answers.py`: the review-question pairs one drive delivers to the reviewer, and which of them it has consumed. It applies `harness-runs/lessons.md` → *"An answered park is archived only once the unit it rules on has landed"*: a pair is consumed — reported on the command's `consumed:` line, so the watcher archives it — only once a review commit lands after its delivery. That is `commit_questions` or `commit_review`, each calling `on_committed(generator.label)`. A pair delivered in a drive that stops before that stays at the top level. The lookup also searches `answered/`, so an early archive would still be found, but the watcher's launch rule reads the top level.

**Two answer carriers, kept apart.**
- An escalation park — a `blocker`, an `error` or the cap — at any of the generator's dispatch nodes is a `Stop` raised by a dispatch node. `UnitAnswers` already keeps it under `generator.label` and appends it as context notes. Nothing in `UnitAnswers` changes.
- A review-question park is raised by the function node `questions_push`, which `UnitAnswers` never keeps. Its answer travels only as the `Park answer:` clause built from this class.

**Depends on:** Task 6, for `records/review_park.py` → `ReviewParkPair(index: int, question: str, answer: str)`, both paths repo-relative.

**Where this task stops.** It adds the class only. Building it at the drive's start, giving `deliver` to `LoopPromptBuilder` as its `answer_pairs` callable, chaining `review_committed` into `on_committed`, and adding `consumed()` to the drive's outcome all belong to Task 13. Holding the undelivered or unlanded pairs on a park is Task 18's (`host/engine_run.py` → `_held`).

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_answers.py`
- `devscene-flow-host/tests/test_loop_answers.py` (new)

**Work:**

- [ ] `ReviewAnswers(pairs: Sequence[ReviewParkPair], label: str)`:
  - `deliver() -> tuple[ReviewParkPair, ...]` returns the pairs and marks them delivered. Every later call returns the same tuple, so a retried answer dispatch gets the same prompt.
  - `review_committed(label)` marks every delivered pair consumed, once, when `label` equals the class's label; any other label changes nothing.
  - `consumed() -> tuple[int, ...]` returns their indices in the order marked.
  - `kept() -> tuple[int, ...]` returns every pair's index, ascending.
  - A pair never delivered is never consumed.
- [ ] Restate the module docstring: its opening line names both classes. Add a rule bullet for `ReviewAnswers`. Add to *"Deliberately not covered"* that reading which pairs are pending is `records/review_park.py`'s. Leave `UnitAnswers` and `escalation_unit` untouched.
- [ ] `tests/test_loop_answers.py`, with the header *"The rule this file exists to enforce"*:
  - a commit before delivery consumes nothing;
  - delivery then a commit of the right label consumes every pair in order;
  - a commit of another label consumes nothing;
  - a second `review_committed` adds nothing;
  - `deliver` returns the same tuple twice;
  - `kept` is ascending whatever the input order.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_answers.py` passes.
- `git diff` shows `UnitAnswers` and `escalation_unit` unchanged.
