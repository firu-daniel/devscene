### Task 8 — Bring the supervised loop, its entry file and `plan_review_rounds.md` to the bar

**Goal:** Cut from three short files the notes to maintainers, the reasons behind rules, and the second statement of a rule the same file already gives.

**Depends on:** Task 4. Tasks 3 and 4 already edited these files' token tables and lead-ins; leave those as they are.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case.

**How to edit.** Apply the edits below and no other. Every heading stays byte-identical. Before each cut, run `git grep -n -F -e '<a distinctive part>' -- plugin cli devscene-flow-host docs .claude`, ignoring dated records under `docs/*-research/`. The known copies are under **Targets**; a further plugin copy gets the same edit here too, recorded under **Deviations from plan:**. A file quoting the text as a literal keeps it in both places, recorded the same way. A test that pins it is a `blocker` naming the test.

### Targets

- `plugin/instructions/plan_orchestration_instructions.md`
- `plugin/instructions/task_plan_implementation_instructions.md`
- `plugin/instructions/plan_review_rounds.md`
- `plugin/instructions/probe_route.md`, `plugin/instructions/review_files.md` (one shared sentence each)
- `plugin/instructions/unit_loop_core.md` → `## Layer routing table` (one shared paragraph)

**Work:**

- [ ] **`plan_orchestration_instructions.md`, opening.** Keep the first blockquote: `.claude/context/plugin.md` states that this file opens on one. Cut the second, opening `**What this file is — read this before "fixing" it.**`. In the paragraph opening `Work through items in the order recorded`, cut the clause saying where in the index the section sits and that there is no `## Tasks` section.
- [ ] **`plan_orchestration_instructions.md`, steps 1 to 4.**
  - Replace the `**The table is generic because …**` paragraph with ``Do not dispatch `layer-reviewer`: step 3 is this loop's review, and you perform it in this session.`` `unit_loop_core.md` carries the same paragraph: cut it whole there. That loop does dispatch `layer-reviewer`, so it takes no replacement, and its table already says there is one row per `layers[]` entry.
  - Cut `No agent overhead for two-token edits.`
  - In step 2's cross-layer bullet, cut `— bottom-layer mistakes propagate up and are expensive to unwind`.
  - In step 4, end the last bullet at `pause and wait for their go-ahead.`
- [ ] **`plan_orchestration_instructions.md`, closing sections.**
  - `## Sub-agent prompts`: cut `Without these the agent cannot verify parity.` and the closing paragraph about what the system prompt covers.
  - `## Commit conventions`: replace the paragraph with ``Each item gets its own commit. Take its subject prefix from `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## Substitution table`'s `commit prefix` column, for the class of commit you are making: the branch-name token for new work, `fix` for a fix to existing work. Decide the class from the item, never from the kind of file it touches.`` Keep the fenced form.
  - `## Notes`: cut the `**Sub-agents run in isolated context**` bullet, which `## Sub-agent prompts` already states, and `This keeps the git history clean and makes it easy to revert individual fixes.`
- [ ] **`task_plan_implementation_instructions.md`.** In Phase 1 step 1, cut `, and there is no monolithic `<branch>_task_plan.md``. In Phase 2, end at `and follow it.`
- [ ] **`plan_review_rounds.md`.**
  - `## The verdict`: cut the second paragraph. `## The writer's revision` item 3 tells the writer not to act on those items.
  - `## Who may cite this`: cut `A document outside the plugin cites this file by its repo-relative path and is not a roster member.`, and make the same cut in the two files that share it, `plugin/instructions/probe_route.md` and `plugin/instructions/review_files.md`.

**`plan_review_rounds.md`, sections read against the bar with no cut found.** Each sentence has a reader:

| Section | Who reaches the wrong answer without it |
|---|---|
| `## The round file` | A reviewer that writes no file on `PASS`, skips a round whose file an interrupted run left, or opens another gate's file while it is being written. The round-file check refuses any other line 1, verdict or mode line. |
| `## The Must Fix entry` | A reviewer whose entry has no `**Class:**` or `**Failure:**` line, so the round is refused; a writer that applies a finding as a text replacement because no property was stated. |
| `## Converging mode` | A reviewer in a later round that re-reviews the whole plan, or that has no earlier file and grades against nothing. |
| `## Incidental findings …` | A converging reviewer that fails the round on a point outside its scope; an end-of-branch reviewer that raises a lead it has not checked. |
| `## A rejection recorded under precedence` | A writer facing two findings that cannot both hold; the losing reviewer, which would otherwise re-raise for ever. |
| `## The writer's revision` | A writer that edits a file before reading every finding on it, or writes the revision note first. |

**Verification:**

- Every heading other files cite in these three files resolves: check with `git grep -n -F -e 'plan_review_rounds.md' -- plugin`.
- The supervised loop still says how to pick an item, who implements it, who reviews it, when to stop for the user, and what the commit holds.
- `git grep -n -F -e 'is not a roster member' -e 'The table is generic because' -- plugin` prints nothing.

**Deviations from plan:**

- The Phase 2 sentence cut from `task_plan_implementation_instructions.md` (`That file is the canonical loop … do not duplicate or reinterpret it here.`) had two further plugin copies, `plugin/instructions/code_review_fixes_instructions.md` and `plugin/instructions/user_review_fixes_instructions.md`, both in `## Phase 2 — Fix orchestration`. Each got the same cut; the text after it stays.
- **Assumption:** `plugin/instructions/unit_loop_core.md` → `## The unit loop` step 1 and `## Substitution table` row `A` also say where the readiness section sits and that there is no `## Tasks` section, in their own words. They are not copies of the clause cut here, so they are left alone; cutting them later is a wording edit.
