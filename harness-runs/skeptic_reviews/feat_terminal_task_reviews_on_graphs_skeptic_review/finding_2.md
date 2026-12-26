### 2. Remove the core's resume route for a parked review question, which no session can take any more

**Sites:**

- `plugin/instructions/plan_orchestration_instructions_core.md`:
  - `## Review questions — every one parks`: the paragraph **A resumed session.**, the bullet "**Pairs found on resume**", and in **Its return.** the words "or this session re-entered after the park"
  - `### B.1 Generate the review plan` and `### C2.1 Generate the skeptic review`: the line "First apply `## Review questions — every one parks` → **A resumed session.**; when it finds an answer pending, it replaces this dispatch."
  - `## Mode contract — bindings this file uses`, the `<park_answer_lookup>` row
  - `## What you must NOT do`: "and in a review answer re-dispatch's (`## Review questions — every one parks`)", which `cli/test/run-gates-park-answer.test.mjs` case (f) holds word for word
- `plugin/instructions/mode_contract.md` → `## Binding vocabulary`, the `<park_answer_lookup>` row
- `devscene-flow-host/src/devscene_flow_host/records/review_park.py` and `devscene-flow-host/src/devscene_flow_host/host/loop_entry.py`, module docstrings
- `devscene-flow-host/README.md`, the `records` bullet: "as the lookup under `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks` reads them"
- `devscene-flow-host/tests/test_review_literals.py`, module docstring, item 2: "the string its lookup is run for"

**Problem.** The paragraph applies only when "`<park_answer_lookup>` is not `none`". This branch removed its last user:

- The autonomous fork now runs Phases E, G and D only, and its `<park_answer_lookup>` row no longer covers a review park.
- The semi-autonomous fork, the only one whose session still runs Phases B and C2, binds `<park_answer_lookup>` to `none`.
- The user-review core enters this file for Phases E and G only.

So the test is always false. The semi-autonomous session still reads it before each of the two reviews, and it changes nothing that session does. The task prompt asks that the instructions "no longer describe steps the graphs own", and finding a pending answer is the flow host's step (`host/loop_entry.py` → `decide_loop_entry`). The story's scope register keeps "every phase" of the core "for the semi-autonomous flow and as the prompts' source". Neither reason holds here: the semi-autonomous flow cannot take the route, and the prompt with the `Park answer:` clause is held against the reviewers' own definitions.

The two docstrings are now wrong too. `review_park.py` says it "reads as the autonomous fork's lookup", which no longer has a review-park form. `loop_entry.py` says it enters B.1 "as a flow typed in a terminal does on a resume", citing the paragraph, but the flow host does that itself. The README bullet and the docstring of `test_review_literals.py` describe the core's lookup, which this fix removes.

This is a Should Fix: nothing fails, and the text was there before the branch. It was confirmed by reading the core, the forks and the tests, not by a run.

**Fix.**

In the `plugin` layer:

- [ ] In the core's `## Review questions — every one parks`, delete the paragraph **A resumed session.** with its bullets, and the bullet that opens "**Pairs found on resume**". In **Its return.**, delete "or this session re-entered after the park". Leave every other line, the fenced block, the two origins and the `Review park: <index path>` line as they are: `devscene-flow-host/tests/test_review_literals.py` reads them.
- [ ] Delete the "First apply …" line from `### B.1` and from `### C2.1`, with the blank line after it.
- [ ] In the core's `<park_answer_lookup>` row, delete "; `## Review questions — every one parks` → **A resumed session.**" from the second cell, and ", or a review park's `Review park: <index path>` line" from the third.
- [ ] In `## What you must NOT do`, end the sentence at "Its paths travel only in G.2's `Park answer:` clause."
- [ ] In `mode_contract.md`'s row, delete ", or the orchestration core's review-question park's `Review park: <index path>` line".

Do not change `plugin/agents/branch-reviewer.md` or `plugin/agents/skeptic-reviewer.md`: the flow host sends them the `Park answer:` clause.

In the `cli` layer, `cli/test/review-questions-park.test.mjs`:

- [ ] In `checkForms`, drop `includes(core, CLAUSE);`. In `checkLiveAndMarker`, drop `includes(core, MARKER);`. Both literals stay checked in the two reviewers.
- [ ] Correct the names of cases (a) and (b), and the header comment, to say that the `Park answer:` clause and the consumed marker are the reviewers' alone.

Also in the `cli` layer, `cli/test/run-gates-park-answer.test.mjs`:

- [ ] In case "(f) the core forbids reading a Phase G answer and quoting one into a question file", the `assert.equal` on the "- Do NOT open a park" bullet holds the whole bullet. Delete " and in a review answer re-dispatch's (`## Review questions — every one parks`)" from the expected string, so that it ends "Its paths travel only in G.2's `Park answer:` clause.", exactly as the core's bullet then reads. Leave the rest of the case as it is.

In the `devscene-flow-host` layer:

- [ ] In the docstring of `records/review_park.py`, delete the sentence that opens "This reads as the autonomous fork's lookup". The rule above it already states the lookup and the pending test in full. Keep the sentence on `pairs_naming_index`.
- [ ] In the docstring of `host/loop_entry.py`, replace "which enters B.1 as a flow typed in a terminal does on a resume (`plan_orchestration_instructions_core.md` → `## Review questions — every one parks` → **A resumed session.**), and the reviewer re-derives and re-returns its questions" with "which starts the review again, and the reviewer re-derives and re-returns its questions".
- [ ] In `devscene-flow-host/README.md`, the `records` bullet, in the clause on `pending_review_answers`, delete ", as the lookup under `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks` reads them", so that the clause ends "on a `Park answer consumed: ` line (`PARK_ANSWER_CONSUMED_PREFIX`);".
- [ ] In the module docstring of `devscene-flow-host/tests/test_review_literals.py`, item 2, replace "the string its lookup is run for" with "the string `records/review_park.py` looks for". Change no test in that file.

In the `general` layer, `docs/flow-graph-walker.md` → `### A task run's reviews typed in a terminal`:

- [ ] Directly above the paragraph "The other steps of a headless run stay as the older entries say.", add this paragraph: "In `### Phases B and C — the branch review row`, the bullet **The answer goes back through `branch-reviewer`'s own contract** cites the core's **A resumed session.** That paragraph is removed, because no session looks for a pending answer any more; `records/review_park.py` → `pending_review_answers` holds the test."

**Verification:** a fixed-string search of `plugin/` for `A resumed session.` and for `Pairs found on resume` finds nothing. Run the three edited test files, `cli/test/review-questions-park.test.mjs`, `cli/test/run-gates-park-answer.test.mjs` and `devscene-flow-host/tests/test_review_literals.py`, each in its own layer. No behaviour changes, so no new test is needed.
