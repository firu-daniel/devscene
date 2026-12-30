## Goal

Fix the seven problems that the user's checks found after the series that moved every run phase onto graphs was merged:

1. **A headless run that parks for a planned workflow change does not say what to do.** When the plan leaves a change under `.github/workflows/` to a person, the run parks with only "How should the A loop continue?" and the blocker `workflow park point: … is not on the branch tip`. Neither the question nor `/devscene:branch-answer` tells the user to commit that change on the branch and push it before answering. A run typed in a terminal does say so.
2. **The run summary still lists a workflow change as owed after it was applied and pushed.** The user had committed and pushed the planned workflow file and the run had completed, yet **Manual setup** under `## Owed before branch merge` still said that the user creates, commits and pushes it.
3. **A task run's summary hides an interactive-test finding that was closed without a fix.** With one such finding on the branch, the summary said `Dispositioned units: none` and `Dispositioned units to settle: none`, so the user is not told before the merge that something is left to settle. The improvement observations and the branch statistics did name it.
4. **The summary says that a blocked interactive test's cause is recorded nowhere, while two committed files hold it.** It printed `Test 5 — cause not recorded in any artifact; it is in the run log`. The cause was in the test round's `qa_review_0.md` and in the improvement observations.
5. **A user-review round typed in a terminal can stop on its own over a file the user changed.** An implementer returned `implemented` with a warning that the commit step stages every changed path, which is wrong for this flow: its commit leaves the user's own uncommitted files out. The session then did not hand the return back. It asked the user whether to go on, in a question that no file records, and the round stood still until it was answered.
6. **The summary counts interactive-test findings that the run did not fix as fixed.** A user-review round's section said `with 5 finding(s) fixed across the rounds` when two were fixed: two others were closed without a fix, and for the fifth the user had made the change by hand. The same section named the two closed ones under `Dispositioned units`, so it contradicted itself. A task run's section makes the same mistake: it said 3 fixed, with one of the three closed without a fix.
7. **The summary lists the run's own unpushed commit as owed to the user.** After the user answered a question at the summary's step, the round's section said `Unpushed commits: 1 not on the remote` under **Owed before branch merge**. That commit was the run's own record of the answer, and the run pushed it three seconds later together with the summary.

## Decided

- These findings are not a user-review round of one branch. The series' branches were merged automatically, without a user review of each. The findings come from the user's checks afterwards: what each branch did, what each left as deviations from its requirements and plan, research into how those items behave, and the real runs the series still owed.
- All seven were seen in real runs on the merged code. All seven are fixed on this branch.

## Done when

- A headless run that parks because a planned workflow change is not on the branch tells the user, in the park's question, which change to make, to commit it on the branch and push it, and to answer only then. `/devscene:branch-answer` says the same for such a park.
- A planned workflow change that is on the pushed branch is not listed as owed in the run summary. One that is not there yet still is, and so is every other manual step.
- An interactive-test finding closed without a fix is named in a task run's summary, both among the dispositioned units and among those to settle, with its cause.
- The summary of a task run and of a user-review round gives a blocked interactive test's recorded cause. It says that no cause is recorded only when no committed file holds one.
- In a user-review round and a task run typed in a terminal, a file the user changed and left uncommitted does not make an implementer warn that the commit takes it, and an implementer's return with a warning is handed back without the session stopping to ask. The questions the flow host itself asks about the user's changes are still asked.
- The number of interactive-test findings the summary gives as fixed counts only those the run fixed, in a task run and in a user-review round. Findings closed without a fix, and findings whose change the user made by hand, are not in it.
- The summary does not list as unpushed a commit that the run itself pushes with or right after the summary, also when a question was answered at the summary's step. Commits that stay off the remote, for example after a push that was refused or held, are still listed.
- Each of the seven has a test that fails without its fix, except where only an agent's instructions change.

