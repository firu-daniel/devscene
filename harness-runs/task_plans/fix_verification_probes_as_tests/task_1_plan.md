### Task 1 — Steer plan Verification to a committed test and keep probes out of the source tree

**Goal:** Make the plan writer stop asking a task to prove a check with files it would then have to delete, and make the probe route say that a probe file never goes into the source tree. In both places, a check worth probing is proved by a committed test that holds the violating input as data.

**Why, in brief.** An unattended run cannot run `rm` or `git clean`, so a Verification step that writes probes into `src/`, runs a check and deletes them parks the run, and it parks again on a remote resume. A committed test needs no deleting, runs in the test gate on every later run, and is the probe's caller. The owner decided this on 2026-12-10. No sanctioned delete is added, and neutralising a probe in place is not a pattern.

**Where this task stops.** This task changes the writing side only. **Task 2** makes the two plan reviewers grade a write-then-delete step as a Must Fix. **Task 3** adds the skeleton line and the corpus test that asserts this task's wording. **Task 4** registers that test. This task edits no reviewer, no `cli/` file and no `devscene.config.json`.

**The shared literal this task writes, which Task 3's test matches byte for byte:** `a probe that proves a check becomes a committed test`. It is lower-case and must appear exactly as written, so place it after a lead-in rather than at the start of a sentence.

### Targets

- `plugin/agents/task-plan-writer.md` → `## Process`, step 7 (b), the `**Work:**` / `**Verification:**` bullet.
- `plugin/instructions/probe_route.md` → `## The route` and `## Who may cite this`.

**Work:**

- [ ] `task-plan-writer.md`: extend the step 7 (b) bullet that opens ``- **`**Work:**`** and **`**Verification:**`** bullet lists, neither asking for a test run…`` with one rule:
  - No bullet has the implementer create a file only to delete, empty or neutralise it before the commit, whether or not `### Targets` lists the file as temporary.
  - A check that only a file planted in the tree could prove (a lint ban, a type-check rule) is proved instead by a test the task creates. That test holds the violating input as data, asserts the check fires on it, and asserts the allowed cases pass. State the rule as one sentence carrying the literal above, for example: "…: a probe that proves a check becomes a committed test…".
  - A probe under `<state_dir>/scratch/`, run by the probe route, is not such a step. Cite the route by pointer as `${CLAUDE_PLUGIN_ROOT}/instructions/probe_route.md` → `## The route`, never restating it (`probe_route.md` → `## Who may cite this`: "A citer **points and never restates**").
  - Add only the words this behaviour needs (`.claude/context/plugin.md` → `## Writing agent prose`, "An agent's growth is paid for by behaviour").
- [ ] `task-plan-writer.md`: the new sentence carries **no grading phrase**: no "Must Fix", whether bolded, after "is a", or after `:`, `—`, `→` or `(`. The Must Fix triggers corpus guard audits every agent definition and would report the line as an uncovered grade. Grading belongs to Task 2's reviewers.
- [ ] `probe_route.md`: add one sentence to `## The route`, after its opening paragraph. It says a probe file never sits in the source tree, only under `<state_dir>/scratch/`, and that a check only a planted file could prove is proved by a committed test holding the violating input as data, because a probe that proves a check becomes a committed test.
  - Keep the existing headings byte-identical. Five agents cite `## The route`, `## A reviewer's probe` and `## A confirmation you did not execute`.
- [ ] `probe_route.md` → `## Who may cite this`: add three citers to the roster, keeping its alphabetical order — `${CLAUDE_PLUGIN_ROOT}/agents/architecture-reviewer.md`, `${CLAUDE_PLUGIN_ROOT}/agents/task-plan-reviewer.md` and `${CLAUDE_PLUGIN_ROOT}/agents/task-plan-writer.md`. The roster is closed ("A new citer joins this list"), and this branch makes each of the three point at `## The route`: the writer through this task's sentence above, the two reviewers through **Task 2**'s new bullets. Leave the roster's closing paragraph unchanged.
  - **The interface Task 2 relies on:** after this task, the citation `${CLAUDE_PLUGIN_ROOT}/instructions/probe_route.md` → `## The route` is permitted from `task-plan-reviewer.md` and `architecture-reviewer.md`. Task 2 adds those two citations, and this task adds the roster lines for them ahead of time, so the roster and the citers agree once Task 2 lands.

**Verification:**

- `grep -c -F 'a probe that proves a check becomes a committed test' plugin/agents/task-plan-writer.md plugin/instructions/probe_route.md` reports at least one match in each file. The writer's match sits inside `## Process` and the probe route's inside `## The route`.
- `grep -n -E 'Must Fix' plugin/agents/task-plan-writer.md` shows no new line beyond those present before this task: the writer's new sentence grades nothing.
- `grep -n -E '^## ' plugin/instructions/probe_route.md` lists the same headings, in the same order, as before this task.
- `grep -n -F 'probe_route.md' plugin/agents/task-plan-writer.md` finds the new citation, and `grep -n -F -e 'agents/architecture-reviewer.md' -e 'agents/task-plan-reviewer.md' -e 'agents/task-plan-writer.md' plugin/instructions/probe_route.md` finds all three roster lines inside `## Who may cite this`.
- This task plants no file to prove its own change. The checks above read the two edited files only.
