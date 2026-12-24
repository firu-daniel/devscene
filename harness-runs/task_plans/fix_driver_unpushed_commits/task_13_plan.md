### Task 13 — Copy the changed wrappers, library and watcher into `scripts/`

**Goal:** this repository's own runs use the changed scripts, whose copies under `scripts/` are byte-for-byte the shipped templates.

**Depends on:** Tasks 1, 2 and 3, which changed the four templates below. The Python packages need no copy: `scripts/python/` links to them.

### Targets

- `scripts/push-branch.sh`
- `scripts/commit-on-branch.sh`
- `scripts/autonomous-watcher.sh`
- `scripts/lib/harness-run-lib.sh`

**Work:**

- [ ] Bring each target to the bytes of its template under `cli/templates/scripts/`, keeping its executable bit. Change no other file under `scripts/`: `test.sh` and `typecheck.sh` differ from their templates on purpose.

**Verification:**

- `diff -r cli/templates/scripts scripts` reports no difference in any of the four files or in any other file both trees share, except `test.sh` and `typecheck.sh`.
- `git diff --summary` shows no mode change.
