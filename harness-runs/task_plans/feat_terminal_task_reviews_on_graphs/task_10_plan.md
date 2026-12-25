### Task 10 — Hold typed reviews equal to headless ones

**Goal:** Prove that for the same branch and the same agent answers both routes send the reviewers and implementers the same prompts and leave the same reviews, files, ticks, ledger entries, records and commits, up to `C2f`.

**Depends on:** Task 9's planted run: `commit_implementation`, the reviewers' scripted answers, the `C2f` end of a headless drive, and `outcome_of` / `assert_same_outcome`, which compare two runs field by field.

### Targets

- `devscene-flow-host/tests/test_terminal_reviews_agreement.py` (new)
- `devscene-flow-host/tests/task_planning_run.py`

**Work:**

- [ ] Each case plants the run twice, drives it on both routes and compares the outcomes:
  - four clean reviews with parity on, and three with it off;
  - findings in every review, over one layer and over two, with a new, a changed and a deleted file among the fixes, and one finding closed `prohibited`;
  - a code review and a skeptic review whose check fails once, then passes;
  - an unusable return of each reviewer, tried again; a fix whose commit found no work, done again.
- [ ] Questions of the branch reviewer and of the skeptic reviewer, two in one return, and a second round of questions after the first answer. The headless run is resumed by its next drive. The answer is in the reviewer's next prompt and in no later one, and the review committed before the question is the same.
- [ ] A review that fails its check five times, asked about and answered, and a blocker of a finding's implementer, on both routes.
- [ ] `corpus_staleness` in the branch reviewer's and the skeptic reviewer's returns: the same entries in the same order in the run reports record, in the same commits.
- [ ] One case from the task prompt to `C2f` in one session: nothing is asked and nothing is typed between the last task and the first review, or between two reviews.

**Verification:**

- Prompts are compared by their whole text, and one byte more in one reviewer's prompt fails a case.
- Commit subjects, bodies, files and ledger marks are literals beside each comparison, so two equal wrong runs do not pass.
- The interactive-test entry and the improvement observations are the only differences allowed, each asserted as a literal.
- An agent CLI first on `PATH` fails any terminal case in which it is called.

**Deviations from plan:**

- A third difference is allowed, in the question cases alone, and asserted as a literal on both sides: a headless drive leaves a branch or skeptic reviewer's return that asks questions out of the run reports record, its `corpus_staleness` included, and makes no commit of the record at that park. A typed run records and commits it. The cause is `host/node_sessions.py` → `NodeSessions._pair`, which compares the usage's result with the one the loop re-routed to `questions`; that module's docstring says such a return is recorded. The verification bullet allows two differences only, but the story's Context lets a headless run change in one other way only and this task's targets are tests, so the source is unchanged. Everything else in those cases is compared whole.
- **Assumption:** the difference is pinned in `test_two_rounds_of_a_reviewers_questions` rather than fixed here. Reversible: once `_pair` finds that usage, the case drops `_without_reports` and its two literals become one.
