### Task 3 — Say in the plugin when a finished gate verdict is reused, and what an answered park then does

**Goal:** Correct every plugin sentence that says a finished gate run is reused only on the same commit, and state what an answered round-cap park and an answered G.2 park do now that a verdict survives state-directory commits.

**Depends on:** Task 1, which makes `run-test-suite.sh` reuse a label's finished verdict while nothing outside the state directory has changed since that run, commits to the state directory included. The gate launcher answers through the same script. The script's header comment `ONE RUN PER LABEL` owns the rule; these files point at it and do not restate its cases. Two facts of that script carry the park's route: a finished verdict with no `<label>.commit` beside it is never reused, and a run that replaces a finished one keeps that run's log and verdict under `replaced/`, so deleting `<label>.commit` buys a fresh run and loses no evidence.

**Where this layer stops.** Prose in four instruction files. No command, verdict, cap or `<escalate>` site changes, and no file under `cli/`, `docs/` or `devscene-flow-host/` is edited here. What changes besides the reuse sentences is what G.1's round-cap escalation tells its reader, and what G.5 says a resume does.

**The decision.** An answered park starts no run by itself: the task prompt requires that a commit touching only the state directory leaves the verdict reusable, and an answer adds nothing else. The round-cap escalation therefore names the two acts that make a resume run the gates. The first hand-off at the round cap still collects the driver's verdict without a run.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md` — `### G.1 Run the gates`, step 2, twice, and its round-cap `fail <log>` bullet; `### G.5 Re-run, and the round cap`, the paragraph opening **An answered park never buys a fresh cap.**
- `plugin/instructions/code_review_instructions.md` — the bullet opening *"The command starts both gates detached"*.
- `plugin/instructions/code_review_fixes_instructions.md` — the same bullet.
- `plugin/instructions/user_review_fixes_instructions.md` — the same bullet.

**Work:**

- [ ] `plan_orchestration_instructions_core.md`, the `pending` bullet: change *"or had already finished on this commit"* to say the round's gates had already finished with nothing outside the state directory changed since. In the run-form paragraph, change *"Where a run of this label already finished on the commit this checkout is at, with nothing it reads changed since"* to *"Where a run of this label already finished and nothing outside the state directory has changed since"*. Keep the sentence's pointer to `ONE RUN PER LABEL`.
- [ ] The three other files: change *"when a run of its label already finished on this commit with nothing it reads changed since"* to *"when a run of its label already finished and nothing outside the state directory has changed since"*, in the same words in all three. Keep the pointer.
- [ ] `plan_orchestration_instructions_core.md` → G.1, the bullet opening "`fail <log>` with `<gate_round>` ≥ `MAX_GATE_ROUNDS`": keep its text, and add that the escalation also states when an answer leads to a fresh gate run. Say all of this, naming no mode and no reader:
  - The resumed phase runs the gates again only after one of two acts, done before the park is answered: a commit on this branch that changes something outside the state directory; or, where the cause was cleared outside the branch, deleting `<log>` with `.log` replaced by `.commit`, in the checkout this run executes in. The escalation gives that file's resolved path.
  - With neither, the resumed phase collects this round's `fail` again and raises the same escalation.
  - This session never deletes that file itself.
- [ ] `plan_orchestration_instructions_core.md` → G.5, the paragraph opening **An answered park never buys a fresh cap.**: keep those opening words, the round-5 derivation and the whole `fixable: 0` clause, which stays true because the next round has a new label. Rewrite the two sentences the reuse makes false.
  - Round-cap park: in place of *"The resumed phase therefore runs the gates exactly once more, and a further `fail` escalates again without another fix loop"*, say that the resumed phase runs the gates once more only where the finished run is not reused, which G.1's round-cap bullet says how to bring about, or where the checkout no longer holds that run's files; otherwise it collects the same `fail`. Either way a `fail` escalates again without another fix loop.
  - G.2 park: in place of *"so the resumed phase re-runs that same round"*, say that it re-enters that same round, where G.1 collects the finished `fail` unless something outside the state directory has changed since, and goes on to G.2.
- [ ] Leave the driver paragraph of `## Phase G — Run gates` and G.0's log-path pointer as they are. Both stay true.

**Verification:**

- `git grep -nE "finished on (this|the) commit" -- plugin` prints nothing.
- `git grep -nE "runs the gates exactly once more|re-runs that same round" -- plugin` prints nothing.
- The G.5 paragraph still opens `**An answered park never buys a fresh cap.**` and still names `fixable: 0` and `G.2`, which `cli/test/run-gates-park-answer.test.mjs` case (e) reads.
- The G.1 round-cap bullet names both acts, and G.5 points at it rather than listing them again.
- `git grep -n "nothing outside the state directory" -- plugin/instructions` lists each of the four target files.
- `git diff --stat` touches only the four target files.
