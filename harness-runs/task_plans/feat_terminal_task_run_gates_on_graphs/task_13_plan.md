### Task 13 — Prove the user's changes survive the gates

**Goal:** Prove, in a run copy and in the main checkout, that no change of the user's is discarded or committed during the gates, but for the cases the documentation names.

**Depends on:** Task 10's planted run with `main_checkout`, its stand-in session and its cuts. Task 5's rules, restated:

- The plan's commit takes the round's index, findings folder and review folder. A change of the user's under one of them is asked about before the writer goes out, every time while it stands.
- A file both changed is asked about once before a commit, then taken as it is.
- The commit of a fix leaves out every file that was uncommitted when its implementer went out.
- What an interrupted fix changed is put back with a copy. Of an interrupted plan only its own files are.
- A change of the index of a plan being fixed, other than a tick, is asked about before the next fix. A tick set by hand is taken back.

### Targets

- `devscene-flow-host/tests/test_terminal_gates_users_changes.py` (new)

**Work:**

- [ ] Changes the gates have no business with: a modified, a new, a deleted, a staged, a renamed and an ignored file, in and outside the state directory, made before the gates and between two calls, through a fail, a plan, two fixes and a pass. Each is at the end as the user left it and in no commit.
- [ ] A change under the plan's own files, before the round starts and while it runs, asked about until it is committed or moved away. The round is not started again after the answer.
- [ ] A file the user and an implementer both changed, asked about once, then committed as it is. The index of a plan edited between two fixes. A tick set by hand.
- [ ] A cut at a fix and at the plan's writer with the user's files around: only what came after the hand-out is put back; a source file changed while the writer was out stays as it is, since the writer does not write there.
- [ ] An edit of the task prompt while a round runs, while the writer is out and between two fixes: the owed return is taken, the edit is screened and committed alone, and the open step is done again whole. An unsafe edit ends the run.

**Verification:**

- Every case runs in both kinds of checkout, by parametrization.
- A file's bytes, mode and index state are compared, not only its presence.
- Each case the documentation lists as one the run cannot tell apart has a test that shows what happens to the edit: made while an implementer is out, after a session ended with one out, and before a session takes over from a headless run.

**Deviations from plan:**

- `devscene-flow-host/tests/task_planning_run.py` changed too: `outcome_of` read every tracked file under the state directory and failed on one the user had deleted. It now leaves such a file out of `files`. No suite could have passed over the old line with such a file, so no other expectation moves. The other suites that share this module were not run here: deferred to the Run gates phase.
- "The round is not started again after the answer" holds while nothing outside the state directory changed since the round started. A source file edited after a cut at the writer makes the verdict stale, by the rule of `host/started_round.py`, so round 1 starts once more. The cut and takeover cases assert that start. The case that moves a plan file away moves it to another place under the state directory.
- An index the user wrote before round 1 is only moved away, never committed: a committed index with no open entry reads as a finished round's (`resolve_gate_round`). The suite's header names this as not covered.
- One more case that cannot be told apart is shown: a file added to the plan's review folder after a cut at the writer goes into the plan's commit, since nothing is put back in that folder.
