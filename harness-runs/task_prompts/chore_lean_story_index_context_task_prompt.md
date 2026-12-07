`chore_lean_story_index_context` keeps the story index's `## Context` to story-level background, so that task-level spec lives only in the per-task files. The bottom `## Scope register` of prose/contract plans is out of scope: it stays as it is.

## Why

Story plans have grown large, and most of the bulk is task-level detail that the task files already carry.

Measured over the last 20 story plans, not counting the Scope register:

- **`## Context` runs 640–1,730 words (4.3–11.1 KB).** The median is about 1,100 words. The sample's own Context (`plugin/samples/sample_story_plan.md`) is 401 words.
- **13–78% of each Context names a specific task** (median about 45%), with headings like "The wrapper contract (Task 1)" or "The push and the hold (Task 2)". These paragraphs spell out flags, exit codes, return-line values, helper names and individual test cases.
- **That detail is repeated in the task files.** Spot checks found every distinctive term in two Contexts also in the task files:
  - `feat_commit_push_tick`: `ledger_flipped` appears in 6 task files, `--hold-workflows` in 4, `restored: not a run copy` in 3.
  - `fix_planning_driver_park_handoff`: `QUESTION_SECTION`, `classify_run_exit` and `stopped: <kind>` each also appear in their task files.
- **This is not recent growth.** Contexts have been this size since mid-October. That points to the plan contract, not to any one run.
- **The size is paid on every dispatch that reads the index.** `chore_remove_run_mode` had an 11 KB Context over 19 tasks.

## Leads (for planning to confirm or refute)

These are leads, not decisions. Planning may find a reason for part of today's shape, including the duplication. For example, implementers read their own task file and turn to the story index only when they need more context, so some repetition may be intended. If so, keep that part and say why.

1. **Narrow what Context holds:**
   - what the story delivers;
   - constraints that apply to every task;
   - exceptions to the layer ship order;
   - `Top risks:`, which the contract already sets at 2–3 sentences but which has drifted into bullet lists of task-level detail;
   - `Manual setup required:`.

   Paragraphs about a single task, or a cross-task wire contract, would move to the owning task file. The producer would state the contract and the consumer would restate it, as step 8 of `plugin/agents/task-plan-writer.md` already asks.
2. **The self-containment wording seems to push detail into Context.** `plugin/agents/task-plan-writer.md` (step 7(b)) says a task file is self-contained "from this file plus the index `## Context`". That makes Context the one channel every task shares. A lead: make the task file self-contained on its own, with Context as background only.
3. **The sample seems to teach the habit.** `plugin/samples/sample_story_plan.md` has a Context paragraph that begins "Two cross-cutting rules apply to Task 2 and are stated here once rather than in that task alone". A lead: move those rules to the sample's Task 2 file, or rephrase the paragraph.
4. **Reviewer fixes add to Context.** A `chore_remove_run_mode` plan review told the writer to record a fix "in the index's `## Context` (What stays, and why) and in the owning task file". Revision rounds add to Context and never trim it. A lead: a finding about one task's behaviour is fixed in that task's file only.
5. **Grade task-specific detail in Context as a Must Fix in `plugin/agents/task-plan-reviewer.md`.** It should not be a Should Fix, because the planning phase does not apply Should Fix items by default.
6. **A size cap on Context, measured in words.** Suggested starting point: about 500 words, a little above the sample's 401. Planning sets the number. Words seem a better measure than bytes for two reasons:
   - The writer drafts in words and can aim for a word budget, while a byte budget means nothing to it while drafting.
   - The reviewer can measure words with one command, for example `awk '/^## Context/{c=1;next} /^## /{c=0} c' <index> | wc -w`, and the count does not swing with path-heavy or backtick-heavy text the way bytes do.

   Over the cap would be a Must Fix, for the same reason as lead 5.

## Where the wording lives

The rules about Context appear in several files that quote one another, so they need to change together:

- `plugin/agents/task-plan-writer.md`
- `plugin/agents/task-plan-reviewer.md`
- `plugin/samples/sample_story_plan.md` and `plugin/samples/sample_story/`
- the plan-writing instruction documents that describe the index (`plugin/instructions/task_plan_writing_instructions_*.md`)

Planning should find the full set with a grep for `## Context` and `Top risks`.

## Dependencies

None known.
