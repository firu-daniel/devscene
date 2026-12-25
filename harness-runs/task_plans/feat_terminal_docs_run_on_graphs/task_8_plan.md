### Task 8 — Ask a park in the terminal and archive its answer

**Goal:** Decide what a run's open questions mean to a terminal session: which are asked, which end the run, and what becomes of an answer once it was used.

**Where this task stops.** It reads and moves question files. Printing an action is Task 9's, and the question's own text stays the park's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/terminal_questions.py` (new)
- `devscene-flow-host/tests/test_terminal_questions.py` (new)

**Work:**

- [ ] `unsafe_parks(repo_root, state_dir, branch)`: the open questions raised by exactly `host/screen_calls.py` → `SCREEN_ORIGIN`, which only the screen script writes, for a file it found unsafe. The same origin followed by `run_records.RAISED_BY_SUFFIX` is the driver's own question about a screen that could not be completed, and is asked like any other.
- [ ] `questions_to_ask(repo_root, state_dir, branch)`: every other open question, ascending, each with the path its answer goes to, `answer_<n>.md` beside `question_<n>.md`.
- [ ] `retire_unsafe_parks(…)`, for a run typed again: it moves each unsafe question to `answered/`, with no answer beside it. The screen script reads its recorded hashes there too, so an unchanged file is refused again with no agent started, and an edited one is screened. No answer to such a question is ever read as leave to go on.
- [ ] `archive_answered(…, indices)`: moves each answered pair to `answered/`, as `cli/templates/scripts/autonomous-watcher.sh` → `archive_answered_pair` does for a headless run. A file already gone is no error, and one that would be overwritten is left where it is.
- [ ] A module docstring with *"The rule:"* and *"Deliberately not covered"*: judging an answer's text, which no park of a docs catalog run needs, since each one runs its step again.

**Verification:**

- `test_terminal_questions.py`: an unsafe park and a halted screen told apart by their `Raised by:` line, both written as their real writers write them; a held push, a failed call and an end-of-run question all asked; two open questions in order; retiring leaves the question's bytes unchanged; archiving a pair, a half-missing pair, and one whose name is taken in `answered/`.

**Deviations from plan:**

- **Assumption:** when one file of an answered pair would be overwritten in `answered/`, its partner is left at the top level too. Moving the question alone would put it beside another question's answer, and moving the answer alone would open the question again. Reversible: it is one check in `terminal_questions.py` → `_archive`.
