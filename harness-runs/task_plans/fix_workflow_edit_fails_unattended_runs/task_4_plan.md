### Task 4 — Park the autonomous run on a workflow park point with the exact change

**Goal:** When a workflow park point's blocker reaches the autonomous flow's `<escalate>`, park the run with a self-contained question file that carries the exact workflow change and the hand route for both execution modes, so the owner can apply and push it cold and the resumed run re-checks it on the branch tip.

**Depends on:** Task 1, which makes `layer-implementer` return, for a unit whose detail file carries a `### Workflow change (applied by hand)` section and whose stated change is not at `HEAD`, an `outcome` of `blocker` whose `` `layer-implementer.blocker` `` line is exactly `workflow park point: <detail file> → ### Workflow change (applied by hand) is not on the branch tip` — `<detail file>` the repo-relative per-task file path — and `implemented`, changing no file, once the change is there (`${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **A workflow park point, in every mode.**). This task recognises that prefix and cites that paragraph; it restates neither the comparison nor the outcomes.

**Source:** `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Mode contract — bindings` → `` ### `<escalate>` — the clarification reroute ``.

**What already carries the rest, unchanged.** `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The unit loop` step 3 already routes an implementer `blocker` to `<escalate>` and leaves the readiness entry `[ ]`, so a resumed run's step 1 picks the same park point again. The clarification file format, the index rule and the consume-then-archive contract stay owned by `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format (canonical, single source of truth)`. The local resume's copy sync (`spawn_engine` → `hr_run_copy_check_var`, whose sync-in heals a clone strictly behind the main checkout) and the job resume's fast-forward from `origin` are scripts this task does not touch; the story index's `## Context` records the assumption.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md` — one new paragraph inside `` ### `<escalate>` — the clarification reroute ``.

**Work:**

- [ ] After the two entry-point bullets of `` ### `<escalate>` — the clarification reroute `` and before **The Phase G answer lookup.**, add a paragraph labelled **`**A workflow park point.**`**: a `` `layer-implementer.blocker` `` that opens `workflow park point: ` (`${CLAUDE_PLUGIN_ROOT}/agents/layer-implementer.md` → **A workflow park point, in every mode.**) always parks — the ask-vs-assume policy is not consulted, because only a person can push a workflow change.
- [ ] In that paragraph, the headless question file's content, in the canonical format: its origin line names `layer-implementer` and the per-task file; then the per-task file's `### Workflow change (applied by hand)` section copied verbatim, read from the path the blocker names; then one `## Q1 — Is this workflow change committed and pushed on <branch>?` section.
- [ ] In that `## Q1` section's required text, the hand route for both execution modes, as an action and never as an answer channel: **in a local run**, commit the change on `<branch>` in the main checkout — in the run's own working copy when that copy is a linked worktree — and push it by hand; **in a GitHub Actions job**, commit it on `<branch>` in any checkout and push it by hand; then answer. The route names no command inline: per `harness-runs/lessons.md` → `## Adopter-facing documentation` (*"Every command an adopter is meant to run sits in a fenced block, one command per line"*), any command the question names sits in its own fenced block, one per line. State that answering decides nothing by itself: the resumed run brings its working copy up to the branch and re-runs the park point, which re-checks the change on the branch tip and parks again if it is not there.
- [ ] One sentence for the manual / interactive entry point: it surfaces the same section and route live, writing no file, exactly as that bullet already states for every blocker.

**Verification:**

- `grep -rn 'workflow park point: ' plugin` prints hits only in `plugin/agents/layer-implementer.md` and `plugin/instructions/plan_orchestration_instructions_autonomous.md`, and the prefix is byte-identical in both.
- `grep -n 'Workflow change (applied by hand)' plugin/instructions/plan_orchestration_instructions_autonomous.md` prints the heading spelled byte-for-byte as in `plugin/agents/layer-implementer.md`.
- `grep -n 'heals a clone strictly behind' cli/templates/scripts/lib/harness-run-lib.sh` resolves the local-resume fact the `## Q1` route relies on, and `grep -n 'hr_run_fast_forward_var' cli/templates/scripts/remote-run.sh` resolves the job-resume one — read both before writing the route, and write no route either does not support.
- The new paragraph names no answer channel (no `answer_<n>.md`, no command, no comment syntax), per the clarification-channel section's *"names no answer channel"* rule, and names no adopter's branch, directory or command as a literal.
- `plugin/instructions/plan_orchestration_instructions_core.md` and `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md` are unchanged (`git diff --stat` lists neither): the addition is headless-mode behaviour and stays in this fork (`${CLAUDE_PLUGIN_ROOT}/instructions/mode_contract.md` rule (3)).
