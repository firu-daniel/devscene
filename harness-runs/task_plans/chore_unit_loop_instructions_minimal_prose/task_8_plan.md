### Task 8 — Bring the unit loop's steps, review step and dispositioned outcome to the bar

**Goal:** State the loop's six steps, its review step and its three closing outcomes as direct instructions, without losing a route, a literal or an edge case.

**Depends on:** Task 7, which trimmed the sections above `## The unit loop` and deleted the `Used at` column of the binding table.

**What the deleted column said.** The steps already state all of it, so there is nothing to add. They are now its only home, so keep each of these:

- `<escalate>`, step 3: an `outcome` of `blocker`, of `already_passing` on a row other than `G.4`, or a third return that fails the check. An `outcome` of `prohibited`, of `park_point_landed`, or of `already_passing` on row `G.4` never reaches it.
- `<escalate>`, the review step: no convergence at `iteration >= 5`, an `outcome` of `blocker`, or a third return that fails the check.
- `<escalate>`, step 5: the commit call exits 1, 2 or 4, or a landed commit is wrong.
- `<per_unit_review>`: whether step 4 runs the review step, whether the `iteration >= 5` cap applies, and whether step 5 passes `--findings`, which commits the unit's findings folder.
- `<commit_call>`: the start of step 5's call, before `--unit`.

**Where this task stops.** It edits `## The unit loop` with its subsections `### Per-unit review step (<per_unit_review> = on)` and `### The dispositioned outcome`, up to the rule line before `## The test-run rule`. Task 9 owns what follows.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. Keep every instruction, fact and edge case it acts on. No heading changes, and the step numbers 1 to 6 stay: other files cite steps 1, 3, 5 and 6.

### Targets

- `plugin/instructions/unit_loop_core.md`

**Work:**

- [ ] **The pre-dispatch rule and steps 1 to 4.** Keep the order STOP check, counter, heartbeat, prompt; the heartbeat example; the prompt being the row's spec plus at most one `context_notes:` line; and that step 5's commit takes none of it. Cut the paragraph opening `**This file neither owns nor restates that contract.**`. Step 1: keep the first-`[ ]` walk, the already-complete case, ignoring `[ ]` markers elsewhere, and `item_<N>` from the walk position. Step 3: keep both prompt forms, where `<findings_file>` comes from and that it is never taken from a folder listing, which return fields the check reads, and all five outcome routes. Replace the fail-safe paragraph with `Escalate an outcome the row does not admit; never close the unit on it.` Step 4: keep it, less its last explanation.
- [ ] **Step 5.** Keep the call, `K` and never `N`, the once-alone definition, `--findings` passed whether or not a reviewer wrote, the exit routes, and the never-repair rule with its list of forbidden commands and its escalation. Cut why the findings folder is kept out of the work-file test, and the last sentence about being the canonical statement.
- [ ] **Step 6.** Rewrite as the progress line plus one list of what is appended to it verbatim: a `plan_flipped: already-[x]: …` report, a `staged: index-only — …` line, an `index_sync: failed — …` line, every `` `layer-implementer.flags` `` item from any layer and iteration, the `dispositioned: ` or `already passing: ` clause, and the `park point landed: ` clause. State once that none of them halts, parks or escalates. Keep the label **One clause, one cause:** with its rule: the first such layer in tag order, `dispositioned` before `already passing`, the park-point clause beside it. End the step with: `Then return to step 1. Do not pause for input. When every [ ] in the row's readiness index is [x], the loop ends and the calling phase continues.` This is the only place the file says not to pause: Task 9 removes the copies in rows A and UR-A. Cut the two closing sentences on where the fact goes on.
- [ ] **`### Per-unit review step`.** Keep the counter and its reset per layer, the pre-dispatch rule, the dispatch block, `<review_index>` and when to resolve it, no `mkdir -p`, and the three outcome routes with `` `iteration >= 5` `` and its message. Cut the opening about being the only statement, the sentence on what the cap is for, and the **Ownership.** paragraph.
- [ ] **`### The dispositioned outcome`.** Say once, for all three outcomes: skip the review, leave `iteration` alone, go to the next layer or step 5, flip `[ ]` to `[x]`, never park or escalate, pass nothing extra to the commit, and open no detail file to decide. Then state what differs, under each existing heading: which rows admit it, the detail-file section the implementer wrote (`## Disposition`, `## Already passing`, or none), the commit's body line, and the progress clause. Keep which section wins when a file holds two. Cut the third-marker paragraph and the sentences on which file owns the admissibility test.

**Kept, and who needs it:**

| Kept text | Agent that goes wrong without it |
|---|---|
| The once-alone definition | An unattended orchestrator that adds `&& echo` to the commit call and has it refused. `cli/test/commit-step-calls.test.mjs` also holds its exact wording. |
| `K`, never `N` | An orchestrator that ticks another finding, one nobody fixed. |
| The never-repair list | An orchestrator that amends a commit the branch already carries. |
| `<findings_file>` never from a folder listing | An orchestrator on a two-layer unit that sends the fix to the wrong layer's findings. |
| Exit 3 continues, exit 4 escalates | An orchestrator that retries an empty commit, or ignores a moved branch. |
| **One clause, one cause:** | An orchestrator with two dispositioned layers that prints a line the Done summary reads as two units. |
| `Do not pause for input.` | A semi-autonomous orchestrator, with a person present, that stops after each commit to ask whether to go on. |
| The loop's end condition in step 6 | An orchestrator that has committed the last unit and does not go on to the calling phase. |

**Verification:**

- These strings are unchanged in the file: `Do not pause for input.` in step 6, every outcome name, every appended-line literal in step 6, the review dispatch block, both implementer prompts, `record disposition of <unit token> — <cause>`, `mark <unit token> already passing — <cause>` and `mark <unit token> done — <set>`.
- `git grep -n -F -e 'unit_loop_core.md' -- plugin` — every citation of these sections still finds what it cites.
- Walk each outcome of both agents from dispatch to the next step in the old text (`git show HEAD:plugin/instructions/unit_loop_core.md`) and the new. Every route is the same.

**Deviations from plan:**

- The review step keeps its citation of `plugin/instructions/review_files.md` → `## The saving rule`: `cli/test/review-files-corpus.test.mjs` fails without it, because the file is on that document's roster.
- `harness-runs/.task8_section.md` is a leftover scratch file outside this task's targets. The permission profile refused both `rm` and `mv` on it, so its content was replaced by one line saying it is safe to delete.
