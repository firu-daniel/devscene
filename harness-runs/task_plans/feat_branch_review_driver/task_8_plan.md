### Task 8 — Remove a review index and findings folder git does not track

**Goal:** Before a reviewer's generating dispatch, remove the review index and its findings folder when git does not track them. `restore-run-copy.sh` leaves `<stateDir>/` alone, so an uncommitted index from a killed or failed drive would otherwise survive into the next drive. There it fails the reviewer's `PASS` check, *"PASS left <index> on disk"*, on rows A1.5 and A2, or is taken for new work on row B. The removal applies to every row with a generator — A1.5, A2 and B — since they share the generator path. A committed index pending a review answer is tracked, so the removal never touches it.

**Depends on:**
- Task 6, for `records/git_tracked.py` → `is_tracked(repo_root, rel) -> bool`, true when git tracks the path or any file under it.
- Task 7, for `host/entry_loop.py` → `review_findings_dir(index)`, the rendered index less `.md` plus `/`.

**Where this task stops.** It adds the removal only. Calling it — once, on a drive whose entry is `StartLoop(GENERATE_NODE)` for a row with a generator, before the walk starts — is Task 13's (`host/loop_run.py`). It never runs for a drive entering at `answer`, `meta_flip` or `pick`. Meta-review files a killed drive left under `<review_plan_review_folder>` are deliberately kept: each records a meta-review that ran, and the next free index continues past it. Say so under *"Deliberately not covered"*. Nothing here runs a shell removal: the removal is in-process (`shutil.rmtree` for the folder, `Path.unlink` for the index).

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/stale_review.py` (new)
- `devscene-flow-host/tests/test_stale_review.py` (new)

**Work:**

- [ ] `host/stale_review.py` → `clear_stale_review(row: LoopRow, *, repo_root: Path, state_dir: str, branch: str, narrate: Callable[[str], None]) -> tuple[str, ...]`:
  - A row with no `generator` removes nothing and returns `()`.
  - Otherwise, with `<index>` the rendered `row.index`: when it is a file and `is_tracked` is false, unlink it.
  - When `review_findings_dir(<index>)` is a directory and `is_tracked` is false for it, remove it whole.
  - Narrate one line per removal, `<row>: removed <path>, which git does not track, before <generator.label>'s dispatch`.
  - Return the removed repo-relative paths, index first.
  - A path git tracks is never touched, nor any path other than these two. A `RecordError` from the git read propagates.
- [ ] Its module docstring states the rule, that it lives in the `host` layer because it writes the run copy, and what it deliberately leaves out: the meta-review files, a tracked index, and choosing when to run it.
- [ ] `tests/test_stale_review.py` opens with the module docstring *"The rule this file exists to enforce"* (`.claude/context/conventions.md` → `## The testing bar`; `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A test file*). It states the removal rule above and what the rule deliberately does not cover: the meta-review files under `<review_plan_review_folder>`. Its cases run under `tmp_path` with a real `git init` repository and a `LoopRow` planted in the test:
  - untracked index and folder both removed, with the narrated lines asserted literally;
  - committed index and folder both kept, with nothing narrated;
  - a committed index with untracked new files in its folder keeps the folder, since git tracks files under it;
  - no index and no folder removes nothing;
  - a row with no generator removes nothing.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_stale_review.py` passes.
- `grep -n "subprocess\|rm -rf" devscene-flow-host/src/devscene_flow_host/host/stale_review.py` finds nothing: the git read is Task 6's, and the removal is in-process.
