### Task 16 — Start the orchestration instructions after the reviews

**Goal:** `plan_orchestration_instructions_autonomous.md` and the ledger's module no longer give the session of a typed task run any step of the reviews, and still give it all it needs for the interactive tests, the gates and the end of the run, on a fresh run and on a resumed one.

**Depends on:** Task 15, and Task 14, which freed this file from the check on review questions. When the session opens the file it finds: every entry up to `C2f` resolved, every review and fix committed, no question of the reviews open, the reviewers' reports in `<state_dir>/run_summaries/<branch>_reports.json`, and the pairs of later phases still at the top level of `<state_dir>/clarifications/<branch>/`.

**Where this task stops.** `plan_orchestration_instructions_core.md` and `unit_loop_core.md` keep every phase, dispatch block, heading and row: the semi-autonomous flow runs them, and the graphs cut the prompts from them. The user-review forks do not change.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/plan_orchestration_instructions_core.md` (two sentences)

**Work:**

- [ ] The opening runs the core's phases **E → G → D**. `## Override F` names `E.3` and `G.4` alone and loses the paragraph on `per_task_findings_root`. `## Override G` loses the flip points `A1.5g` to `C2f`, **Zero-finding rounds.** and the meta-review half of the cap paragraph, and says those entries are resolved on entry. The `<commit_call>` subsection keeps `--unit review_plan_file` for Phases E and G.
- [ ] The bindings and ``### `<escalate>` — the clarification reroute``: **A review question.** goes, with the review half of `<park_answer_lookup>`. `<ask>` keeps its row, whose value says that no phase this fork runs uses it, because the core declares it. A pair with a review-question origin, or of a review row, is one no step of this fork reads. **A workflow park point.**, for a test finding, and the `Phase G` text stay word for word.
- [ ] `## Override I`: its `note:` bullet covers the calls that reviewed. The review indexes, meta folders and findings folders stay as inputs, since they are read from committed files, and a review index is still read as `review_files.md` → `## Reading a saved review` states. Plan writer's and reviewers' corpus staleness alike come from the reports file; only the plan's is an observation, as today.
- [ ] `## Override L`: **The reviewers' reports.** goes, with its citation of `run_reports.md`. On the fallback arm, every bullet of the core's Done summary on Phases A to C2 is taken from committed files: verdicts and counts from the four review indexes, whether the code review converged at once from the number of `review_<n>.md` files in its meta folder, and corpus staleness from the reports file. `## Autonomous-fork commit points`: the one point made before this fork starts runs to the tick of `C2f`, and the reports point is the one before the run summary alone. In the core, the sentence *"Where the fork records reports, its own step records them."* goes from B.1 and C2.1, since no fork does.
- [ ] `autonomous_pause_and_ledger.md`, §1.5: the orchestrator's row starts at `E`, and every entry before it is resolved before a task run's session reads the ledger. §1.3's meaning of the review entries stays. Correct any other sentence there that gives a task run's session a review to run.

**Verification:**

- No line of the fork or of the ledger's module has a typed task run's session dispatch a reviewer, commit a review, fix a review's finding or tick an entry before `E`.
- `git grep -nE "A1\.5|A2\b|Phase B\b|Phase C2?\b|run_reports" -- plugin/instructions/plan_orchestration_instructions_autonomous.md` finds only inputs read from files, resolved entries, and pairs no step reads.
- Every heading of the three files that another plugin file, `docs/instruction-files.md` or a test under `cli/test/` cites is unchanged, and no fenced block of the core changed by a byte.

**Deviations from plan:**

- The second verification bullet's `git grep -nE` with `\b` prints nothing on this machine, matches included. The check was run as `grep -nE "A1\.5|A2|Phase B|Phase C|run_reports|Phases A"` instead: it finds the pairs no step reads and the fallback arm's lead sentence on Phases A to C2.
- The cap paragraph of `## Override G` names Phase E beside Phase G, since those are the two phases of this fork that have a cap.
- **Assumption:** `autonomous_pause_and_ledger.md` §1.6 keeps `A1.5f` in its example subject; it tells nobody to flip that entry, and `.claude/context/conventions.md` quotes the example. Reversible: one word.
