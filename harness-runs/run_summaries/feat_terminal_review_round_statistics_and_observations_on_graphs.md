# Run summary — feat_terminal_review_round_statistics_and_observations_on_graphs

## Task run

**Outcome:** ready for review — 59 commit(s) on feat_terminal_review_round_statistics_and_observations_on_graphs ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 26 of 26 done (390 of 390 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 2 of 2 findings fixed
- **Branch review:** converged on attempt 2
- **Review fixes:** 3 of 3 findings fixed
- **Skeptic review:** 1 of 1 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 2, covering type check and tests, with 2 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_terminal_review_round_statistics_and_observations_on_graphs/statistics.md
- **Improvement observations:** 5 observation(s) logged → harness-runs/improvement_observations/feat_terminal_review_round_statistics_and_observations_on_graphs.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 2: `round_closing_entries` logs a condition it cannot derive and raises nothing. Such a line counts as an error while deriving, so the file is the user's even where its block lacks that condition's entry. Reversible: it is one test in `closing_files.py` → `_is_runs_observations`.
- Task 2: an entry whose `## ` line the round's block at `HEAD` already holds is never counted as the run's, because `add_closing` adds none there. Reversible: it is one test in `Observations._is_edited`.
- Task 6: every planted round has a `main` at its first commit, with the documentation phase off too, because the round's closing observations read the commits since `main`. Reversible: one line of `RoundPlanningRun`.
- Task 8: the push that failed at each of the two commits is one case with both failures, since the first entry must be in the step's commit and the second in the one after it. Reversible: one row of `_CLOSING_KINDS`.
- Task 10: `_fixed_round` commits an observations file when it plants `R5o` resolved, as a real step does. Without one, the next call commits a new file with only its heading. Reversible: a few lines of `_fixed_round`.
- Task 12: the kills also have the point where the tick is made and nothing is committed, which the plan does not list and the model suite has. Reversible: one word in each of two rows of `_KILLS`.
- Task 13: the ordinary at-the-commit cases reach that point by a process killed at the commit, since the row leaves no other moment between a write and its commit for the user to act in. Reversible: it is a choice of test setup alone.
- Task 19: beyond the cap-pressure trip-wire, the **Rework after resume** trip-wire and the counting rules for plan rounds and suffixed index files are gone too, because neither fork's `## Override I` names a condition that uses them. Reversible: text only.
- Task 19: the "never a gate" rule moved from the numbered rules to the opening, so the rules after rule 3 are renumbered. Reversible: no pointer found under `plugin/`, `docs/instruction-files.md`, `docs/development.md` or `cli/templates` names one of them by number.
- Task 19: in the digest's duties, the second call after exit 4 applies to a digest that was already tracked only, as the borrowed text had it; for an untracked one it would commit the file. No rule about the digest changes.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule: `.claude/context/devscene-flow-host.md`. In `## Errors`, the rules on `devscene-flow-walker` list an `observations` verb with its own exit statuses, and say that `run` and `returned` drive the user_review engine only through its documentation phase, handing over at an open `R4` and then at the first open entry after `R5d`. After this branch there is no `observations` verb, and the engine is driven through its improvement observations, with the second hand-over at the first open entry after `R5o`. Restate by a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: `.claude/context/plugin.md`. In `## Cores, forks and the single-owner rule`, the commit-step bullet says that in a user-review round typed in a terminal the flow host makes every commit up to the tick of `R5d`, and the session makes those after it. After this branch the flow host makes every commit up to the tick of `R5o`, the statistics' and the improvement observations' included, except those of the interactive tests with the tick of `R4`. The session makes those and the ones after `R5o`. Restate by a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md. The exit-code rule names the `observations` verb, for its one line on exit 0 and for its refusal while another call runs. The rendered-line rule says the user_review engine is driven only through its documentation phase, hands over at the first open entry after `R5d`, and that `observations` hands over the round's observations. Restated: `devscene-flow-walker` has no `observations` verb, and a typed user-review round is driven through its statistics and observations and handed over at an open `R4` and then at the first open entry after `R5o`. Route: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md. The commit-step rule says that in a user-review round typed in a terminal the flow host makes every commit up to the tick of `R5d`, except those of the interactive tests, and the session makes those after `R5d`. Restated: the flow host makes every commit up to the tick of `R5o`, the statistics' and the observations' included, except those of the interactive tests, and the session makes those after `R5o`. Route: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md — the rule on rendered lines says that run and returned drive the user_review engine only through its documentation phase, hand over at the first open entry after R5d, and that an observations verb hands over what the flow host noticed. After this branch a typed round is driven through R5o, the hand-over is at the first open entry after R5o, and the observations verb no longer exists. Restate it by a supervised /devscene:analyze devscene-flow-host re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md — the rule on commit steps says that in a typed user-review round the flow host makes every commit up to the tick of R5d and the session makes those after it. After this branch the flow host makes every commit up to the tick of R5o, the statistics' and the observations' included, except those of the interactive tests, the tick of R4 included; the session makes these and the ones after R5o. Restate it by a supervised /devscene:analyze plugin re-run or a hand edit.
  - branch-reviewer: stale-rule: `.claude/context/devscene-flow-host.md` → `## Errors` still gives `devscene-flow-walker` an `observations` verb (its exit statuses, and what it hands over) and says `run` and `returned` drive a user-review round only through its documentation phase, handing over at the first open entry after `R5d`. The verb is removed, and the hand-over is after `R5o`. Follow-up: `/devscene:analyze devscene-flow-host` or a hand edit.
  - branch-reviewer: stale-rule: `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` says that in a user-review round typed in a terminal the flow host makes every commit up to the tick of `R5d`, and the session those after it. The flow host now commits up to the tick of `R5o`, the statistics and the observations included. Follow-up: `/devscene:analyze plugin` or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/devscene-flow-host.md — the command-line rules still give `devscene-flow-walker` an `observations` verb (its one output line, its refusal while another call runs, and that it hands over the round's observations), and say `run` and `returned` drive the user_review engine only through its documentation phase and hand over at the first open entry after `R5d`. The verb is removed, and the hand-over is now at the first open entry after `R5o`. Follow-up: restate both rules with `/devscene:analyze devscene-flow-host` or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/plugin.md — the commit-step rule says that in a user-review round typed in a terminal the flow host makes every commit up to the tick of `R5d` and the session makes those after it. The flow host now also commits the branch statistics and the improvement observations, up to the tick of `R5o`. Follow-up: restate the rule with `/devscene:analyze plugin` or a hand edit.
