# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

- **`task_2_plan.md` — the leave-out file's place among the host's records is not stated.** The task says the JSON record is written whole under `RefusalStore`'s lock, but says neither for `task_files/<percent-encoded branch>.leave-out`, which sits in the same directory. It also does not name the directory's `Final` constant. Source: `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth` (*"A record the host keeps beside the walk is its own per-branch JSON file in a named subdirectory of `<stateDir>/.flow_walker_state/`, its directory name a `Final` constant, written whole and only while `RefusalStore`'s lock is held"*). Fix: name the directory constant in the Work, have `leave_out_file()` write whole under the same lock, and have the module docstring say that this file is the commit call's argument, rebuilt for each commit, and not a record.

- **`task_3_plan.md` — `reopen_index_ticks` has no stated reason to live in `host/set_aside.py`.** That module's rule is copying files and returning them to `HEAD`; reopening a readiness tick no commit holds is a different rule. The package already keeps its siblings apart by what they reopen: `host/catalog_ticks.py` → `reopen_uncommitted_ticks` for a checklist, `host/fix_item_entry.py` → `reopen_uncommitted_tick` for the ledger. Source: `.claude/context/devscene-flow-host.md` → `## Shared code and constants` (*"A module states the rule it holds in its docstring"*). Fix: give it its own `host` module with its own docstring and suite, or have the task say that the `set_aside.py` docstring states both rules.

- **`task_3_plan.md` — the relation to the existing restore helpers is not stated.** `host/put_back.py` → `put_back_to_head` and `host/stale_review.py` → `restore_to_head` already return paths to `HEAD`. The new function differs on file modes, which `put_back.py` lists as not covered, and on copies and symbolic links, so a separate function is defensible, but the task mentions neither helper. Source: `.claude/context/conventions.md` → `### Where a new responsibility goes` (*"Before adding a copy of anything, grep for it, and import the owner instead"*). Fix: name both helpers in the Work, and say which part is reused and why the rest is new.
