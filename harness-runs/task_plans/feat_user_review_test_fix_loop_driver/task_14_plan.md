### Task 14 — Document the round's test fixes in the flow host's README

**Goal:** Have the flow host's README say that the round's Run gates row makes and reviews the round's test fixes, which pieces it reuses and how they are keyed, and what check 22 now holds.

**Depends on:**

- Task 9: `run_review_gates_row` composes the fix loop for a round.
- Task 11: check 22 `round-hand-off` holds `resolve`'s `fix` edge to `pick` and `gates`'s `in_session` edge to a terminal.

**Where this layer stops.** The README only. The developer documents under `docs/` are Task 18's, and the conventions document `.claude/context/devscene-flow-host.md` is no task's (it is recorded as stale instead).

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **A user-review round's Run gates.** paragraph: replace "as far as its test fixes" and the hand-off on G.0's `fix` arm with what the row does now.
  - On the `fix` arm the walk runs the reviewed unit loop over the round's test fix plan: `host/fix_loop.py` → `GateFixLoop` keyed by `review_gate_key(<n>)` over `review_gate_fix_row`, with `LayerReviews` and the round's `FixItemAnswers`. It commits each fix with its review folder under `test_fix_point_reviews/` and returns to `resolve`.
  - A fix found already passing closes by its commit, as a task run's does.
  - A fix's park names `Finding <K> of gate round <j> of user-review round <n>` and opens with the round's line.
  - An unfinished fix is told by `host/open_review_gates.py` → `unfinished_gate_fix` and restored by `host/review_gate_fixes.py` → `start_round_fixes`.
  - The only hand-off at `RG` left is the launcher's `in-session`.
- [ ] **Check 22 for the round's Run gates.** paragraph: state the check as Task 11 rewrote it, and that `tests/test_review_gates_agreement.py` holds the loop's nodes to the canonical reviewed, limited loop and the round's row to row `G.4` and the fixes core's `<test_fix_findings_root>`.

**Verification:**

- `grep -n "as far as its test fixes\|SESSION_FIX_LINE" devscene-flow-host/README.md` finds nothing.
- Every module and symbol the two paragraphs name exists: `git grep -n "def unfinished_gate_fix\|def start_round_fixes\|def review_gate_fix_row" -- devscene-flow-host/src` finds each.

**Deviations from plan:**

- The phrase "as far as its test fixes" was not in the README at `HEAD`. The paragraph instead said the walk handed off at `RG` on the `fix` arm and that the engine session fixes the round's findings. That text is what was replaced.
- Two more README sentences said the same thing, and both were corrected: **A user-review round's start.** ("QA, the round's test fixes and every step after `RG` are the engine session's") and **The phase table.** ("`RG` on the `fix` arm and on `in-session`"). Both are in this task's one target file.
- The **A user-review round's Run gates.** lead no longer calls the task run's fix loop "unchanged", since the round now reuses `GateFixLoop`. It now says the task run's loop stays unreviewed (`gate_fix_row`).
