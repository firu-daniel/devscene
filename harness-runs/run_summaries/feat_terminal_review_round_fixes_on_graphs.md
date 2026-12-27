# Run summary — feat_terminal_review_round_fixes_on_graphs

## Task run

**Outcome:** ready for review — 50 commit(s) on feat_terminal_review_round_fixes_on_graphs ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 23 of 23 done (360 of 360 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 1 of 1 findings fixed
- **Branch review:** converged on attempt 1
- **Review fixes:** 3 of 3 findings fixed
- **Skeptic review:** passed clean (no findings)
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_terminal_review_round_fixes_on_graphs/statistics.md
- **Improvement observations:** 4 observation(s) logged → harness-runs/improvement_observations/feat_terminal_review_round_fixes_on_graphs.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 1: at `pick`, `OpenFixStore` is also asked when a record of this flow names a unit that is no longer the first one open, not only when there is no such record. A headless run can land the recorded fix and start the next one, whose changes would otherwise count as the user's. Reversible: one condition in `loop_units`.
- Task 2: in `fixes_begun`, a record that cannot be decoded counts only when `HEAD`'s index has an entry, as in `unfinished_fix`, which reads no record without one. No fix can have been picked before its plan is committed. Reversible: one condition in one function.
- Task 2: `fixing_round` does not switch off `skips_interactive_tests`, so a headless drive passing both would still mark an open `R4` skipped. Only a typed run passes `fixing_round`, and it never skips. Reversible: one condition in `_write_ledger`.
- Task 3: "review file" in the second verification bullet is the fix's own `item_<K>/review_<i>.md`, since the round's user-review files are never asked about (Task 1). Reversible: one branch in `_before_pick`.
- Task 7: the plan's argument for open findings is `writes_round_plan(fixes=…)`, a sequence of `fix_item_drive_run.py`'s `Fix`. Reversible: a test helper's signature.
- Task 7: `RoundPlanningRun(layers=True)` now has the layers `app`, `server` and `general`, so a fix can span two. Reversible: planted configuration.
- Task 10: "a workflow change the user has to push" is the push held at `push` after the first fix's commit. The implementer's blocker case covers a workflow change a person makes by hand, since that is an `outcome` of `blocker`. Reversible: one test case.
- Task 11: "a workflow change" is the workflow park point, an implementer's `blocker` answered until the change is on the branch, since the plan names a held push beside it. Reversible: one test case.
- Task 12: an edit made at a blocker's question in a file the agent did touch is left to `test_terminal_loop.py`, since the plan names only the untouched one. Reversible: one test case.
- Task 17: the fixes' review files, dispositions and index-only commits are limited to this round by the round's own ledger commit, because `<per_item_findings_root>` and the `Finding K` tokens are shared by every round of a branch and the session no longer sees the fixes made. It is reversible: it is wording in `## Override I` alone.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md — `## Errors`, the bullet on a rendered line a caller parses, says that `run` and `returned` drive the user_review engine only up to its committed fix plan, and that `observations` hands over the round's planning observations. This branch drives it up to its implemented fixes, with the hand-over at the first open entry after `R3`, and `observations` covers the planning and the fixes. Restate both in a supervised `/devscene:analyze devscene-flow-host` re-run or by a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md — `## Cores, forks and the single-owner rule`, the commit-step bullet, says that in a user-review round typed in a terminal the flow host makes every commit up to the committed fix plan and the session those from the ledger's `R3` on. After this branch the flow host makes every commit up to the flip of `R3`, each fix's included, and the session those after it. Restate it in a supervised `/devscene:analyze plugin` re-run or by a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md — the rule on rendered lines says that `run` and `returned` drive the user_review engine only up to its committed fix plan and that `observations` hands over the round's planning observations. After this branch they drive it through the round's fixes, up to the resolved `R3`, and hand over at the first open entry after it, and the observations include those of the fixes. Restate it by a supervised `/devscene:analyze` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md — the rule on commit steps says that in a user-review round typed in a terminal the flow host makes every commit up to the committed fix plan, and the session those from the ledger's `R3` on. After this branch the flow host also makes the fixes' commits and `R3`'s, and the session those after `R3`. Restate it by a supervised `/devscene:analyze` re-run or a hand edit.
  - branch-reviewer: stale-rule: .claude/context/devscene-flow-host.md, `## Errors`, the rule on rendered lines a caller parses, says that `run` and `returned` drive the user_review engine only up to its committed fix plan, handing over at the ledger's first open entry, and that `observations` hands over the round's planning observations. They now drive it up to its implemented fixes, hand over at the first open entry after `R3`, and `observations` hands over the fixes' observations too. Follow-up: a hand edit of that rule, or `/devscene:analyze` on that document.
  - branch-reviewer: stale-rule: .claude/context/plugin.md, `## Cores, forks and the single-owner rule`, the commit-step rule, says that in a user-review round typed in a terminal the flow host makes every commit up to the committed fix plan and the session those from the ledger's `R3` on. The flow host now makes every commit up to and including the tick of `R3`, and the session those after it. Follow-up: a hand edit of that rule, or `/devscene:analyze` on that document.
  - skeptic-reviewer: stale-rule — .claude/context/devscene-flow-host.md → ## Errors: the rule on rendered lines says `run` and `returned` drive the user_review engine "only up to its committed fix plan" and that `observations` hands "the round's planning observations" over. They now drive it up to the implemented fixes (the tick of `R3`), hand over at the first open entry after `R3`, and `observations` hands over those of the planning and the fixes. Follow-up: a supervised `/devscene:analyze devscene-flow-host` or a hand edit that restates it.
  - skeptic-reviewer: stale-rule — .claude/context/plugin.md → ## Cores, forks and the single-owner rule: the commit-step rule says that in a user-review round typed in a terminal the flow host makes every commit "up to the committed fix plan, and the session those from the ledger's `R3` on". The flow host now makes every commit up to and including the tick of `R3`, and the session those after it. Follow-up: a supervised `/devscene:analyze plugin` or a hand edit that restates it.
