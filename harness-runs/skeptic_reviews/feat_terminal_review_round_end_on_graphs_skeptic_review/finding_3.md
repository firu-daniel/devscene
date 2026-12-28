### 3. A test-support docstring still lists `put-back` as a verb of `run-summary.sh`

**File:** `devscene-flow-host/tests/review_complete_drive_run.py` (module docstring) — "the `write`, `put-back` and `report` verbs, and the launch through the flow host's environment"

**Problem.** The docstring lists what its fake `run-summary.sh` leaves out of the real script, and names the `put-back` verb among it, held by `devscene-run-report/tests/test_review_round_command.py`. This branch removed that verb, so the real script has none and that suite no longer covers one. The task prompt asks that *"nothing in the repository still offers or describes one"*. The branch did not touch this file.

**Fix.** Replace

```
- the `write`, `put-back` and `report` verbs, and the launch through the flow host's environment.
```

with

```
- the `write` and `report` verbs, and the launch through the flow host's environment.
```

No code changes.

**Verification:** ``git grep -n '`put-back`' -- devscene-flow-host`` prints nothing.
