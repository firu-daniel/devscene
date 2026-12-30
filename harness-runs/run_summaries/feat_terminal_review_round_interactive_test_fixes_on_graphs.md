# Run summary — feat_terminal_review_round_interactive_test_fixes_on_graphs

## Task run

**Outcome:** ready for review — 57 commit(s) on feat_terminal_review_round_interactive_test_fixes_on_graphs ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 25 of 25 done (385 of 385 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** passed clean (no findings)
- **Branch review:** converged on attempt 1
- **Review fixes:** 7 of 7 findings fixed
- **Skeptic review:** 1 of 1 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_terminal_review_round_interactive_test_fixes_on_graphs/statistics.md
- **Improvement observations:** 5 observation(s) logged → harness-runs/improvement_observations/feat_terminal_review_round_interactive_test_fixes_on_graphs.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 5: the plan asks for an open finding of "an earlier round"; the case plants it under the ledger of another round, numbered 2, before round 1's. It is reversible, since only the ledger's header decides which test rounds are the round's own.
- Task 10: the three assertions on `action.findings` went with the field, and `_assert_handed_over` of `test_terminal_round_tests_interruptions.py` lost the two parameters only that assertion read. Reversible: Task 13 rewrites the cases that call it.
- Task 20: `## 3. Interaction with the clean-tree invariant + hard boundary` became `## 3. Hard boundary`, because only the protected-branch bullet is left under it. No file under `plugin`, `cli`, `docs`, `devscene-flow-host` or `.claude` cites the old heading, so it is reversible.
- Task 20: the file table of `### 2.1` also says that on a headless run the watcher removes `PAUSE` and `PAUSE_ACK` at the resume (`cli/templates/scripts/autonomous-watcher.sh`), beside the user's deletion of `PAUSE`, which holds for a run typed in a terminal. Reversible: one table cell each.
- Task 21: the passages on `<per_unit_review>` in both documents named the unattended fork as what sets it, so they changed too: they now state the setting of an unattended task run and of a user-review round. Reversible: wording alone.
- Task 21: `AUTONOMOUS_FLOW.md` → `## Dispatch additions` now says that the session composes prompts in a supervised or semi-autonomous flow, because the flow host builds every prompt of an autonomous one. Reversible: wording alone.
- Task 23: the sweep for `clean-tree invariant` is dropped beside the one for `overrides? [ei]`. Task 20 removed the last heading that carried the phrase, and no file under `plugin`, `cli` or `.claude` holds it. Reversible: one line of a command list.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule — .claude/context/plugin.md: the bullet 'A commit step is `<commit_call>`…' says that `--push` is bound in an autonomous fork and that the session of a user-review round typed in a terminal commits the fixes of a failed round of interactive tests and their dispatch-additions record, citing plugin/instructions/user_review_fixes_instructions_autonomous.md, which this branch deletes. Other bullets name that file as an example of a fork: the `…_autonomous.md` name in `## Naming`, and the `## What this file does NOT redefine` citation in `## The sections an asset carries`. Restated: no session of an autonomous flow commits, the flow host makes every commit, and the user-review fixes family has only a semi-autonomous fork. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/conventions.md: `## Commit-message policy` cites plugin/instructions/improvement_observations_instructions.md → 'The match's one case rule.' for how a unit's body record is matched, and this branch deletes that file. Restated: the rule is held by devscene-flow-host/src/devscene_flow_host/records/unit_commits.py, whose docstring states that the first word matches in any case and the rest exactly. Follow-up: a supervised `/devscene:analyze` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/devscene-flow-host.md: `## Errors` says that `run` and `returned` hand over to the session at a user-review round's open `R4` for the fixes of its findings, and the 'A new engine row' entry of `## What accompanies a new unit here` names only the task engine's interactive-test fixes row as one that owns no ledger entry. Restated: no engine hands an entry over, and each of the two engines has such a row, checked over `E` or `R4` and the last failed round's list. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/plugin.md: the commit-step rule says that in a user-review round typed in a terminal the session commits the fixes of a failed round of interactive tests and their dispatch-additions record, and it and the mode-fork rule cite plugin/instructions/user_review_fixes_instructions_autonomous.md, which Task 22 deletes. The restatement: the flow host makes every commit of such a round, only the semi-autonomous forks bind <commit_call>, without --push, and the mode-fork rule cites a file that stays. Follow-up: a supervised /devscene:analyze plugin or a hand edit.
  - plan writer: stale-rule — .claude/context/devscene-flow-host.md: the wire-grammar rule says that run and returned hand over to the session at a user-review round's open R4 for the fixes of a failed test round. The restatement: they drive all three engines to their end and hand over nowhere. Follow-up: a supervised /devscene:analyze devscene-flow-host or a hand edit.
  - plan writer: stale-rule — .claude/context/conventions.md: the rule on a unit's record line cites plugin/instructions/improvement_observations_instructions.md → 'The match's one case rule.', which Task 22 deletes. The restatement: state the case-insensitive match of the leading word without that citation, or cite the flow host module that reads the record. Follow-up: a supervised /devscene:analyze general or a hand edit.
  - plan writer: stale-rule: `.claude/context/devscene-flow-host.md` says a terminal drive hands over to the session at a user-review round's open `R4`, for the fixes of a failed round of interactive tests. After this branch the flow host runs those fixes from a graph and no call hands over there. Restate it by a supervised `/devscene:analyze` re-run on that document or a hand edit.
  - plan writer: stale-rule: `.claude/context/plugin.md` says the session of a user-review round typed in a terminal commits the fixes of a failed round of interactive tests and their dispatch-additions record, and cites `user_review_fixes_instructions_autonomous.md` for that and as an example of a fork's own statement of what it does not redefine. After this branch the flow host makes every commit and that file is deleted. Restate the rule and replace both citations by a supervised `/devscene:analyze` re-run on that document or a hand edit.
  - plan writer: stale-rule: `.claude/context/conventions.md` cites `plugin/instructions/improvement_observations_instructions.md` for the case rule on matching a commit's subject. This branch deletes that file. The rule should cite the code that now does the matching, by a supervised `/devscene:analyze` re-run on that document or a hand edit.
  - branch-reviewer: stale-rule — .claude/context/plugin.md: `## Cores, forks and the single-owner rule` says that in a user-review round typed in a terminal the session commits the fixes of a failed round of interactive tests and their dispatch-additions record, and that an autonomous fork binds `--push`; the flow host now makes every commit and no autonomous fork is left. That rule and the mode-fork rule in `## The sections an asset carries` also cite the deleted `plugin/instructions/user_review_fixes_instructions_autonomous.md`. Follow-up: `/devscene:analyze plugin` or a hand edit.
  - branch-reviewer: stale-rule — .claude/context/devscene-flow-host.md: `## Errors` says `run` and `returned` hand over to the session at a user-review round's open `R4` for the fixes of its findings; they now hand nothing over. The `A new engine row` entry of `## What accompanies a new unit here` names only the task engine's interactive-test fixes row as owning no ledger entry; the user-review engine's row owns none either, and is checked over `R4`. Follow-up: `/devscene:analyze devscene-flow-host` or a hand edit.
  - branch-reviewer: stale-rule — .claude/context/conventions.md: `## Commit-message policy` cites `plugin/instructions/improvement_observations_instructions.md` → **The match's one case rule.** for how a unit's record line is matched; this branch deleted that file. Follow-up: `/devscene:analyze general` or a hand edit that cites the reader, `devscene-flow-host/src/devscene_flow_host/records/unit_commits.py`.
  - skeptic-reviewer: stale-rule: `.claude/context/devscene-flow-host.md` — `## Errors` says `run` and `returned` hand over to the session at a user-review round's open `R4`, after a failed round of interactive tests, for the fixes of its findings; no call hands over any more. `## What accompanies a new unit here` names only the task engine's interactive-test fixes row as owning no ledger entry; the user-review engine now has one too. Follow-up: a supervised `/devscene:analyze devscene-flow-host` or a hand edit.
  - skeptic-reviewer: stale-rule: `.claude/context/plugin.md` — `## Cores, forks and the single-owner rule` says the session of a user-review round typed in a terminal commits the fixes of a failed round of interactive tests and their dispatch-additions record, and that `<commit_call>` carries `--push` in an autonomous fork; the session now commits nothing and no autonomous fork is left. That section, `## Naming` and `## The sections an asset carries` also cite the deleted `plugin/instructions/user_review_fixes_instructions_autonomous.md`. Follow-up: a supervised `/devscene:analyze plugin` or a hand edit.
  - skeptic-reviewer: stale-rule: `.claude/context/conventions.md` — `## Commit-message policy` cites the deleted `plugin/instructions/improvement_observations_instructions.md` → **The match's one case rule.** as the source for how a unit's record line is matched. Follow-up: a supervised `/devscene:analyze` or a hand edit that names the readers in `devscene-flow-host/src/devscene_flow_host/records/unit_commits.py` instead.
