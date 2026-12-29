### Task 32 — Document how a typed run takes its interactive tests

**Goal:** A user learns how the interactive tests of a task run typed in a terminal run, what they are asked, and that the fixes still follow the session's instructions. A maintainer finds the decisions on record.

**Depends on:** Tasks 2 to 23, the finished behaviour and its suites.

### Targets

- `docs/cli.md`
- `docs/watcher.md`
- `docs/flow-graph-walker.md`

**Work:**

- [ ] `docs/cli.md`, the section on `/devscene:branch-start-plan-autonomous`: replace **The interactive tests** and the sentence that calls them the session's one part. Say that the flow host starts the dev server, without a sandbox, and stops it; that tests run one at a time, each pass committed at once; that a failed round is one committed list, which the session fixes from its instructions before the next round starts by itself; that a blocked test stays open and does not fail a round; that you are asked after the third failed round, and what an answer does.
- [ ] In the same place, for the user: the four other reasons for a question, a server that does not start, a tester that cannot proceed, returns that cannot be read, and a commit or push that failed or was held. What cannot be told apart: your own file in the round's folder under the name of the test that goes out or where the list is written, which is moved to a copy under `<stateDir>/scratch/`, and an edit of a tester's file while that tester is out. The session's fix commits take every changed file, yours included, as before.
- [ ] `docs/watcher.md`: the `flow-walker.sh` row, a row for the new graph beside the other graphs, and the task sequence, whose table has thirteen rows, with `task_interactive_tests` owning `E`, which a headless run always finds skipped.
- [ ] `docs/flow-graph-walker.md`: a new last section, `### A task run's interactive tests typed in a terminal`, in the form of the sections before it: the decision with its date and branch; each choice with its **Reason** and **Cost**, among them a loop of its own, the hand-over for the fixes, how a server is known as the run's, results kept between calls, and the new graph's effect on the digest of runs under way; what it supersedes, by section and bullet; what stays; **Not yet run**, with what only a real session can show; and the suites that prove each part.

**Verification:**

- Older sections of `docs/flow-graph-walker.md` keep their text; the new one names what it supersedes in them.
- No sentence claims that a real session has run the tests this way.
- Every module, suite and heading named exists.

**Deviations from plan:**

- `docs/cli.md` names one more question than the plan's: the run also asks about a change of the user's in the index of the UI-test plan (`host/test_round_functions.py` → `INDEX_CHANGED_CAUSE`). Its sentences on STOP and PAUSE, on what does not follow the branch, on changing routes and on the session's notes are brought in line too, since they spoke of tests the session ran.
- `docs/development.md` → **Gate 3** lists the graphs `npm run validate:graphscene-schema` validates and lacks `task_interactive_tests.graph.json`, which `package.json` now passes to it. It is not a target here, and row 28 of the scope register keeps it as it is, so it was left alone and is reported.
