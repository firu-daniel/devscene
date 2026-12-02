### Task 9 — Read the commit return block and add the push callable in the flow host

**Goal:** Give the flow host the two side effects the new nodes are built from:
- a commit call that passes `--flip`, can leave the push to a following node, and reads the wrapper's whole return block instead of its exit alone;
- a push call that runs the main checkout's `push-branch.sh --hold-workflows` and classifies the outcome as `pushed`, `failed`, `held`, `gone` or `refused`.

**Depends on:** Task 1 and Task 2.
- **Task 1's** front-end return block carries:
  - `commit_sha:`, `subject:`, `files_committed:`, `plan_flipped:`, `ledger_flipped:` and `pushed:` lines, plus `error: <line>` on a non-zero exit;
  - exits 0 (committed), 3 (nothing to commit), 4 (ref lock, no commit made), and 1 / 2 / 5 for the rest;
  - `ledger_flipped:` as `- [x] <id>. …`, `already-[x]: <line> — not flipped by this call`, or `none`.
- **Task 2's** push-branch.sh prints, under `--hold-workflows`:
  - `push-branch.sh: holding the push: …`, then `push-branch.sh: held workflow path: <path>` per path;
  - the send refusal `push-branch.sh: refusing to push: <reason naming "commits to send">`;
  - and the existing `no longer has`, `push failed for …`, `— nothing to push` and other `refusing to push` lines.

**Where this layer stops.** This task decides no outcome a node routes on. Mapping a result to `committed`, `landed_wrong`, `pushed`, `push_held`, `branch_gone` or a `Failed` is **Task 11's** (`host/planning_functions.py`), and the drive start that publishes is **Task 10's**.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/push_points.py` (new)
- `devscene-flow-host/tests/test_commit_points.py`
- `devscene-flow-host/tests/test_push_points.py` (new)

**Work:**

- [ ] `commit_points.py`: add a frozen `CommitResult` with these fields, read from the return block's lines by their prefixes and order-insensitive:
  - `committed: bool` (exit 0 `True`, exit 3 `False`);
  - `commit_sha: str | None`, `subject: str | None`, `files_committed: int | None`, `plan_flipped: str | None`, `ledger_flipped: str | None`, `pushed: str | None`.

  `commit_artifact(wrapper, worktree, kind, *, round_number=None, entry=None, flip=None, push=True) -> CommitResult`:
  - `--flip <id>` is appended when `flip` is given, and `--push` only when `push` is true;
  - exit 4 raises the new `CommitRefLockError(CommitPointError)`;
  - every other exit keeps today's `CommitPointError` message;
  - cancellation keeps killing the child.

  The existing callers (`host/observations.py`, `host/run_exits.py`, `host/planning_functions.py` → `commit_round`) keep working unedited through the defaults. They ignore the return value and catch `CommitPointError`.
- [ ] `commit_points.py`: add `landed_wrong_reason(result: CommitResult, *, flip: str | None) -> str | None`. It returns `None` for an exit-3 result or a landing as expected. Otherwise it returns one line, always opening `commit_sha: <sha or "not reported">`, then the cause:
  - `files_committed` 0 or missing;
  - with `flip`, a `ledger_flipped:` that is neither `- [x] <flip>.…` nor `already-[x]: …`;
  - a missing `commit_sha:`.

  The module docstring's rule names `flip_ledger_entry` as the file half of the flip-**alone** form only, the ride-on flip being the wrapper's.
- [ ] `push_points.py` (new, `host` layer), with a docstring stating its rule and what it leaves out:
  - `PUSH_SCRIPT: Final = "push-branch.sh"`, `HOLD_FLAG: Final = "--hold-workflows"`, and `push_script_path(main_repo)` → `<main_repo>/<scriptsDir>/push-branch.sh` through `read_config`, the one place it is resolved.
  - A frozen `PushResult(kind: Literal["pushed", "failed", "held", "gone", "refused"], held_paths: tuple[str, ...], line: str)`.
  - `PushPointError(CommitPointError)`.
  - `async push_branch(script, worktree) -> PushResult` runs `bash <script> --hold-workflows <worktree>` as one fixed argv with no shell, its cwd the worktree, stdin from `DEVNULL`, and stdout and stderr captured. Cancellation is handled as `commit_artifact` handles it.
  - Classification of stdout, in this precedence: a `holding the push` line is `held`, with every `held workflow path:` value; a `refusing to push: ` line naming `commits to send` is `refused`; `no longer has` is `gone`; any other `refusing to push`, `— nothing to push`, `push failed for …`, or a non-zero exit, is `failed`; else `pushed`. `line` is the deciding line.
  - The docstring declares this a mirror of `commit-on-branch.sh` → `fe_push`, with push-branch.sh's header owning the line shapes.
- [ ] `test_commit_points.py`: extend, against a fake wrapper planted under `tmp_path` as the suite already does. Cover:
  - the argv with `--flip P1` and without `--push`;
  - a parsed return block;
  - exit 4 raising `CommitRefLockError`;
  - `landed_wrong_reason` for each cause and for a clean landing.

  Every expected value is a literal written from the rules.
- [ ] `test_push_points.py` (new): its docstring opens "The rule this file exists to enforce". Using fake `push-branch.sh` scripts planted under `tmp_path`, each printing one recorded line shape, assert:
  - the argv carries `--hold-workflows` first;
  - each of the five kinds;
  - `held_paths` for two held paths;
  - `refusing to push: <main>/.git/config names no URL for remote 'origin' …` is `failed`, not `refused`. That is the story index's third `Top risks:` entry, a run with no reachable remote that must not park.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_commit_points.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_push_points.py` pass.
- `grep -n '"git"' devscene-flow-host/src/devscene_flow_host/host/push_points.py` finds nothing: the push runs only through the main checkout's script.
