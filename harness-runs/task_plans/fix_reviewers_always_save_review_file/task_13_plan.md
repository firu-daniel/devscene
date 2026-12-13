### Task 13 — Make the branch review collect unfixed items from every layer review of a unit

**Goal:** A Should Fix or Nice to Have raised by any layer review of a unit, and still unfixed, reaches the branch review, even when a later review of that unit saved a file without it.

**Depends on:** Task 5 — `plugin/instructions/review_files.md`: `## The verdict`, `## A file with no finding`; and Task 6, after which every layer review saves a file, so a unit's highest-numbered file is often a clean one.

**The defect this prevents.** `branch-reviewer` Pass 2 reads only *"the highest-numbered `review_*.md`"* of each `task_<N>/` folder. Once a passing re-review saves a clean file, that rule would drop every item the earlier review raised. Every layer of a multi-layer unit also writes into the same folder, so the last file may be another layer's.

### Targets

- `plugin/agents/branch-reviewer.md`

**Work:**

- [ ] `### Pass 2 — Reconcile with per-unit findings (two-pass mode only)` step 1: in each `task_<N>/` subfolder read **every** `review_*.md`, not the latest alone.
- [ ] Step 2: every Should Fix and Nice to Have item in any of those files is a candidate. Must Fix items are not, whichever review raised them: each was resolved before its unit was committed. An item several files of one unit raise is one candidate. That a later file omits an item is no evidence it was fixed: step 3 decides against the current diff.
- [ ] Step 3 and step 4 keep their three outcomes and the do-not-promote rule. The counts `carried_over`, `skipped_covered` and `skipped_stale` count candidates after that merge.
- [ ] `## Output contract`: an index for a review with no finding takes the split-index shape of `review_files.md` → `## A file with no finding`; the review is still saved and returned as `returned` with a `finding_count` of `0`. The return, the schema and the rule that every finding is fixed do not change.

**Verification:**

- `git grep -n "highest-numbered" -- plugin/agents/branch-reviewer.md` returns no hit.
- The empty or absent `per_task_findings_root` is still a no-op, not an error.
- Reading the section with two files, `review_0.md` raising a Should Fix and `review_1.md` reading `No findings.`, gives one candidate, carried over unless Pass 1 covers it or the diff no longer shows it.

**Deviations from plan:**

- `## Invocation contract` → **Re-dispatch with answers.** also gains the sentence `skeptic-reviewer.md` carries: the first finding added to an index with none replaces its `No findings.` line. Without it an answered question would leave that line above a live readiness entry.
- **Assumption:** an index with no finding keeps a call-out section that holds an item, because `review_files.md` → `## A file with no finding` excludes only severity sections and an intentional divergence would otherwise be lost; reversible, as it is one clause of prose.
