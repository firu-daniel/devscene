### Task 17 — Record the skeptic review row and the first real review-question park in `docs/flow-graph-walker.md` and `docs/watcher.md`

**Goal:** The two developer documents of record state what the run driver now walks — Phase C2 as the sixth row, its decisions and their reasons — and record what the *Feat branch review driver* run (#555) showed: the first real review-question park, and that run's drive of row `A`.

**What the row decided, with each reason** — the facts to record, each cited to its symbol, never to a task:
- **One graph, never two rows.** `PHASE_TABLES["task"]` gains `SKEPTIC_REVIEW_PHASE`, flow `task_skeptic_review`, owning `C2g`, `C2m`, `C2f`, narrating `[skeptic-drive] ` (`host/phases.py`; `records/ledger.py` → `SKEPTIC_REVIEW_ENTRIES`; `host/loop_rows.py` → `SKEPTIC_REVIEW_ROW`; `cli/templates/scripts/flows/task_skeptic_review.graph.json`). Reason: as for B and C, a resume reads the generating, meta and fix halves in one place.
- **The meta-review runs only on `FAIL`.** A question-free `PASS` writes no file and ticks `C2g`, `C2m`, then `C2f`, each alone (`pass_flip`, `meta_flip`, `close`). Reason: the core's C2.1 routes a `PASS` straight past C2.2 and C2.4.
- **One reader, parameterised by the generator** (`host/entry_loop.py` → `ReviewGenerator.verdicts`; `host/loop_prompts.py` → `EntryLoopExecutor`). Reason: the skeptic returns `PASS` / `FAIL` with `index_path`, which neither existing reader took.
- **The tick order copies Phase B's**: `--flip C2g` rides C2.3's commit after the meta `PASS`, then `C2m` alone.
- **Commit, then park, when there is an index; park alone when there is none.** Questions on a `FAIL` commit and push the index with no tick; questions on a `PASS` are `pass_questions`, parking with no commit. Either opens `Phase C2 review questions` with `Review park: <skeptic_review_path>`. Reason: on `PASS` there is nothing to commit, and `commit_questions` refuses with no index.
- **A `PASS` while the index is on disk escalates.** Reason: the skeptic never removes a finding, so a committed `FAIL` index cannot become a clean pass, and ticking over it would leave its findings unfixed.
- **On the `PASS` route the `C2g` flip consumes the answer**, and `host/engine_run.py` → `_held` holds a row's pairs only while its generating entry is open. Reason: with no index the pending rule never retires a pair, so a resolved `C2g` must stop holding it.
- **An untracked index is removed before `answer` too** (`host/loop_run.py`). Reason: on the `PASS` route the answer may write the index fresh, so a killed answer drive's leftover is as stale as a killed generating drive's.
- **The hand-off is now `E`, or `G` where QA is off.** Rows from `E` on hand off to the engine session.

**What the real run showed** (#555, *Feat branch review driver*), recorded with its evidence and no wall-clock figure (`harness-runs/lessons.md` → *"A wall-clock figure in a document of record is never one a run measured inside its own session"*):
- The driver walked planning and row `A` — 22 units over three drives — and A2's clean `PASS`, then handed off at `Bg`, because the main checkout had no `task_branch_review` graph until its re-render (#560). Phases B, C and C2 ran in the engine session.
- There the skeptic returned `FAIL` with one question: the engine committed the index, parked with `Phase C2 review questions`, and on resume re-dispatched `[C2 · skeptic-review · answers]`, which added finding 3; then a meta-review `FAIL`, a revision, a meta-review `PASS` and three fixes. That is the first real review-question park, and an engine-session one, not a driver-raised one. Evidence: `harness-runs/skeptic_reviews/feat_branch_review_driver_skeptic_review.md` (its `Park answer consumed:` line), `harness-runs/skeptic_review_plan_reviews/feat_branch_review_driver/review_0.md`, `harness-runs/run_analytics/feat_branch_review_driver/run-analytics.md`, and #555's `fix: Skeptic review finding 1`–`3` commits.
- **Still unwalked**, each to be recorded when a real run shows it: row `B` and row `C2` on the driver, a driver-raised review park, a skeptic `PASS` with questions, A2's `FAIL` path, A1.5 with `phases.parity` on, a GitHub job's budget stop, a unit killed mid-run. A question park cannot be forced. This branch's own drive is recorded here by hand after it runs, never as a unit's evidence.

**Where this task stops.** Two documents of record; their dated **Decision** and **Changed** paragraphs are kept as written, and change is added as a new dated paragraph after them. These belong to other tasks; do not edit their files: the flow host's README (Task 15); `docs/config.md`, `docs/development.md`, the schema (Task 16).

### Targets

- `docs/flow-graph-walker.md` → a new `### Phase C2 — the skeptic review row` after `### Phases B and C — the branch review row`; that section's **Not yet run.**; `### Phase A — the implementation row` → **Not yet run.**; `### The boundary time check and the per-entry loop` → **Not yet run.**; and new dated **Changed** paragraphs after the **The phase table.** bullet's and after the launch rule's `feat_branch_review_driver` **Changed** paragraphs
- `docs/watcher.md` → `### Script-driven planning (opt-in pilot)` → **When a launch takes it.**, the off-reason paragraph after it, and **The sequence: the driver, then the engine session, in one launch subshell.**

**Work:**

- [ ] `docs/flow-graph-walker.md`: add `### Phase C2 — the skeptic review row` with a **Decision 2026-12-08 (`feat_skeptic_review_driver`).** paragraph and one bullet per decision above, each with its **Reason:**, then a **Not yet run.** paragraph stating that no drive has walked this row and the owed real-run checks under `### The boundary time check and the per-entry loop` → **Not yet run.** apply to it.
- [ ] Same file: rewrite `### Phases B and C` → **Not yet run.** to record what #555 showed, as above, keeping its owed-checks sentence; add #555's three-drive walk of row `A` to `### Phase A` → **Not yet run.**; and name the skeptic row among the rows the boundary section's owed checks apply to.
- [ ] Same file: a **Changed 2026-12-08 (`feat_skeptic_review_driver`).** paragraph after the phase-table bullet's — the `task` engine has six rows, the sixth `task_skeptic_review` — and one after the launch rule's — the ready test also takes `C2g`, `C2m` and `C2f`, `PLANNING_DRIVER_REVIEW_ENTRIES` being `A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f`.
- [ ] `docs/watcher.md`: **When a launch takes it.** and its off-reason paragraph name the skeptic review entries and quote the new off reason, `the ledger's planning, Phase A, the implemented-branch reviews, the branch review and the skeptic review are all done, so none is pending`; **The sequence …** lists the sixth row, `task_skeptic_review` owning `C2g`, `C2m` and `C2f`, cites `### Phase C2 — the skeptic review row`, says the engine session then starts at the next open entry — `E`, or `G` where QA is off — and that a skeptic park is relaunched and its answer consumed or held as the branch review's is.

**Verification:**

- `git grep -n "hand-off is now \`C2g\`\|starts at the ledger's next open entry — \`C2g\`" docs` finds only the kept dated `feat_branch_review_driver` records.
- Every path and symbol the new text cites exists: `git ls-files` lists the three evidence files, and `grep -rn "SKEPTIC_REVIEW_PHASE\|SKEPTIC_REVIEW_ROW" devscene-flow-host/src` finds both symbols.
- `grep -n "Phase C2 — the skeptic review row" docs/flow-graph-walker.md docs/watcher.md` finds the section and its citation.
