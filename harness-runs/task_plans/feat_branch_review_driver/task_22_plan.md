### Task 22 — Record the branch review row and the first real drives in `docs/flow-graph-walker.md` and `docs/watcher.md`

**Goal:** The developer documents of record record three things:
- the decision this branch took, Phases B and C on the run driver, with each choice and its reason;
- the launch rule it widened;
- what the first real drives of rows `A` and `A2` showed. On the *Fix review questions park* run (`fix_review_questions_park`, PR #551) the driver walked row `A` over six units and A2's clean `PASS`, and handed off at `Bg`. The task prompt quotes that run's log line as `A2: the architecture review passed with no findings; no index to walk`.

**Depends on:**
- Task 19, the last code task. The docs describe what Tasks 1–19 built.
- Task 5, the watcher's launch rule and its off reason, `the ledger's planning, Phase A, the implemented-branch reviews and the branch review are all done, so none is pending`.

**The decision, restated for the record** (`### Phases B and C — the branch review row`, dated 2026-12-08, `feat_branch_review_driver`):
- one graph, `task_branch_review`, never two rows, owning `Bg`, `Bm`, `C`, narrating `[review-drive] `;
- `generate` → `meta` → `revise` under the `meta` cap of 5, counted within one drive. **Reason:** the core's B.2 resets `iteration` at each loop start;
- meta-review files take the next free index;
- the tick order — `commit_review` carries `Bg` through `--flip Bg` with `--extra <review_plan_review_folder>`, then `meta_flip` ticks `Bm` alone. **Reason:** the work and its tick land in one commit, the meta `PASS` writes no file, and the ledger stays monotonic;
- commit, then park: `commit_questions` with no tick, then `questions_push`, then `<review_ask>` resuming at `answer`. **Reason:** a remote job's resume must find the index;
- the park carries `Phase B review questions` and `Review park:`. **Reason:** the planning fork's Override 2(a) and the watcher's driver-raised rule route it;
- the answer goes back through `branch-reviewer`'s own contract, found pending as the core's **A resumed session.** finds it;
- the two answer carriers are kept apart;
- the stale untracked index is removed on every generator row. **Reason:** `restore-run-copy.sh` leaves `<stateDir>/` alone;
- there is no node for `review-sweep.sh`, which is the reviewer's Pass 0;
- `per_task_findings_root` resolves to `<state_dir>/task_plan_point_reviews/<branch>_task_plan/`, absent on this engine, so Pass 2 is a no-op;
- the hand-off is now `C2g`.

**Where this task stops.** It edits two documents of record. Recorded **Decision** and **Changed** paragraphs from earlier branches are kept verbatim; new ones are added after them. Record what a run showed, never a wall-clock figure (`harness-runs/lessons.md` → *"A wall-clock figure in a document of record is never one a run measured inside its own session"*). This branch's own drive is recorded by hand after it runs, never by this task. A real question park has not been seen on any run. Say so under **Not yet run.**, to be recorded when a reviewer first returns one.

### Targets

- `docs/flow-graph-walker.md` → **The phase table.** bullet (a new dated **Changed** paragraph after the existing one), the launch rule's **Changed** paragraphs (a new one after them), `### The boundary time check and the per-entry loop` → **Not yet run.**, `### Phase A — the implementation row` → **Not yet run.**, `### Phases A1.5 and A2 — the implemented-branch review rows` (a dated note on the stale-index removal, and its **Not yet run.**), and a new `### Phases B and C — the branch review row` after it
- `docs/watcher.md` → `### Script-driven planning (opt-in pilot)` → **When a launch takes it.**, the off-reason paragraph after it, and **The sequence: the driver, then the engine session, in one launch subshell.**

**Work:**

- [ ] `docs/flow-graph-walker.md`:
  - **Changed 2026-12-08 (`feat_branch_review_driver`).** after the phase table's last one: five rows, the fifth `task_branch_review` owning `Bg`, `Bm` and `C`, narrating `[review-drive] `;
  - another after the launch rule's: the ready test also takes `Bg`, `Bm` and `C`, through `PLANNING_DRIVER_REVIEW_ENTRIES`, with the new off reason quoted. Cite `cli/templates/scripts/autonomous-watcher.sh` → `planning_driver_review_pending`.
- [ ] New `### Phases B and C — the branch review row` after the A1.5 / A2 section. It opens with **Decision 2026-12-08 (`feat_branch_review_driver`).**, then one bullet per choice restated above, each with its **Reason:**, citing modules by path and symbol. It closes with **Not yet run.**: no drive has walked this row, and no real question park has been seen. The real-run checks under `### The boundary time check and the per-entry loop` → **Not yet run.** are owed against it.
- [ ] In `### Phases A1.5 and A2`, after its bullets, add **Changed 2026-12-08 (`feat_branch_review_driver`).**: an untracked index and findings folder are removed before `generate`, so a killed drive's index no longer fails the reviewer's `PASS` check (`host/stale_review.py`).
- [ ] The three **Not yet run.** paragraphs:
  - Phase A's records that the `fix_review_questions_park` run walked row `A`'s six units on the driver;
  - A1.5 / A2's records A2's clean `PASS` on that run, quoting its log line as the task prompt gives it, and that A2's `FAIL` path, A1.5 with parity on, the budget stop and a killed unit are still unwalked;
  - the boundary section's adds the branch review row to the rows the checks are owed against.

  Each keeps its sentence that the behaviour is held by the suites with the agent runner stubbed.
- [ ] `docs/watcher.md`:
  - **When a launch takes it.** — the entry list adds `Bg`, `Bm` and `C`, and the mirror names all four ledger constants;
  - the off-reason paragraph — the new reason, verbatim;
  - **The sequence** — five rows, the fifth owning `Bg`, `Bm` and `C`, citing the new section; the engine session starts at `C2g` on a run whose branch review resolved; and a review-question park the driver raises is relaunched by `planning_driver_answered_park`, its answer consumed from the driver's `consumed:` line once the review's commit lands, and held on a park before that.

  Keep the quoted test case name byte-identical.

**Verification:**

- `grep -n "task_branch_review\|C2g\|review-drive" docs/flow-graph-walker.md docs/watcher.md` finds every section listed under Targets.
- `grep -n "next open entry — \`Bg\`" docs/watcher.md` finds nothing.
- Every earlier dated **Decision** and **Changed** paragraph is byte-identical to before (`git diff` shows only added lines inside them).
  - **Deviations from plan:** The first Verification grep does not match `docs/watcher.md`'s off-reason paragraph or `docs/flow-graph-walker.md`'s `### Phase A` **Not yet run.**: the first carries the new off reason verbatim, the second records row `A`'s drive, and neither names the row, the hand-off or the narration. Every other Targets section matches; `git diff -U0 docs/` shows `-` lines only in the three **Not yet run.** paragraphs and the three `docs/watcher.md` paragraphs this task targets.
  - **Assumption:** "the `meta` cap of 5" is written as the graph's `iteration` counter's cap of 5 (`cli/templates/scripts/flows/task_branch_review.graph.json` → `counters.iteration`), the counter `meta`'s `FAIL` increments; reversible by rewording one bullet.
  - **Assumption:** the watcher's **The sequence** sentence also says a pending review answer is named on the `held:` line on a park, citing `host/engine_run.py` → `_held`, which adds `pending_review_answers` to the held set; reversible by dropping the citation.
