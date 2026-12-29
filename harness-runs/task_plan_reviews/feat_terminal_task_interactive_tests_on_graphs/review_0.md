# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` — the graph's `commit_pass` node is flagged `atomicWithPredecessor` and has two predecessors**
   The node table routes to `commit_pass` from `test` (`PASS`) and from `pick` (`uncommitted_pass`). GraphScene's check 13, `atomic-one-predecessor` (`graphscene/src/graphscene/engine/static_check.py` → `_atomic_one_predecessor`), refuses a flagged node whose number of predecessors, itself aside, is not 1. `graphscene.load_graph` runs that check on every load (`graphscene/src/graphscene/facade/loading.py`). The task's own verification is against the JSON schema alone, which does not catch it, so the refusal would first show in Task 13 or 14, neither of which has the graph file in its targets.
   **Raised against:** "`commit_pass` | function `commit_test_pass`, `atomicWithPredecessor`" together with "`uncommitted_pass` → `commit_pass`"
   **Must hold:** The graph passes `graphscene.static_violations`, and a passed test's commit still comes before a PAUSE is honoured.
   **Class:** Wrong build
   **Failure:** If the implementer writes the node table of Task 2 as it stands, then `load_graph` refuses `task_interactive_tests.graph.json` with "atomic-one-predecessor: node 'commit_pass' is flagged atomicWithPredecessor and has 2 predecessors, not 1", and every task drive that loads the engine's graphs fails.
   **Fix:** In `task_2_plan.md`, give `commit_pass` the one predecessor `test`. Route `pick`'s `uncommitted_pass` to a second, unflagged function node over the same function `commit_test_pass`, with its own `landed_wrong` and `error` parks resuming at itself and `committed` → `pass_push`. Add a verification bullet that the graph has no `graphscene.static_violations`. Carry the new node into the saved-`Call` list of the entry rule in `task_13_plan.md`, and into any other task file that lists the graph's commit nodes.

2. **`task_2_plan.md` — `FAIL` is declared a fail verdict and routes into a cycle with no counter**
   The task has the `test` node's outcomes "declared as `task_run_gates` declares" them, and there `FAIL` carries `"verdict": "fail"`. The table routes `FAIL` → `pick`, and `pick` → `server` → `test` leads back with no increment. Check 3, `fail-cycle-capped` (`graphscene/src/graphscene/engine/static_check.py` → `_fail_cycle_capped`), refuses exactly that.
   **Raised against:** "Its verdict outcomes are declared as `task_run_gates` declares `PASS`, `FAIL` and `blocker`."
   **Must hold:** The graph passes `graphscene.static_violations` while a round goes on to its next test after a failed one, with no cap on the number of tests in a round.
   **Class:** Wrong build
   **Failure:** If the implementer declares `FAIL` with the verdict `fail` and routes it to `pick`, then `load_graph` refuses the graph with "fail-cycle-capped: outcome 'FAIL' routes 'test' -> 'pick' with no increment, and 'pick' reaches 'test' again".
   **Fix:** In `task_2_plan.md`, declare `FAIL` in the graph's vocabulary without a `verdict`, and say why: one failed test does not decide the round, `conclude` does. Keep `blocker` and `error` held as `task_run_gates` has them. Do not put a counter on the edge, since its cap would limit how many tests of a round may fail.

3. **`task_10_plan.md` and `task_23_plan.md` — one blocked test may reach the committed observations twice**
   The task prompt asks for a blocked test with its cause "once each, also when several sessions took part". Task 23 asserts the opposite for a branch whose first session began the tests from its instructions: the session's note and the flow host's own entry side by side. Task 10 says that such a branch "must not get the entry twice", but limits this to an entry "under the same heading". Today's session is given no heading for a blocked test (`plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override I`), so `add_once`, which compares headings alone, does not see the two as one.
   **Raised against:** "its note is there, and the flow host's own entry at most once beside it"
   **Must hold:** A blocked test is in the committed observations file once, also when a session noted it from today's instructions before the flow host took the tests over.
   **Class:** Wrong behaviour
   **Failure:** If the flow host runs `note_blocked` for test 3 on a branch whose session already noted test 3 as blocked in its notes file, then the committed observations file holds two entries for that one blocked test.
   **Fix:** In `task_10_plan.md`, have `note_blocked` read the session's notes through `records/session_notes.py` → `read_session_notes` and add nothing when a note already reports that test as blocked. State the rule by which a note is recognised, and give it a case with a free heading. In `task_23_plan.md`, change the last Work bullet to assert exactly one entry for that test.

## Should Fix
1. **`task_6_plan.md`, `task_12_plan.md` — the quoted log is not the server's.** The shipped wrapper sends the server's output to a file of its own and prints only `STARTING:` and `LOG: <path>` (`cli/templates/scripts/start-dev-server.sh`). The "last lines of its log" of the host's own log file then hold those two lines and not why the server failed. Follow a `LOG:` line of the command's output where there is one, and quote the end of that file.
2. **`task_6_plan.md` — the server's environment is not stated.** The gate round runs the run copy's code under `host/agent_flags.py` → `session_env`, so that the flow host's own `PYTHONPATH` and environment do not reach it (`host/run_gates_run.py`, docstring). The dev server also runs the code under test; say that it gets the same environment.
3. **Story index, `## Scope register` row 28 — the reason for `docs/development.md` does not hold.** Its Gate 3 paragraph lists by path every graph that `npm run validate:graphscene-schema` validates. Task 30 adds the new graph to that script, so the list becomes incomplete. Make the row `change` and give the sentence to Task 30 or 32.
4. **Task files 5, 6, 7, 12 and 13 — signatures are left out.** `stop_dev_server(...)`, `ensure_dev_server(..., halted, call_ends)` and `merged_index_text(...)` are written with an ellipsis where they are defined, and their consumers (Tasks 11, 13 and 16) name them without parameters. State the parameters on both sides, and whether `stop_dev_server` is a coroutine: Task 13 awaits it, Task 16 calls it from the command.
5. **`task_26_plan.md` — `**Depends on:**` names a later task.** "Task 27 writes the file step 6 of the command reads" is no dependency of Task 26. Move the sentence to a **Where this task stops** line.
6. **`task_18_plan.md` — an open target.** "any other suite there that expects a hand-over at `E` with nothing tested" leaves the target list to the implementer. Name the suites found by `grep -rln "next: E\|next_entry=\"E\"\|tests_open\|tests_pass" devscene-flow-host/tests`, less the user-review ones.

## Nice to Have
1. **Story index, `## Scope register` — row `9a` stands before row `9`.** Number the rows in one series.
