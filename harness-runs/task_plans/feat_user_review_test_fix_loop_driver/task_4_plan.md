### Task 4 — Let a loop park open with a round's line

**Goal:** Let `act_on_loop_exit` write each park it raises with a given line ahead of the text. A user-review round's test-fix park then carries `Run gates: user-review round <n>`, which the round's Run gates row reads its parks and answers by.

**Where this layer stops.** One optional keyword. Every caller that passes none — every loop row, the round's fixes and the task run's Run gates fix loop — writes the same bytes as today. Which line a round passes, and when, is Task 5's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py`
- `devscene-flow-host/tests/test_loop_exits.py`

**Work:**

- [ ] `act_on_loop_exit(…, round_line: str | None = None)`. Given, the body of every park the function writes opens with `round_line`, then a blank line, then the body it writes today. That covers the escalation park, with the review-limit and `park_note` texts inside it, the function-failure park, the review-question park and the refused park. Raiser, title, narration and observations are unchanged. `None` writes the body unchanged.
- [ ] Docstring: add the rule to the **Every park is raised by** paragraph.
- [ ] `test_loop_exits.py`: a `Stop` at `implement` with reason `blocker` and `round_line="Run gates: user-review round 2"` writes a question whose body's first line is that text and whose second line is empty, followed by today's escalation text. A `cap` stop at `limit` with a `failed_review` carries the line ahead of the review-limit text. The same stops without `round_line` write today's bytes, compared against the existing expectations.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_exits.py` passes.
- `git grep -n "act_on_loop_exit(" -- devscene-flow-host/src` shows no existing caller changed by this task.
