### 6. The setup functions' docstring names a push a user-review round does not have

**File:** `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` → the module docstring's *"Deliberately not covered"* list — "The ledger commit's push: the planning row's drive-start publish, not this node's."

This is true for the `task` engine only. The `user_review` engine's phase table is empty (`host/phases.py` → `PHASE_TABLES`), so a round has no planning row and no drive-start publish. There the local ledger commit goes out with the next commit call that carries `--push`, such as the observations commit at the drive's end (`host/observations.py` → `Observations._land`, `push=True`). The package README already limits its own sentence to the `task` engine ("on the `task` engine the planning row's drive-start publish pushing it"); the docstring was left behind.

**Fix:** replace the bullet

```
- The ledger commit's push: the planning row's drive-start publish, not this node's. A drive whose
  setup row parks leaves the commit local until a later drive's publish.
```

with

```
- The ledger commit's push, which is not this node's. On the `task` engine it is the planning row's
  drive-start publish, so a drive whose setup row parks leaves the commit local until a later push.
  The `user_review` engine has no planning row: the next commit call with `--push` sends it, the
  drive-end observations commit's among them.
```

The change is to a docstring only, so it needs no new test.
