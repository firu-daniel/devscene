### Task 10 — Add the drive start: publish, then restore the run copy

**Goal:** Give every planning drive its decided opening, before the walk is entered:
1. Publish: a landed but unpushed commit is pushed first, through the same push callable the push nodes use.
2. Restore: unless the saved walk sits at an answered function-node park, an uncommitted run copy is restored to its last commit. A restore that changed anything tells the caller to discard the saved walk, so the entry is rebuilt from the ledger.

**Depends on:** Task 3 and Task 9.
- **Task 3's** `restore-run-copy.sh <run-copy-dir>`, the main checkout's copy:
  - prints exactly one stdout line, `restored: none`, `restored: <t> tracked, <u> untracked` or `restored: not a run copy`, and exits 0;
  - exits 1 with a `restore-run-copy.sh: refusing to restore: …` line, or 3 with `restore-run-copy.sh: restore failed: …`.
- **Task 9's** `push_points.push_branch(script, worktree) -> PushResult` (kinds `pushed`, `failed`, `held`, `gone`, `refused`), `push_script_path(main_repo)` and `PushPointError(CommitPointError)`.

**Where this layer stops.** This module does not read the walk. Whether the saved walk is at an answered function-node park is decided by **Task 11** (`host/planning_entry.py`), which passes it in as `keep_walk`. Task 11 also calls this from `host/planning_run.py`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/drive_start.py` (new)
- `devscene-flow-host/tests/test_drive_start.py` (new)

**Work:**

- [ ] `drive_start.py`: its docstring states the rule and what it leaves out (the pin and rebuild-from-ledger rule, which belongs to the Driver-shape item, and a non-run-copy target).
  - `RESTORE_SCRIPT: Final = "restore-run-copy.sh"` and `restore_script_path(main_repo)` → `<main_repo>/<scriptsDir>/restore-run-copy.sh` through `read_config`.
  - `RestoreError(CommitPointError)`, so the planning driver's existing `failure` mapping reports it as a fault without an edit.
  - A frozen `RestoreResult(changed: bool, line: str)`.
- [ ] `async restore_run_copy(script, worktree) -> RestoreResult` runs `bash <script> <worktree>` as one fixed argv with no shell, cwd the worktree, stdin `DEVNULL`, output captured, and the child killed on cancellation.
  - `restored: none` and `restored: not a run copy` are `changed=False`.
  - `restored: <t> tracked, <u> untracked` is `changed=True`.
  - Any other exit or stdout raises `RestoreError` naming the exit and the script's last `restore-run-copy.sh: ` line.
- [ ] `async prepare_drive(*, push_script, restore_script, worktree, keep_walk, narrate, observations) -> DriveStart` (a frozen `DriveStart(discard_walk: bool)`). It publishes first through `push_branch`:
  - `pushed` narrates `publish: pushed`;
  - `failed` narrates the line and adds an observation in `host/observations.py`'s vocabulary;
  - `held` narrates `publish: push held — <paths>` and continues, because the walk's own push node parks on it;
  - `gone` raises `PushPointError` naming the deleted branch, because a run must not keep working on a branch its remote deleted;
  - `refused` raises `PushPointError` with the line.

  Then, when `keep_walk` is false, it restores. A `changed` restore narrates its line and returns `discard_walk=True`. Anything else returns `False`. When `keep_walk` is true it narrates `restore: kept for an answered function-node park` and skips the restore.
- [ ] `test_drive_start.py`: its docstring opens "The rule this file exists to enforce". Using fake `push-branch.sh` and `restore-run-copy.sh` planted under `tmp_path`, each recording its argv to a file, assert:
  - the publish runs before the restore;
  - `keep_walk=True` never runs the restore script;
  - each of the three restore lines maps as stated, and exits 1 and 3 raise `RestoreError`;
  - `gone` and `refused` raise `PushPointError` before any restore;
  - `held` continues to the restore.

  Expected values are literals written from the rules. Async code runs through `asyncio.run(…)` inside synchronous tests.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_drive_start.py` passes.
- `grep -n '"git"\|"rm"' devscene-flow-host/src/devscene_flow_host/host/drive_start.py` finds nothing. The flow host never runs git or a removal against the run copy itself, which is the story index's second `Top risks:` entry.

**Deviations from plan:**
- `failed` narrates `publish: <line>` (prefixed like the other publish lines); its observation is category `silent-failure`, problem `The drive start could not publish a landed commit`. The plan named neither the prefix nor the category.
- `gone` raises `publish: the remote deleted this run's branch: <line>`: the branch is named through `push-branch.sh`'s own line, since `prepare_drive` takes no branch argument.
- `RestoreError`'s last `restore-run-copy.sh: ` line is read from stdout and stderr together; the script's header puts its refusal and failure lines on stderr.
