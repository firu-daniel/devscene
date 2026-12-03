### Task 8 — Planning entry: exclude driver-raised pairs, rebuild with loop budgets and a resolved check

**Goal:** Make the planning row's entry rule ready for the run driver, with four changes:
- a park the driver raises is never delivered to a writer;
- a rebuilt walk takes its loop budget from the round files, so a resume never resets the `iteration` cap;
- a saved walk that cannot be read, such as one at another walk-state version, is rebuilt from the ledger rather than refused as a fault;
- a cheap check says whether the planning row is resolved, before any publish or restore runs.

**Depends on:**
- **Task 4:** GraphScene's `RoundResume(round, number, records=(), counters=…)`. `Walker.start(entry, resume=…)` seeds each counter `resume.counters` names and refuses an undeclared or negative one. `start_run` passes `resume` through unchanged.
- **Task 7:** `host/graph_change.py` → `GRAPH_CHANGE_RAISER` (`"graph-hash"`). Its parks carry `Raised by: graph-hash (script-driven planning)`.

**The contract this task produces.** Task 9 (`run_engine`) and Task 10 (`host/planning_run.py`) consume it.

- **`host/planning_entry.py` → `planning_resolved(walker: Walker, repo_root: Path, state_dir: str, branch: str) -> bool`:** `True` exactly when `decide_planning_entry` would return `PlanningDone`. That is, `P1`–`P3` are all resolved and the saved step is not an `Interrupt` at a `FunctionNode` resuming at itself. It writes nothing, runs no script and never publishes or restores. So a ticked phase whose walk sits at a function-node park still reads as outstanding, which is #512's rule carried across phases.
- **`StartWalk` gains `lost_walk: str | None`, default `None`.** It holds the one-line reason the saved walk could not be read, which Task 10's `run_planning` narrates.
- **An unreadable saved walk:** when the store's read raises `ValueError` (GraphScene's codec refusing a malformed state or another `version`), `decide_planning_entry`, `answered_function_park` and `planning_resolved` treat it as no saved walk. `decide_planning_entry` then returns its `StartWalk` with `lost_walk` set to the error's message. `Walker.start` overwrites the file. A `TimeoutError` or any `OSError` still propagates.
- **Writer pairs:** `_writer_pairs` also drops a pair whose `raised_by`, up to its first space, equals `GRAPH_CHANGE_RAISER`. That sits beside the existing `Phase G`, screen and function-node exclusions.
- **`host/resume.py` → `round_resume`:** every `RoundResume` it returns for a review loop (`rn.counter is not None`) carries `counters={rn.counter: <that RoundResume's number>}`.
  - **The rule:** the loop's counter advances once per `FAIL` round and resets on `PASS`, so at round `n` of a loop it stands at `n`. That covers the writer's `r + 1` as well as the round's `r`.
  - **Result:** a rebuilt walk's next `FAIL` takes `onCap` exactly when an unbroken walk's would.
  - A round that is not a review loop carries no counters, and `None` stays `None`.
- **`host/re_entry.py` → `start_walk`** is unchanged in code. Its step-mode starts get the same counters through `round_resume`, and its docstring's *"Deliberately not covered"* drops the statement that every `start` sets the counter to 0.

**What this task does not do.** It does not narrate the lost walk, set or drop the dispatch cap, or change `run_planning`'s order; that is `host/planning_run.py`, Task 10's. It does not run the phase loop; that is Task 9's `host/engine_run.py`. It does not decide what a `graph-hash` answer means; that is Task 7's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py`.
- `devscene-flow-host/src/devscene_flow_host/host/resume.py`.
- `devscene-flow-host/src/devscene_flow_host/host/re_entry.py` — the docstring only.
- `devscene-flow-host/tests/test_planning_entry.py`.
- `devscene-flow-host/tests/test_resume.py`.
- `devscene-flow-host/tests/test_re_entry.py`.

**Work:**

- [ ] `planning_entry.py`:
  - add `planning_resolved`;
  - read the saved step through one private helper that turns the store's `ValueError` into "no saved walk" plus its reason, used by all three readers;
  - add `lost_walk` to `StartWalk`;
  - drop `GRAPH_CHANGE_RAISER` pairs in `_writer_pairs`.

  Update the docstring's *"The rule:"*: the resolved check, the unreadable walk and the excluded origin.
- [ ] `resume.py`: seed `counters` on every review-loop `RoundResume`, as above. Replace the docstring's *"The counter, the prompt variants and the refusal count: a lost walk loses them"* with: the counter is rebuilt from the round number, and the prompt variants and the refusal count are still lost.
- [ ] `re_entry.py`: docstring only. *"Deliberately not covered"* no longer claims the counter is lost.
- [ ] `test_planning_entry.py`, with expected values as literals:
  - `planning_resolved` is `True` for `P1`–`P3` `[x]` with no saved walk;
  - it is `False` for the same ledger with a saved `Interrupt` at a function node resuming at itself, answered or not;
  - it is `False` with `P2` open;
  - a saved walk file holding `{"version": 2}` gives a `StartWalk` whose `lost_walk` names the file, and `answered_function_park` returns `False` for it;
  - an answered pair raised by `graph-hash (script-driven planning)` is not in `StartWalk.pairs`.
- [ ] `test_resume.py` and `test_re_entry.py`:
  - a planted `plan_round` at round 2 with all three gates `FAIL` and the round-3 revision note present resumes with `counters={"iteration": 3}`;
  - the writer entry after round 1's `FAIL` carries `{"iteration": 2}`;
  - a non-loop round carries none;
  - in `test_re_entry.py`, a `start_walk` at `plan_round` round 2 saves `iteration` 2.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_planning_entry.py`, `bash scripts/python-service.sh --package devscene-flow-host test tests/test_resume.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_re_entry.py` pass.
- `planning_resolved` and `decide_planning_entry` agree on every planted ledger in `test_planning_entry.py`: assert `planning_resolved(...) == isinstance(decide_planning_entry(...), PlanningDone)` across them. That is the first `Top risks:` entry's guard against a rebuild that differs from today.
