### 2. `task_setup.graph.json`'s description still says the driver walks it "before the ledger is read"

**File:** `cli/templates/scripts/flows/task_setup.graph.json` (`description`) — "the run driver walks it on every launch before the ledger is read"; and its self-adopted copy `scripts/flows/task_setup.graph.json` (`description`), same substring

This branch rewrote most of the graph's `description`: it now names `write_ledger`, `commit_ledger`, `mark_screened` and `commit_marked`. Its opening clause is still the pre-branch one: *"the run driver walks it on every launch before the ledger is read"*. That stopped being true in two ways:

- On a resume, `run_engine` runs the graph-change gate, which reads the ledger's `- graph-hash:` line, **before** the setup row whenever the ledger exists (`devscene-flow-host/src/devscene_flow_host/host/engine_run.py` → `run_engine`, `gated = ledger_path(...).is_file()`).
- On a fresh drive, this graph's own `write_ledger` node now **creates** the ledger. The walk is where the ledger comes from, not something that runs ahead of reading it.

The description is what an adopter or maintainer reads to learn the graph's place in the drive, and it ships to every adopter through `init`. This is a description falsified by the change, so it is a Should Fix (`finding_grades.md` → `## Calibration`, first row).

**Fix:** in **both** files, which must stay byte-identical (`scripts/` is the self-adopted copy of `cli/templates/scripts/`), replace the substring

```
the run driver walks it on every launch before the ledger is read.
```

with

```
the run driver walks it on every launch, after the graph-change gate when the ledger exists and before the ledger exists on a fresh drive, where write_ledger creates it.
```

Change nothing else in either file. The edit changes the graph's canonical-JSON digest. That is expected, because this branch already changes the graph, and a run that recorded the old digest parks once on the graph-change question. No test pins the description text, and no test file is edited.
