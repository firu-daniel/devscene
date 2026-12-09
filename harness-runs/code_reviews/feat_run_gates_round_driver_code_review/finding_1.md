### 1. `RunGatesRequest.scratch` is carried but never read, against its own "fields a function-only row needs" docstring

**File:** `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` (`RunGatesRequest`) — "scratch: Path"

`RunGatesRequest`'s docstring says it holds *"`SetupRequest`'s fields a function-only row needs"*, but nothing reads `scratch`. `run_gates_row` and `_act` never use `request.scratch`. The Run gates graph has no dispatch node and opens no session prompt, so it has no scratch directory to put anything in. The field exists only because `host/engine_run.py` → `_run_gates_row` copies `scratch=request.scratch` into it, and the two suites that build the request pass it too (`devscene-flow-host/tests/test_run_gates_run.py` and `devscene-flow-host/tests/test_run_gates_drive.py`, each `scratch=tmp_path / "scratch",`). A field a request carries and no reader reads tells the next maintainer that the row writes into the scratch directory, and the docstring vouches for it.

Found by reading: a `grep -n scratch` over `host/run_gates_run.py` finds only the field declaration.

**Fix:** drop the field and every place that passes it:

1. In `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` → `RunGatesRequest`, delete the line `    scratch: Path`.
2. In `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` → `_run_gates_row`, delete the argument line `            scratch=request.scratch,` from the `RunGatesRequest(...)` call. Leave `EngineRequest.scratch` and the other rows' `scratch=request.scratch` arguments alone, because those rows read it.
3. In `devscene-flow-host/tests/test_run_gates_run.py` and `devscene-flow-host/tests/test_run_gates_drive.py`, delete the `scratch=tmp_path / "scratch",` argument from each `RunGatesRequest(...)` construction.

Then run only the two edited test files, each as one plain foreground command from the repository root:

```
bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_run.py
```

```
bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_drive.py
```

The full suite runs later, in the Run gates phase.
