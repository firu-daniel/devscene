### Task 15 — Hold a round's tests to what the session's steps leave

**Goal:** For one UI-test plan and the same answers of the tester, a typed user-review round leaves the ticks, review files, commits and ledger entries that the session's steps leave today. Each difference is a named case.

**What stands in for today.** No other route runs these steps in code. The expected values are literals written from `plugin/instructions/user_review_fixes_instructions_core.md` → `### QA.1+ Run the QA loop (Phase E, E.0–E.4)`, from `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase E — QA testing`, from `## Override G` of the user-review fixes fork as it reads before Task 22, and from the commit-message policy. They are never taken from the output of the code under test.

**Depends on:** Task 12's planted round: `with_ui_tests`, a scripted `qa-tester`, a session that has the findings of the list a call names fixed and types `run` again.

**On the number of cases.** `test_terminal_tests_agreement.py` proves the loop itself for a task run, over the same code. A case here proves something that is a round's own.

### Targets

- `devscene-flow-host/tests/test_terminal_round_tests_agreement.py` (new)

**Work:**

- [ ] One long run on a branch that holds older test rounds: a failed one whose list still has an open finding, then one that passed and has a folder but no list. The round's plan has four tests. In its first test round one passes, two fail and one is blocked. The findings are fixed, one of the two fails again, its finding is fixed, and the third test round passes but for the blocked test. Assert the whole list of commits with subject and files, the marks of the index and the ledger, the two merged lists as text, and that every file of the older test rounds has its bytes and no new commit.
- [ ] In the same run: each prompt names that test, the round's own folder and one URL; only tests that are not ticked go out, one at a time; the calls go on to the gates by themselves; no agent session is started.
- [ ] A round after a task run with three failed test rounds: its first and second failed test rounds are fixed with no question, its third is asked about, and so is its fourth.
- [ ] With no plan, with every test ticked, and with `R4` at `[-]`: no server, no tester, and the round goes on. The first two have the one commit of `R4`.
- [ ] The differences, each asserted and listed in the docstring: the fixed order of the merged findings; what a cut tester left stays out of the findings' commit; the commit pushed in a step of its own; `R4` ticked by the flow host; the question from the third failed test round on, where a session halts.

**Verification:**

- Each subject is one the policy lists: `chore: Mark UI test <N> passing for feat_x`, `chore: add code review for feat_x`, `chore: Flow progress R4 for feat_x`.
- A difference that is not in the list is a defect in the code, not a new line in the list, unless the task prompt asks for it.
