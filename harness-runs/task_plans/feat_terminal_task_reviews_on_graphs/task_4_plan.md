### Task 4 — Let a review's memory pass between two calls

**Goal:** What a headless drive remembers of a review in memory can be written as JSON values and read back in a later process, and an agent's heartbeat is told apart from the other lines a review narrates.

**Why.** In a run typed in a terminal each call is its own process. Two objects would forget what the next call needs. `host/loop_prompts.py` → `ReviewMemory` holds the findings file a revision prompt names, and the revising agent may have to be started again. `host/loop_answers.py` → `ReviewAnswers` counts an answered pair as used only when it was delivered, and the delivery and the commit fall into different calls.

**Where this task stops.** Which call stores and restores them is Task 5's and Task 6's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_answers.py`
- `devscene-flow-host/tests/test_loop_prompts.py`
- `devscene-flow-host/tests/test_loop_answers.py`

**Work:**

- [ ] `ReviewMemory.state()` and `ReviewMemory.restored(state)`: the last failed meta-review's findings file, or `None`. The questions are not in it, since the call that records them also parks them.
- [ ] `ReviewAnswers.state()`: the indices of the delivered pairs, ascending, empty before `deliver`. `ReviewAnswers.restored(pairs, label, state)`: such an object over the pairs pending now. Only a pair the state names counts as delivered, so one answered in between is not used before a reviewer was given it.
- [ ] For both, a value `state()` does not write is a `ValueError` naming the wrong part, as `UnitNotes.restored` does.
- [ ] `EntryLoopExecutor` gains `heartbeat: Callable[[str], None] | None = None`. The one line it says before each agent goes to `heartbeat`, or to `narrate` when none is given. Its other lines, `Pass 2 reconciliation: …` and `… read as FAIL`, always go to `narrate`.
- [ ] Both module docstrings state these rules.

**Verification:**

- `test_loop_prompts.py`: a revision prompt built from a restored memory equals the one built in the same process, byte for byte; every wrong shape of a state is refused with its literal message.
- `test_loop_answers.py`: a delivered pair, restored, is used at the review's commit; a pair not in the state is not.
- With a `heartbeat` callable, each of the five review nodes and an implementer sends it exactly one line, and `narrate` gets the reconciliation line; without one, `narrate` gets every line in today's order.

**Deviations from plan:**

- **Assumption:** an index in a `ReviewAnswers` state that no pair pending now has is dropped, not refused, since `state()` wrote it and the pair may have been used in between; reversible, as one line of `ReviewAnswers.restored`.
