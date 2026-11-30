### Task 3 — Count an answered pair as consumed only once its writer's result is taken

**Goal:** Make `PlanningOutcome.consumed` name exactly the answered pairs a drive **delivered**. Those are the pairs appended to a writer dispatch whose run returned a `Completed` result to the walk. It must never name a pair appended to a prompt that no session got to answer. This is the set the driver will report on a stop as well as on a hand-off (finding 2), so it must be safe to archive: an archived answer is never re-attached.

**Where this layer stops.** This task changes what `consumed` **means** inside the host, and nothing the command prints. `commands/planning_driver.py` → `answer` still prints `consumed` on a hand-off only. Printing it on a stop is **Task 4's**, which reads this task's `PlanningOutcome.consumed` unchanged. Archiving is the watcher's (**Task 1**), never the host's (`host/planning_entry.py` → *"Archiving consumed pairs: the watcher's."*). On a hand-off nothing changes in practice: the walk only reaches its `End` past a writer whose result it took.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/agent_prompts.py` — `CorePromptBuilder` records which dispatch the pairs went to.
- `devscene-flow-host/src/devscene_flow_host/host/planning_run.py` — `run_planning` reports only delivered pairs.
- `devscene-flow-host/tests/test_agent_prompts.py` — the builder's new property.
- `devscene-flow-host/tests/test_planning_run.py` — delivered and undelivered cases.

**Work:**

- [ ] `agent_prompts.py`: beside `consumed`, add a read-only property `consumed_dispatch: Dispatch | None`. It holds the `Dispatch` the pairs were appended to: set in `__call__` in the same branch that sets `self._consumed`, and `None` when no build appended them. A repeated build of an equal dispatch returns the cached text, which already carries the pairs. That is how a retried writer attempt gets them again, and it leaves `consumed_dispatch` unchanged. Add one sentence to the docstring's *"The pairs are spent by the first build that succeeds"* bullet naming `consumed_dispatch` as that build's dispatch.
- [ ] `planning_run.py`: record delivery in the executor wrapper that already sees every `Dispatch` and its `NodeResult`, which is `_RoundRecorder`; extend it or add one beside it. After `await self._inner.run(dispatch)` returns, mark the pairs delivered when `dispatch == builder.consumed_dispatch` and the result `isinstance(…, Completed)` (`from graphscene import Completed`). Mark them **after** `run` returns, because `ClaudeExecutor` calls the builder inside `run`. Build `PlanningOutcome(… consumed=builder.consumed if delivered else () …)`. Undelivered, a `Failed` result, a session whose result `PlanningExecutor` turned into `Failed("infra", …)`, and a walk that stopped before the writer ran all report `()`. Leave every other `PlanningOutcome` field unchanged.
- [ ] `planning_run.py` docstring: add to *"The rule:"* one bullet, *"`consumed` is the entry's pairs only when the dispatch `CorePromptBuilder` appended them to returned a `Completed` result, else `()`"*. Add to *"Deliberately not covered:"* *"Printing `consumed` and archiving the pairs: `commands/planning_driver.py` and the watcher."* `.claude/context/devscene-flow-host.md` → `## Shared code and constants` asks for that docstring rule.
- [ ] `test_agent_prompts.py`: in `test_pairs_are_appended_to_the_first_writer_build_only`, assert `builder.consumed_dispatch == initial` after the first build and still `initial` after the repeated build. In `test_pairs_are_dropped_when_the_first_build_is_a_gate`, assert it is `None`. Extend the module docstring's rule by the same clause.
- [ ] `test_planning_run.py`: keep `test_an_answered_pair_is_consumed_and_reported` (a writer that returns: `(1,)`). Add a case where the same planted pair goes to a writer whose every attempt returns a document failing its schema, so the walk takes no `Completed` from it, and assert `outcome.consumed == ()` while the writer's recorded prompt still carries the answer text. That proves the pair was appended but not delivered. Plant the schema-failing return the way the fake supports it (`tests/fake_planning_agent.py`), with `PD_BACKOFF_SECS=0` set as the driver suites set it. Extend the module docstring's *"an answered pair is spent on the writer and reported in `consumed`"* with *"only once the writer's result is taken"*.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_agent_prompts.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_planning_run.py` each pass, run from the repository root as plain foreground commands.
- Every expected value in the new assertions is a literal written from this file's rule (`(1,)`, `()`, the planted answer text), never read off the code under test (`.claude/context/devscene-flow-host.md` → `## Tests — what "done" means here`).
- Read the diff: `PlanningOutcome`'s field set and `answer`'s hand-off line are unchanged. Task 4 consumes `consumed` as this task leaves it.
