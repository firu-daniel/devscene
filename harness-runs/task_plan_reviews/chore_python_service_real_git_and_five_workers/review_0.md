# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_5_plan.md` — the documentation would carry wall-clock figures that runs measured inside their own sessions**
   The lessons ledger (`harness-runs/lessons.md` → `## Evidence and measurement`) says: *"A wall-clock figure in a document of record is never one a run measured inside its own session: record figures taken by hand, outside any headless session, on an otherwise idle machine."* The 636 s, 742 s and 1,031 s of gate 13j, and the matching gate 4, 13c and 13g seconds, come from `harness-runs/run_analytics/<branch>/run-analytics.json`, where each run's gate round recorded its own duration. The task has them copied into `docs/development.md`. Labelling them "not a benchmark" does not meet the rule. The task prompt asks for each cause with its evidence, which a pointer to the committed records gives; it does not ask for the seconds to be copied into the document.
   **Raised against:** "with the three rounds' table and these causes, each with its evidence"
   **Must hold:** No duration that a run's own gate round recorded, and no percentage computed from one, is written into `docs/development.md`. The slowdown is still stated and its evidence can still be found.
   **Class:** Broken contract
   **Failure:** If the implementer follows "with the three rounds' table", then `docs/development.md` holds 636 s, 742 s and 1,031 s, each measured by a run inside its own session, which the ledger forbids.
   **Fix:** In `task_5_plan.md`, replace the instruction to write the three rounds' table with one that states the direction (gate 13j took longer in each of the three rounds) and cites the three `harness-runs/run_analytics/<branch>/run-analytics.json` records by path and round id. Remove "a rise of about 62%" and any other round duration from the text to be written, and change the "Label the rounds' seconds" paragraph to match. The figures may stay in the task's own evidence table as background for the implementer. Where the maintainer's hand-taken runs are cited, keep the statement that another harness run was active.

2. **`task_5_plan.md` — a round's conditions are listed as a cause of the slowdown on evidence that does not show it**
   The second cause compares a 4-worker round with the maintainer's runs outside a round, on nearly the same code. That shows how long the gate takes inside a round compared with outside. It does not show that the gate became slower between the first and the last round, because the first round also ran under a round's conditions. The two sides also differ in time, sandbox and load, with no control run. The ledger says: *"Attribute a measured effect to one rule family only after a control run that removes that family alone."* The task's own table shows the runner files did not change, and the task says gates 13c and 13g "point in different directions", so whether the conditions changed at all is not established. The bullet also breaks the task's own Verification line, "nothing listed as not established is stated as a cause elsewhere in it".
   **Raised against:** "The conditions of a round cost about as much again as the tests themselves. The comparison with the maintainer's runs shows this."
   **Must hold:** The paragraph names as a cause of the slowdown only what its evidence shows changed between the rounds. The gap between a round and a run outside one is presented as a separate observation, and whether a round's conditions contributed to the slowdown is listed as not established.
   **Class:** Broken contract
   **Failure:** If the implementer follows the second cause bullet, then `docs/development.md` gives a round's conditions as a reason gate 13j got slower, backed by a comparison that holds no earlier round and no control run.
   **Fix:** In `task_5_plan.md`, keep the suite's growth, mostly in its end-to-end tests, as the one cause found. Move the round-against-outside comparison out of the causes into its own bullet, worded as an observation about the gate's level and not its growth. In the "could not be established" list, say that whether a round's conditions changed between the rounds is not known, with 13c and 13g as the reason. Write the comparison without round seconds, as finding 1 requires.

## Should Fix
1. **`task_1_plan.md` — a failed lookup under `check` prints more than one line.** The task says a failed lookup prints "one line on stderr", but `check` starts the script once per row and leg. When the lookup fails, no link is on `PATH`, so each of the eight children repeats the lookup and prints its own line, and `scripts/typecheck.sh` runs `check` for every unit. Either say that this is accepted, or have the parent tell its children that the lookup already failed. Task 3's "exactly one stderr line about `git`" should then say which sub-commands it covers.
2. **`task_1_plan.md` — a signal sent to `probe` alone behaves differently.** Today `exec` makes `uv` the process that receives a `TERM`. Run as a child, `uv` survives a `TERM` sent only to the wrapper, while the wrapper's `EXIT` trap removes the link it is using. The bullet "so a signal ends the other commands as it does today" does not cover this. State it as accepted, or forward the signal.

## Nice to Have
1. **`task_5_plan.md` — round 2 of `feat_driver_no_session_handoff` is left out.** The first row's command also prints a second full round of that branch, with gate 13j at 1,008 s. It supports the direction, so the citation can name both rounds.
