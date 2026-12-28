# Run summary — feat_terminal_review_round_docs_phase_on_graphs

## Task run

**Outcome:** ready for review — 55 commit(s) on feat_terminal_review_round_docs_phase_on_graphs ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 25 of 25 done (375 of 375 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** passed clean (no findings)
- **Branch review:** converged on attempt 1
- **Review fixes:** 3 of 3 findings fixed
- **Skeptic review:** 1 of 1 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 2, covering type check and tests, with 1 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_terminal_review_round_docs_phase_on_graphs/statistics.md
- **Improvement observations:** 5 observation(s) logged → harness-runs/improvement_observations/feat_terminal_review_round_docs_phase_on_graphs.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 1: "names no document for the docs paths" in `branch_artifacts.py` covers `DOCS_TARGETS`, `DOCS_NEEDS_REVIEW` and `DOCS_REVIEWS`, the three that cited `docs_phase_instructions.md`. `DOCS_CHECKLIST` and `DOCS_PARITY_GAPS` still cite `docs_orchestration_instructions_autonomous.md`, a different document this task does not discuss. Reversible: a docstring sentence.
- Task 3: a round killed after its walk reached `switched_off` and before its question was written counts an older round's pair still on disk, since the saved walk stands at `switched_off`. This is the rule as the Work states it; the docstring of `review_docs_run.py` names it, and it is reversible by a narrower test of the saved walk.
- Task 6: `refuse_commit_of` also takes `times`, since the docs phase tries a refused document again inside one call, so a refusal lifted by `take_commits` cannot be a single one. Reversible: an optional argument of a test helper.
- Task 8: `round_planning_run.py` has no commit that lands wrong and no push that fails, and it is not a target. The new suite puts a small script in front of the planted commit wrapper that changes one line of one answer. Reversible: the helper is local to the suite and can move to `round_planning_run.py` if a later task needs it.
- Task 9: the model's case of a target whose commit and skip were each refused twice is left out, since the plan does not list it and `refuse_commit_of` holds one commit's refusals at a time. Reversible: a case can be added once the helper takes two.
- Task 10: the model's cases of a tick set by hand at the ledger's docs entry are left out, since the plan does not list them and the ledger is the run's own record. Reversible: cases can be added to this file.
- Task 10: the round at work is the second one, so that an older section and an earlier review file exist. A list `HEAD` does not hold is left to the task run's suite. Reversible: a case can plant the round with no section.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule: .claude/context/plugin.md — `## Cores, forks and the single-owner rule`, the commit-step bullet, says the docs phase of a user-review round typed in a terminal is the exception whose session commits each document through the wrapper's subject form, cites `plugin/instructions/docs_phase_instructions.md` → `## Commit mechanics` and `plugin/instructions/commit_calls.md`, and says the session makes the commits after `RG`. This branch gives that phase to the flow host, removes that section and deletes `commit_calls.md`. Restatement: no session commits through the subject form; in a typed round the flow host makes every commit up to the tick of `R5d` except those of the interactive tests, the tick of `R4` included, and the session makes those after `R5d`. Follow-up: a supervised `/devscene:analyze plugin` or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md — `## Errors`, the bullet on `devscene-flow-walker`, says `run` and `returned` drive the user_review engine only up to its passed gates, hand over at an open `R4` and then at the first open entry after `RG`, and that `observations` hands over the round's start, planning, fixes, UI-test plan update and gates. This branch drives the round's documentation phase too. Restatement: they drive it up to the end of its documentation phase, hand over at an open `R4` and then at the first open entry after `R5d`, and `observations` covers the documentation phase as well. Follow-up: a supervised `/devscene:analyze devscene-flow-host` or a hand edit.
  - plan writer: stale-rule — .claude/context/plugin.md: the bullet opening "A commit step is `<commit_call>`" says that the session of a user-review round typed in a terminal commits each document through the wrapper's subject form, cites `plugin/instructions/docs_phase_instructions.md` → `## Commit mechanics` and `plugin/instructions/commit_calls.md`, and ends the flow host's commits at the tick of `RG`. After this branch no session uses the subject form, both cited texts are gone, and the flow host makes every commit up to the tick of `R5d`, except those of the interactive tests. Restate it by a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/devscene-flow-host.md: the bullet opening "A rendered line a caller parses keeps" says that `run` and `returned` drive the user_review engine only up to its passed gates, hand over at the first open entry after `RG`, and that `observations` covers the round's start to its gates. After this branch they drive it through the documentation phase, hand over at an open `R4` and then at the first open entry after `R5d`, and `observations` covers the documentation phase too. Restate it by a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md, the rule 'A commit step is `<commit_call>` followed by its `--unit` or `--artifact` arguments'. It says that the session of a user-review round typed in a terminal commits each document through the wrapper's subject form, citing docs_phase_instructions.md and commit_calls.md, and that the flow host commits up to the tick of `RG`. After this branch the flow host makes the documentation phase's commits too, up to the tick of `R5d`, the exception is gone and commit_calls.md is deleted. The restatement would drop the exception and name `R5d` as the bound. Route: a supervised `/devscene:analyze` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md, the rule 'A rendered line a caller parses keeps `cli/templates/scripts/flow-walker.sh`'s wire grammar'. It says that `run` and `returned` drive the user_review engine only up to its passed gates and hand over at the first open entry after `RG`. After this branch they go on through the documentation phase and hand over at the first open entry after `R5d`, and the hand-over at an open `R4` stays. Route: a supervised `/devscene:analyze` re-run or a hand edit.
  - branch-reviewer: stale-rule: .claude/context/plugin.md → ## Cores, forks and the single-owner rule, the bullet opening 'A commit step is `<commit_call>`': it says that the session of a user-review round typed in a terminal commits each docs-phase document through the wrapper's subject form, and that the flow host commits only up to the tick of `RG`. The flow host now makes every commit up to the tick of `R5d` except those of the interactive tests. The bullet also cites plugin/instructions/commit_calls.md, which this branch deletes, and docs_phase_instructions.md → ## Commit mechanics, which it removes. Follow-up: a supervised `/devscene:analyze plugin` or a hand edit.
  - branch-reviewer: stale-rule: .claude/context/devscene-flow-host.md → ## Errors, the bullet opening 'A rendered line a caller parses': it says that `run` and `returned` drive the user_review engine only up to its passed gates and hand over at the first open entry after `RG`, and that `observations` covers the round only through its gates. They now drive the round through its documentation phase and hand over at the first open entry after `R5d`, and `observations` covers that phase too. Follow-up: a supervised `/devscene:analyze devscene-flow-host` or a hand edit.
  - skeptic-reviewer: stale-rule: `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule`, the commit-step bullet. It still gives the session of a typed user-review round the documentation phase's commits, limits the flow host's commits to the tick of `RG`, and cites the deleted `plugin/instructions/commit_calls.md` and the removed `## Commit mechanics` heading of `docs_phase_instructions.md`. The flow host now makes every commit up to `R5d` except those of the interactive tests. Follow-up: `/devscene:analyze plugin` or a hand edit.
  - skeptic-reviewer: stale-rule: `.claude/context/devscene-flow-host.md` → `## Errors`, the wire-grammar bullet. It says `run` and `returned` drive the user_review engine only up to its passed gates and hand over at the first open entry after `RG`, and that `observations` covers the round only up to its gates. They now drive through the documentation phase and hand over after `R5d`, and `observations` covers that phase too. Follow-up: `/devscene:analyze devscene-flow-host` or a hand edit.
