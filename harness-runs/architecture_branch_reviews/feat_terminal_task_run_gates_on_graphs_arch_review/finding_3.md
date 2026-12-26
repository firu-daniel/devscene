### 3. Keep the seconds override and the never-ending default in one place each

**Sites:**

- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py` → `call_seconds`, *"raw = environ.get(CALL_SECONDS_ENV, "")"*, and `_DECIMAL`.
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` → `_never_ends`.
- `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` → `_never_ends`.

**Problem.** `.claude/context/conventions.md` → `### Where a new responsibility goes` says: *"Before adding a copy of anything, grep for it, and import the owner instead"*. This branch adds copies of two things:

- **The seconds override.** `call_seconds` repeats, line for line, the rule of `host/run_control.py` → `backoff_seconds` and `host/gate_round.py` → `gate_poll_seconds`: a value that is not a run of decimal digits gives the default, and a larger one is capped to it. Each of the three modules also has its own `_DECIMAL` pattern. The new docstring says that it reads its variable as `gate_poll_seconds` does, so the rule is known to be shared, and a change to it now has to be made three times.
- **The default of `call_ends`.** `engine_run.py` and `run_gates_run.py` each define the same `_never_ends`, both added by this branch, although `engine_run.py` already imports from `run_gates_run.py`.

**Fix.**

- [ ] In `host/run_control.py`, add `capped_seconds(environ: Mapping[str, str], name: str, cap: float) -> float`, holding the body `backoff_seconds` has now, with `name` and `cap` in place of its two constants. State the rule once, in that module's docstring.
- [ ] Have `backoff_seconds`, `gate_poll_seconds` and `call_seconds` each return `capped_seconds(…)` with their own variable name and cap. Keep the three functions, their signatures, their constants and their values. `commands` may import `host`, and `gate_round.py` and `terminal_run.py` already import from `run_control.py`.
- [ ] Remove `_DECIMAL` from `gate_round.py` and `terminal_run.py`, and `import re` from `terminal_run.py`, where nothing else uses it. In the docstrings of `gate_round.py` and `terminal_run.py`, point at `capped_seconds` instead of restating the rule.
- [ ] Rename `_never_ends` in `run_gates_run.py` to `never_ends`, import it in `engine_run.py` beside `RunGatesRequest`, and delete the copy there.
- [ ] Add `capped_seconds` to the `host/run_control.py` names, and `never_ends` to the `host/run_gates_run.py` names, in the `host` row of `devscene-flow-host/README.md` → `## The layers`.
- [ ] In `devscene-flow-host/tests/test_run_control.py`, add cases for `capped_seconds`: unset, empty, not decimal, `0`, below the cap, and above it.

**Verification:** `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_control.py`, the file this finding edits.
