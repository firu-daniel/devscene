### Task 8 — Planning entry: exclude driver-raised pairs, rebuild with loop budgets and a resolved check

**Goal:** Make the planning row's entry rule ready for the run driver, with four changes:
- a park the driver raises is never delivered to a writer;
- a **rebuilt** walk takes its loop budget from the round files, counting from the last fresh budget, so rebuilding a lost walk never resets the `iteration` cap. A deliberate start that resets the budget today still begins its counter at 0;
- a saved walk that cannot be read, such as one at another walk-state version, is rebuilt from the ledger rather than refused as a fault;
- a cheap check says whether the planning row is resolved, before any publish or restore runs.

**Depends on:**
- **Task 4:** GraphScene's `RoundResume(round, number, records=(), counters=…)`. `Walker.start(entry, resume=…)` seeds each counter `resume.counters` names and refuses an undeclared or negative one. `start_run` passes `resume` through unchanged.
- **Task 7:** `host/graph_change.py` → `GRAPH_CHANGE_RAISER` (`"graph-hash"`). Every park that gate raises, whether it is the graph-change question or the commit-failure park, carries `Raised by: graph-hash (script-driven planning)`.

**The contract this task produces.** Task 9 (`run_engine`) and Task 10 (`host/planning_run.py`) consume it.

- **`host/planning_entry.py` → `planning_resolved(walker: Walker, repo_root: Path, state_dir: str, branch: str) -> bool`:** `True` exactly when `decide_planning_entry` would return `PlanningDone`. That is, `P1`–`P3` are all resolved and the saved step is not an `Interrupt` at a `FunctionNode` resuming at itself. It writes nothing, runs no script and never publishes or restores. So a ticked phase whose walk sits at a function-node park still reads as outstanding, which is #512's rule carried across phases.
- **`StartWalk` gains `lost_walk: str | None`, default `None`.** It holds the one-line reason the saved walk could not be read, which Task 10's `run_planning` narrates.
- **An unreadable saved walk:** when the store's read raises `ValueError` (GraphScene's codec refusing a malformed state or another `version`), `decide_planning_entry`, `answered_function_park` and `planning_resolved` treat it as no saved walk. `decide_planning_entry` then returns its `StartWalk` with `lost_walk` set to the error's message. `Walker.start` overwrites the file. A `TimeoutError` or any `OSError` still propagates.
- **Writer pairs:** `_writer_pairs` also drops a pair whose `raised_by`, up to its first space, equals `GRAPH_CHANGE_RAISER`. That sits beside the existing `Phase G`, screen and function-node exclusions.
- **Which start is a rebuild.** `decide_planning_entry`'s `StartWalk` is one of two kinds:
  - **A start that delivers writer pairs** (`pairs` non-empty). This is the **extend** the autonomous core names: it includes the start after an answered cap park, because a cap park is raised by `plan_round` and is a writer pair. It keeps today's `round_resume(…, entry)`, which carries **no** counters, so its counter begins at 0 and it gets the full cap budget. This is `plugin/instructions/task_plan_writing_instructions_autonomous.md` → **The round cap's counter.** (*"an **extend** after an answered cap park … each get the full five rounds"*).
  - **A rebuild** (`pairs` empty). Its saved walk is lost, unreadable, unusable, or discarded by `discard_walk` or by Task 7's `continue`. It takes its entry and resume from `rebuild_resume` below.
- **`host/resume.py` → `round_resume`** keeps its signature and its behaviour: it carries no counters. So `host/re_entry.py` → `start_walk`, and through it `flow-walker.sh`'s step-mode `start`, still begin every counter at 0. `cli/test/flow-walker-ui-and-reentry.test.mjs` cases (6) and (13) are unaffected, and that suite is not a target.
- **`host/resume.py` → `rebuild_resume(graph: FlowGraph, host: PredicateHost, repo_root: Path, state_dir: str, branch: str, entry: str) -> tuple[str, RoundResume | None]`** (new). It reads the round evidence once, through one private helper that `round_resume` also uses. It returns `(entry, round_resume(…, entry))` unchanged when that resume is `None`, or when the entry's round node `rn` (the entry itself, or the round whose writer it is) declares no `counter` or no `revisionNote`. Otherwise:
  - **The base** is the first round of the current budget: the greatest round `b`, with `1 ≤ b ≤ r`, whose revision note (`rn.revision_note` rendered with `{round}` = `b`) is absent, or `0` when every one is present. `r` is the evidence's round, the last round with files. Why this works: every round a writer revises carries that writer's note. A round entered by a `start` (an extend, a proceed-fresh, or a review) has none, and every `start` begins a fresh budget.
  - **The seed** is `number − base`, where `number` is the resume's round number. The loop's counter advances once per `FAIL` round and resets on `PASS`, so at round `n` of a budget it stands at `n − base`. That covers the writer's `r + 1` as well as the round's `r`.
  - **A spent budget.** Take a resume that closes its round at once: this is `round_resume`'s *"a FAIL without the note records every verdict"* arm, where every non-skipped gate is recorded and at least one is `FAIL`. When that resume also has `seed + 1 ≥ cap` (`graph.counters[rn.counter].cap`), the cap already fired at round `r`. The walker records a round's `FAIL` and takes `onCap` in one step, before any commit or exit, so a full budget closed `FAIL` with no next note had its cap park raised. A rebuild is only reached once that park's answer has been consumed: unanswered, the watcher does not run the driver; answered and still at the top level, it is a writer pair. So the walk is rebuilt as that answer's start was: `rebuild_resume` returns `(rn.writer, round_resume(…, rn.writer))`, with **no** counters. That is the writer at round `r + 1` on a fresh budget.
  - **Otherwise** it returns `(entry, <the resume with counters={rn.counter: seed}>)`. The result: a rebuilt walk's next `FAIL` takes `onCap` exactly when an unbroken walk's would, counting from the last fresh budget. That includes a walk lost inside an extended budget.
- **`host/re_entry.py`** is not changed. Its docstring's *"every `start` sets the counter to 0"* stays true.

**What this task does not do.** It does not narrate the lost walk, set or drop the dispatch cap, or change `run_planning`'s order; that is `host/planning_run.py`, Task 10's. It does not run the phase loop; that is Task 9's `host/engine_run.py`. It does not decide what a `graph-hash` answer means; that is Task 7's. It does not seed the UI-test loop's counter: `ui_review` is a dispatch node, not a round, so `round_resume` gives it no resume, as today. It does not re-deliver the answers of a cap park that was archived before its writer's round reached disk.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py`.
- `devscene-flow-host/src/devscene_flow_host/host/resume.py`.
- `devscene-flow-host/tests/test_planning_entry.py`.
- `devscene-flow-host/tests/test_resume.py`.

**Work:**

- [ ] `planning_entry.py`:
  - add `planning_resolved`;
  - read the saved step through one private helper that turns the store's `ValueError` into "no saved walk" plus its reason, used by all three readers;
  - add `lost_walk` to `StartWalk`;
  - drop `GRAPH_CHANGE_RAISER` pairs in `_writer_pairs`;
  - in `decide_planning_entry`'s start, call `round_resume` when `pairs` is non-empty and `rebuild_resume` when it is empty, taking the entry `rebuild_resume` returns.

  Update the docstring's *"The rule:"*: the resolved check, the unreadable walk, the excluded origin, and the two kinds of start.
- [ ] `resume.py`: add `rebuild_resume` as above, sharing the evidence read with `round_resume` through one private helper. Leave `round_resume`'s behaviour unchanged. Replace the docstring's *"The counter, the prompt variants and the refusal count: a lost walk loses them, as in bash"* with three statements:
  - `round_resume` carries no counters, as bash's `start` does;
  - `rebuild_resume` rebuilds the counter from the round files, counting from the last fresh budget;
  - the prompt variants and the refusal count are still lost.
- [ ] `test_planning_entry.py`, with expected values as literals:
  - `planning_resolved` is `True` for `P1`–`P3` `[x]` with no saved walk;
  - it is `False` for the same ledger with a saved `Interrupt` at a function node resuming at itself, answered or not;
  - it is `False` with `P2` open;
  - a saved walk file holding `{"version": 2}` gives a `StartWalk` whose `lost_walk` names the file, and `answered_function_park` returns `False` for it;
  - an answered pair raised by `graph-hash (script-driven planning)` is not in `StartWalk.pairs`;
  - **an answered cap park gives counter 0:** plant round files 0–4 all `FAIL`, notes 1–4, and an answered `question_<n>.md` raised by `plan_round (script-driven planning)` titled `Planning escalated at plan_round (cap)`. The result is `StartWalk("plan_writer", RoundResume("plan_round", 5), …)` whose `resume.counters` is empty;
  - **a lost walk after an extend:** plant rounds 0–6 all `FAIL`, notes 1–4, 6 and 7 (no note 5), and no pairs and no saved walk. The result is a `StartWalk` at `plan_round` whose resume is round 7 with `counters={"iteration": 2}`.
- [ ] `test_resume.py`, each through `rebuild_resume` unless named:
  - a planted `plan_round` at round 2 with all three gates `FAIL` and the round-3 revision note present resumes at round 3 with `counters={"iteration": 3}`;
  - the writer entry after round 1's `FAIL`, notes 1 present, gives `("plan_writer", …)` at round 2 with `{"iteration": 2}`;
  - rounds 0–2 `FAIL`, notes 1 and 2, no note 3 gives `plan_round` round 2 with the three records and `{"iteration": 2}`;
  - **the spent budget:** rounds 0–4 `FAIL`, notes 1–4, no note 5 gives `("plan_writer", RoundResume("plan_round", 5))` with empty counters;
  - a non-loop entry carries none;
  - `round_resume` for the first case carries empty counters.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_planning_entry.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_resume.py` pass.
- `planning_resolved` and `decide_planning_entry` agree on every planted ledger in `test_planning_entry.py`: assert `planning_resolved(...) == isinstance(decide_planning_entry(...), PlanningDone)` across them. That is the first `Top risks:` entry's guard against a rebuild that differs from today.
- `git diff --stat -- devscene-flow-host/src/devscene_flow_host/host/re_entry.py cli/test/flow-walker-ui-and-reentry.test.mjs` prints nothing: deliberate starts are untouched.
