# Story: Planning driver — park questions written once, answered pairs archived across a pause

## Context

The first real local run of script-driven planning on the Python driver (`devscene-planning-driver`, after #495/#496) left three findings, all recorded in the task prompt as established fact. This branch fixes all three.

**Finding 1 — each park question is written twice.** `devscene-flow-host/src/devscene_flow_host/host/run_exits.py` → `_ask` renders every item of a writer's `questions` as `QUESTION_SECTION` = `## Q{k} — {first}\n\n{item}\n\n`: the first line becomes the heading, then the **whole** item, first line included, becomes the body. A writer's items are usually one line, so the heading and the body are the same text. The retired bash pilot's `pd_ask_park` (`cli/templates/scripts/lib/planning-driver-lib.sh`, read at `be16d294`) did the same thing (`"## Q" + … + ($t | split("\n") | .[0]) + "\n\n" + $t`), so the reference behaviour has the same defect. The clarification channel format (`plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format (canonical, single source of truth)`) asks for `## Q<k> — <decision needed>` followed by the question's detail. The writers' return schemas (`plugin/schemas/task-plan-writer.return.json`, `plugin/schemas/ui-tests-plan-writer.return.json`) carry one string per question and no separate title. The fix has two halves. Task 2 tells both writers that an item's **first line** states the decision needed and the lines after it carry the self-contained question. Task 5 renders the first line as the heading and **only the lines after it** as the body, so no text repeats.

**Finding 2 — a pair consumed before a pause is not archived.** The driver's `CorePromptBuilder` (`host/agent_prompts.py`) appends answered pairs to the first writer prompt it builds and records them as `consumed`. `commands/planning_driver.py` → `answer` reports `consumed` only on a hand-off (`0`, `consumed: <i>…`); a clean stop prints only `stopped: <kind>`. The watcher (`cli/templates/scripts/autonomous-watcher.sh` → `planning_driver_run`) archives only the hand-off's set. On a stop it returns `0`, and `classify_run_exit` archives the record's `launch_answered_set` ∪ `resumed_for_index` on any **non-pause** exit, so a driver park, STOP, cap or kill-switch stop has no gap. The **pause arm deliberately archives nothing**, because an engine session's pause may leave an answer unread. When the pair was consumed by a driver that then paused (or self-paused undelivered), no later launch archives it. The next launch re-derives `launch_answered_set` from disk, the next driver consumes nothing, and the pair sits at the top level. The bash pilot set `PD_CONSUMED_SET` only for a hand-off too, so the gap is ported, not new. The fix: the driver reports the pairs it **delivered** (Task 3 defines delivered; Task 4 prints it on a stop as a second stdout line), and the watcher archives them at any clean stop (Task 1).

**Finding 3 — the hand-off's engine session calls itself "Resuming a parked run".** The hand-off prompt (`autonomous-watcher.sh` → `handoff_prompt` = `task_prompt_head` + `task_prompt_tail`) carries no resume or pause clause. Its tail does say *"If a clarification answer is present under `<state_dir>/clarifications/<branch>/`, resume from the park point rather than restarting"*. The session's own narration (*"answer_2 was screened"*) shows it read the top-level `answer_2.md` that finding 2 left behind. So the label comes from finding 2's stranded pair, and fixing finding 2 removes it. Task 1's two-pass watcher case checks this end to end: after a pause that consumed a pair, the hand-off's engine session sees no top-level copy of that pair.

> Assumption: finding 1 is fixed without changing the return wire. `questions` stays an array of strings in both schemas (only its `description` text gains the first-line convention), because a new item shape would break every reader of `` `task-plan-writer.questions` `` / `` `ui-tests-plan-writer.questions` `` and the interactive route, which shows each item to the user verbatim. An item written the old way (one line) renders as a heading with no body: nothing repeats and nothing is lost.
>
> Assumption: finding 3 needs no change to the hand-off prompt. The evidence above traces the label to the stranded pair. A Phase G or prompt-injection-screen pair that legitimately sits at the top level at a hand-off is still the engine session's to read (Override 2(a), G.0), and the prompt's park-resume tail is right for it.
>
> Assumption: the pairs the driver reports on a stop are only those whose writer dispatch the walk took a `Completed` result from. A pair appended to a writer that was undelivered, or whose result the walk did not take, is **not** reported. It stays at the top level, so the next drive's `decide_planning_entry` appends it again, and an answer is never archived unread. A non-pause stop still archives it through `classify_run_exit`, as today.

**The wire between the two halves (stated in full in Task 1 and restated in Task 4).** On exit `3` the driver's stdout is line 1, exactly `stopped: <kind>`. Only when the drive delivered answered pairs does a line 2 follow, exactly `consumed:` then ` <i>` per index. Each line ends with a newline. A stop that delivered nothing stays byte-identical to today's one line, so every existing `stopped: <kind>` assertion and the watcher's existing one-line cases keep holding. The watcher ships first and treats a missing second line as nothing consumed.

**Execution modes.** Local runs and GitHub Actions job runs share the watcher arm Task 1 changes: `spawn_engine`'s launch subshell calls `planning_driver_run` in both modes. Task 1 asserts the archive in a job-mode case as well as a local one, so the recovery covers every mode the failure reaches (`harness-runs/lessons.md` → *"A recovery for an unattended run's failure covers every execution mode"*).

**Out of scope.** The self-adopted copies under `scripts/` (`scripts/autonomous-watcher.sh`, `scripts/python/`) are `init`'s output in this checkout. As in #496, they are re-rendered after merge by a separate chore, not by this branch (see `Manual setup required:`). No conventions document is falsified: `.claude/context/devscene-flow-host.md` and `.claude/context/cli.md` say nothing about the driver's stop line or the park's section layout.

**Top risks:**
- **An answer archived before the writer received it.** That would silently lose the user's ruling. Task 3 counts a pair as consumed only after a `Completed` result for the exact dispatch it was appended to. Task 5 proves end to end that an undelivered writer's stop line reports nothing.
- **A consumed index the watcher turns into a path.** A malformed line could reach `mv`. Task 1 accepts only digits and spaces after `consumed:`, as the hand-off arm already does, and archives nothing otherwise.
- **The halves split mid-branch.** Task 1 makes the watcher accept both the one-line and the two-line stop before Task 4 makes the driver print the second line.

**Manual setup required:**
- After this branch merges, re-render this checkout's self-adopted outer-loop scripts and shipped flow host (`scripts/autonomous-watcher.sh`, `scripts/python/`) from `cli/templates/` and the built package, as #496 did for #495, so this repository's own watcher runs the fix. Depends on Tasks 1, 3, 4 and 5.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`.** That is the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets inside the per-task files, are informational progress markers for the implementer. They are never the iteration source, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/fix_planning_driver_park_handoff/task_<K>_plan.md`. Entries are ordered bottom-up in the configured layer order, with the catch-all layer last.

1. [ ] **Task 1** — Archive the answered pairs a stopped planning driver reports, in the watcher _(layer: cli)_ _(points: 20)_
2. [ ] **Task 2** — Make each writer's question item open with a one-line decision _(layer: plugin)_ _(points: 10)_
3. [ ] **Task 3** — Count an answered pair as consumed only once its writer's result is taken _(layer: devscene-flow-host)_ _(points: 15)_
4. [ ] **Task 4** — Print the delivered pairs on a stop as a second stdout line _(layer: devscene-flow-host)_ _(points: 10)_
5. [ ] **Task 5** — Park each question once, heading then detail, and hold the stop lines end to end _(layer: devscene-flow-host)_ _(points: 15)_
6. [ ] **Task 6** — Document the driver's stop line and the watcher's archive at a stop _(layer: general)_ _(points: 8)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: the three findings it names, *"Each park question is written twice"*, *"An answered pair consumed before a pause is not archived at hand-off"* and *"The engine session after hand-off calls its launch "resuming a parked run""*. The corpus scope is every durable text that states the driver's stdout contract to the watcher, or the form of a park's `## Q<k>` sections and the `questions` items they are rendered from.

**Derivation entry 1 — corpus files stating the driver's stdout wire (command).** Re-run verbatim from the checkout root:

```
git grep -l -e 'stopped: <kind>' -e 'stopped: `' -e '`consumed:`' -e 'consumed: line' -- '*.md' ':!harness-runs/**' ':!examples/**'
```

**Derivation entry 2 — corpus files stating a park section's or a `questions` item's form (command).** Re-run verbatim from the checkout root:

```
git grep -l -e '## Q<k>' -e 'questions` item' -e '`questions` items' -- '*.md' ':!harness-runs/**' ':!examples/**'
```

**Derivation entry 3 — standing tracked artifacts (procedure).** **Artifact:** the top level of `harness-runs/`, listed with `ls harness-runs`. **Traversal:** each standing file in listing order (`lessons.md`, `improvement_suggestions.md`, `README.md`), then each top-level row or rule inside it. **Decision rule:** a row is reached when it is a check id or matrix row keyed on one of this plan's target files. Walked for this plan: no standing file is such a matrix; `lessons.md`'s rules are planning constraints this plan follows, not rows keyed on a target file. This entry reaches no row.

**Closure invariant:** every site that derivation entries 1 and 2 reach appears as a row below, and every row came from one of them. `examples/**` is excluded because its prose is a frozen capture (`.claude/context/conventions.md` → `## Documents of record`); `harness-runs/**` holds run artifacts, not corpus.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `devscene-flow-host/README.md` → `## The command line`, the exit table's `3` row (*"Exactly one line, `stopped: <kind>`"*) and the paragraph after it | — | entry 1, `stopped: <kind>` | `change` | Task 4 |
| 2 | `docs/watcher.md` → the script-driven planning paragraph (*"On the hand-off the watcher archives exactly the answered pairs"*) and its exit table's `3` row | — | entry 1, `stopped: <kind>` | `change` | Task 6 |
| 3 | `docs/flow-graph-walker.md` → **Its answer to the watcher.** (*"`3` with `stopped: <kind>`"*) | — | entry 1, `stopped: <kind>` | `change` | Task 6 |
| 4 | `docs/sandbox-verification.md` → row `AN6` (*"and stopped: `cannot resolve the main checkout`"*) | — | entry 1, `stopped: \`` | `no-change` | prose about `branch-status`'s clone fallback; it names no driver wire |
| 5 | `docs/scene-integration-layer-research/02-flow-host-module-map.md` → the `planning_driver.py` row (*"`consumed:` / `stopped:` contract"*) | — | entry 1, `` `consumed:` `` | `no-change` | a dated research record of the module map as measured; a record of what was true is not edited |
| 6 | `plugin/agents/task-plan-writer.md` → `### Return fields`, the `questions` bullet | — | entry 2, `` `questions` items `` | `change` | Task 2 |
| 7 | `plugin/agents/ui-tests-plan-writer.md` → `### Return fields`, the `questions` bullet | — | entry 2, `` `questions` items `` | `change` | Task 2 |
| 8 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format (canonical, single source of truth)` (*"one `## Q<k> — <decision needed>` section per question"*) and the headless reroute's *"one `## Q<k>` section per concrete decision needed"* | — | entry 2, `## Q<k>` | `no-change` | already requires a decision-needed heading with the detail beneath it; Tasks 2 and 5 make the driver's park meet it rather than change it |
| 9 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → the `<ask>` row and the headless reroute (*"`## Q<k>` section"*) | — | entry 2, `## Q<k>` | `no-change` | the engine-written park of the user-review-fix flow; the driver does not run that flow, and the form it cites is unchanged |
| 10 | `plugin/commands/branch-answer.md` → its opening and step 5 (*"one `## Q<k> — <decision needed>` section per question"*) | — | entry 2, `## Q<k>` | `no-change` | describes the file's sections, whose form is unchanged |
| 11 | `plugin/commands/branch-status.md` (*"`## Q<k>` headings under it"*) | — | entry 2, `## Q<k>` | `no-change` | prints the headings as they are; their form is unchanged |
| 12 | `plugin/instructions/prompt_injection_screen.md` → the manual entry point and the screen-park route (*"its `## Q<k>` sections"*) | — | entry 2, `## Q<k>` | `no-change` | the screen's own park already writes a short heading and its detail beneath it (the task prompt's `question_1.md`) |
| 13 | `cli/templates/state-dir/clarifications/README.md` → its opening (*"its own `## Q<k> — <decision needed>` section"*) | — | entry 2, `## Q<k>` | `no-change` | states the same form the channel format does; unchanged |
| 14 | `docs/scene-integration-layer-research/04-licensing-delivery-constraints.md` (*"`## Open questions` item 1"*) | — | entry 2, `questions` item | `no-change` | an unrelated research document's "open questions" list |
| 15 | `docs/scene-integration-layer-research/reviews/04-licensing-delivery-constraints.md` (*"`## Open questions` item 1"*) | — | entry 2, `questions` item | `no-change` | an unrelated review of that research document |
