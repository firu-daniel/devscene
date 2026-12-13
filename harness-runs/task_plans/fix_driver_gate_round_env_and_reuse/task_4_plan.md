### Task 4 — Start the driver's gate round without the flow host's Python environment

**Goal:** The launcher the run driver starts receives none of the flow host's Python variables, and the rest of the driver's environment still reaches it.

**Why.** `hr_flow_host_exec` starts the driver through `uv run` with `PYTHONPATH` naming the main checkout's flow host and `UV_PROJECT_ENVIRONMENT` naming its environment. `run_gates_row` hands the driver's `environ` to the launcher unchanged, so the gates' `devscene-flow-host` tests import the main checkout's package instead of the branch's, and the round can end `fail` for a failure the branch does not have.

**Where this layer stops.** The fix is the one environment the Run gates row passes to its launcher. The launcher, `hr_flow_host_exec` and the commit and push wrappers are unchanged. Which finished verdict is reused belongs to Task 1, in `cli/`, and this task depends on nothing from it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` — the environment given to `RunGatesFunctions`.
- `devscene-flow-host/src/devscene_flow_host/host/gate_round.py` — docstring only.
- `devscene-flow-host/src/devscene_flow_host/host/agent_flags.py` — docstring only.
- `devscene-flow-host/tests/fake_launcher.py` — record the environment each invocation received.
- `devscene-flow-host/tests/test_run_gates_run.py` — the new case.
- `devscene-flow-host/README.md` — the `host` bullet's `host/gate_round.py` clause.

**Work:**

- [ ] `run_gates_run.py` → `run_gates_row`: pass `environ=session_env(request.environ, venv=request.venv)` to `RunGatesFunctions` in place of `request.environ`. `session_env` is already imported. It drops `VIRTUAL_ENV`, `UV_PROJECT_ENVIRONMENT`, `PYTHONPATH`, `PYTHONDONTWRITEBYTECODE` and `PYTHONHOME`, and the `PATH` entries equal to `<venv>/bin`, and keeps everything else, `PD_GATE_POLL_SECS` included. Do not write a second list of names. `read_deadline(request.environ)` stays as it is.
- [ ] Docstrings. In `run_gates_run.py`, say on the `RunGatesFunctions` bullet that it is given that environment, and why: the gates must import the branch's own packages, as they do when an engine session launches the round. In `gate_round.py`, say that the request's `environ` reaches the launcher as given, and that clearing the flow host's variables from it is the row runner's. In `agent_flags.py`, add the Run gates launcher beside the node sessions as a user of `session_env`.
- [ ] `fake_launcher.py`: each invocation writes the environment it received, as one JSON object, to a file beside its argv record, and a typed helper returns the last one as `dict[str, str]`. Add both to the module docstring. The existing argv record and steps stay as they are.
- [ ] `test_run_gates_run.py`: let `_drive` take an environment and a `venv`, defaulting to today's values. Add one case that drives a `pass` with all five variables set, `PATH` led by `<venv>/bin`, and one unrelated variable. Assert that the launcher received none of the five, that its `PATH` is the one without the `<venv>/bin` entry, and that the unrelated variable arrived unchanged. Write the five names as literals, not from `FLOW_HOST_LAUNCH_VARIABLES`, and add the rule to the file's docstring.
- [ ] `README.md`: in the `host/gate_round.py` → `run_gate_round` clause, add that the round is launched without the flow host's Python environment (`host/agent_flags.py` → `session_env`).

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_run.py` passes, and the new case fails with the `run_gates_run.py` change reverted.
- `bash scripts/python-service.sh --package devscene-flow-host lint` and `bash scripts/python-service.sh --package devscene-flow-host typecheck` pass.
- `git grep -n "environ=request.environ" -- devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` prints nothing.
