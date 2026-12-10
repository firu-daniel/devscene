### Task 2 — Grade a write-then-delete Verification step Must Fix in both plan reviewers

**Goal:** Make `task-plan-reviewer` and `architecture-reviewer` grade, in plan review, a Verification or Work step that plants a file only to delete, empty or neutralise it before the commit as a **Must Fix**. They grade it so even when the plan lists the file as a temporary target. The fix each one names replaces the step with a committed test that holds the violating input as data.

**Depends on:** Task 1, which adds the writer's rule to `plugin/agents/task-plan-writer.md` → `## Process` step 7 (b). That rule says no bullet creates a file only to delete, empty or neutralise it before the commit, whether or not `### Targets` lists it as temporary; that a check only a planted file could prove is proved by a test the task creates, holding the violating input as data; and that a probe under `<state_dir>/scratch/`, run by the probe route, is exempt. This task grades the same rule and does not restate it in the writer.

**The rule source both new bullets cite, and the roster Task 1 has already updated.** Task 1 adds to `plugin/instructions/probe_route.md` → `## The route` the sentence that a probe file never sits in the source tree and that a check only a planted file could prove is proved by a committed test. Task 1 also adds `${CLAUDE_PLUGIN_ROOT}/agents/architecture-reviewer.md` and `${CLAUDE_PLUGIN_ROOT}/agents/task-plan-reviewer.md` (with the writer) to that file's closed `## Who may cite this` roster. So each new bullet here cites `${CLAUDE_PLUGIN_ROOT}/instructions/probe_route.md` → `## The route` as its rule source and for its scratch-probe exemption, and points at the route without restating it. This task edits no roster line, and `probe_route.md` is not one of its targets.

**Owner's decision this task carries out (2026-12-10, done-when #4, option D).** Leftover probes get no new detection check. The convention is enforced by the writer's rule, by this Must Fix in **both** plan reviewers with its own row in each reviewer's `### Must Fix triggers` table, and by Task 3's corpus test.

**Where this task stops.** It edits the two reviewer definitions only. The corpus test that asserts the wording below is **Task 3's**, and its tree-guard registration is **Task 4's**.

**The literals this task writes, which Task 3's test matches byte for byte:**

- check label, in each reviewer: `**No write-then-delete verification.**`
- triggers-table row, in each reviewer: `| **No write-then-delete verification** | Wrong build |`
- rule phrase, in each reviewer's check text: `a probe that proves a check becomes a committed test`

The row's first cell is the bare bold label with nothing else in it. That way the existing Must Fix triggers corpus guard reads the row as covering the bold-labelled check line, and that test needs no edit. The class is `Wrong build` (`plugin/instructions/finding_grades.md` → `### 1. It belongs to one of four classes`): an implementer following the step cannot finish the task unattended.

### Targets

- `plugin/agents/task-plan-reviewer.md` → `### Completeness (Must Fix)` and `### Must Fix triggers`.
- `plugin/agents/architecture-reviewer.md` → the check list under `## What to check (the architecture checks)`, `### Must Fix triggers`, and, under `## Scope boundary (avoid overlap with the sibling reviewers)`, the sentence opening `**Only architecture violations,`.

**Work:**

- [ ] `task-plan-reviewer.md` → `### Completeness (Must Fix)`: add one bullet opening `**No write-then-delete verification.**`.
  - **What it grades:** a per-task file whose `**Verification:**` or `**Work:**` bullet has the implementer create a file only to delete, empty or neutralise it before the commit is a **Must Fix** naming the task file and the bullet. That holds even when `### Targets` lists the file as temporary.
  - **The fix it names:** replace the step with a test the task creates, holding the violating input as data, because a probe that proves a check becomes a committed test.
  - **What is not a finding:** a probe under `<state_dir>/scratch/` run by the probe route.
  - **Its source:** end the bullet with a parenthesised citation of `${CLAUDE_PLUGIN_ROOT}/instructions/probe_route.md` → `## The route`, in the form the forbidden-test-run bullet beside it uses.
  - Place it after the forbidden-test-run bullet.
- [ ] `task-plan-reviewer.md` → `### Must Fix triggers`: add the row `| **No write-then-delete verification** | Wrong build |` beside the other `Wrong build` rows.
- [ ] `architecture-reviewer.md`: add the same check as a bullet in the check list, after **No plan asks for a test run.** It opens `**No write-then-delete verification.**`, applies in plan-review mode, and carries the same grade, fix, rule phrase and scratch-probe exemption as the bullet above. Like every bullet in that list, it ends `(Source: ${CLAUDE_PLUGIN_ROOT}/instructions/probe_route.md → ## The route.)`. Add the row `| **No write-then-delete verification** | Wrong build |` to its `### Must Fix triggers` table, after the forbidden-test-run row.
- [ ] `architecture-reviewer.md` → `## Scope boundary (avoid overlap with the sibling reviewers)`: extend the sentence opening `**Only architecture violations,` so the list of what is Must Fix includes a plan's write-then-delete verification step. Keep its opening words byte-identical, because the Must Fix triggers corpus guard exempts that line by them.

**Verification:**

- `grep -n -F '**No write-then-delete verification' plugin/agents/task-plan-reviewer.md plugin/agents/architecture-reviewer.md` shows, in each file, both the check line and the triggers-table row.
- `grep -c -F 'a probe that proves a check becomes a committed test' plugin/agents/task-plan-reviewer.md plugin/agents/architecture-reviewer.md` reports at least one match in each file.
- `grep -n -F 'probe_route.md' plugin/agents/task-plan-reviewer.md plugin/agents/architecture-reviewer.md` finds the new `## The route` citation in each file, and `grep -n -F -e 'agents/architecture-reviewer.md' -e 'agents/task-plan-reviewer.md' plugin/instructions/probe_route.md` finds both files on the `## Who may cite this` roster that Task 1 updated.
- `grep -n -F '**Only architecture violations,' plugin/agents/architecture-reviewer.md` still finds the scope-boundary sentence, now naming the write-then-delete step.
- Neither reviewer's new text asks for a test run (`plugin/instructions/unit_loop_core.md` → `## The test-run rule`). This task plants no file to prove its own change.
