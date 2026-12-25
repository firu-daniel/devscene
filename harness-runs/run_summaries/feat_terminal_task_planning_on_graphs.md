# Run summary — feat_terminal_task_planning_on_graphs

## Task run

**Outcome:** ready for review — 57 commit(s) on feat_terminal_task_planning_on_graphs ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 23 of 23 done (341 of 341 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 3 of 3 findings fixed
- **Branch review:** converged on attempt 1
- **Review fixes:** 2 of 2 findings fixed
- **Skeptic review:** 1 of 1 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 3, covering type check and tests, with 2 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_terminal_task_planning_on_graphs/statistics.md
- **Improvement observations:** 6 observation(s) logged → harness-runs/improvement_observations/feat_terminal_task_planning_on_graphs.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 3: a deleted planning file the run vouches for is recorded in `files` as `absent`, since it has no SHA-256. Reversible: the record is an aid the next `vouch` rewrites.
- Task 3: the elided arguments of `GuardedPlanningFunctions(inner, start, …)` are the keywords `repo_root`, `main_repo`, `state_dir`, `branch`, `home` and `taken`. `main_repo` and `home` take machine paths out of a raised check's cause, as `GuardedCatalogFunctions` does, because that text reaches a committed question. `taken` is read at each call, so the caller may pass a set it still adds to. Reversible: no caller exists before Task 5.
- Task 4: a capped round whose commit is skipped still clears the kept revision findings, as `commit_round` does after its commit, because the round is closed either way. Reversible: one call in `_capped_round`.
- Task 4: an exception `users_files` raises propagates, so no commit is made and no pause file or park is written; the plan names no other behaviour. Reversible: one call site, `_holds_users_files`, and no caller before Task 5.
- Task 5: `vouch` is also called when any other exception ends the call, not only `PromptEdited`. Without it a walk that moved before the exception would read as a headless run's at the next call, and the user's files as the run's. Reversible: one `except` clause.
- Task 5: when an exception ends the call, `AgentsNeeded` included, the row passes the pairs it consumed to `TerminalDrive.note_consumed` itself, because no outcome reaches the engine. Reversible: `note_consumed` keeps each index once, so Task 6 may note them too.
- Task 5: `resumed_entry` raises `ValueError` when the saved step is neither a `Dispatch` nor a `DispatchSet`. The command already refuses a hand-out whose walk changed. Reversible: no caller but `run_planning`.
- Task 10: "the answer goes on in the same session" is played by a second `drive_session` call, which types `run` again before it gives the reply. An `ask`'s `then:` is that same `run` command, and `test_terminal_docs_users_changes.py` does the same. Reversible: test code only.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule — .claude/context/devscene-flow-host.md: the rule listing the only facts `run_engine` sets on `EngineRequest`, and the rule that `run` and `returned` drive the docs engine, no longer cover a task run typed in a terminal. The restatement would say that both verbs drive the `docs` and `task` engines, that a typed task run drives only the setup and planning rows and hands off at the ledger's first open entry, and that `.flow_walker_state/planning_files/` is one more record kept beside the walk. Route: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/plugin.md: it names `task_plan_writing_instructions_autonomous.md` as a mode fork of the planning core, in the instruction-family example and in the example of a fork's `What this file does NOT redefine` section, and it names only a docs catalog run as one whose session commits nothing. After this branch that file holds the session's part of planning and two shared contracts, the core's only fork is the semi-autonomous one, and the flow host makes a typed task run's commits up to the committed plan. Route: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md — two sentences describe `run` and `returned` as driving the docs engine only (`## Errors`, the wire-grammar bullet) and a drive typed in a terminal as a docs catalog run's (`## Records, and which one is the truth`, the facts `run_engine` sets). The restatement would say that both verbs drive the `docs` and `task` engines through `run_engine` with a `TerminalDrive`, the `task` engine up to the committed plan. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md — the commit-step bullet names a docs catalog run as the only one whose session leaves commits to the flow host, and the mode-fork bullet cites `plugin/instructions/task_plan_writing_instructions_autonomous.md` as a fork of the planning core, which Task 18 cuts to the session's part. The restatement would say that in a typed task run the flow host makes the commits up to the committed plan and the session commits afterwards, and would check that the cited heading still exists. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md — three statements stop being true. The instruction-family rule lists `task_plan_writing_instructions_autonomous.md` as a fork of the planning core, and the rule that a mode fork states what it does not redefine cites that file's `## What this file does NOT redefine`; after Task 18 the file is no fork and that section is gone. The commit-step rule says only a docs catalog run's session commits nothing. Restatement: the planning core has one fork, the semi-autonomous one; the second example is another fork's section; and the flow host also makes the commits of a typed task run's start and planning. Follow-up: a supervised `/devscene:analyze` re-run on this document, or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md — the rendered-line rule says `run` and `returned` drive the docs engine through `run_engine` with a `TerminalDrive`. Restatement: they drive the docs engine, and the task engine up to its committed plan. Follow-up: a supervised `/devscene:analyze` re-run on this document, or a hand edit.
  - branch-reviewer: stale-rule — .claude/context/plugin.md: `## The sections an asset carries` cites `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## What this file does NOT redefine` as a mode fork's statement, and `## Naming` lists that file as a fork of the planning core; the heading is gone and the file binds nothing. `## Cores, forks and the single-owner rule` names only a docs catalog run as one whose session commits nothing, and a task run typed in a terminal now commits nothing itself up to its committed plan. Follow-up: a supervised `/devscene:analyze plugin` or a hand edit.
  - branch-reviewer: stale-rule — .claude/context/devscene-flow-host.md: `## Errors` says `run` and `returned` drive the docs engine through `run_engine` with a `TerminalDrive`; they now also drive the `task` engine's setup and planning rows. Follow-up: a supervised `/devscene:analyze devscene-flow-host` or a hand edit.
  - skeptic-reviewer: stale-rule — .claude/context/plugin.md: `## The sections an asset carries` cites `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## What this file does NOT redefine`, a heading this branch removed, and `## Naming` lists that file as a fork of the planning core, which it no longer is. `## Cores, forks and the single-owner rule` names only a docs catalog run as one whose session commits nothing; a task run typed in a terminal now commits nothing itself up to its committed plan. Follow-up: a supervised `/devscene:analyze plugin` or a hand edit.
  - skeptic-reviewer: stale-rule — .claude/context/devscene-flow-host.md: `## Errors` says `run` and `returned` drive the docs engine through `run_engine` with a `TerminalDrive`; they now also drive the `task` engine's setup and planning rows. Follow-up: a supervised `/devscene:analyze devscene-flow-host` or a hand edit.
