### Task 7 — Prove whole drives over a list with another run's section

**Goal:** Show, through whole drives with stubbed agents, that the driver finishes a task run whose list holds another run's section, with no engine session, over the right changes and the right targets.

**Depends on:** Task 6. The behaviour under test, on a task run with the docs phase on:

- With only other runs' sections at `HEAD`, the driver surveys `git log -c … <last surveyed>..<HEAD> --not <default branch>`, or the whole branch (`git diff <default branch>...<HEAD>`) when the last surveyed commit is not in the branch's history.
- This run's section is added after the others. Every `[ ]` target of an earlier section joins it, unless its slug is there, and is marked `[-]` with the cause `moved to task` where it stood, in the same `docs-targets` commit.
- When no changed path needs a survey, no survey session starts. Targets taken over are still written; with none, the section says `no product-code changes` and `Dd` is ticked in the list's commit.
- The writer and the reviewer of a taken-over target, and of a document its review reported as missed, get the whole-branch commands. Every other document gets the since-last-survey commands.
- With this run's section after another's, the driver continues at its first open target with no survey.

This task changes no source file. A case that fails shows a defect in an earlier task: report it, do not bend the case.

### Targets

- `devscene-flow-host/tests/docs_drive_run.py` — builders for an earlier section and for a merge of the default branch.
- `devscene-flow-host/tests/test_docs_since_survey_drive.py` (new)

**Work:**

- [ ] `docs_drive_run.py`: add what the new suites share, without changing an existing name's behaviour: a builder of a list with earlier sections and this run's, a target's moved form (`[-]` with its cause), the two expected command pairs for given commits, and a method that merges a new commit of `main` into the branch. Update its docstring.
- [ ] New suite, the survey: an earlier round's section with a written, a skipped and an open target, then a product change by hand. Assert the outcome `("handed_off", "Do")`, the sessions, the whole committed list, the files of the list's commit, the survey's prompt commands and `Dd` ticked. Vary it: a target both name; two earlier sections; a survey that answers `targets_none` with a target to take over, and with none.
- [ ] New suite, the range: a file changed only by merging `main` is in no survey, and alone starts none; a last surveyed commit that was rewritten out of the history gives the whole-branch commands.
- [ ] New suite, no survey needed: nothing changed since, with an open target, writes it with no survey session, and with none commits the list with the tick. An open documentation index as the only target taken over is written and reviewed as a document, and the run goes on.
- [ ] New suite, the documents: assert from the prompts which command pair each writer, reviewer and revision got, for a target of this survey, a taken-over one, a document missed by each one's review, and the index. Then this run's section after another's, planted once as the driver writes it and once as an engine session does, with one target done: the drive starts at the open one, with no survey and the same commands.

**Verification:**

- `tests/test_docs_since_survey_drive.py` passes.
- In the diff, every name `docs_drive_run.py` already had keeps its signature and behaviour, since other suites import it.
- Every drive of the new suite ends with `questions()` empty, and no case is handed off at `Dd`.
- The new file opens with *"The rule this file exists to enforce"* and lists what it leaves out, the interrupted drives among it.

**Deviations from plan:**

- **Assumption:** the plan does not say how a list planted "as an engine session does" differs from the driver's. The case plants the same sections in a looser layout the reader accepts: a blank line after `- result: targets` and a space after an empty `hints:`. Reversible: it is one test helper, `_as_an_engine_session_writes`.
