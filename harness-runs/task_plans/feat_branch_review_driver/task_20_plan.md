### Task 20 — Bring `devscene-flow-host/README.md` up to the branch review row

**Goal:** The package README states what the code now does. It covers the fifth phase row and the meta-reviewed, question-parking generator: its nodes, functions, entry rules, park, answer route and stale-index removal. It also covers the agreement checks' new clauses and the new modules.

**Depends on:** Task 19, the last code task. The README describes what Tasks 4–19 built, under these names:
- `records/git_tracked.py` (`is_tracked`, `committed_text`) and `records/review_park.py` (`pending_review_answers`, `REVIEW_PARK_PREFIX`, `PARK_ANSWER_CONSUMED_PREFIX`).
- `host/stale_review.py` (`clear_stale_review`).
- `host/entry_loop.py`: `MetaReview`; the `ReviewGenerator` fields `phase`, `meta`, `questions_origin` and `review_noun`; the functions `commit_questions` and `flip_meta_entry`; the nodes `answer`, `revise`, `meta` and `meta_flip`; the counter `meta`; the binding `<review_ask>`.
- `host/loop_prompts.py`: `ReviewMemory`, and the `loop_templates/` files `review_revision.md` and `review_answers.md`.
- `host/loop_answers.py` → `ReviewAnswers`.
- `host/loop_rows.py` → `CODE_REVIEW_ROW`, `BRANCH_REVIEW_FLOW`.
- `host/phases.py` → `BRANCH_REVIEW_PHASE`, `[review-drive] `.
- `tests/core_agreement.py`: checks 7, 14, 16 and 17 widened.
- `tests/test_review_literals.py`.

**The behaviour to state, restated.**
- **The meta loop.** `generate` → `meta`; a meta `FAIL` goes to `revise` under the `meta` cap of 5, counted within one drive; a meta `PASS` goes to `commit_review` with `--extra <review_plan_review_folder> --flip Bg`, then `meta_flip` (`Bm` alone), then `review_push`, then the row `C` loop, then `close` (`C`).
- **The question park.** Any `branch-reviewer` return carrying questions goes to `commit_questions` — B.3's call with no tick — then `questions_push`, then a `<review_ask>` park titled `Phase B review questions` with a `Review park:` line, resuming at `answer`.
- **Entry.** The entry adds two rules: a pending answer while `Bg` is open enters at `answer`; `Bg` `[x]` with `Bm` open enters at `meta_flip`.
- **The answers.** A review answer is delivered as the `Park answer:` clause and consumed once a review commit lands, and held on a park before that. A blocker or cap escalation's answer keeps the context-notes carrier.
- **Removal.** Before any generating dispatch, an untracked index and findings folder are removed, on every generator row.
- **Hand-off.** The `task` engine hands off at `C2g`.

**Where this task stops.** It edits this README only. `docs/flow-graph-walker.md` and `docs/watcher.md` are Task 22's. Every statement cites its module by path and symbol, never a line number (`.claude/context/plugin.md` → `## Citation`, which this README's existing text follows).

### Targets

- `devscene-flow-host/README.md` → `## The layers` (the `host` row and the `records` and `host` layer bullets), **The phase table.**, **Check 15.**, **The per-entry loop.**, the log-file bullet naming the loop rows' prefixes, **Check 10.**, **Checks 7, 16 and 17 for a loop flow.**, **Check 11.**, and `## The command line`'s `--log` row

**Work:**

- [ ] `## The layers`:
  - the `host` row and the layer bullets name `host/stale_review.py` and `ReviewAnswers`;
  - `host/loop_rows.py` declares four loop rows, `CODE_REVIEW_ROW` carrying a `ReviewGenerator` with a `MetaReview`;
  - the `records` bullet names `records/git_tracked.py` and `records/review_park.py`;
  - `commit_review_file`'s phrase gains its `--extra` and no-tick forms.
- [ ] **The phase table.** and **Check 15.**: five rows, the fifth `BRANCH_REVIEW_PHASE` — the flow `task_branch_review` (`BRANCH_REVIEW_FLOW`), owning `Bg`, `Bm` (`BRANCH_REVIEW_ENTRIES`) and `C` (`CODE_REVIEW_ENTRY`), narrating `[review-drive] `. The hand-off example becomes `C2g` once the branch review resolved. Check 15's held ids and graphs add the new row's.
- [ ] **The per-entry loop.**: add one paragraph after the generator paragraph, stating the meta-reviewed variant as restated above, in this README's voice and citing each module. Add the two entry rules to the `decide_loop_entry` sentence, in their place in the order. Add the `answer` stopping point and its estimate to the `UnitBoundary` sentence. Add the review park to the parks sentence. Add the stale-index removal, which applies to every generator row, to `run_entry_loop`'s sentence.
- [ ] **Check 10.**, **Checks 7, 16 and 17 for a loop flow.**, **Check 11.**:
  - `CORE_FOR_FLOW` and `LOOP_FLOWS` add `task_branch_review`;
  - check 16's `meta`, `answer` and `revise` clauses;
  - check 17's two-way token clause and the meta block;
  - check 7's meta cap;
  - check 14's `<review_ask>` clause.

  Name `tests/test_review_literals.py` and the four agreements it holds.
- [ ] The log-file bullet and the `--log` row add `[review-drive] ` to the loop rows' prefixes.

**Verification:**

- `grep -n "task_branch_review\|review-drive\|meta_flip\|<review_ask>\|C2g" devscene-flow-host/README.md` finds each of the sections listed under Targets.
- No sentence still says the `task` engine hands off at `Bg`, or that it has four rows.

- **Deviations from plan:**
  - The plan says a meta `FAIL` goes to `revise` "under the `meta` cap of 5" and lists "the counter `meta`". The shipped graph has no `meta` counter. `cli/templates/scripts/flows/task_branch_review.graph.json` → `meta`'s `FAIL` increments `iteration` (cap 5) and its `PASS` resets `iteration`. `tests/entry_loop_graph.py` says the same: *"the meta-review loop counting on `iteration`"*. `tests/core_agreement.py` → check 7 also reads the meta cap as `counters.iteration.cap`. `host/entry_loop.py` → `META_COUNTER` is declared but nothing reads it. The README says the meta loop counts on `iteration`, cap 5.
  - I also edited `## What it is` in place (same paragraph, same line), even though it is not in Targets. It still said "the three loop rows", which the Goal makes stale. The line stays where it was, because `docs/scene-integration-layer-research/` cites `devscene-flow-host/README.md:7`.
  - **Assumption:** `## The command line`'s exit-`3` row still says `held:` names answered escalations only. The code now also holds pending review-park pairs (`host/engine_run.py` → `_held`). That row is not in Targets, so I left it as is. The per-entry loop's new paragraph states the review-pair hold. This is reversible: a one-clause edit to that row.
