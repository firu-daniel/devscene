### 1. A driver park archives an answered escalation whose unit has not committed, so the unit's re-run on the next drive never gets the ruling

**File:** `cli/templates/scripts/autonomous-watcher.sh` (`classify_run_exit`) — `consumed_set="$(registry_get "$branch" resumed_for_index) $(registry_get "$branch" launch_answered_set)"`; (`planning_driver_run`) — `log "planning driver stopped '$branch' with an unreadable consumed line; archived no answered pair"`; `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` (`answer`) — "if outcome.consumed:"; `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` (`run_engine`, `EngineOutcome`) — "consumed: tuple[int, ...] = ()"; `devscene-flow-host/src/devscene_flow_host/host/loop_answers.py` (`UnitAnswers`) — "def consumed(self) -> tuple[int, ...]:"
**Class:** Wrong behaviour
**Failure:** If the watcher runs a drive in which `layer-implementer` is given an answered escalation for `Task 1` and then returns `blocker` (or `error`) before the unit commits, then `planning_driver_run`'s `3:*` arm archives nothing (the driver prints `stopped: park` with no `consumed:` line), `classify_run_exit`'s non-pause branch moves `question_1.md` / `answer_1.md` into `clarifications/<branch>/answered/` because index `1` is in `launch_answered_set`, and on the next drive `read_answered_pairs` no longer returns the pair, so `Task 1`'s re-run implementer prompt carries no `context_notes:` line for it.

## The problem

The skeptic review's Finding 1 (`harness-runs/skeptic_reviews/feat_phase_a_implementation_skeptic_review/finding_1.md`) made a loop row report an answered escalation as consumed only once its unit commits (`UnitAnswers.unit_committed`). That fix has landed. Its "Scope of this fix" paragraph left the park exit open, and the current code still loses the pair there:

- `spawn_engine` writes `launch_answered_set` with every top-level answered pair's index at each launch, so an escalation answered before the drive is in it.
- On a driver exit `3`, `planning_driver_run` archives only what a `consumed:` line names. It then returns `0`.
- `classify_run_exit` takes the pause branch only when `PAUSE_ACK` exists. A park writes no `PAUSE_ACK`, so the non-pause branch runs. It archives the union of `resumed_for_index` and `launch_answered_set`, whatever the driver reported.
- The loop row never keeps a unit's partial work across drives (`host/loop_entry.py`: *"a unit a crash or kill interrupted is re-run whole"*). The next drive re-runs the unit from `pick`. `UnitAnswers` is built from `read_answered_pairs`, which reads only top-level pairs, so the ruling is gone. The implementer may raise the same question again (a repeat park), or it may decide the point differently from the user's answer.

The user's expectation: an answered escalation stays available to its unit until that unit commits. This applies on a park exit, as it already does on a pause or a budget or overload stop.

## Why not the skeptic's direction as stated (the user's leads, checked)

**Lead 1** was: on a driver exit, archive only what `consumed:` names and leave the rest of `launch_answered_set` at the top level. As stated, that strands pairs the driver has read but never reports:

- A planning function-park pair. `host/planning_entry.py` → `decide_planning_entry` continues an answered function interrupt as `ContinueWalk(action.resume_outcome, ())`, with no pairs. `planning_run`'s `consumed` covers only pairs appended to a writer dispatch.
- A loop function-park pair. `host/loop_entry.py` → `ContinueLoop` re-runs the node, and nothing marks it consumed.

Such a pair would stay at the top level forever. `classify_run_exit` reads any top-level `question_<n>.md` left after its archival as `parked` (*"A pair still at the top level after the archival above => parked too"*). A finished run would then re-trigger a resume for an answer it had already read (**lead 2**).

So the fix inverts the direction. The driver names, on a park, the escalations it is still **holding** for a unit that has not committed. The watcher leaves exactly those at the top level. Every other pair keeps today's consume-then-archive treatment.

**Lead 3** was confirmed. `answer()` prints `stopped: park\n`, plus `consumed: …\n` when `EngineOutcome.consumed` is non-empty, and the `3:*` arm reads that line.

## Scope

- **Covered:** the `stopped: park` exit, whatever raised the park — the loop's own escalation (`blocker` or `error` at `implement`), a later unit's park in the same drive, a setup-row screen park, or the graph-change gate's park. The held set is computed from disk at the end of the drive, not only when the loop row ran. Local and job mode both go through `planning_driver_run`, so both are covered.
- **Deliberately not covered:**
  - `stopped: stop` and `stopped: kill-switch`. These exits write no question. A held pair left at the top level would make `classify_run_exit` read the run as `parked`, and the resume pass would then re-launch a run the operator stopped.
  - Exit `2`, a fault. It prints nothing on stdout, so the watcher has nothing to read.

  Each item gets one sentence in the docstring and documents named below.
- **Unchanged:** the engine-session path (no driver), the hand-off (exit `0`) and the pause-type stops.

## Fix

### `devscene-flow-host` — the driver names what it holds

1. `devscene-flow-host/src/devscene_flow_host/host/loop_answers.py`:
   - Add `kept(self) -> tuple[int, ...]` to `UnitAnswers`, after `consumed`. It returns the index of every kept pair, in index order: `tuple(kept.pair.index for kept in self._kept)`.
   - In the module docstring's rule list, add a bullet after the `unit_committed` bullet: *"`kept()` is the index of every kept pair, in index order, whether or not its unit committed; `host/engine_run.py` reads it on a park to name the escalations the drive is still holding."*
2. `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`:
   - Add `held: tuple[int, ...] = ()` to `EngineOutcome`, after `consumed`. Extend its docstring: *"`held` is non-empty only on `park`: the answered escalations a loop row keeps for a unit, less `consumed`, ascending."*
   - Rename today's `run_engine` body to a private `_drive(request)`. Make `run_engine` call it. When the outcome's `kind` is `"park"`, `run_engine` returns `dataclasses.replace(outcome, held=_held(request, outcome.consumed))`. Otherwise it returns the outcome unchanged.
   - Add `_held(request, consumed)`. It reads `state_dir` through `read_config(request.worktree).state_dir` and the pairs through `read_answered_pairs(request.worktree, state_dir, request.branch)`. For each `flow, row in LOOP_ROWS.items()` whose `flow` is in `request.graphs`, it builds `UnitAnswers(pairs, request.graphs[flow], row.row, repo_root=request.worktree)` and collects its `kept()` indices that are not in `consumed`. It returns them ascending, without duplicates. Import `UnitAnswers` from `host/loop_answers.py` and `read_answered_pairs` from `records/clarifications.py`. Neither import creates a cycle: `engine_run` already imports `loop_run`, which imports both.
   - Module docstring: after the sentence ending *"`consumed` without duplicates."*, add: *"On a `park`, `held` is the index of every answered escalation a `LOOP_ROWS` row's `UnitAnswers` keeps, read from disk once the drive has stopped, less `consumed`, so the watcher leaves it for the unit's whole re-run whichever step parked; every other kind's `held` is `()`."*
3. `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`:
   - Add `HELD_LINE: Final = "held:"` beside `CONSUMED_LINE`.
   - In `answer`, after the `if outcome.consumed:` append, add: `if outcome.held: text += HELD_LINE + "".join(f" {i}" for i in outcome.held) + "\n"`. The hand-off text is unchanged.
   - Module docstring, the `3:` bullet: after *"…`consumed:`, ` <i>` per index and a newline."*, add: *"then, when `EngineOutcome.held` is non-empty — only on `park` — `held:`, ` <i>` per index and a newline."*
4. `devscene-flow-host/README.md`:
   - In the exit table's `3` row, after *"…a second line `consumed:` with ` <i>` per index"*, add: *"; then, on `park` only and when the drive holds answered escalations for a unit that has not committed, a line `held:` with ` <i>` per index"*.
   - In the paragraph after the table, after *"after archiving the pairs a second `consumed:` line names"*, add: *"and, on `stopped: park`, dropping the pairs a `held:` line names from the record's consumed set without archiving them"*.
   - In **The per-entry loop.** paragraph, after *"a pair whose unit does not commit in it is not consumed."*, add: *"On a `park` the drive names every such pair it still keeps on the command's `held:` line, so the watcher leaves it at the top level for the unit's re-run (`host/engine_run.py` → `run_engine`)."*

### `cli` — the watcher honours the held line

5. `cli/templates/scripts/autonomous-watcher.sh`:
   - **`planning_driver_run`'s `3:*` arm.** Parse the lines after the `stopped:` line. Accept exactly these tails, with the index words screened to digits and spaces as today:
     - none;
     - one `consumed:` line;
     - one `held:` line;
     - a `consumed:` line followed by a `held:` line.

     A `held:` line counts only after `stopped: park`. Any other tail is unreadable, and so is a `held:` line after another stop word. For an unreadable tail, log the existing `planning driver stopped '$branch' with an unreadable consumed line; archived no answered pair` line once, archive nothing, hold nothing, and return `0`.

     For a readable tail, archive the `consumed:` indices through `archive_driver_consumed` as today, keeping today's log line. Then pass the `held:` indices to a new `hold_driver_held` and log `planning driver parked '$branch' holding answered escalation(s) for their unit's re-run: <indices>`.
   - **Add `hold_driver_held <indices>`** beside `archive_driver_consumed`, with a header comment in that function's style. It drops `<indices>` from `resumed_for_index` and from `launch_answered_set` with `indices_without`, exactly as `archive_driver_consumed`'s `registry_set` does, and it archives nothing. Because of that drop, `classify_run_exit`'s union archive leaves the held pairs at the top level, while every other launch-set pair is still archived. `classify_run_exit` itself needs no code change.
   - **Comments that state the rule** must move with it (lead 4):
     - the header's paragraph *"On the hand-off and on a clean stop the watcher archives exactly the answered pairs…"*: add that on a park it also leaves the pairs the driver's `held:` line names at the top level, so they are out of the consumed set;
     - the header's `THE DRIVER'S ARGV` status `3` text: add the optional third line, `held:` then ` <i>` per held pair index, on `stopped: park` only;
     - `planning_driver_run`'s header comment: add the `held:` line and `hold_driver_held`;
     - the registry field notes for `resumed_for_index` and `launch_answered_set`: add that a driver park's `held:` indices are dropped from both before `classify_run_exit` reads them;
     - `classify_run_exit`'s *"Consume-then-archive contract"* comment, and the inline comment above `consumed_set=`: the archived union is less the escalations a driver park held for their unit;
     - the `parked` loop's comment (*"A pair still at the top level after the archival above => parked too"*): name the held escalation as the second case. That exit is a park anyway, because a park always leaves an open question.

### `general` — the documents of record

6. `docs/watcher.md`:
   - In the **The sequence** paragraph, after *"…every other pair is the engine session's, archived by `classify_run_exit` as on any run."*, add: *"A park's `held:` line names the answered escalations the drive is still holding for a unit that has not committed; the watcher drops them from the record's consumed set and archives none of them, so they stay at the top level for that unit's whole re-run on the next drive (`autonomous-watcher.sh` → `hold_driver_held`)."*
   - In the exit table's `3` row: add the optional `held:` line to the stdout cell, and to the last cell add that on `stopped: park` the pairs a `held:` line names are left at the top level.
   - In the **Parking is the same shape** paragraph, after *"…with the resume's named set, `resumed_for_index`, among them."*, add: *"less, after a driver park, the answered escalations the driver's `held:` line named, which stay for their unit's re-run."*
7. `docs/flow-graph-walker.md`:
   - In the **The hand-off.** bullet, after the `stopped:` kinds, add: *"followed by an optional `consumed:` line and, on `park` only, an optional `held:` line naming the answered escalations held for a unit that has not committed"*.
   - In the **An answered escalation reaches its own unit's next implementer** bullet, replace *"its index is reported on the drive's `consumed:` line so the watcher archives it"* with *"its index is reported on the drive's `consumed:` line once its unit commits, so the watcher archives it; a park before that names it on the `held:` line, so the watcher leaves it for the unit's re-run"*.

### Tests

8. `devscene-flow-host/tests/test_loop_prompts.py`: add `test_kept_names_every_kept_pair_whether_or_not_its_unit_committed`. Plant two `implement` pairs naming `Task 2` and `Task 3` with the module's `_plant` / `_plant_pair` / `_escalation` / `_answers` helpers. Assert `answers.kept() == (1, 2)` both before and after `answers.unit_committed("Task 2")`. Add one sentence for `kept()` to the module docstring.
9. `devscene-flow-host/tests/test_run_driver_command.py`: add `test_a_park_names_the_pairs_it_holds_after_any_consumed_line`, parametrized:
   - `EngineOutcome("park", held=(2,))` → `(3, "stopped: park\nheld: 2\n")`;
   - `EngineOutcome("park", consumed=(1,), held=(2, 4))` → `(3, "stopped: park\nconsumed: 1\nheld: 2 4\n")`.

   Add the held line to the module docstring.
10. `devscene-flow-host/tests/test_engine_run.py`:
    - Add `test_a_park_holds_an_answered_escalation_and_the_next_drive_delivers_it`. Plant the loop and pair 1 exactly as `test_an_answered_implement_park_is_in_the_engines_consumed` does, with `command = _agent(tmp_path, [{"return": {"outcome": "blocker", "blocker": "symbol missing"}}, _IMPLEMENTED])`.
      - First drive: assert `(outcome.kind, outcome.consumed, outcome.held) == ("park", (), (1,))`, and that `question_1.md` and `answer_1.md` are still at the top level.
      - Write `answer_2.md` for the escalation park the drive wrote (`question_2.md`), then run a second drive with the same `command`.
      - Second drive: assert `(outcome.kind, outcome.next_entry, outcome.consumed, outcome.held) == ("handed_off", "done", (1, 2), ())`, and that the last `layer-implementer` call's `prompt` in `read_calls(tmp_path / "agent" / "calls.jsonl")` contains `question_1.md`.
    - Extend `test_an_implementer_blocker_parks_the_loop_row`'s assertion to `outcome.held == ()`.
    - Update the module docstring to match.
11. `cli/test/watcher-planning-driver.test.mjs`:
    - Make the `uv` stub (`UV_STUB_SOURCE`) record `topLevel: names('${CLAR}')` on each call, as the engine stub does, with a `names` helper defined in the stub the same way. Update the stub's doc comment to match.
    - Add `test('a park that held escalation 1: it stays at the top level, the other answered pair is archived, and the resumed drive sees it', …)`:
      - **Setup:** plant pair 1, whose question carries `Raised by: implement (script-driven planning)` and names `Task 1`, and the planning writer pair 3 (`WRITER_QUESTION`), both answered; `seedRecord({ status: 'parked' })`; driver `{ status: 3, stdout: 'stopped: park\nheld: 1', files: { [`${CLAR}/question_2.md`]: '<an escalation question>' } }`.
      - **First pass:** assert `archived()` is `['answer_3.md', 'question_3.md']`, `topLevel()` is `['answer_1.md', 'question_1.md', 'question_2.md']`, the record is `parked`, and the held log line appears once.
      - **Resume:** `writeAnswer(2, …)`, `setDriver(HANDOFF)`, then `pass()`. Assert the resumed `uv` call's `topLevel` includes `question_1.md` and `answer_1.md`.
    - Add `test('a held line after a stop other than park is unreadable: nothing is held or archived by the driver, and the log says so once', …)`, with driver `{ status: 3, stdout: 'stopped: pause\nheld: 1', files: { [`${STATE_DIR}/PAUSE_ACK`]: '' } }`. Assert the `UNREADABLE_CONSUMED` line appears once and the run is `paused`.
    - Add the held rule to the file's header.

Run only the test files this fix edits, each through its layer's single-file command:
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_prompts.py`;
- the same for `tests/test_run_driver_command.py` and `tests/test_engine_run.py`;
- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs`.
