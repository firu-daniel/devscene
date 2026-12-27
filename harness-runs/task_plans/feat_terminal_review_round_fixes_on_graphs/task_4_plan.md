### Task 4 — Run a round's fixes in a typed round

**Goal:** `run_entry_loop` drives the `user_review_fixes` graph in a terminal: it stops for each implementer and each reviewer, a later call goes on with what that agent returned, and prompts, limits and commits are the ones a headless drive makes.

**Depends on:** Task 3: `TerminalLoop(…, fix_round=<number>)` with `fix_answers()`, `consumed()` and `walk_moves()`, and `GuardedLoopFunctions`, which at `pick_entry` puts an interrupted fix back and keeps its review files.

**What needs no saved state.** `LayerReviews` reads the failed reviews from the files on each call, and the prompt of a fix iteration falls back to its latest one, so neither is added to the row's state between two calls.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_run.py`
- `devscene-flow-host/tests/test_terminal_fixes.py` (new)
- `devscene-flow-host/tests/test_terminal_loop.py`

**Work:**

- [ ] `FixItems` gains `round_number: int | None = None`, required with a `terminal`: it is the `fix_round` of `TerminalLoop`. A `LoopRequest` may now hold `terminal` and `fix_items` together. `NOT_IN_A_TERMINAL` goes, with its case in `test_terminal_loop.py`.
- [ ] With both set, `answers` is `TerminalLoop.fix_answers()`. The `LayerReviews`, its cap the graph's `iteration` cap and its `answered_after` those answers', goes to the prompt builder, the executor and the functions' `review_limit`, as in a headless drive. The outcome's `failed_review` is set the same way, so the question at the limit is the same.
- [ ] The start is `publish_landed` alone, never `start_fix_drive`, whose restore would remove the user's files. A `ContinueLoop` for an answered question at `limit` or `advance` starts at `pick` instead, as a headless drive does, so the fix is done again whole. One at `commit`, `push`, `close` or `close_push` runs that step alone.
- [ ] `open_fix_callbacks` run on this route too: the picked fix is recorded and cleared once it is committed, so that a headless run that takes over finds it.
- [ ] Update the module docstring. A headless drive makes the same calls as before.

**Verification:**

- `test_terminal_fixes.py`, over the real graph, the real `commit-on-branch.sh` and a planted repository, opening with the rule it enforces: two fixes over one and two layers, each with its implementer, its reviewer, one commit and a push, then `R3` ticked in its own commit; a failed review, whose file the second implementer's prompt names; `prohibited` and `park_point_landed`; a plan with no open finding, which ticks `R3` with no agent.
- The fifth failed review asks, its answer reaches that fix's next prompt alone, and the count starts again. A blocker's answer does the same.
- A refused commit is asked about and made again with the same files. A held push is asked about, and its answer reaches no agent.
- STOP while a reviewer is out: its return is taken, nothing is committed, and the next run does the fix again from the implementer, its review file still counted.
- A prompt or a review file edited while an implementer is out: `PromptEdited`, and no agent goes out.
