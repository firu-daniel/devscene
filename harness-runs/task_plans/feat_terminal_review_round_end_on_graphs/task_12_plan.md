### Task 12 — Prove the user's changes survive the round's end

**Goal:** Prove that the digest and the completion of a typed round neither discard nor commit a change the user made, in a run copy and in the main checkout, but for the cases the rules name.

**Depends on:**

- Task 1: what of an uncommitted summary counts as the run's.
- Tasks 2 and 3: each row asks before it writes and before it commits its file while a change of the user's is in it.
- Task 6: `plant_observed`, and a planted round whose checkout is the main one, with `main_checkout`.

**The model to follow** is `test_terminal_review_closing_users_changes.py`, the same suite for the two steps before.

### Targets

- `devscene-flow-host/tests/test_terminal_review_end_users_changes.py` (new)

**Work:**

- [ ] Changes the steps have no business with, all at once, in both kinds of checkout: a changed, a new, a deleted, a staged and an ignored file, from before the digest to the round's end. Nothing is asked and nothing of them is committed.
- [ ] A change of the digest and one of the summary, each made before its step and between its write and its commit: the question names the file, is asked again while the change stands, and the round goes on once the user committed the file or put it back. An added line in a block or a section of an earlier run counts as such a change.
- [ ] An edited review file and an edited task prompt during the last two steps: both steps finish, the edit is screened and committed alone, and the same round ends. One found unsafe ends the call with `reason: unsafe`.
- [ ] What cannot be told apart, one case each: an edit inside the section the run has just written, a block in the digest that is exactly the run's own, a mark of `R5c` or `R5` the user committed, and a headless run that takes over, which asks about neither file and commits the user's text.
- [ ] The module docstring lists those cases, each naming its test. Task 26 takes the documentation's list from it.

**Verification:**

- Each case compares every commit's files with literals, and the bytes, the mode, git's index entry and git's status of what the user changed with what they were when the user had changed it.
- Cases that `test_terminal_closing_users_changes.py` proves through the same guard, such as a change that is only staged, are named in the docstring and not repeated.

**Deviations from plan:**

- **Assumption:** both kinds of checkout are used for the changes the steps have no business with and for a change of either file made before its step and then committed; every other case runs in a run copy alone, as in the model suite. The guard with the main checkout is proved for the rest by `test_terminal_closing_users_changes.py`. Reversible: more parameters of one test.
- **Assumption:** the edits of the review file and of the task prompt are made by a wrapper around the guard, right before the digest's commit and the section's, since neither step starts an agent during which a stand-in could act. Reversible: one helper.
- **Assumption:** the headless run that takes over is two cases, one for each file, edited while its own step is the open one. In each window `unfinished_digest_paths` and `unfinished_summary_paths` name that step's file alone. Reversible: parameters of one test.
