### 5. Open the tester dispatch module's docstring with both graphs

**File:** `devscene-flow-host/src/devscene_flow_host/host/test_dispatch.py`, the module docstring, at "The `task_interactive_tests` graph's one dispatch"

**Problem.** The docstring still says that the module holds the dispatch of the `task_interactive_tests` graph. `host/interactive_tests_run.py` now uses it for `user_review_interactive_tests` as well, and `tester_heartbeat` takes a `QaScope` for that reason. The branch updated the same opening in `host/test_round_functions.py` and `host/interactive_tests_run.py`, but not here.

**Fix.** Replace the docstring's first sentence

```
"""The `task_interactive_tests` graph's one dispatch: `TesterPromptBuilder`, its
`AgentPromptBuilder`; `tester_heartbeat`; `clear_leftovers`; and `TesterExecutor`, a
`graphscene.Executor` over an inner one that keeps what a tester returned as its test's result.
```

with

```
"""The one dispatch of the interactive tests' graph, a task run's or a user-review round's:
`TesterPromptBuilder`, its `AgentPromptBuilder`; `tester_heartbeat`, whose tag is the `QaScope`'s;
`clear_leftovers`; and `TesterExecutor`, a `graphscene.Executor` over an inner one that keeps what a
tester returned as its test's result.
```

Change no code.

**Verification:** `grep -n "task_interactive_tests" devscene-flow-host/src/devscene_flow_host/host/test_dispatch.py` finds nothing.
