### 1. Remove the scratch file committed at the root of `harness-runs/`

**Site:** `harness-runs/tmp_task3_edit.pl` (the whole file).

**Grade:** Should Fix. Nothing reads the file, so no step fails because of it.

**Problem:** Task 3's commit (`chore: Task 3 — Cut the shared token-row and roster sentences in every`) added this file. Its only line is `# Unused scratch file from Task 3; safe to delete.`. It is not among Task 3's `### Targets`, and no tracked file names it.

It breaks two placement rules:

- `plugin/instructions/probe_route.md` → `## The route`: a throwaway script sits only under `<state_dir>/scratch/`, here `harness-runs/scratch/`, and *"nothing under `<state_dir>/scratch/` is committed"*. This one sits one level above that git-ignored directory, so the commit step picked it up as a work file.
- `.claude/context/conventions.md` → `### Where a new responsibility goes`: no row gives a one-off edit script a home at the root of the run-artifact tree.

**Fix:**

- [ ] Delete `harness-runs/tmp_task3_edit.pl`. Add no replacement and no ignore entry.

**Verification:**

- `git ls-files --deleted -- harness-runs/tmp_task3_edit.pl` prints the path before the commit.
- `git grep -n tmp_task3_edit -- plugin cli docs scripts devscene-flow-host` prints nothing.
