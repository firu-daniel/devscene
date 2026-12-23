### 1. The round's `git` link directory makes gate 13c fail where `jq` is not beside `dirname`

**File:** `docs-retrieval-service/tests/test_launcher_e2e.py` (`_launcher_path`) — "str(Path(_required("git")).parent)"
**Class:** Wrong behaviour
**Failure:** If a Run gates round runs gate 13c on a Mac whose `git` is Apple's shim and whose first `jq` on `PATH` is Homebrew's, then `test_the_launcher_exits_3_when_the_python_backend_cannot_reach_its_store` fails with `dirname: command not found`, and the round fails.

`_launcher_path` builds the launcher's `PATH` from three directories: the venv's `bin`, the directory of `git` and the directory of `jq`. Before this branch the directory of `git` on such a Mac was `/usr/bin`, which also supplied `dirname`. `scripts/run-gates.sh` now calls `gg_use_real_git`, so `git` resolves to a directory holding only the `git` link. With `jq` in `/opt/homebrew/bin`, `/usr/bin` is no longer on the launcher's `PATH`. The launcher, `docs-search-server.sh`, calls `dirname` on its `script_dir=` line, before `hr_path_with_fallbacks` adds the usual directories, so it exits `1` instead of `3`.

The case carries no `container` marker, so it runs in gate 13c in every round. The `container`-marked case in the same file, gate 13d, uses the same `PATH`.

**Executed probe.** On this Mac, a scratch probe run through `scripts/scratch-run.sh` sourced `scripts/lib/gate-git-lib.sh`, called `gg_use_real_git`, and ran `bash scripts/python-service.sh test tests/test_launcher_e2e.py` twice:

| `PATH` | Result |
|---|---|
| The session's own | exit 0: 1 passed, 1 skipped |
| The one `gg_use_real_git` leaves | exit 1: 1 failed, 1 skipped; `line 60: dirname: command not found`, then `assert 1 == 3` |

**Fix:** name the directory the launcher needs instead of getting it by accident from `git`'s. In `_launcher_path`, add `dirname` as a fourth entry and update the docstring:

```python
def _launcher_path() -> str:
    """The venv's `bin`, where the console script lives, then the directories of `git`, `jq` and
    `dirname`, which the launcher calls before it settles its own `PATH`."""
    directories: list[str] = []
    for directory in (
        str(Path(sys.executable).parent),
        str(Path(_required("git")).parent),
        str(Path(_required("jq")).parent),
        str(Path(_required("dirname")).parent),
    ):
```

The rest of the function stays as it is. In the module docstring, change "need `bash`, `git` and `jq` on this process's `PATH`" to "need `bash`, `git`, `jq` and `dirname` on this process's `PATH`".

Do not change `scripts/lib/gate-git-lib.sh` or the launcher: the link directory must hold only `git`.

The file's own run, `bash scripts/python-service.sh test tests/test_launcher_e2e.py`, passes before and after this fix, because it does not go through `gg_use_real_git`. The Run gates phase's 13c shows the fix working.
