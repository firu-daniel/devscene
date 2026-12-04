### 1. `SetupFunctions` defaults `main_repo` to the run copy, against the screen functions' own "never the run copy" rule

**File:** `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` (`SetupFunctions.__init__`) — "main_repo: Path | None = None"

`SetupFunctions.__init__` takes `main_repo: Path | None = None` and builds its `ScreenFunctions` with `main_repo=repo_root if main_repo is None else main_repo`. The module docstring repeats that default: "`main_repo` (`repo_root` when `None`)". So a caller that omits `main_repo` runs `prompt-injection-screen.sh` and `commit-on-branch.sh` from the worktree it was given, which in a run is the run copy. That contradicts the rule this branch states in `host/screen_functions.py`: "The screen script and the commit wrapper come from the main checkout, never the run copy." It also contradicts `.claude/context/devscene-flow-host.md` → `## Errors`: a function table's "scripts and trusted paths come from the main checkout, never the run copy". The script's own header gives the reason: "a run copy's scripts are writable from inside the sandbox it screens for."

The only production caller, `host/setup_run.py` → `run_setup`, passes `main_repo=request.main_repo`, so no run takes the fallback today. The default was a transitional device: the architecture round accepted it "so `host/setup_run.py` keeps type-checking until Task 7". Task 7 has landed, and the default is still there, now asserted as contract by `tests/test_setup_functions.py` → `test_with_no_main_repo_the_screen_runs_the_repo_roots_script`.

**Fix:** make `main_repo` a required keyword argument, so no call can silently fall back to the run copy.

In `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py`:

```python
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        engine: str = "task",
        screen_state: ScreenState | None = None,
    ) -> None:
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._screen = ScreenFunctions(
            repo_root=repo_root,
            main_repo=main_repo,
            state_dir=state_dir,
            branch=branch,
            engine=engine,
            state=ScreenState() if screen_state is None else screen_state,
        )
```

In the same file's module docstring, replace "`main_repo` (`repo_root` when `None`)" with "`main_repo`, the main checkout".

In `devscene-flow-host/tests/test_setup_functions.py`:

- Change `_host` to `return SetupFunctions(repo_root=root, main_repo=root, state_dir="state", branch="feat_x")`. Every case that uses `_host` plants one fake checkout, which serves as both roots.
- Delete `test_with_no_main_repo_the_screen_runs_the_repo_roots_script`: the behaviour it asserts no longer exists. `test_the_given_main_repo_engine_and_screen_state_reach_the_screen` already covers the given main checkout's script being run, and needs no change.
- In the module docstring, replace "— over `repo_root` as the main checkout when none is given —" with "— over the `main_repo` it is given —".

`host/setup_run.py` already passes `main_repo=request.main_repo` and needs no change. This fix edits one test file, `tests/test_setup_functions.py`, so that is the test file it runs, together with the tree guards its change selects.
