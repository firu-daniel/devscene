### 1. The flow host's README and `host/phases.py` still say the setup rows run before the ledger is read and before the gate

**File:** `devscene-flow-host/README.md` (`**The phase table.**` paragraph) — "which run before the ledger is read and before the gate"; and `devscene-flow-host/src/devscene_flow_host/host/phases.py` (module docstring, the `SETUP_TABLES` bullet) — "runs on every launch before the ledger is read"

This branch moved the graph-change gate ahead of the setup rows whenever the flow-progress ledger already exists (`devscene-flow-host/src/devscene_flow_host/host/engine_run.py` → `run_engine`, `gated = ledger_path(worktree, state_dir, branch).is_file()`, then `_gate(...)` before the `for phase in request.setup:` loop). On a resume the drive therefore reads the ledger (the gate's `check_graphs` reads its `- graph-hash:` line) and may park on a graph change before any setup row runs.

Two statements of the old order survive outside the diff's hunks:

- `devscene-flow-host/README.md` → the **The phase table.** paragraph says `SETUP_TABLES` holds each engine's setup rows, *"which run before the ledger is read and before the gate"*. The same README's **The graph-change gate.** paragraph, which this branch did update, now says the gate runs *"before the setup rows when the flow-progress ledger exists"*. The two paragraphs contradict each other.
- `devscene-flow-host/src/devscene_flow_host/host/phases.py` → the module docstring's `SETUP_TABLES` bullet says a setup row *"runs on every launch before the ledger is read"*.

The reader who gets this wrong is whoever adds the next engine's setup row: the user-review and docs engines' rows, which the task prompt names as later work. Going by these two sentences, they would expect a setup row to run before any ledger read or gate on every drive. On a resume it does not. A row that relies on running first, for example to write something the gate reads, would be built on an order the drive no longer has. This is a description falsified by the change, so it is a Should Fix (`finding_grades.md` → `## Calibration`, first row).

**Fix:** reword both sentences to the order `run_engine` now has.

In `devscene-flow-host/README.md` → **The phase table.**, replace

```
which run before the ledger is read and before the gate;
```

with

```
which run on every launch: after the graph-change gate when the flow-progress ledger exists, and before it on a fresh drive, whose setup row's `write_ledger` creates the ledger;
```

In `devscene-flow-host/src/devscene_flow_host/host/phases.py`, in the module docstring's `SETUP_TABLES` bullet, replace

```
  ledger entry, runs on every launch before the ledger is read, and its graph file follows the
  same `<flows>/<flow>.graph.json` rule.
```

with

```
  ledger entry, runs on every launch — after the graph-change gate when the ledger exists, before
  it on a fresh drive, whose setup row creates the ledger — and its graph file follows the same
  `<flows>/<flow>.graph.json` rule.
```

Keep each docstring line within the package's 100-character `ruff` line length. No behaviour changes and no test file is edited.
