### 1. State that the started-round record has no bash reader

**Site:** `devscene-flow-host/src/devscene_flow_host/host/started_round.py` → the module docstring, *"It holds a `StartedRound`: the round's label"*.

**Problem.** The module reads a new per-branch record, `<stateDir>/.flow_walker_state/started_rounds/<quote(b, safe="")>.json`, through `StartedRoundStore.read`. `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A record reader*, requires a docstring that names the bash reader the record is read as, or states that there is none. `## Records, and which one is the truth` states the same rule. This docstring does neither. The stores beside it do: `host/task_files.py`, `host/planning_files.py`, `host/docs_progress.py` and `host/terminal_record.py` each say *"It has no bash reader."*

**Fix.** In the module docstring, add the sentence *"It has no bash reader."* right after the sentence that gives the file's path, and rewrap the paragraph to the 100-column limit. Change no code.
