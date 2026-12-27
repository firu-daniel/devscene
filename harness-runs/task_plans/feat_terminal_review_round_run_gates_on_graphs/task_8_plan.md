### Task 8 — Prove which round is at work and where it goes on

**Goal:** Prove that a typed round goes from the update to the interactive tests to the gates to the step after them without the user typing anything, that a newer review file does not mix two rounds, and that nothing of another round or of the task run is taken for this round's.

**Depends on:** Task 7: `RoundPlanningRun` with planted gate scripts, `plant_updated`, the answers of the gates' agents, and a stand-in session that plays the interactive tests at `R4`. Task 5's rules, restated: with `R3` and `RU` resolved and `RG` open in `HEAD`, a fresh typed `run` goes by the ledger's round; once `RG` is resolved there, the next one starts a newer round.

### Targets

- `devscene-flow-host/tests/test_terminal_round_starts.py`

**Work:**

- [ ] One typed command from the review file to `next: R5d`, or `next: R5s` with the docs phase off: with interactive tests that ran, with them turned off by `phases.qa`, with `R4` `[-]` from a headless run, and with a branch that has no UI-test plan, where the session ticks `R4` with nothing tested.
- [ ] `R4` open: no gate round starts, also when the session that ticked it on disk could not commit the tick. The tick is taken back and the command hands over at `R4` again.
- [ ] A newer review file dropped during the interactive tests, while a gate round runs, while an agent of the gates is out and beside an open question, then the call that follows and a fresh `run`: the gates, the plan and the fixes are the older round's, and its ledger goes on to `RG`. Only the `run` after that starts the newer round, with its own ledger and with none of the older round's saved walks.
- [ ] A branch whose task run and first round each left gate rounds with a pass and a fail, test fix plans, an open and an answered question and a failed review: the second round starts at `review_2_round_1`, and no prompt, count or commit of it holds any of these.
- [ ] A round whose gates have passed, typed again with a later step's files uncommitted and with a later entry ticked but not committed: it answers with the first open entry and leaves the files as they are. The existing cases that said a newer round starts at once with `RU` resolved now say so for `RG`.

**Verification:**

- Every case names the entry handed over, the label of each gate round started and the ledger's first line as literals.
- What the session needs after the gates is asserted from disk, on a fresh round and on a resumed one: the round's number in the ledger's first line, its fix plan and findings folder, the committed test fix plans, and the UI-test index where there is one.
- The module docstring no longer says that the entries after `RU` are the session's.

**Deviations from plan:**

- The task run's and round 1's open questions cannot stay open through the second round: a typed `run` asks every open question, whoever raised it, before it drives anything (`commands/terminal_run.py` → *"with a question still open, answers `ask` with nothing driven"*). The case answers both first, and asserts that nothing had run by then, that neither answer is in a prompt of the round's gates, and that all four pairs stay where they were.
- The prompts and commits that must hold nothing of the older gates leave out the screen's. The screen reads every answered question on the branch, whoever raised it, so its prompts name those files and the ledger gets their `screened:` lines.
- The older gate rounds, plans, questions and reviews of that case are planted as files, not driven.
- The case of an updated round typed again with `RG` open and other files uncommitted is gone: such a round now starts its gates. A user's files during the gates are Task 11's.
