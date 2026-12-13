# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_2_plan.md` — the launcher fixture's tree is dirty, so step 1's `.commit` assertion fails as written.** `cli/test/launch-sandboxed-gates.test.mjs` → `launcherFixture` makes its adoption commit, then appends the probe override and `HR_TEST_RUN_STALE_SECONDS` to the tracked `scripts/lib/harness-run-lib.sh`. `run-test-suite.sh` writes `.commit` only on a tree clean outside the state directory, so no launch over this fixture writes one, and the second launch would run the gate again. Step 1 needs a commit of that file before the first launch. Graded Should Fix because the fix is inside the test the task writes, and the implementer's own run of it shows the gap at once.
2. **Story index — `**Top risks:**` runs to four sentences.** `task-plan-writer.md` → `## Process` → step 7 (a) allows 2–3. Graded Should Fix because no failure sentence can be completed. The Context is 354 words, within the cap.

## Nice to Have
1. **`task_1_plan.md` — a move interrupted between `.commit` and `.log` splits one run over two numbers.** The next call picks the first `<n>` with none of the three names, so `.commit` stays under `.1` and the log and verdict land under `.2`. Both stay readable; one clause in the header would say so.
2. **`task_3_plan.md` — the G.1 bullet says the gates run again "only after one of two acts", while the G.5 bullet adds a third case, a checkout that no longer holds the run's files.** The two acts still work in every case, so nothing fails; the same clause in G.1 would make the two agree.
