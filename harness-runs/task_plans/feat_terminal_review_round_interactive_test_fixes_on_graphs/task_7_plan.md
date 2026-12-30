### Task 7 — Derive what went wrong in these fixes at the round's end

**Goal:** Have the round's closing observations report a fix that needed three or more reviews, reviews that changed nothing, a commit that held no work and a finding closed without a fix, once each, from the committed files, however many sessions took part, and lose no note an earlier session made.

**Depends on:** Task 2, which gives `review_test_round_fix_row(review_round, number)`, whose `findings_folder` holds the reviews of the finding at place `{n}` of test round `number`'s list.

**Today** the session derives these four and writes them to `<state_dir>/scratch/session_observations/<branch>/user_review_<n>.md`, which the observations step takes over note by note. It also notes that two reviewers raised the same finding and that one kind of finding came up in three units; the task prompt drops both.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ui_test_rounds.py`
- `devscene-flow-host/src/devscene_flow_host/host/round_closing_observations.py`
- `devscene-flow-host/src/devscene_flow_host/host/observations_step.py`
- `devscene-flow-host/src/devscene_flow_host/records/session_notes.py` and `devscene-flow-host/src/devscene_flow_host/records/unit_commits.py` — docstring and comment only
- `devscene-flow-host/tests/test_round_closing_observations.py`, `devscene-flow-host/tests/test_observations_step.py`, `devscene-flow-host/tests/test_ui_test_rounds.py`

**Work:**

- [ ] `ui_test_rounds.py`: `failed_review_test_rounds` answers the numbers of the round's failed test rounds, ascending, instead of their count, `()` for a branch whose ledger is not the round's. Its two callers use the length.
- [ ] `round_closing_observations.py`: the four conditions also cover the round's own failed lists, read from `HEAD`.
  - `ROUNDS_PROBLEM`: each fix by the review files that carry a Must Fix, counted as those of the round's other fixes, named `Finding <K> of round <n> of the interactive tests`.
  - `NO_CHANGE_PROBLEM`: one item, `the layer review of the interactive tests' fixes`, when there is at least one review over all lists and none carries a Must Fix.
  - `INDEX_ONLY_PROBLEM` and `NO_FIX_PROBLEM`: the round's `QA finding` commits that change one of these lists. A finding's number repeats in every test round, so the changed list decides, not the label; the evidence holds the commit's short SHA and the recorded cause, as it does for the others.

  The entries must stay derivable from the committed files alone, because `round_closing_block` compares them with the file to find a user's edit.
- [ ] `observations_step.py` → `_write_round`: a note that a session of an earlier version derived itself is left out where the derived entries report the same, so that nothing is there twice. These are its headings `A fix of the interactive tests needed three or more layer reviews`, `The layer review of the interactive tests' fixes changed nothing` and `Commits of the interactive tests' fixes held no work file`, each when the matching entry was made and names one of these fixes, and `QA finding <K> was closed without a fix (<short SHA>)` when the derived evidence holds that finding with that SHA. The facts of such a note are in the committed files, but a hypothesis is not: a left-out note that has one is added with the evidence `reported in the closing entries` and its hypothesis. Every other note is taken over as today, and so is one of these four where the entry could not be derived or does not hold.
- [ ] Bring the texts in line: the three docstrings, `session_notes.py`, which now reads a round's file only for what a session of an earlier version noted, as it does a task run's, and the comment above `_ROUND_TOKEN_WORDS`, which says that the session commits a round's QA fixes.
- [ ] Tests: each condition over two lists whose findings share a number, with an older list of the task run that counts for nothing; a condition of these fixes beside one of the round's other fixes in one entry; each left-out note and each kept one, the hypothesis included; and a second run of the step that adds nothing.

**Verification:**

- `test_round_closing_observations.py`, `test_observations_step.py` and `test_ui_test_rounds.py` pass.
- `git diff` shows no change to `devscene-flow-host/src/devscene_flow_host/host/closing_observations.py`, so a task run's entries are derived as before.

**Deviations from plan:**

- The plan keeps every note but the four as today. The note `The interactive tests needed three or more QA rounds` was already left out when the derived entry counts those rounds, and its hypothesis was lost with it. It now takes the same route as the four, so a left-out one with a hypothesis is added with that hypothesis, as the Goal asks for no lost note.
- `failed_review_test_rounds` had two callers. `observations_step.py` no longer calls it: `round_closing_observations.py` → `reported_note_headings` decides there which notes the derived entries report, from the same facts and not from the evidence text, which quotes free text of commits.
