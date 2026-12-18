### 2. Re-point the test comments that quote the deleted driver paragraph

**Site:** `devscene-flow-host/tests/test_run_gates_drive.py`, the comments directly above these five tests:

- `test_a_fail_is_planned_fixed_one_commit_per_finding_and_regated_in_one_drive` — *"the driver paragraph "one commit and one push per finding""*
- `test_an_already_passing_finding_is_committed_without_work_and_the_next_round_runs` — *"The driver paragraph: "one commit and one push per finding, the `already_passing` close included""*
- `test_an_answered_blocker_reaches_round_ones_finding_and_not_round_twos` — *"The driver paragraph: "An answered park of a finding reaches that finding's next implementer …""*
- `test_a_fail_at_the_round_cap_parks_and_stays_parked` — *"the driver paragraph "On a `fail` at `MAX_GATE_ROUNDS` or later it raises G.1's round-cap park itself …""*
- `test_stop_mid_wait_tries_to_end_the_round_and_halts` — *"Phase G's driver paragraph "STOP, the kill switch and a PAUSE during the wait …""*

**Grade:** Should Fix. These are code comments, and no test reads them.

**Problem:** Each comment names the rule its test was written from by quoting the driver paragraph of `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates`. This branch deleted that paragraph, so the quotes resolve nowhere in the core. `.claude/context/devscene-flow-host.md` → `## Tests — what "done" means here` requires every expected value to be *"a literal written from the rules"*; these comments are where a reader finds which rule, and they now point at missing text. The driver's behaviour on this row is owned by `docs/flow-graph-walker.md` → `### Phase G — the Run gates row`.

**Fix:** Edit comments only; change no test body, name or assertion.

- [ ] In each of the five comments, replace the driver-paragraph reference and its quotation with a pointer to `docs/flow-graph-walker.md` → `### Phase G — the Run gates row`, followed by the rule in the comment's own words, with no quotation marks around text the document does not contain. The facts to keep: one commit and one push per finding, the `already_passing` close included; an answered park of a finding reaches that finding's next implementer and is consumed once its commit lands; a `fail` at `MAX_GATE_ROUNDS` or later raises the round-cap park and writes no plan; STOP, the kill switch and a PAUSE during the wait each try, best effort, to end the round's process group.
- [ ] Keep the G.1, G.2.1, G.3 and G.5 parts of the same comments. Where one quotes the core, check the quotation against the core's current text and correct it if it differs.
- [ ] Keep every line within the package's 100-character limit.

**Verification:**

- `git grep -n "driver paragraph" -- devscene-flow-host` prints nothing.
- `git diff -- devscene-flow-host/tests/test_run_gates_drive.py` shows changed comment lines only.

**Deviations from plan:**

- Two further comments in the same file quoted text the core no longer holds and were re-pointed the same way: the one above `test_an_answered_not_fixable_park_is_written_in_answer_mode_then_round_two_runs` (its "driver paragraph" was split across two lines, so the `git grep` above does not find it) and the one above `test_pause_tries_to_end_the_round_and_a_resumed_drive_launches_it_again` (a deleted G.1 sentence).
