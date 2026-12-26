# Run summary — feat_terminal_task_docs_phase_on_graphs

## Task run

**Outcome:** ready for review — 46 commit(s) on feat_terminal_task_docs_phase_on_graphs ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 18 of 18 done (275 of 275 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** passed clean (no findings)
- **Branch review:** converged on attempt 1
- **Review fixes:** 2 of 2 findings fixed
- **Skeptic review:** 1 of 1 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_terminal_task_docs_phase_on_graphs/statistics.md
- **Improvement observations:** 5 observation(s) logged → harness-runs/improvement_observations/feat_terminal_task_docs_phase_on_graphs.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 2: where `HEAD`'s section of `run` is an empty survey, a case the Work leaves open, the answer is `True` only when `disk` equals `head`: the run writes nothing more to such a list. It is one line in `_replayed`, so it is reversible.
- Task 3: "the record names that target" compares the slug and the path and not the `surveyed` commit, so a target taken over from an earlier section keeps its own review files; reversible, one comparison in `_is_users_review_file`.
- Task 3: a `review_<n>.md` in a subfolder of a review folder is the user's, since the run writes none there; reversible, one condition in `_is_users_review_file`.
- Task 7: `TaskPlanningRun` also takes `changed`, the source files the branch changes, so that Task 8 can plant a branch that needs no survey. It is a test-support argument with a default, so it can be renamed or dropped.
- Task 7: the target list's commit is numbered by how many such commits the branch already has, not by calls, so a refused commit asked for again keeps its number. Only test support reads it.
- Task 8: a change made while an agent is out (the phase turned off before a document, a commit refused at the tick, a hold on pushes) is left by that agent's scripted session, since a headless drive has no other moment for it. Reversible: it is the case's `while_out` alone.
- Task 9: the question about the user's own changes is not among "each question of the phase" here, since Task 10 proves it on its own; the module docstring lists it as not covered. Reversible: it is one more `_Question`.
- Task 10: the tick by hand on a target at `refused` is made after a process killed at the commit of the skip, because the run closes such a target in the same call that refuses it, and no agent or question comes between. Reversible: only that case's setup rests on it.
- Task 17: Task 14 made `plugin/instructions/plan_orchestration_instructions_autonomous.md` a new citer of `plugin/instructions/untrusted_input.md` → `## The rule`, in words other than the pointer `cli/test/untrusted-input-corpus.test.mjs` pins. That test holds the plugin entries of the list equal to the files carrying a pinned pointer, so an entry for the fork would fail it. The section names the fork in its opening paragraph instead. Reversible: once the test's rows cover the fork, the sentence becomes an entry.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md. The rule under `## Errors`, last bullet, that `run` and `returned` drive the task engine until the gates passed and the ledger's `G` is resolved, handing over to the session at an open `E` and after `G`, is falsified: they now drive it through the documentation phase until `Dd` is resolved, and hand over at an open `E` and at the first open entry after `Dd`. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md. Two statements in the commit-step bullet of `## Cores, forks and the single-owner rule` are falsified. (1) That the session of a task run typed in a terminal commits only for the interactive tests, the ledger's `E`, and from the first entry after `G`: the flow host now also makes every commit of the documentation phase, so the session commits only for the interactive tests and from the first entry after `Dd`. (2) That the docs phase is the exception which commits each document through the wrapper's subject form: this now holds only for a user-review round whose session runs the phase itself. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md, the bullet 'A commit step is `<commit_call>` followed by its `--unit` or `--artifact` arguments'. It says the session of a task run typed in a terminal commits from the first entry after `G`; after this branch the flow host also makes the documentation phase's commits, so the session commits only for the interactive tests (`E`) and from the first entry after `Dd`. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md, the bullet 'A rendered line a caller parses keeps `cli/templates/scripts/flow-walker.sh`'s wire grammar'. It says `run` and `returned` drive the task engine until the ledger's `G` is resolved and hand over after `G`; after this branch they drive it until `Dd` is resolved, handing over at an open `E` and at the first open entry after `Dd`. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md, the bullet "A commit step is `<commit_call>` followed by its `--unit` or `--artifact` arguments": it says the session of a task run typed in a terminal commits from the first entry after `G`. The flow host now also makes the documentation phase's commits, so the restatement is: the session commits only for the interactive tests, the ledger's `E`, and from the first entry after `Dd`. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md, the bullet 'A commit step is `<commit_call>` followed by its `--unit` or `--artifact` arguments'. Two statements are falsified. (1) That the session of a task run typed in a terminal commits from the first entry after `G`: the flow host now also makes the documentation phase's commits, so the session commits only for the interactive tests, the ledger's `E`, and from the first entry after `Dd`. (2) That the docs phase is the exception which commits each document through the wrapper's subject form: this now holds only for a user-review round whose session runs the phase itself. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md, the bullet 'A rendered line a caller parses keeps `cli/templates/scripts/flow-walker.sh`'s wire grammar'. It says `run` and `returned` drive the task engine until the gates passed and the ledger's `G` is resolved, handing over at an open `E` and after `G`; they now drive it through the documentation phase until `Dd` is resolved, handing over at an open `E` and at the first open entry after `Dd`. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - branch-reviewer: stale-rule: .claude/context/devscene-flow-host.md, `## Errors`, the bullet 'A rendered line a caller parses keeps `cli/templates/scripts/flow-walker.sh`'s wire grammar'. It says `run` and `returned` drive the task engine until the gates passed and the ledger's `G` is resolved, handing over at an open `E` and after `G`. They now drive it through the documentation phase until `Dd` is resolved, handing over at an open `E` and at the first open entry after `Dd`. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - branch-reviewer: stale-rule: .claude/context/plugin.md, `## Cores, forks and the single-owner rule`, the bullet 'A commit step is `<commit_call>` followed by its `--unit` or `--artifact` arguments'. It says the session of a task run typed in a terminal commits for `E` and from the first entry after `G`; the flow host now also makes the documentation phase's commits, so the session commits for `E` and from the first entry after `Dd`. Its exception for the docs phase, which commits each document through the wrapper's subject form, now holds only for a user-review round whose session runs that phase itself. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/devscene-flow-host.md, `## Errors`, the bullet 'A rendered line a caller parses keeps `cli/templates/scripts/flow-walker.sh`'s wire grammar'. It says `run` and `returned` drive the task engine until the gates passed and the ledger's `G` is resolved, handing over at an open `E` and after `G`. They now drive it through the documentation phase until `Dd` is resolved, handing over at an open `E` and at the first open entry after `Dd`. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/plugin.md, `## Cores, forks and the single-owner rule`, the bullet 'A commit step is `<commit_call>` followed by its `--unit` or `--artifact` arguments'. It says the session of a task run typed in a terminal commits for `E` and from the first entry after `G`; the flow host now also makes the documentation phase's commits, so the session commits for `E` and from the first entry after `Dd`. Its docs-phase exception, the wrapper's subject form, now holds only for a user-review round whose session runs that phase itself. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
