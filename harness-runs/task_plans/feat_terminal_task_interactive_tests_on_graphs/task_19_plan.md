### Task 19 — Hold the tests to what the session's steps leave

**Goal:** For one plan and the same answers of the tester, a run leaves the ticks, review files, commits and ledger entries that the session's steps in Phase E leave today. Each difference is a named case.

**What stands in for today.** No other route runs these steps in code, so the expected values are literals written from `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase E — QA testing`, from `## Override G` of the autonomous fork as it reads before Task 27, and from the commit-message policy. They are never taken from the output of the code under test.

**Depends on:** Task 18's planted run with `with_ui_tests`, a scripted tester and a session that makes the fixes.

### Targets

- `devscene-flow-host/tests/test_terminal_tests_agreement.py` (new)

**Work:**

- [ ] One long run over four tests. Round 1: one passes, two fail, one is blocked. The findings are fixed. Round 2: one of the two passes, the other fails, the blocked one passes. Its finding is fixed. Round 3 passes. Assert the whole list of commits, with each one's subject and files, the marks of the index and of the ledger, and the merged indices of rounds 1 and 2 as text.
- [ ] In the same run: every prompt, which names only that test, that round's folder and one URL; that a round hands out only tests that are not ticked; that one tester is out at a time; and that the calls go on to the gates by themselves.
- [ ] A round in which only blocked tests are left: it passes, `E` is ticked and the tests stay open. The same run with no plan, and with every test ticked before: no server, no tester, one commit for `E`.
- [ ] A third failed round: the findings are committed, then the question; the answer has them fixed and a fourth round run; when that one fails, the question comes again.
- [ ] The differences, each asserted and listed in the module's docstring: the fixed order of the merged findings; a cut tester's leftovers, which stay out of the findings' commit; the commit pushed in a step of its own; the ledger's `E` ticked by the flow host, with no dispatch-additions commit of the session before it.

**Verification:**

- Each subject is one the policy lists: `chore: Mark UI test <N> passing for feat_x`, `chore: add code review for feat_x`, `chore: Flow progress E for feat_x`.
- A difference that is found and is not in the list is a defect in the code, not a new line in the list, unless the task prompt asks for it.
