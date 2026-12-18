### 1. Delete the leftover scratch file `harness-runs/.task8_section.md`

**Site:** `harness-runs/.task8_section.md` (the whole file)

**Grade:** Should Fix. No agent or program reads the file, so no step gives a wrong result.

**Problem.** The Task 8 commit added this tracked file. Its one line is `Leftover scratch file from Task 8; safe to delete.` It is in the wrong place twice:

- Task 8 is tagged `_(layer: plugin)_` and its one target is `plugin/instructions/unit_loop_core.md`. This file is outside `plugin/`, under the catch-all layer's path (`.claude/context/conventions.md` → `## The layers`).
- A scratch file belongs under `harness-runs/scratch/`, and nothing under that directory is committed (`plugin/instructions/probe_route.md` → `## The route`). This one sits at the root of the run-artifact tree, where it would be merged into `dev`.

Task 8's `**Deviations from plan:**` note records the cause: the permission profile refused both `rm` and `mv` on the file, so its content was replaced instead.

**Fix.** Delete the file; change nothing else.

- [ ] Run `rm harness-runs/.task8_section.md` as one plain command.
- [ ] If that call is refused again, do not empty the file, move it, or delete it by another route such as a script. Report the refusal as the cause: a person then deletes the file before the merge with `git rm harness-runs/.task8_section.md`.

**Verification:**

- `git ls-files --deleted -- harness-runs/.task8_section.md` prints the path before the commit.
