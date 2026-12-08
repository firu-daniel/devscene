### Task 3 — Bind `<ask>` for review questions in both orchestration forks, and widen their review-park lookup

**Goal:** Complete the orchestration core's new `<ask>` binding and its widened `<park_answer_lookup>` in the two forks that run Phases B and C2. A review question then parks in every mode of the engine session, each through its own binding:
- **Semi-autonomous:** the questions surface live, and the session resumes in place.
- **Autonomous, headless:** the run writes one question file and ends the session.
- **Autonomous, interactive:** the questions surface live.

Also correct this fork's own statements that a review question's only disposition is the Done summary, and say which commit flips `Bg` and `C2g`.

**Depends on:** Task 2, which declares `<ask>` in `plugin/instructions/plan_orchestration_instructions_core.md` → `## Mode contract — bindings this file uses` and states the rule in `## Review questions — every one parks`. The contract this task binds against, as Task 2 defines it:
- **Trigger and route.** Every item of `` `branch-reviewer.questions` `` (Phase B) and of `` `skeptic-reviewer.questions` `` (Phase C2) is routed verbatim through `<ask>`.
- **What the park carries.** It names the origin `Phase B review questions` or `Phase C2 review questions`, and carries the line `Review park: <index path>`, with `<index path>` the repo-relative `<code_review_path>` or `<skeptic_review_path>`.
- **The commit before the park.** Before `<ask>`, the core commits the reviewer's index with that phase's own closing call (B.3's or C2.3's `--unit review_plan_file` call). That commit flips nothing.
- **The resumed session.** It finds the answered pairs by running `<park_answer_lookup>` for the string `Review park: <index path>`. It treats a pair as consumed when the index's committed version names the pair's answer file on a `Park answer consumed:` line.

This task binds values; it restates none of that body (`.claude/context/plugin.md` → `## Cores, forks and the single-owner rule`, rules 1–3).

**Story-wide constraints this task acts on:**
- **The existing Phase G lookup command stays byte for byte.** `cli/test/run-gates-park-answer.test.mjs` case (d) requires both implementation forks' `## Mode contract — bindings` to contain `grep -rlF --include='question_*.md' '<test_fix_plan_path>' <state_dir>/clarifications/<branch>/`. Add a sentence; never rewrite that command.
- **Headings stay byte for byte.** Do not rename the subsection heading ``### `<escalate>` — the clarification reroute``, or any `## Override …` heading; tests slice sections by them.
- **A review question parks without consulting the ask-vs-assume policy.** A question is by definition a decision the review declined to take (task prompt, *"Every review question parks"*).
- **The run driver is not this branch's.** Write nothing about `devscene-run-driver` for Phases B and C2.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md`

**Work:**

- [ ] **The semi-autonomous fork's `## Mode contract — bindings` table.**
  - Add an `<ask>` row with this value: *Surface each item of the reviewer's `questions` — `` `branch-reviewer.questions` `` or `` `skeptic-reviewer.questions` `` — verbatim to the user in your text output and wait for their answer — the flow resumes in this same session, which is what distinguishes `<ask>` from `<escalate>`. (What the answer is re-dispatched with is the core's `## Review questions — every one parks`, not restated here.)*
  - In its `<park_answer_lookup>` row, replace `so the core's G.0 pending-answer test never holds here` with `so neither the core's G.0 pending-answer test nor its review pending-answer test ever holds here`.
- [ ] **The autonomous fork's `## Mode contract — bindings` table.**
  - Add an `<ask>` row with this value: ***The same clarification reroute, unconditionally.** Stated in the **A review question.** paragraph of the ``### `<escalate>` — the clarification reroute`` subsection below.*
  - At the end of its `<park_answer_lookup>` value, after the existing text, append: *For a review park, the same command takes the string `Review park: <index path>` in place of `'<test_fix_plan_path>'`, `<index path>` being the review index's repo-relative path.*
- [ ] **The autonomous fork's ``### `<escalate>` — the clarification reroute``: the new paragraph.** Insert a paragraph opening `**A review question.**` immediately before `**The Phase G answer lookup.**`. It states:
  - `<ask>` resolves to this same reroute without consulting the ask-vs-assume policy.
  - Headless, the park writes one `question_<n>.md` in the canonical format. It opens with the origin line, spelled as one of the two literals `Phase B review questions` or `Phase C2 review questions`, byte for byte, as the core names them. Then comes the `Review park:` line, then one `## Q<k> — <the item's first line>` section per item, carrying the rest of the item verbatim.
  - The resumed session reaches the core's answer re-dispatch through §1.7's resume point (`Bg` or `C2g` still `[ ]`). No other step reads the answer.
  - The manual / interactive entry point surfaces the items live and writes no file.
- [ ] **The same subsection's **Headless / watcher entry point** bullet.** Where it says a non-Phase-G pair *"is fed back via the planner's resumability branch"*, carve out the two review-question origins by their exact literals: *a pair whose `question_<n>.md` names the origin `Phase B review questions` or `Phase C2 review questions`* is read as **A review question.** states, not through the planner's Override 2(a). Task 6's case (c) asserts both literals inside this subsection, and Task 6 cannot edit this file.
- [ ] **`## Override G` and `## Override I`.**
  - **`Bg` bullet:** it flips after **B.3**'s commit, and the commit `## Review questions — every one parks` makes before a park flips nothing.
  - **`C2g` bullet:** the same, with C2.3.
  - **The `Each `*g` flip fires once its phase reached a **recorded outcome**` paragraph:** add one sentence. An index committed before a review-question park is not that outcome: its entry stays `[ ]`, and resume re-enters the phase.
  - **The `## Override I` bullet `**A review's questions are not an observation.**`:** keep it, but replace *"its sole disposition is the core's `### D.2 Done summary` bullet"* with *"its disposition is the park the core's `## Review questions — every one parks` raises, and Override J's clarification digest records the answered park"*.

**Verification:**

- Run `grep -c "grep -rlF --include='question_\*.md' '<test_fix_plan_path>' <state_dir>/clarifications/<branch>/" plugin/instructions/plan_orchestration_instructions_autonomous.md`. It must print at least `1`, as before.
- Run `grep -n '^| `<ask>` |' plugin/instructions/plan_orchestration_instructions_autonomous.md plugin/instructions/plan_orchestration_instructions_semi_autonomous.md`. Each file must print one row, inside its `## Mode contract — bindings` table.
- Every binding the core's `## Mode contract — bindings this file uses` table declares has one row in each fork. Compare the first-column tokens of the three tables.
- Run `grep -c 'sole disposition is the core' plugin/instructions/plan_orchestration_instructions_autonomous.md`. It must print `0`.
- Run `grep -c 'Phase B review questions' plugin/instructions/plan_orchestration_instructions_autonomous.md` and `grep -c 'Phase C2 review questions' plugin/instructions/plan_orchestration_instructions_autonomous.md`. Each must print at least `1`, and the hits must sit inside ``### `<escalate>` — the clarification reroute`` — the headless bullet's carve-out, the **A review question.** paragraph, or both.
- Run `grep -n 'Phase B review questions\|Phase C2 review questions\|Review park: ' plugin/instructions/plan_orchestration_instructions_autonomous.md`. Every hit must sit in the `<park_answer_lookup>` row, the `**A review question.**` paragraph or the headless bullet's carve-out.
